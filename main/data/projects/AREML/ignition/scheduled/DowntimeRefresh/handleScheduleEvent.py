def handleScheduleEvent():
	logger = system.util.getLogger('Shift Refresh')
	logger.info('Shift Refresh Started')
	EQUIPMENTS = ['COS', 'PB', 'BMS', 'ICW', 'HS']
	ABD2.KPI.Get.refresh_downtime_tracking(EQUIPMENTS)
	logger.info('Shift Refreshed')