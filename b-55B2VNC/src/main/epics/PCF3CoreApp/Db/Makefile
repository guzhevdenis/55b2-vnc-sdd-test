TOP=../..
include $(TOP)/configure/CONFIG
#----------------------------------------
#  ADD MACRO DEFINITIONS AFTER THIS LINE

#----------------------------------------------------
#  Optimization of db files using dbst (DEFAULT: NO)
#DB_OPT = YES

#----------------------------------------------------
# Create and install (or just install)
# databases, templates, substitutions like this


# Install instance substitutions for dbLoadTemplate at IOC startup.
DB += PCF3_Ni5763.substitutions

DB += PCF3_Ni7976.substitutions

# Automagically install .proto files
DB += $(notdir $(wildcard ../*.proto))

# Nds3Receiver db file
DB += Nds3Receiver.db

#----------------------------------------------------
# If <anyname>.db template is not named <anyname>*.template add
# <anyname>_TEMPLATE = <templatename>

include $(TOP)/configure/RULES
#----------------------------------------
#  ADD RULES AFTER THIS LINE
