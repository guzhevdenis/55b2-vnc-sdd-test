############################################################################
## User provided PLC or fast controller driver pre configuration
############################################################################

# Enable parallel callback threads to improve 'I/O Intr' record scanning
#    see https://bugzilla.iter.org/codac/show_bug.cgi?id=10413
callbackParallelThreads

# NI5763 board and its matching DAN publisher; identity matches PCF5_Ni5763.substitutions.
epicsEnvSet("BOARDTYPE", "DAQ_NI5763")
epicsEnvSet("BOARDTYPEIDX", "6")
ndsLoadDriver $(PWD)/../c++/nds3-ni5763/target/lib/libnds3-Ni5763.so
ndsCreateDevice(Ni5763, "$(BOARDTYPE)-$(BOARDTYPEIDX)")
ndsLoadDriver $(PWD)/../c++/DANDrivers/nds-dan-plugin/lib/libnds3-dev-nds-dan-plugin.so
ndsCreateDevice(PluginNDSDAN, "$(BOARDTYPE)_DAN-$(BOARDTYPEIDX)", "DAN_PLUGIN_XML=../resources/ni5763-$(BOARDTYPEIDX)-nds-dan-metadata.xml", "DAN=YES")

# Two NI7976/NI5772 boards; identity matches PCF5_Ni7976.substitutions.
# RESOURCE=RIO0 is a temporary mapping; set the actual resource for each board.
epicsEnvSet("BOARDTYPE", "DAQ_NI7976")
epicsEnvSet("NI7976_BITFILE", "$(TOP)/../c++/nds3-ni5772/bitfile/NiFpga_exp_test_FIC.lvbitx")
ndsLoadDriver $(PWD)/../c++/nds3-ni5772/target/lib/libnds3-Ni5772Digitizer.so

epicsEnvSet("BOARDTYPEIDX", "11")
epicsEnvSet("BOARDRESOURCE", "RIO0")
ndsCreateDevice(Ni5772Digitizer, "$(BOARDTYPE)-$(BOARDTYPEIDX)", "RESOURCE=$(BOARDRESOURCE)", "BITFILE=$(NI7976_BITFILE)", "INIT=YES")
ndsCreateDevice(PluginNDSDAN, "$(BOARDTYPE)_DAN-$(BOARDTYPEIDX)", "DAN_PLUGIN_XML=../resources/ni7976-$(BOARDTYPEIDX)-nds-dan-metadata.xml", "DAN=YES")

epicsEnvSet("BOARDTYPEIDX", "12")
epicsEnvSet("BOARDRESOURCE", "RIO0")
ndsCreateDevice(Ni5772Digitizer, "$(BOARDTYPE)-$(BOARDTYPEIDX)", "RESOURCE=$(BOARDRESOURCE)", "BITFILE=$(NI7976_BITFILE)", "INIT=YES")
ndsCreateDevice(PluginNDSDAN, "$(BOARDTYPE)_DAN-$(BOARDTYPEIDX)", "DAN_PLUGIN_XML=../resources/ni7976-$(BOARDTYPEIDX)-nds-dan-metadata.xml", "DAN=YES")

#- End-of-file marker - do not delete or add lines below!