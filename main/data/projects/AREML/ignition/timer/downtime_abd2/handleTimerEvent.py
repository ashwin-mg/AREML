def handleTimerEvent():
	tables = ['PB','BMS','ICW', 'HS']
	for table in tables:
	    ABD2.KPI.Put.machine_status(table)