def handleTimerEvent():
	date_time = system.date.now()
	logger  = system.util.getLogger('execution_start_assy_kpi')
	dt = Utility.Date.datetimeStringFormat(date_time)
	logger.info(str(dt))
	obj = ABD2.KPI.Parallel_Process.Production(date_time)
	obj.assy_kpi_parallel()
	dt2 = Utility.Date.datetimeStringFormat(system.date.now())
	logger.info(str(dt2))