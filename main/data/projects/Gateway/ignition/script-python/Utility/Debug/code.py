def testRunGet_Lx_COS():
	obj = ABD2.KPI.Get.Production('2025-02-08 13:59:59')
	print obj.Uptime_Lx_COS(tableName = 'ABD2_L1_COS')
	print obj.Availability_Lc_COS(tableName = 'ABD2_L1_COS')
	print obj.Performance_Lx_COS(tableName = 'ABD2_L1_COS')
	print obj.Quality_Lx_COS(tableName = 'ABD2_L1_COS')
	print obj.OEE_Lx_COS(tableName = 'ABD2_L1_COS')

def testRunPut_Lx_COS():
	obj = ABD2.KPI.Put.Production('2025-02-08 13:59:59')
	obj.putUptime_Lx_COS('ABD2_L1_COS')
	obj.putAvailability_Lc_COS('ABD2_L1_COS')
	obj.putPerformance_Lx_COS('ABD2_L1_COS')
	obj.putQuality_Lx_COS('ABD2_L1_COS')
	obj.putOEE_Lx_COS('ABD2_L1_COS')
	
def testRunPut_KPIValue():
	LineID = 'ABD2_L1_COS'
	date = Utility.Date.parseDate('2025-02-08 06:05:00')
	for i in range(60):
		obj = ABD2.KPI.Put.Production(date)
		obj.putUptime_Lx_COS(LineID)
		obj.putAvailability_Lc_COS(LineID)
		obj.putPerformance_Lx_COS(LineID)
		obj.putQuality_Lx_COS(LineID)
		obj.putOEE_Lx_COS(LineID)
		date = system.date.addMinutes(date, 5)
		print i
		print ''