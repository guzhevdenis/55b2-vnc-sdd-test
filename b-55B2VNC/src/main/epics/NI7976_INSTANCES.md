# NI7976 в PCF CORE

В каждом PCF CORE создаются одна NI5763 и две NI7976. Каждая плата имеет свой
`PluginNDSDAN`. PSH остаётся без аппаратных драйверов.

| IOC | NI7976 BOARDTYPEIDX |
| --- | --- |
| PCF0CORE | 1, 2 |
| PCF1CORE | 3, 4 |
| PCF2CORE | 5, 6 |
| PCF3CORE | 7, 8 |
| PCF4CORE | 9, 10 |
| PCF5CORE | 11, 12 |

`BOARDTYPE=DAQ_NI7976`. NDS-имена: `DAQ_NI7976-<index>` и
`DAQ_NI7976_DAN-<index>`. EPICS-префикс:
`$(CBS1)-$(CBS2)-HWCF:$(BOARDTYPE)-$(BOARDTYPEIDX)-`.
CBS1/CBS2 задаются в substitutions как D1/I2.

Драйвер для связки PXIe-7976R + NI5772 называется `Ni5772Digitizer` и собирается
в `nds3-ni5772/target/lib/libnds3-Ni5772Digitizer.so`. Название NDS-класса
не меняется при выборе BOARDTYPE.

## Конфигурация

- `SharedTemplateApp/Db/Ni7976_NDS_LabVIEW_Variables.template` — переменные
  существующего драйвера; тестовые генераторы TEST:* не включены, все records
  имеют префикс экземпляра, включая Step и MaximumAmplitude.
- `SharedTemplateApp/Db/Ni7976_NDS_DataAcquisition.template` — узел acquisition,
  его StateMachine и waveform Data (int16, до 800000 элементов).
- `PCF<n>CoreApp/Db/PCF<n>_Ni7976.substitutions` — две строки экземпляров в каждом
  шаблоне и StateMachine обеих плат и обоих DAN-плагинов.
- `iocBoot/iocD1-I2-PCF<n>CORE/userPreDriverConf.cmd` — загрузка библиотеки один
  раз, затем создание двух плат и двух плагинов. BOARDTYPEIDX и BOARDRESOURCE
  задаются перед каждой командой создания. DAN-библиотека уже загружена в блоке NI5763.
- `dbToLoad.cmd` вызывает `dbLoadTemplate("PCF<n>_Ni7976.substitutions")`.
  Промежуточные db при сборке не создаются; Makefile устанавливает templates
  и substitutions в общую папку db.
- `../resources/ni7976-<index>-nds-dan-metadata.xml` и
  `../resources/ni7976-<index>-dan-config.xml` — индивидуальные подписки и DAN sources.

## Ресурс и bitfile

По текущей договорённости `BOARDRESOURCE=RIO0` у обоих экземпляров на каждом IOC.
Это временное значение: два разных имени NDS с одним RIO0 не выбирают две
разные физические платы. NI5763 также пока использует RIO0. Перед аппаратным
запуском нужно назначить реальные ресурсы в каждой команде создания.

Драйвер принимает `RESOURCE` и `BITFILE`. Путь bitfile в IOC задаётся от TOP,
используется существующий `NiFpga_exp_test_FIC.lvbitx` с соответствующей ему
скомпилированной signature. Для перехода на другую FPGA-программу недостаточно
заменить путь: требуется согласовать bindings драйвера и signature.
Без новых параметров сохраняются прежние значения пути и RIO0.

При ошибке NiFpga_Open экземпляр теперь сообщает об ошибке и прекращает создание,
а не продолжает обращаться к недействительной FPGA-сессии.

## DAN и проверка

Каждый DAN-плагин подписывается на `DAQ_NI7976-<index>-DataAcquisitionNode-Data`.
Размер блока согласован с максимумом DataAcquisition — 800000 int16; число
буферных блоков задано как 8. Частота 10 Гц является **тестовым значением** из
текущего SamplingRate initializer драйвера, а не аппаратной частотой NI7976.
Перед рабочим сбором данных необходимо согласовать частоту, размеры реальных
пакетов и настройки DAN. Сеть и сервер DAN унаследованы из конфигурации NI5763.

Статическая проверка из папки epics:

```text
python tools/validate_ni7976_instances.py
```

Она проверяет оба типа плат, последовательное раскрытие startup-макросов,
соответствие substitutions, уникальность PV и DAN sources, существование bitfile
и соответствие root PV именам в C++ драйвере. Компиляция и аппаратный запуск
требуют CODAC/NDS/NI FPGA; этот скрипт их не заменяет.
