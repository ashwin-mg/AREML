def handleTimerEvent():
	line_prefix = 'ABD2_L'
	line_prefix1 = 'ABD2_BW'
	
	# Start with the current system time
	currentDateTime = system.date.now()
	#currentDateTime = Utility.Date.parseDate('2025-05-05 23:59:30')
	# Loop through 60 intervals (5 mins each)
	for i in range(1):
		for line_num in range(1, 9):  # For ABD2_L1_COS to ABD2_l8_COS
		    lineID = line_prefix + str(line_num) + "_COS"
		    obj = ABD2.KPI.Put.Production(currentDateTime)
		    # Assembly Uptime
		    obj.putuptime_lx_cos(lineID)
		    # Assembly Availability
		    obj.putAvailability_Lx_COS(lineID)
		    # Assembly Performance
		    obj.putPerformance_Lx_COS(lineID)
		    # Assembly Quality
		    obj.putQuality_Lx_COS(lineID)
		    # Assembly OEE
		    obj.putOEE_Lx_COS(lineID)
	    
		for line_num in range(1, 5):  # For ABD2_BW1 to ABD2_BW4
		    lineID = line_prefix1 + str(line_num)
		    obj = ABD2.KPI.Put.Production(currentDateTime)
		    # Assembly Uptime
		    obj.putUptime_BWx(lineID)
		    # Assembly Availability
		    obj.putAvailability_BWx(lineID)
		    # Assembly Performance
		    obj.putPerformance_BWx(lineID)
		    # Assembly Quality
		    obj.putQuality_BWx(lineID)
		    # Assembly OEE
		    obj.putOEE_BWx(lineID)
	    
	    
	    
		    # Move to the next 5-minute interval
		    #current_datetime = system.date.addMinutes(current_datetime, 5)