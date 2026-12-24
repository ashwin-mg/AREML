def machine_status(date, no_line=8):
	logger = system.util.getLogger('ABD2_downtime_trace')
	
	shift_data = Utility.Date.shift(date)
	start_date = Utility.Date.datetimeStringFormat(
	    shift_data.get('StartDateTime')
	)
	asy_base_line_id = 'ABD2_L{line}_COS'
	asy_base_tag_path = '[default]Edge Nodes/AREML/ABD2/P02/SEC02/L0{line_no}'
	for line in range(1, no_line + 1):
	
	
	    asy_line_id = asy_base_line_id.format(line=line)
	
	    asy_tag_path = asy_base_tag_path.format(line_no=line - 1)
	
	    status_tag = asy_tag_path + '/kpi_line_status'
	    downtime_tag = asy_tag_path + '/downtime_start_time'
	
	    try:
	        machine_data = system.db.execQuery(
	            'KPI/Get/Get_Machine_status_Assy_new',
	            {
	                'tableName': asy_line_id,
	                'shiftStart': start_date
	            }
	        )
	
	    except Exception as e:
	        system.util.getLogger("ASSY_DB").error(
	            "Line {} DB Error: {}".format(line, e)
	        )
	        continue  
	    present_status = str(
	        system.tag.readBlocking([status_tag])[0].value
	    )
	
	    if machine_data:
	
	        machine_status_value = machine_data[0][0]
	        downtime_initiated = machine_data[0][1]
	
	        if machine_status_value == 'Down' and present_status != 'Down':
	            system.tag.writeBlocking(
	                [downtime_tag],
	                [downtime_initiated]
	            )
	
	    else:
	        machine_status_value = present_status
#	    logger.info(str(status_tag))
#	    logger.info(str(machine_status_value))
	    system.tag.writeBlocking(
	        [status_tag],
	        [machine_status_value]
	    )
