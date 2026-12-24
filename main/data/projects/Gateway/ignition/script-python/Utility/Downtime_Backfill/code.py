#start_time = system.date.parse("2026-05-17 22:10:00", "yyyy-MM-dd HH:mm:ss")
##end_time   = system.date.parse("2026-05-18 06:10:00", "yyyy-MM-dd HH:mm:ss")
##start_time = system.date.parse("2026-05-14 22:10:00", "yyyy-MM-dd HH:mm:ss")
#end_time   = system.date.now()
#
#
#def getShift(dt):
#    hour = system.date.getHour24(dt)
#    minute = system.date.getMinute(dt)
#    total_min = hour * 60 + minute
#    A_start = 6*60 + 10
#    B_start = 14*60 + 10
#    C_start = 22*60 + 10
#    if total_min >= A_start and total_min < B_start:
#        return "A"
#    elif total_min >= B_start and total_min < C_start:
#        return "B"
#    else:
#        return "C"
#
#def already_exists_in_tracker(line_key, equipment_key, downtime_start, downtime_end):
#    try:
#        if downtime_end is not None:
#            check_ds = system.db.runPrepQuery(
#                """
#                SELECT COUNT(*) AS cnt
#                FROM DowntimeTracker
#                WHERE LineKey      = ?
#                  AND EquipmentKey = ?
#                  AND CONVERT(VARCHAR, StartTime, 120) = CONVERT(VARCHAR, ?, 120)
#                  AND CONVERT(VARCHAR, EndTime,   120) = CONVERT(VARCHAR, ?, 120)
#                """,
#                [line_key, equipment_key, downtime_start, downtime_end],
#                "localhost"
#            )
#        else:
#            check_ds = system.db.runPrepQuery(
#                """
#                SELECT COUNT(*) AS cnt
#                FROM DowntimeTracker
#                WHERE LineKey      = ?
#                  AND EquipmentKey = ?
#                  AND CONVERT(VARCHAR, StartTime, 120) = CONVERT(VARCHAR, ?, 120)
#                  AND EndTime IS NULL
#                """,
#                [line_key, equipment_key, downtime_start],
#                "localhost"
#            )
#        print check_ds[0]['cnt'] 
#        print check_ds
#        if check_ds and check_ds[0]['cnt'] > 0:
#            return True
#        return False
#
#    except Exception as e:
#        return False
#
#
#def downtime_backlog(lines):
#    for line in lines:
#        try:
#            tableName = "Assy_COS_L{}".format(line)
#            print("Processing Line:", tableName)
#            #### For Assy_COS_L1 tables ####
#            query = """
#                SELECT Time_Stamp,Auto_On,Production_On,
#                    CASE 
#                        WHEN Production_On = 1 AND Auto_On = 1 
#                        THEN 'Running'
#                        ELSE 'Down'
#                    END AS MachineStatus
#                FROM {}
#                WHERE Time_Stamp BETWEEN ? AND ?
#                ORDER BY Time_Stamp ASC
#            """.format(tableName)
#            
#            #### For ABD2_L1_COS tables ####
##            query = """
##                SELECT Datetime as Time_Stamp ,Auto,Prod,
##                    CASE 
##                        WHEN Prod = 1 AND Auto = 1 
##                        THEN 'Running'
##                        ELSE 'Down'
##                    END AS MachineStatus
##                FROM {}
##                WHERE Datetime BETWEEN ? AND ?
##                ORDER BY Datetime ASC
##            """.format(tableName)
#
#            data = system.db.runPrepQuery(query, [start_time, end_time], "localhost")
#            if not data:
#                print("No data for", tableName)
#                continue
#
#            key_data = system.db.execQuery(
#                "KPI/BreakdownTracker/Get_Equipment_Dt",
#                {'equipment': 'Cast On Strap'}
#            )
#            equipment_key  = key_data[0]['equipmentKey']
#            section_key    = key_data[0]['sectionKey']
#            subsection_key = key_data[0]['subsectionKey']
#
#            Cos_tableName = "ABD2_L{}_COS".format(line)
#            line_key_ds = system.db.runPrepQuery(
#                "SELECT linekey FROM line WHERE lineId = ?",
#                [Cos_tableName],
#                "localhost"
#            )
#            if not line_key_ds:
#                print("Line key not found for", Cos_tableName)
#                continue
#            line_key = line_key_ds[0][0]
#
#            prev_status       = None
#            downtime_open     = False
#            downtime_start    = None
#            current_item_code = None
#            current_std_cycle = 0
#
#            for row in data:
#                dt     = row['Time_Stamp']
#                status = row['MachineStatus'] 
#
#                if prev_status is None:
#                    prev_status = status
#                    if status == 'Down':
#                        downtime_open  = True
#                        downtime_start = dt
#                    continue
#
#                if prev_status == 'Running' and status == 'Down':
#                    downtime_open  = True
#                    downtime_start = dt
#
#                    shift_name = getShift(dt)
#                    item_ds = system.db.execQuery(
#                        "KPI/Get/Get_BatteryPartNumber",
#                        {
#                            "datetime": system.date.format(dt, "yyyy-MM-dd"),
#                            "line":  str(line),
#                            "shift": shift_name,
#                            "database": "localhost"
#                        }
#                    )
#                    current_item_code = None
#                    current_std_cycle = 0
#                    if item_ds and len(item_ds) > 0:
#                        current_item_code = item_ds[0]['Battery_part_no']
#                    if current_item_code:
#                        std_ds = system.db.execQuery(
#                            "KPI/Get/Get_StdCycleTime",
#                            {
#                                "item_code": current_item_code,
#                                "line_id":   line,
#                                "database":  "localhost"
#                            }
#                        )
#                        if std_ds and len(std_ds) > 0:
#                            current_std_cycle = std_ds[0]['cycle_time']
#
#                    print("DOWN START", tableName, dt, current_item_code, current_std_cycle)
#
#                elif prev_status == 'Down' and status == 'Running':
#                    if downtime_open:
#                        shift_name = getShift(downtime_start)
#
#                        if already_exists_in_tracker(line_key, equipment_key, downtime_start, dt):
#                            print("SKIPPED (already exists)", tableName, downtime_start, "→", dt)
#                        else:
##                            system.db.execUpdate(
##                                "KPI/BreakdownTracker/Insert_Data_1",
##                                {
##                                    "Sectionkey":   section_key,
##                                    "SubsecKey":    subsection_key,
##                                    "LineKey":      line_key,
##                                    "EquipmentKey": equipment_key,
##                                    "StartTime":    downtime_start,
##                                    "EndTime":      dt,
##                                    "Shift":        shift_name,
##                                    "ItemCode":     current_item_code,
##                                    "StdCycleTime": current_std_cycle
##                                }
##                            )
#                            print("INSERTED", tableName, downtime_start, "→", dt, current_item_code, current_std_cycle)
#
#                        downtime_open = False
#
#                prev_status = status
#
#            if downtime_open:
#                shift_name = getShift(downtime_start)
#
#                if already_exists_in_tracker(line_key, equipment_key, downtime_start, None):
#                    print("SKIPPED open downtime (already exists)", tableName, downtime_start)
#                else:
##                    system.db.execUpdate(
##                        "KPI/BreakdownTracker/Insert_Data_1",
##                        {
##                            "Sectionkey":   section_key,
##                            "SubsecKey":    subsection_key,
##                            "LineKey":      line_key,
##                            "EquipmentKey": equipment_key,
##                            "StartTime":    downtime_start,
##                            "EndTime":      None,
##                            "Shift":        shift_name,
##                            "ItemCode":     current_item_code,
##                            "StdCycleTime": current_std_cycle
##                        }
##                    )
#                    print("OPEN DOWNTIME INSERTED", tableName, downtime_start, "→ NULL")
#
#        except Exception as e:
#            print("ERROR Line {}: {}".format(line, str(e)))
#
#    print("==== BACKFILL COMPLETE ====")
#



