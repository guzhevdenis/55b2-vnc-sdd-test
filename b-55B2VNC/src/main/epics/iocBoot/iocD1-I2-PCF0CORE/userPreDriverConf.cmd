############################################################################
## User provided PLC or fast controller driver pre configuration
############################################################################

# Enable parallel callback threads to improve 'I/O Intr' record scanning
#    see https://bugzilla.iter.org/codac/show_bug.cgi?id=10413
callbackParallelThreads

ndsLoadDriver $(PWD)/../c++/nds3-ni5763/target/lib/libnds3-Ni5763.so
ndsCreateDevice Ni5763 B-8

ndsLoadDriver $(PWD)/../c++/DANDrivers/nds-dan-plugin/lib/libnds3-dev-nds-dan-plugin.so
ndsCreateDevice(PluginNDSDAN, "NDSDAN-0", "DAN_PLUGIN_XML=../resources/ni5763-nds-dan-metadata.xml", "DAN=YES")

nds setLogLevelDebug NDSDAN-0

## Load record instances
#- End-of-file marker - do not delete or add lines below!
