def handleScheduleEvent():
	line_prefix = 'ABD2_BW'
	
	# Start with the current system time
	currentDateTime = system.date.now()
	
	# Loop through 60 intervals (5 mins each)
	for i in range(1):
	    for line_num in range(1, 5):  # For ABD2_BW1 to ABD2_BW4
	        lineID = line_prefix + str(line_num)
	        obj = ABD2.KPI.Put.Production(currentDateTime)
	        result = obj.putQuality_Lx_COS(LineID)
	        print "Iteration:", i, "Line:", lineID, "Time:", currentDateTime, "Result:", result
	    
	    # Move to the next 5-minute interval
	    #current_datetime = system.date.addMinutes(current_datetime, 5)
