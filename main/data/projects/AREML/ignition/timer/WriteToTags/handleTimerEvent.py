def handleTimerEvent():
	# currently writing to the tags 
	date_time = system.date.now()
	obj = ABD2.KPI.Get.Production(date_time)
	obj.section_plp_avg()