# Rev 2 - Back log


# ================================================================
# CONFIG
# ================================================================
IS_SHIFT_END_RUN = True

start_time = system.date.parse("2026-06-12 06:10:00", "yyyy-MM-dd HH:mm:ss")
end_time   = system.date.parse("2026-06-12 14:10:00", "yyyy-MM-dd HH:mm:ss")

# If live run uncomment below:
# IS_SHIFT_END_RUN = False
# end_time = system.date.now()

lines = [1,2,3,4,5,6,7,8]

# ================================================================
# SHIFT HELPERS
# ================================================================
def getShift(dt):
    hour      = system.date.getHour24(dt)
    minute    = system.date.getMinute(dt)
    total_min = hour * 60 + minute
    A_start   = 6*60  + 10
    B_start   = 14*60 + 10
    C_start   = 22*60 + 10
    if total_min >= A_start and total_min < B_start:
        return "A"
    elif total_min >= B_start and total_min < C_start:
        return "B"
    else:
        return "C"

# ================================================================
# TRACKER CHECK
# ================================================================
def already_exists_in_tracker(line_key, equipment_key, downtime_start, downtime_end):
    try:
        if downtime_end is not None:
            check_ds = system.db.runPrepQuery(
                """
                SELECT COUNT(*) AS cnt
                FROM DowntimeTracker
                WHERE LineKey      = ?
                  AND EquipmentKey = ?
                  AND CONVERT(VARCHAR, StartTime, 120) = CONVERT(VARCHAR, ?, 120)
                  AND CONVERT(VARCHAR, EndTime,   120) = CONVERT(VARCHAR, ?, 120)
                """,
                [line_key, equipment_key, downtime_start, downtime_end],
                "localhost"
            )
        else:
            check_ds = system.db.runPrepQuery(
                """
                SELECT COUNT(*) AS cnt
                FROM DowntimeTracker
                WHERE LineKey      = ?
                  AND EquipmentKey = ?
                  AND CONVERT(VARCHAR, StartTime, 120) = CONVERT(VARCHAR, ?, 120)
                """,
                [line_key, equipment_key, downtime_start],
                "localhost"
            )

        print("TRACKER CHECK cnt:", check_ds[0]['cnt'],
              "| start:", downtime_start,
              "| end:", downtime_end)

        if check_ds and check_ds[0]['cnt'] > 0:
            return True
        return False

    except Exception as e:
        print("ERROR in already_exists_in_tracker: {}".format(str(e)))
        return False

