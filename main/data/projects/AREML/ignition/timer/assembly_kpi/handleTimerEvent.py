def handleTimerEvent():
	date_time = system.date.now() #system.date.addDays(system.date.now(), -3)
	dt = Utility.Date.datetimeStringFormat(date_time)
	obj = ABD2.KPI.Get.Production(date_time)
	obj.assy_kpi()
	dt2 = Utility.Date.datetimeStringFormat(system.date.now())
	#(system.date.addDays(system.date.now(), -3))