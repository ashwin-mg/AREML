def handleTimerEvent():
	#	ABD2.KPI.Archive.LeadConsumption.processLeadConsumption()
#	ABD2.KPI.Archive.LeadConsumption.processUsageVariance()

#''' Script for check Username and the Path is accessible or not '''

	from java.lang import System
	from java.nio.file import Files, Paths
	from java.nio.file.attribute import BasicFileAttributes
	
	logger = system.util.getLogger("Test_username")
	
	path = r"\\Arsrva001\FOF\SAP_MIGO"
	
	try:
	    # Get Windows account running Ignition Gateway
	    windows_user = System.getProperty("user.name")
	
	    logger.info("Gateway Windows User: %s" % windows_user)
	    logger.info("Testing path: [%s]" % path)
	
	    p = Paths.get(path)
	
	    attrs = Files.readAttributes(
	        p,
	        BasicFileAttributes
	    )
	
	    logger.info("SUCCESS - path is accessible")
	    logger.info("Is directory: %s" % attrs.isDirectory())
	    logger.info("Last modified: %s" % attrs.lastModifiedTime())
	
	except Exception as e:
	    logger.error("ERROR: %s" % str(e))
