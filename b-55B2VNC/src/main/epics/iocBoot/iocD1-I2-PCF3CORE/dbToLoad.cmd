# Load IOC diagnostics and the NI5763/NI7976 boards with their DAN plugins.
cd "$(TOP)/db"
dbLoadRecords("PCF3-D1-I2-SYSM-iocD1-I2-PCF3CORE.db")

epicsEnvSet("EPICS_DB_INCLUDE_PATH", ".:$(TOP)/db:$(EPICS_BASE)/db")
dbLoadTemplate("PCF3_Ni5763.substitutions")

dbLoadTemplate("PCF3_Ni7976.substitutions")

#- End-of-file marker - do not delete or add lines below!
