def handleScheduleEvent():
	logger = system.util.getLogger("CD2 Shift PN Refresh")
	try:
	    shiftStart = system.date.now()
	    shiftStart = system.date.setTime(
	        shiftStart,
	        system.date.getHour24(shiftStart),
	        system.date.getMinute(shiftStart),
	        0
	    )
	    machines = system.db.runNamedQuery("CD2/PN_Tracking/Get_All_Machines")
	    for row in machines:
	        machine = row["MachineName"]
	        openRec = system.db.runNamedQuery(
	            "CD2/PN_Tracking/Get_Open_PN_record",
	            {
	                "machine_name": machine
	            }
	        )
	        if openRec.getRowCount() == 0:
	            continue
	        recID = openRec.getValueAt(0, "ID")
	        moldData = system.db.runPrepQuery(
	            "select MoldName from CD2_PNTracking where ID = ?",
	            [recID]
	        )
	        if len(moldData) == 0:
	            logger.warn("Record exists but mold missing")
	            continue
	        mold = moldData[0]["MoldName"]
	        system.db.runNamedQuery(
	            "CD2/PN_Tracking/Update_PN_record",
	            {
	                "id": recID,
	                "endtime": shiftStart
	            }
	        )
	        if not mold or mold == "NA":
	            continue
	        system.db.runNamedQuery(
	            "CD2/PN_Tracking/Insert_PN_record",
	            {
	                "machine_name": machine,
	                "mold_name": mold,
	                "starttime": shiftStart
	            }
	        )
	except Exception as e:
	    logger.error("CD2 Shift rollover failed : %s" % str(e))