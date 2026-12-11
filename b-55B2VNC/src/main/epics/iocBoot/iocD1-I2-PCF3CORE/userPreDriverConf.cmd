############################################################################
## User provided PLC or fast controller driver pre configuration
############################################################################

# Enable parallel callback threads to improve 'I/O Intr' record scanning
#    see https://bugzilla.iter.org/codac/show_bug.cgi?id=10413
callbackParallelThreads

ndsLoadDriver $(PWD)/../c++/nds3-receiver/target/lib/Nds3Receiver.so
ndsCreateDevice(Nds3Receiver, B-6)

# NI5763 board and its matching DAN publisher; identity matches PCF3_Ni5763.substitutions.
epicsEnvSet("BOARDTYPE", "DAQ_NI5763")
epicsEnvSet("BOARDTYPEIDX", "4")
ndsLoadDriver $(PWD)/../c++/nds3-ni5763/target/lib/libnds3-Ni5763.so
ndsCreateDevice(Ni5763, "$(BOARDTYPE)-$(BOARDTYPEIDX)")
ndsLoadDriver $(PWD)/../c++/DANDrivers/nds-dan-plugin/lib/libnds3-dev-nds-dan-plugin.so
ndsCreateDevice(PluginNDSDAN, "$(BOARDTYPE)_DAN-$(BOARDTYPEIDX)", "DAN_PLUGIN_XML=../resources/ni5763-$(BOARDTYPEIDX)-nds-dan-metadata.xml", "DAN=YES")

#- End-of-file marker - do not delete or add lines below!
