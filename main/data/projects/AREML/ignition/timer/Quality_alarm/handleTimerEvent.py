def handleTimerEvent():
	try:
	    Utility.Mtalkz_Quality.database_status(sectionKey = 2, subSectionKey = None)
	except Exception as e:
	    system.util.getLogger("DB_Status").error("Error in database_status: " + str(e))