# ================================================================
# UPDATE OPEN RECORD HELPER
# ================================================================
# ================================================================
# UPDATE OPEN RECORD HELPER (gap-aware)
# ================================================================
def update_open_downtime(line_key, equipment_key, downtime_start, downtime_end, 
                         section_key, subsection_key, tableName, line):
    """
    If a record exists with matching start and NULL end time,
    instead of directly patching with downtime_end,
    first check if there are intermediate Running/Down cycles
    inside the window — if yes, split them correctly.
    """
    try:
        check_ds = system.db.runPrepQuery(
            """
            SELECT COUNT(*) AS cnt
            FROM DowntimeTracker
            WHERE LineKey      = ?
              AND EquipmentKey = ?
              AND CONVERT(VARCHAR, StartTime, 120) = CONVERT(VARCHAR, ?, 120)
              AND EndTime IS NULL
            """,
            [line_key, equipment_key, downtime_start],
            "localhost"
        )

        if not (check_ds and check_ds[0]['cnt'] > 0):
            return False

        print("OPEN RECORD FOUND — checking for gaps between", downtime_start, "->", downtime_end)

        # ── Fetch all raw records between open start and new end ──────
        gap_query = """
            SELECT Time_Stamp,
                CASE 
                    WHEN Production_On = 1 AND Auto_On = 1 
                    THEN 'Running'
                    ELSE 'Down'
                END AS MachineStatus
            FROM {}
            WHERE Time_Stamp > ?
              AND Time_Stamp <= ?
            ORDER BY Time_Stamp ASC
        """.format(tableName)

        gap_data = system.db.runPrepQuery(
            gap_query, [downtime_start, downtime_end], "localhost"
        )

        if not gap_data:
            # No records in window — patch directly as continuous downtime
            print("NO RECORDS IN WINDOW — patching directly", downtime_start, "->", downtime_end)
#            system.db.runPrepUpdate(
#                """
#                UPDATE DowntimeTracker
#                SET EndTime = ?
#                WHERE LineKey      = ?
#                  AND EquipmentKey = ?
#                  AND CONVERT(VARCHAR, StartTime, 120) = CONVERT(VARCHAR, ?, 120)
#                  AND EndTime IS NULL
#                """,
#                [downtime_end, line_key, equipment_key, downtime_start],
#                "localhost"
#            )
            return True

        # ── Run mini state machine to detect gaps ─────────────────────
        prev_status = 'Down'   # we know machine was down at open start
        seg_start   = downtime_start
        seg_open    = True
        first_seg   = True     # first segment = patch existing NULL record

        for row in gap_data:
            dt     = row['Time_Stamp']
            status = row['MachineStatus']

            # Down → Running (close current down segment)
            if prev_status == 'Down' and status == 'Running':
                if seg_open:
                    shift_name = getShift(seg_start)
                    item_code, std_cycle = fetch_item_and_cycle(seg_start, line)

                    if first_seg:
                        # ✅ Patch the existing NULL record (don't insert new)
                        print("GAP SPLIT — PATCHING first segment", seg_start, "->", dt)
