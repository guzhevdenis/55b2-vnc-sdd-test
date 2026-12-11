"""Check NI7976 startup, templates, driver PV names and DAN links."""
import re
import xml.etree.ElementTree as ET
from validate_ni5763_instances import EPICS, read, expand, validate as validate_ni5763


def validate():
    validate_ni5763()
    shared = EPICS / "SharedTemplateApp/Db"
    driver = read(EPICS.parent / "c++/nds3-ni5772/src/Ni5772Digitizer.cpp")
    root_pvs = set(re.findall(r'(?:PVDelegate(?:In|Out)|PVVariable(?:In|Out))<.*?>\s*\(\s*"([^"]+)"', driver, re.S))
    names, sources, boards = set(), set(), set()
    for n in range(6):
        boot = EPICS / f"iocBoot/iocD1-I2-PCF{n}CORE"
        app = EPICS / f"PCF{n}CoreApp/Db"
        env = {"TOP": str(EPICS), "PWD": str(EPICS)}
        commands = []
        for line in read(boot / "userPreDriverConf.cmd").splitlines():
            if not line.strip() or line.lstrip().startswith("#"):
                continue
            line = expand(line, env)
            assignment = re.fullmatch(r'epicsEnvSet\("(\w+)",\s*"([^"]*)"\)', line)
            if assignment:
                env[assignment[1]] = assignment[2]
            else:
                commands.append(line)
        startup = "\n".join(commands)
        indices = [2*n+1, 2*n+2]
        expected_boards = {f"DAQ_NI7976-{idx}" for idx in indices}
        assert set(re.findall(r'ndsCreateDevice\(Ni5772Digitizer, "([^"]+)"', startup)) == expected_boards
        for idx in indices:
            assert f'"DAQ_NI7976-{idx}", "RESOURCE=RIO0"' in startup
            assert f'ndsCreateDevice(PluginNDSDAN, "DAQ_NI7976_DAN-{idx}"' in startup
        for bitfile in re.findall(r'"BITFILE=([^"]+)"', startup):
            assert (EPICS / bitfile).is_file(), bitfile
        subst_name = f"PCF{n}_Ni7976.substitutions"
        assert f"DB += {subst_name}" in read(app / "Makefile")
        assert f'dbLoadTemplate("{subst_name}")' in read(boot / "dbToLoad.cmd")
        blocks = re.findall(r'file "([^"]+)"\s*\{\s*pattern\s*\{([^}]+)\}((?:\s*\{[^}]*\})+)\s*\}', read(app / subst_name))
        assert len(blocks) == 3
        for template, keys, rows in blocks:
            keys = [key.strip() for key in keys.split(",")]
            ports = set()
            for row in re.findall(r"\{([^}]+)\}", rows):
                values = re.findall(r'"([^"]*)"', row)
                assert len(keys) == len(values)
                macros = dict(zip(keys, values))
                assert (macros["CBS1"], macros["CBS2"]) == ("D1", "I2")
                port = expand("$(BOARDTYPE)-$(BOARDTYPEIDX)", macros)
                assert port not in ports
                ports.add(port)
                if template == "nds3_StateMachine.template":
                    continue
                assert port in expected_boards
                boards.add(port)
                assert f"DB += {template}" in read(shared / "Makefile")
                db = expand(read(shared / template), macros)
                records = re.findall(r'record\s*\([^,]+,\s*"([^"]+)"\)', db)
                assert records and len(records) == len(set(records))
                assert all(name.startswith(f"D1-I2-HWCF:{port}-") for name in records)
                assert not names.intersection(records), "Duplicate PV names"
                names.update(records)
                assert set(re.findall(r"@asyn\(([^,]+),", db)) == {port}
                if "LabVIEW" in template:
                    reasons = set(re.findall(r'@asyn\([^)]*\)([^"\s]+)', db))
                    assert reasons <= root_pvs, reasons - root_pvs
            expected_ports = expected_boards
            if template == "nds3_StateMachine.template":
                expected_ports = expected_boards | {f"DAQ_NI7976_DAN-{idx}" for idx in indices}
            assert ports == expected_ports
        for idx in indices:
            metadata = ET.parse(EPICS.parent / f"resources/ni7976-{idx}-nds-dan-metadata.xml").getroot().find("nds-dan")
            source = metadata.findtext("sourceName")
            assert source not in sources
            sources.add(source)
            expected_pv = f"DAQ_NI7976-{idx}-DataAcquisitionNode-Data"
            assert metadata.find("nds-pv").get("name") == expected_pv
            assert metadata.find("attribute").get("nds-pv") == expected_pv
            assert metadata.find("nds-pv").get("nelm") == "800000"
            config = ET.parse(EPICS / metadata.findtext("xml")).getroot().find("ICprogram")
            assert config.get("name") == metadata.findtext("ICProgram")
            assert config.find("source").get("name") == source
            assert config.findtext("source/deviceInfo/deviceName") == f"DAQ_NI7976_DAN-{idx}"
    assert len(boards) == len(sources) == 12
    assert 'parameters.find("RESOURCE")' in driver
    assert 'parameters.find("BITFILE")' in driver
    assert "resource.c_str()" in driver and "bitfile.c_str()" in driver
    print(f"OK: 12 NI7976 boards, 12 DAN sources, {len(names)} unique template records.")
    print("RIO0 is a temporary shared mapping, not a physical board assignment.")


if __name__ == "__main__":
    validate()
