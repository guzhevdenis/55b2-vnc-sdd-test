"""Check NI5763 deployment links without requiring CODAC or hardware."""
from pathlib import Path
import re
import xml.etree.ElementTree as ET

EPICS = Path(__file__).resolve().parents[1]
MAIN = EPICS.parent


def read(path):
    return path.read_text(encoding="utf-8")


def expand(text, macros):
    return re.sub(r"\$\((\w+)\)", lambda m: macros[m[1]], text)


def validate():
    names = set()
    sources = set()
    record_count = 0
    shared = EPICS / "SharedTemplateApp/Db"
    for n in range(6):
        boot = EPICS / f"iocBoot/iocD1-I2-PCF{n}CORE"
        app = EPICS / f"PCF{n}CoreApp/Db"
        identity = {"CBS1": "D1", "CBS2": "I2", "BOARDTYPEIDX": str(n + 1)}
        board = f"DAQ_NI5763-{n + 1}"
        plugin = f"DAQ_NI5763_DAN-{n + 1}"
        startup = read(boot / "userPreDriverConf.cmd")
        env = dict(re.findall(r'epicsEnvSet\("(\w+)",\s*"([^"]*)"\)', startup))
        assert env["BOARDTYPE"] == "DAQ_NI5763", boot
        assert env["BOARDTYPEIDX"] == identity["BOARDTYPEIDX"], boot
        startup = expand(startup.replace("$(PWD)", "."), env)
        assert startup.count(f'ndsCreateDevice(Ni5763, "{board}")') == 1, boot
        assert startup.count(f'ndsCreateDevice(PluginNDSDAN, "{plugin}"') == 1, boot
        subst_name = f"PCF{n}_Ni5763.substitutions"
        makefile = read(app / "Makefile")
        assert f"DB += {subst_name}" in makefile
        assert f"DB += PCF{n}_Ni5763.db" not in makefile
        assert f'dbLoadTemplate("{subst_name}")' in read(boot / "dbToLoad.cmd")
        subst = read(app / subst_name)
        blocks = re.findall(r'file "([^"]+)"\s*\{\s*pattern\s*\{([^}]+)\}((?:\s*\{[^}]*\})+)\s*\}', subst)
        assert len(blocks) == 3, subst_name
        state_roots = set()
        for template, keys, rows in blocks:
            keys = [key.strip() for key in keys.split(",")]
            for row in re.findall(r"\{([^}]+)\}", rows):
                values = re.findall(r'"([^"]*)"', row)
                assert len(values) == len(keys)
                macros = dict(zip(keys, values))
                assert all(macros[key] == identity[key] for key in ("CBS1", "CBS2", "BOARDTYPEIDX"))
                port = expand("$(BOARDTYPE)-$(BOARDTYPEIDX)", macros)
                if template == "nds3_StateMachine.template":
                    state_roots.add(port)
                    continue  # Installed CODAC template is checked at IOC startup.
                assert port == board
                assert f"DB += {template}" in read(shared / "Makefile")
                db = expand(read(shared / template), macros)
                records = re.findall(r'record\([^,]+,\s*"([^"]+)"\)', db)
                assert records and len(records) == len(set(records))
                assert not names.intersection(records), "Duplicate PV names across IOCs"
                names.update(records)
                record_count += len(records)
                ports = re.findall(r"@asyn\(([^,]+),", db)
                assert ports and set(ports) == {board}, template
        assert state_roots == {board, plugin}
        metadata_path = re.search(r'DAN_PLUGIN_XML=([^"\s]+)', startup)[1]
        metadata = ET.parse(EPICS / metadata_path).getroot().find("nds-dan")
        source = metadata.findtext("sourceName")
        assert source not in sources, "Duplicate DAN sourceName"
        sources.add(source)
        expected = board + "-DataAcquisitionNode_FissCh-Data"
        assert metadata.find("nds-pv").get("name") == expected
        assert metadata.find("attribute").get("nds-pv") == expected
        config = ET.parse(EPICS / metadata.findtext("xml")).getroot().find("ICprogram")
        assert config.get("name") == metadata.findtext("ICProgram")
        assert config.find("source").get("name") == source
        assert config.findtext("source/deviceInfo/deviceName") == plugin
    psh = EPICS / "iocBoot/iocD1-I2-PSH0CORE"
    assert "ndsCreateDevice(Ni5763" not in read(psh / "userPreDriverConf.cmd")
    assert "Ni5763" not in read(psh / "dbToLoad.cmd")
    print(f"OK: 6 boards, 6 matched DAN sources, {record_count} unique template records; PSH has no board.")
    print("CODAC StateMachine template expansion and hardware startup require the target environment.")


if __name__ == "__main__":
    validate()