#                        system.db.runPrepUpdate(
#                            """
#                            UPDATE DowntimeTracker
#                            SET EndTime = ?
#                            WHERE LineKey      = ?
#                              AND EquipmentKey = ?
#                              AND CONVERT(VARCHAR, StartTime, 120) = CONVERT(VARCHAR, ?, 120)
#                              AND EndTime IS NULL
#                            """,
#                            [dt, line_key, equipment_key, seg_start],
#                            "localhost"
#                        )
                        first_seg = False
                    else:
                        # ✅ Insert fresh record for subsequent segments
                        print("GAP SPLIT — INSERTING segment", seg_start, "->", dt)
                        insert_downtime(
                            section_key, subsection_key, line_key, equipment_key,
                            seg_start, dt, shift_name,
                            item_code, std_cycle, tableName
                        )
                    seg_open = False

            # Running → Down (open new down segment)
            elif prev_status == 'Running' and status == 'Down':
                seg_start = dt
                seg_open  = True
                print("GAP SPLIT — new DOWN segment starts at", dt)

            prev_status = status

        # ── If still down at end of window ────────────────────────────
        if seg_open:
            if first_seg:
                # Never recovered — patch original NULL record with downtime_end
                print("GAP SPLIT — no recovery found, patching original", seg_start, "->", downtime_end)
#                system.db.runPrepUpdate(
#                    """
#                    UPDATE DowntimeTracker
#                    SET EndTime = ?
#                    WHERE LineKey      = ?
#                      AND EquipmentKey = ?
#                      AND CONVERT(VARCHAR, StartTime, 120) = CONVERT(VARCHAR, ?, 120)
#                      AND EndTime IS NULL
#                    """,
#                    [downtime_end, line_key, equipment_key, seg_start],
#                    "localhost"
#                )
            else:
                # New down segment opened after a recovery — insert fresh
                shift_name = getShift(seg_start)
                item_code, std_cycle = fetch_item_and_cycle(seg_start, line)
                print("GAP SPLIT — INSERTING last open segment", seg_start, "->", downtime_end)
                insert_downtime(
                    section_key, subsection_key, line_key, equipment_key,
                    seg_start, downtime_end, shift_name,
                    item_code, std_cycle, tableName
                )

        return True

    except Exception as e:
        print("ERROR in update_open_downtime: {}".format(str(e)))
        return False

# ================================================================
# PRE-SHIFT OPEN RECORD PATCH
# ================================================================
def patch_preshift_open_records(line_key, equipment_key, shift_start, tableName):
    """
    If an open record (NULL end) exists with StartTime BEFORE shift start,
    it means the machine may have recovered sometime after.
    Find the actual recovery time from the raw table and patch it.
    """
    try:
        open_ds = system.db.runPrepQuery(
            """
            SELECT StartTime
            FROM DowntimeTracker
            WHERE LineKey      = ?
              AND EquipmentKey = ?
              AND EndTime IS NULL
              AND StartTime < ?
            """,
            [line_key, equipment_key, shift_start],
            "localhost"
        )

        if not open_ds:
            print("No pre-shift open records found for patching")
            return

        for rec in open_ds:
            open_start = rec['StartTime']
            print("PRE-SHIFT OPEN RECORD FOUND — StartTime:", open_start)

            # Find when machine recovered AFTER this open start
            recovery_query = """
                SELECT TOP 1 Time_Stamp
                FROM {}
                WHERE Time_Stamp > ?
                  AND Production_On = 1
                  AND Auto_On = 1
                ORDER BY Time_Stamp ASC
            """.format(tableName)

            recovery_ds = system.db.runPrepQuery(
                recovery_query, [open_start], "localhost"
            )

            if recovery_ds:
                recovery_time = recovery_ds[0]['Time_Stamp']
                print("RECOVERY FOUND at:", recovery_time, "— patching open record")
                update_open_downtime(line_key, equipment_key, open_start, recovery_time)
            else:
                print("NO RECOVERY FOUND — machine still down, leaving NULL end")

    except Exception as e:
        print("ERROR in patch_preshift_open_records: {}".format(str(e)))