def machine_status_test(date, start_line=8, no_line=8):
    import sys
    logger = system.util.getLogger("ASSY_STATUS")
    shift_data = Utility.Date.shift(date)
    start_date = Utility.Date.datetimeStringFormat(shift_data.get('StartDateTime'))

    asy_base_line_id = 'ABD2_L{line}_COS'
    asy_base_tag_path = '[default]Edge Nodes/AREML/ABD2/P02/SEC02/L0{line_no}'

    for line in range(start_line, no_line + 1):
        try:
            asy_line_id = asy_base_line_id.format(line=line)
            asy_tag_path = asy_base_tag_path.format(line_no=line - 1)

            status_tag      = asy_tag_path + '/kpi_line_status'
            downtime_tag    = asy_tag_path + '/downtime_start_time'
            downtime_id_tag = asy_tag_path + '/Downtime_ID'

            # --- NEW TAG: persists the open (unresolved) downtime DB key ---
            open_dt_key_tag = asy_tag_path + '/open_downtime_key'

            last_processed_id = system.tag.readBlocking([downtime_id_tag])[0].value
            open_downtime_key = system.tag.readBlocking([open_dt_key_tag])[0].value

            # ----------------------------------------------------------------
            # Build query
            # ----------------------------------------------------------------
            if last_processed_id and int(last_processed_id) > 0:
                query = """
                    SELECT
                        ID,
                        Prod,
                        Auto,
                        datetime,
                        CASE
                            WHEN Prod=1 AND Auto=1 THEN 'Running'
                            ELSE 'Down'
                        END AS MachineStatus
                    FROM {tableName}
                    WHERE ID > ?
                    ORDER BY ID ASC
                """.format(tableName=asy_line_id)
                params = [last_processed_id]
            else:
                query = """
                    SELECT TOP 40
                        ID,
                        Prod,
                        Auto,
                        datetime,
                        CASE
                            WHEN Prod=1 AND Auto=1 THEN 'Running'
                            ELSE 'Down'
                        END AS MachineStatus
                    FROM {tableName}
                    WHERE datetime > ?
                    ORDER BY ID DESC
                """.format(tableName=asy_line_id)
                params = [start_date]

            machine_data = system.db.runPrepQuery(query, params, "localhost")
            if not machine_data or len(machine_data) == 0:
                continue

            machine_data = sorted(machine_data, key=lambda x: x['ID'])

            # ----------------------------------------------------------------
            # Resolve equipment / line keys (only for COS lines)
            # ----------------------------------------------------------------
            if 'COS' not in asy_line_id.split('_'):
                continue

            key_list = system.db.execQuery(
                'KPI/BreakdownTracker/Get_Equipment_Dt',
                {'equipment': 'Cast On Strap'}
            )
            equipment_key   = key_list[0]['equipmentKey']
            section_key     = key_list[0]['sectionKey']
            subsection_key  = key_list[0]['subsectionKey']

            line_key_ds = system.db.runPrepQuery(
                "SELECT linekey FROM line WHERE lineId = ?",
                [asy_line_id],
                "localhost"
            )
            if len(line_key_ds) == 0:
                continue
            line_key = line_key_ds[0]['linekey']

            item_code      = ''
            std_cycle_time = 0

            # ----------------------------------------------------------------
            # Determine the starting status.
            # Read the persisted tag rather than the live tag so we survive
            # restarts without losing state.
            # ----------------------------------------------------------------
            present_status = str(system.tag.readBlocking([status_tag])[0].value)
            previous_status = present_status

            latest_processed_id = last_processed_id
            batch_down_start    = None

            # If there is already an open downtime in the DB we note its key
            # so we can close it when the machine recovers.
            current_open_downtime_key = open_downtime_key if open_downtime_key else None

            # ----------------------------------------------------------------
            # If the persisted status is already "Down", reconstruct
            # batch_down_start from the downtime_tag so we don't lose it.
            # ----------------------------------------------------------------
            if previous_status == 'Down':
                persisted_down_start = system.tag.readBlocking([downtime_tag])[0].value
                if persisted_down_start is not None:
                    batch_down_start = persisted_down_start

            # ----------------------------------------------------------------
            # Main processing loop
            # ----------------------------------------------------------------
            for row in machine_data:
                row_id     = row['ID']
                row_status = row['MachineStatus']
                row_time   = row['datetime']

                latest_processed_id = row_id

                # ---------- Running → Down: start of a downtime ----------
                if previous_status == 'Running' and row_status == 'Down':
                    batch_down_start = row_time

                    # Guard: only insert if there is no open record already
                    if current_open_downtime_key is None:
                        down_shift = Utility.Date.shift(batch_down_start).get('ShiftName')
                        SourceId = None
                        new_dt_key = system.db.execUpdate(
                            path="KPI/BreakdownTracker/Insert_Data",
                            parameters={
                                "Sectionkey"   : section_key,
                                "SubsecKey"    : subsection_key,
                                "LineKey"      : line_key,
                                "EquipmentKey" : equipment_key,
                                "StartTime"    : batch_down_start,
                                "Shift"        : down_shift,
                                "ItemCode"     : item_code,
                                "StdCycleTime" : std_cycle_time,
                                "SourceId"     : SourceId
                            },
                            getKey=True
                        )
                        current_open_downtime_key = new_dt_key
                    else:
                        logger.warn(
                            "Running→Down ignored for {} at {} — open DT {} already exists".format(
                                asy_line_id, row_time, current_open_downtime_key
                            )
                        )

                # ---------- Down → Running: close the open downtime ----------
                elif previous_status == 'Down' and row_status == 'Running':
                    if current_open_downtime_key is not None and batch_down_start is not None:

                        actual_start = batch_down_start
                        actual_end   = row_time

                        # Guarantee chronological order (defensive)
                        if actual_end < actual_start:
                            actual_start, actual_end = actual_end, actual_start

                        last_shift     = Utility.Date.shift(actual_start).get('ShiftName')
                        end_shift_data = Utility.Date.shift(actual_end)
                        end_shift      = end_shift_data.get('ShiftName')

                        if last_shift == end_shift:
                            # Simple case: downtime stays within one shift
                            system.db.execUpdate(
                                "KPI/BreakdownTracker/Update_Data",
                                {
                                    "EndTime"     : actual_end,
                                    "UpdatedTime" : system.date.now(),
                                    "DowntimeID"  : current_open_downtime_key
                                }
                            )
                        else:
                            # Downtime crosses a shift boundary — split it.
                            start_shift_data  = Utility.Date.shift(actual_start)
                            shift_end_time    = start_shift_data.get('EndDateTime')
                            next_shift_start  = end_shift_data.get('StartDateTime')

                            # Close the existing open record at shift boundary
                            system.db.execUpdate(
                                "KPI/BreakdownTracker/Update_Data",
                                {
                                    "EndTime"     : shift_end_time,
                                    "UpdatedTime" : system.date.now(),
                                    "DowntimeID"  : current_open_downtime_key
                                }
                            )

                            # Insert second record for the next shift
                            SourceId = None
                            second_dt_key = system.db.execUpdate(
                                path="KPI/BreakdownTracker/Insert_Data",
                                parameters={
                                    "Sectionkey"   : section_key,
                                    "SubsecKey"    : subsection_key,
                                    "LineKey"      : line_key,
                                    "EquipmentKey" : equipment_key,
                                    "StartTime"    : next_shift_start,
                                    "Shift"        : end_shift,
                                    "ItemCode"     : item_code,
                                    "StdCycleTime" : std_cycle_time,
                                    "SourceId"     : SourceId
                                },
                                getKey=True
                            )
                            system.db.execUpdate(
                                "KPI/BreakdownTracker/Update_Data",
                                {
                                    "EndTime"     : actual_end,
                                    "UpdatedTime" : system.date.now(),
                                    "DowntimeID"  : second_dt_key
                                }
                            )

                        # Reset open-downtime tracking
                        current_open_downtime_key = None
                        batch_down_start          = None

                # (Down→Down and Running→Running: no action needed)

                previous_status = row_status

            # ----------------------------------------------------------------
            # Persist state after processing all rows
            # ----------------------------------------------------------------
            system.tag.writeBlocking([downtime_id_tag], [latest_processed_id])

            # Persist the open downtime key (None / null clears it)
            system.tag.writeBlocking(
                [open_dt_key_tag],
                [current_open_downtime_key if current_open_downtime_key is not None else 0]
            )

            # Update live status tag
            latest_row    = machine_data[-1]
            latest_status = latest_row['MachineStatus']
            system.tag.writeBlocking([status_tag], [latest_status])

            # Update downtime start tag
            if latest_status == 'Down' and batch_down_start is not None:
                system.tag.writeBlocking([downtime_tag], [batch_down_start])
            else:
                system.tag.writeBlocking([downtime_tag], [None])

        except Exception as e:
            logger.error(
                "Line {} Error: {}".format(line, str(sys.exc_info()))
            )