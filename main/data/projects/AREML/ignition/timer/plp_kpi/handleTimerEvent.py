def handleTimerEvent():
	date_time = system.date.now()
	# Production values to tags 
	obj = ABD2.KPI.Get.Production(date_time)
	#obj.plp_kpi()
	obj.pasting_kpi(shift_tag = 'Edge Nodes/AREML')