# ================================================================
# ITEM CODE & STD CYCLE FETCH
# ================================================================
def fetch_item_and_cycle(dt, line):
    shift_name = getShift(dt)
    item_ds = system.db.execQuery(
        "KPI/Get/Get_BatteryPartNumber",
        {
            "datetime": system.date.format(dt, "yyyy-MM-dd"),
            "line":     str(line),
            "shift":    shift_name,
            "database": "localhost"
        }
    )
    item_code = None
    std_cycle = 0
    if item_ds and len(item_ds) > 0:
        item_code = item_ds[0]['Battery_part_no']
    if item_code:
        std_ds = system.db.execQuery(
            "KPI/Get/Get_StdCycleTime",
            {
                "item_code": item_code,
                "line_id":   line,
                "database":  "localhost"
            }
        )
        if std_ds and len(std_ds) > 0:
            std_cycle = std_ds[0]['cycle_time']
    return item_code, std_cycle

# ================================================================
# INSERT HELPER
# ================================================================
def insert_downtime(section_key, subsection_key, line_key, equipment_key,
                    downtime_start, downtime_end, shift_name,
                    item_code, std_cycle, tableName):

    # ── Case 1: end time known — check if open record exists to patch ──
    if downtime_end is not None:
        was_updated = update_open_downtime(
            line_key, equipment_key, downtime_start, downtime_end,
            section_key, subsection_key, tableName,        # ✅ pass these for gap splitting
            getShift(downtime_start)                        # line needed inside
        )
        if was_updated:
            print("PATCHED/SPLIT open record", tableName, downtime_start, "->", downtime_end)
            return

    # ── Case 2: duplicate check ──────────────────────────────────────
    if already_exists_in_tracker(line_key, equipment_key, downtime_start, downtime_end):
        print("SKIPPED (exists)", tableName, downtime_start, "->", downtime_end)
        return

    # ── Case 3: fresh insert ─────────────────────────────────────────
#    system.db.execUpdate(
#        "KPI/BreakdownTracker/Insert_Data_1",
#        {
#            "Sectionkey":   section_key,
#            "SubsecKey":    subsection_key,
#            "LineKey":      line_key,
#            "EquipmentKey": equipment_key,
#            "StartTime":    downtime_start,
#            "EndTime":      downtime_end,
#            "Shift":        shift_name,
#            "ItemCode":     item_code,
#            "StdCycleTime": std_cycle
#        }
#    )
    print("INSERTED", tableName, downtime_start, "->", downtime_end,
          "| LineKey:", line_key, "| Shift:", shift_name, "| Item:", item_code, "| Cycle:", std_cycle)
