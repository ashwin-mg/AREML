def handleTimerEvent():
	date_time = system.date.now()
	obj = ABD2.KPI.Get.Production(date_time)
	obj.assy_production()