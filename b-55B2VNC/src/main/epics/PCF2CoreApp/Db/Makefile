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
DB += nds-dan_NDSDAN.template
DB += nds-dan_NDSDANCP.template
DB += my_nds3_DataAcquisition.template

# Install instance substitutions for dbLoadTemplate at IOC startup.
DB += PCF2_Ni5763.substitutions

DB += PCF2_Ni7976.substitutions

# Automagically install .proto files
DB += $(notdir $(wildcard ../*.proto))


#----------------------------------------------------
# If <anyname>.db template is not named <anyname>*.template add
# <anyname>_TEMPLATE = <templatename>

include $(TOP)/configure/RULES
#----------------------------------------
#  ADD RULES AFTER THIS LINE
