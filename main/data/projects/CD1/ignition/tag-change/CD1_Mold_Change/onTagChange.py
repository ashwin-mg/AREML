def onTagChange(initialChange, newValue, previousValue, event, executionCount):
	if initialChange:
		return
	if newValue is None or newValue.value is None:
		return
	tag_path = str(event.getTagPath())
	if tag_path.startswith("[default]Edge Nodes_Shift/"):
		return
	logger = system.util.getLogger("CD1_mold_change")
	try:
		date = system.date.now()
		machine_folder = tag_path.rsplit("/", 1)[0]
		tags = system.tag.readBlocking([
			machine_folder + "/kpi_machine_name",
			machine_folder + "/table_name",
			machine_folder + "/kpi_operator_name"
		])
		machine_name = tags[0].value
		table_name = tags[1].value
		operator_name = tags[2].value if tags[2].value is not None else ""
		mold_name = newValue.value

		op_params = {"machine_name": machine_name}
		open_record = system.db.execQuery("CD_Operations/PN_Tracking/Get_Open_PN_record", op_params)

		if open_record is not None and open_record.getRowCount() > 0:
			record_id = open_record.getValueAt(0, "ID")
			start = open_record.getValueAt(0, "starttime")
			mold_rs = system.db.execQuery(
				"CD_Operations/PN_Tracking/Get_MoldName",
				{"mold_name": mold_name, "machine_name": machine_name}
			)
			if mold_rs is not None and mold_rs.getRowCount() > 0:
				mold_data = mold_rs.getValueAt(0, 0)

			if table_name:
				cycle_result = system.db.execQuery(
					"CD_Operations/PN_Tracking/Get_AvgCycleTime_PN",
					{"start": start, "end": date, "table_name": table_name}
				)
				if cycle_result is not None and cycle_result.getRowCount() > 0 and cycle_result.getValueAt(0, 0) is not None:
					cycle_time = cycle_result.getValueAt(0, 0)
				else:
					cycle_time = 0
			else:
				cycle_time = 0

			system.db.execUpdate(
				"CD_Operations/PN_Tracking/Update_PN_record",
				{"endtime": date, "cycle_time": cycle_time, "id": record_id}
			)
			insert_result = system.db.execUpdate(
				"CD_Operations/PN_Tracking/Insert_PN_record",
				{
					"starttime": date,
					"machine_name": machine_name,
					"mold_name": mold_name,
					"operator_name": operator_name
				}
			)
			logger.info("Existing PN record closed and new PN record inserted: " + str(insert_result))
		else:
			insert_result = system.db.execUpdate(
				"CD_Operations/PN_Tracking/Insert_PN_record",
				{
					"starttime": date,
					"machine_name": machine_name,
					"mold_name": mold_name,
					"operator_name": operator_name
				}
			)
			logger.info("New PN record inserted because no open record existed: " + str(insert_result))
	except Exception as e:
		logger.error("========== CD1 Mold Name Script FAILED ==========")
		logger.error("Exception Type: " + str(type(e)))
		logger.error("Exception Message: " + str(e))
		logger.error("Full Exception / Stack Trace:", e)
