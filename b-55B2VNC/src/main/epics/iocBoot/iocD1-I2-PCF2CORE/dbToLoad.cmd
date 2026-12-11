# Load IOC diagnostics and the NI5763/NI7976 boards with their DAN plugins.
cd "$(TOP)/db"
dbLoadRecords("PCF2-D1-I2-SYSM-iocD1-I2-PCF2CORE.db")

epicsEnvSet("EPICS_DB_INCLUDE_PATH", ".:$(TOP)/db:$(EPICS_BASE)/db")
dbLoadTemplate("PCF2_Ni5763.substitutions")

dbLoadTemplate("PCF2_Ni7976.substitutions")

#- End-of-file marker - do not delete or add lines below!
