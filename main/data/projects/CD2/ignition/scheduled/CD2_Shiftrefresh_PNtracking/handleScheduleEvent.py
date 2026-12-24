def handleScheduleEvent():
	logger = system.util.getLogger("CD2 Shift PN Refresh")
	try:
	    now = system.date.now()
	    shiftStart = system.date.setTime(now, system.date.getHour24(now), system.date.getMinute(now), 0)
	    machines = system.db.execQuery("CD2/PN_Tracking/Get_All_Machines")
	    for row in machines:
	        machine = row["MachineName"]
	        machineID = row["MachineID"]
	        lineKey = int(row["LineKey"]) - 1
	        basePath = "[default]Edge Nodes/AREML/CD2/P05/L%02d/%s" % (lineKey, machineID)
	        tags = system.tag.readBlocking([
	            basePath + "/configured",
	            basePath + "/table_name",
	            basePath + "/kpi_operator_name"
	        ])
	        config = tags[0].value
	        tablename = tags[1].value
	        operatorname = tags[2].value
	        if not config or not tablename or tablename == "M3_Data":
	            continue
	
	        openRec = system.db.execQuery(
	            "CD2/PN_Tracking/Get_Open_PN_record",
	            {"machine_name": machine}
	        )
	        if not openRec.getRowCount():
	            continue
	        recID = openRec.getValueAt(0, "ID")
	        mold = openRec.getValueAt(0, "MoldName")
	        starttime = openRec.getValueAt(0, "starttime")
	        result = system.db.execQuery(
	            "CD2/PN_Tracking/Get_AvgCycleTime_PN",
	            {
	                "start": starttime,
	                "end": shiftStart,
	                "table_name": tablename
	            }
	        )
	        avg_cycletime = result.getValueAt(0, 0) if result.getRowCount() and result.getValueAt(0, 0) is not None else 0
	        system.db.execUpdate(
	            "CD2/PN_Tracking/Update_PN_record",
	            {
	                "id": recID,
	                "endtime": shiftStart,
	                "cycle_time": avg_cycletime
	            }
	        )
	        system.db.execUpdate(
	            "CD2/PN_Tracking/Insert_PN_record",
	            {
	                "machine_name": machine,
	                "mold_name": mold,
	                "starttime": shiftStart,
	                "operator_name": operatorname
	            }
	        )
	    logger.info("CD2 shift refresh completed successfully")
	
	except Exception as e:
	    logger.error("CD2 Shift rollover failed: %s" % str(e), e)