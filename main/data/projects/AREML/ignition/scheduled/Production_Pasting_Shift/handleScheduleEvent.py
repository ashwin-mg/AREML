def handleScheduleEvent():
	logger = system.util.getLogger('Shift Calculation for Pasting')
	logger.info(str(system.date.now()))
	date = system.date.addHours(system.date.now(), -1)
	prod = ABD2.KPI.Get.Production(date)
	shiftDetails = Utility.Date.shift(date)
	prod.shift = shiftDetails.get('ShiftName')
	prod.start_date = shiftDetails.get('StartDateTime')
	prod.end_date = shiftDetails.get('EndDateTime')
	prod.pasting_kpi(shift_tag = 'Edge Nodes_Shift/AREML_Shift')
#	line_mapping = {
#		1: "L00",
#		2: "L01",
#		3: "L02",
#		4: "L03"
#	}
#	for line in [1, 2, 3, 4]:
#		edge_line = line_mapping[line]
#		base_path = "[default]Edge Nodes_Shift/AREML_Shift/ABD2/P02/SEC01/SUBSEC02/%s/" % edge_line 
#		target_path = base_path + "kpi_line_trgproduction"	
#		target_production = prod.assy_trg_production(line)
#		system.tag.writeBlocking(target_path,target_production)
	logger.info(str(system.date.now()))