# ================================================================
# MAIN BACKFILL
# ================================================================
def downtime_backlog(lines):
    for line in lines:
        try:
            tableName = "Assy_COS_L{}".format(line)
            print("\n========== Processing Line:", tableName, "==========")

            # ── Main data query ───────────────────────────────────
            query = """
                SELECT Time_Stamp, Auto_On, Production_On,
                    CASE 
                        WHEN Production_On = 1 AND Auto_On = 1 
                        THEN 'Running'
                        ELSE 'Down'
                    END AS MachineStatus
                FROM {}
                WHERE Time_Stamp BETWEEN ? AND ?
                ORDER BY Time_Stamp ASC
            """.format(tableName)

            data = system.db.runPrepQuery(query, [start_time, end_time], "localhost")
            if not data:
                print("No data for", tableName)
                continue

            # ── Get equipment keys ────────────────────────────────
            key_data = system.db.execQuery(
                "KPI/BreakdownTracker/Get_Equipment_Dt",
                {'equipment': 'Cast On Strap'}
            )
            equipment_key  = key_data[0]['equipmentKey']
            section_key    = key_data[0]['sectionKey']
            subsection_key = key_data[0]['subsectionKey']

            # ── Get line key ──────────────────────────────────────
            Cos_tableName = "ABD2_L{}_COS".format(line)
            line_key_ds = system.db.runPrepQuery(
                "SELECT linekey FROM line WHERE lineId = ?",
                [Cos_tableName],
                "localhost"
            )
            if not line_key_ds:
                print("Line key not found for", Cos_tableName)
                continue
            line_key = line_key_ds[0][0]

            # ✅ Patch any open records from before this shift window
            patch_preshift_open_records(line_key, equipment_key, start_time, tableName)

            # ── Check if machine was already DOWN before shift start ──
            pre_query = """
                SELECT TOP 1 Time_Stamp, Auto_On, Production_On,
                    CASE 
                        WHEN Production_On = 1 AND Auto_On = 1 
                        THEN 'Running'
                        ELSE 'Down'
                    END AS MachineStatus
                FROM {}
                WHERE Time_Stamp < ?
                ORDER BY Time_Stamp DESC
            """.format(tableName)

            pre_data = system.db.runPrepQuery(pre_query, [start_time], "localhost")

            # ── Init state ────────────────────────────────────────
            prev_status       = None
            downtime_open     = False
            downtime_start    = None
            current_item_code = None
            current_std_cycle = 0

            # ✅ Carry-over: machine was down before shift start
            if pre_data and pre_data[0]['MachineStatus'] == 'Down':
                downtime_open  = True
                downtime_start = start_time
                prev_status    = 'Down'
                print("PRE-SHIFT DOWN DETECTED — carry-over from:", pre_data[0]['Time_Stamp'])
                current_item_code, current_std_cycle = fetch_item_and_cycle(start_time, line)

            # ── State machine loop ────────────────────────────────
            for row in data:
                dt     = row['Time_Stamp']
                status = row['MachineStatus']

                if prev_status is None:
                    prev_status = status
                    if status == 'Down':
                        downtime_open  = True
                        downtime_start = dt
                        current_item_code, current_std_cycle = fetch_item_and_cycle(dt, line)
                    continue

                # Running → Down
                if prev_status == 'Running' and status == 'Down':
                    downtime_open  = True
                    downtime_start = dt
                    current_item_code, current_std_cycle = fetch_item_and_cycle(dt, line)
                    print("DOWN START", tableName, dt, current_item_code, current_std_cycle)

                # Down → Running
                elif prev_status == 'Down' and status == 'Running':
                    if downtime_open:
                        shift_name = getShift(downtime_start)
                        insert_downtime(
                            section_key, subsection_key, line_key, equipment_key,
                            downtime_start, dt, shift_name,
                            current_item_code, current_std_cycle, tableName
                        )
                        downtime_open = False

                prev_status = status

            # ── End of data — line still down ─────────────────────
            if downtime_open:
                shift_name = getShift(downtime_start)

                if IS_SHIFT_END_RUN:
                    now = system.date.now()

                    if not system.date.isBefore(now, end_time):
                        # ── Shift has ended ───────────────────────────────────
                        # Record 1: Close current shift downtime
                        # (patches open NULL record if exists, or inserts fresh)
                        insert_downtime(
                            section_key, subsection_key, line_key, equipment_key,
                            downtime_start, end_time, shift_name,
                            current_item_code, current_std_cycle, tableName
                        )

                        # Record 2: Open new record for next shift (NULL end)
                        if already_exists_in_tracker(line_key, equipment_key, end_time, None):
                            print("SKIPPED next shift open (already exists)", tableName, end_time)
                        else:
                            next_shift_name = getShift(end_time)
                            next_item_code, next_std_cycle = fetch_item_and_cycle(end_time, line)
                            insert_downtime(
                                section_key, subsection_key, line_key, equipment_key,
                                end_time, None, next_shift_name,
                                next_item_code, next_std_cycle, tableName
                            )

                    else:
                        # ── Shift still running ───────────────────────────────
                        # Insert open record (NULL end) as placeholder
                        if already_exists_in_tracker(line_key, equipment_key, downtime_start, None):
                            print("SKIPPED open record (already exists)", tableName, downtime_start)
                        else:
                            insert_downtime(
                                section_key, subsection_key, line_key, equipment_key,
                                downtime_start, None, shift_name,
                                current_item_code, current_std_cycle, tableName
                            )
                        print("Open downtime recorded, shift still running", tableName,
                              "now:", now, "shift end:", end_time)

                else:
                    # ── Live run — insert open record (NULL end) ──────────────
                    if already_exists_in_tracker(line_key, equipment_key, downtime_start, None):
                        print("SKIPPED open record (already exists)", tableName, downtime_start)
                    else:
                        insert_downtime(
                            section_key, subsection_key, line_key, equipment_key,
                            downtime_start, None, shift_name,
                            current_item_code, current_std_cycle, tableName
                        )

        except Exception as e:
            print("ERROR Line {}: {}".format(line, str(e)))

    print("\n==== BACKFILL COMPLETE ====")

