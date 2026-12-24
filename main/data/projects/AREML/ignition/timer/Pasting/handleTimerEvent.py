def handleTimerEvent():
	#	logger = system.util.getLogger("PastingProductionTest")
#
#	# Create Production class object using current datetime
#	production = ABD2.KPI.Get.Production(system.date.now())
#
#	logger.info("========== PASTING PRODUCTION TEST ==========")
#	logger.info("Shift: %s" % production.shift)
#	logger.info("Start Date: %s" % production.start_date)
#	logger.info("End Date: %s" % production.end_date)
#
#	# Test Lines 1 to 4
#	for line in [1, 2, 3, 4]:
#
#		# Actual Production
#		actual_production = production.assy_production_pasting(line)
#
#		# Target Production
#		target_production = production.assy_trg_production(line)
#
#		# Downtime and Micro Stoppage
#		downtime = production.assy_downtime(line)
#
#		total_downtime = downtime[0]
#		micro_stoppage = downtime[1]
#
#		logger.info(
#			"Line %s | Actual Production = %s | Target Production = %s | Total Downtime = %s min | Micro Stoppage = %s min"
#			% (
#				line,
#				actual_production,
#				target_production,
#				total_downtime,
#				micro_stoppage
#			)
#		)
#
#	logger.info("=============================================")
	logger = system.util.getLogger("PastingProductionTest")

	# Create Production class object using current datetime
	production = ABD2.KPI.Get.Production(system.date.now())

#	logger.info("========== PASTING PRODUCTION TEST ==========")
#	logger.info("Shift: %s" % production.shift)
#	logger.info("Start Date: %s" % production.start_date)
#	logger.info("End Date: %s" % production.end_date)

	# Line 1 -> L00
	# Line 2 -> L01
	# Line 3 -> L02
	# Line 4 -> L03
	line_mapping = {
		1: "L00",
		2: "L01",
		3: "L02",
		4: "L03"
	}

	for line in [1, 2, 3, 4]:

		# Get production values
#		actual_production = production.assy_production_pasting(line)
		target_production = production.assy_trg_production(line)

		# Get downtime values
		downtime = production.assy_downtime(line)
		itemcode = production.assy_itemcode(line)
		status = production.assy_pasting_linestatus(line)

		total_downtime = downtime[0]
		micro_stoppage = downtime[1]

		# Get Edge Node line
		edge_line = line_mapping[line]

		base_path = "[default]Edge Nodes/AREML/ABD2/P02/SEC01/SUBSEC02/%s/" % edge_line

		# Tag paths
		production_path = base_path + "kpi_line_production"
		target_path = base_path + "kpi_line_trgproduction"
		downtime_path = base_path + "kpi_line_downtime"
		microstoppage_path = base_path + "kpi_recorded_microstoppage"
		itemcode_path = base_path + "kpi_line_itemcode"
		status_path = base_path + "kpi_line_status"

		# Write values to tags
		tag_paths = [
#			production_path,
			#target_path,
			downtime_path,
			microstoppage_path,
			itemcode_path,
			status_path
		]

		tag_values = [
#			actual_production,
			#target_production,
			total_downtime,
			micro_stoppage,
			itemcode,
			status
		]

		system.tag.writeBlocking(
			tag_paths,
			tag_values
		)
#
#		logger.info(
#			"Line %s | Actual Production = %s | Target Production = %s | Total Downtime = %s min | Micro Stoppage = %s min|Status = %s "
#			% (
#				line,
#				actual_production,
#				target_production,
#				total_downtime,
#				micro_stoppage,
#				status
#			)
#		)
#
#	logger.info("========== TAG WRITE COMPLETE ==========")