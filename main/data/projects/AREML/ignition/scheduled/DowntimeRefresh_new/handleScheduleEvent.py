def handleScheduleEvent():
	logger = system.util.getLogger('Shift Refresh')
	logger.info('Shift Refresh Started')
	ABD2.KPI.Get.refresh_downtime_tracking_new()
	logger.info('Shift Refreshed')