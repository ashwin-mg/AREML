def handleScheduleEvent():
	logger = system.util.getLogger('CD2 Shift Refresh')
	CD2.KPI.Get.refresh_downtime_tracking()
	logger.info('Cd2 Shift Refreshed')