def handleTimerEvent():
	ABD2.KPI.Downtime_Status.machine_status(
		system.date.now(),
		no_line=7
	)
	