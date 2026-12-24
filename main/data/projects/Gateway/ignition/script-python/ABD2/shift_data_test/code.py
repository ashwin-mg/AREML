# =========================================================
# Author: Nikhil Farande
# Date: 25-06-2026
# Desc: Get the all mold running on line for time period
# =========================================================
def mold_running(start, end, shift, line):
    'Returns the running molds in a line'
    linekey = line + 4  # map physical line number to traceability table's line key
    path = 'KPI/Report/Get_PartNumber'
    params = {
        'database': ABD2.KPI.Get.g_traceability,
        'startDate': start,
        'endDate': end,
        'shift': shift,
        'Linename': linekey
    }
    part_dataset = system.db.execQuery(path, params)

    # pull out just the part numbers produced in this window
    item_list = [
        part_dataset.getValueAt(row, "part")
        for row in range(part_dataset.rowCount)
    ]
    mold_data = []
    mold = ''
    sector_data = []
    sector = ''
    
    # for each part produced, look up which mold/sector it belongs to
    for item in item_list:
        path = 'ABD2/Assembly/get_mold_frm_itemcode'
        params = {'item_code': item}
        mold_t = system.db.execQuery(path, params)

        if mold_t.getRowCount() > 0:
            # only add the mold if it hasn't already been recorded
            if mold_t.getValueAt(0, 0) not in mold_data:
                mold = mold_t.getValueAt(0, 0)
                mold_data.append(str(mold))
            else:
                pass
            # track sector changes (avoids duplicate consecutive entries)
            if sector != mold_t.getValueAt(0, 1):
                sector = mold_t.getValueAt(0, 1)
                sector_data.append(str(sector))
        else:
            # no mapping found for this item code
            mold = 'No Record'
            sector = 'No Record'
            mold_data.append(str(mold))
            sector_data.append(str(sector))
    
    return {'Mold': mold_data, 'Sector': sector_data}
    
    


# =========================================================
# Author: Nikhil Farande
# Date: 25-06-2026
# Desc: Get the rejection count for line for time period
# =========================================================
def rejectionCount(start, end, shift, line_id):
    shift_start = start
    shift_end = end
    shift = shift

    # fetch rejection counts grouped by rejection type for this line/shift
    path = "KPI/Rejection/Get_RejectionCount_Rev1"
    params = {
        'lineid': line_id,
        'shiftStart': shift_start,
        'shiftEnd': shift_end,
        'shift': shift
    }
    result = system.db.execQuery(path, params)
    rejection_count = {}
    pyData = result #system.dataset.toPyDataSet(result)
    for i in pyData:
        rejection_count[i[1]] = i[0]  # map rejection type name -> count

    # default to 0 if a rejection type wasn't present in the result set
    group_rejection = rejection_count.get('Group') if rejection_count.get('Group') else 0
    duf_rejection = rejection_count.get('DUF') if rejection_count.get('DUF') else 0

    # Group rejections are weighted by 1/6 (likely 6 cells per group) before combining with DUF rejections
    total_reject_count = max(0, duf_rejection + (group_rejection / 6.0))

    return total_reject_count
    
    
    
    
# =========================================================
# Author: Nikhil Farande
# Date: 25-06-2026
# Desc: Get all report kpis for shift
# =========================================================   
def generateShiftReport(startDate, endDate, shift, line):
    """
    Generate KPI report for a single production line.

    Parameters:
        startDate : Shift Start DateTime
        endDate   : Shift End DateTime
        shift     : Shift (A/B/C)
        line      : Line Number (1-8)

    Returns:
        Dictionary containing all calculated KPI values.
    """

    logger = system.util.getLogger("KPI_Report")

    # --------------------------------------------------
    # Helper function to avoid divide-by-zero / None
    # --------------------------------------------------
    def safeDivide(numerator, denominator):
        try:
            if denominator in (0, None):
                return 0.0

            return float(numerator) / float(denominator)

        except:
            return 0.0

    try:

        # --------------------------------------------------
        # Line Information
        # --------------------------------------------------
        line = int(line)

        # Table/key name used for rejection lookup
        lineKey = "ABD2_L{}_COS".format(line)

        # Display name used for parameterized queries
        lineName = "Line {}".format(line)

        # --------------------------------------------------
        # Production Parameters
        # --------------------------------------------------
        params = {
            "Date": startDate,
            "Shift": shift,
            "Line": lineName
        }

        ds = system.db.execQuery(
            "KPI/Report/Get_ShiftParameters",
            params
        )

        # --------------------------------------------------
        # Dataset validation
        # No toPyDataSet() - Ignition 8.3 compatible
        # --------------------------------------------------
        if ds is None or ds.getRowCount() == 0:
            return {}

        row = 0

        # --------------------------------------------------
        # Read production parameters directly from Dataset
        # --------------------------------------------------
        runtime = float(
            ds.getValueAt(row, "Runtime") or 0
        )

        production = float(
            ds.getValueAt(row, "Production") or 0
        )

        sum_act_ct = float(
            ds.getValueAt(row, "Sum_Act_CT") or 0
        )

        st_ct = float(
            ds.getValueAt(row, "St_CT") or 0
        )

        avg_act_ct = float(
            ds.getValueAt(row, "Avg_Act_CT") or 0
        )

        # --------------------------------------------------
        # Mold & Sector
        # --------------------------------------------------
        moldInfo = mold_running(
            startDate,
            endDate,
            shift,
            line
        )

        # Flatten lists into comma-separated strings
        mold = ", ".join(
            moldInfo.get("Mold", [])
        )

        sector = ", ".join(
            moldInfo.get("Sector", [])
        )

        # --------------------------------------------------
        # Rejection Details
        # Display Purpose Only
        # --------------------------------------------------
        rejParams = {
            "database": "localhost",
            "lineKey": (line + 4),
            "shift": shift,
            "startDate": startDate,
            "endDate": endDate
        }

        rejDS = system.db.execQuery(
            "KPI/Rejection/Get_ReportRejectionCount_Report",
            rejParams
        )

        # --------------------------------------------------
        # Initialize rejection values
        # --------------------------------------------------
        group_scrap = 0
        duf_scrap = 0
        sct1_scrap = 0
        sct2_scrap = 0
        pos_plate_scrap = 0
        neg_plate_scrap = 0

        # --------------------------------------------------
        # Read rejection dataset directly
        # No toPyDataSet()
        # --------------------------------------------------
        if rejDS is not None and rejDS.getRowCount() > 0:

            row = 0

            group_scrap = int(
                rejDS.getValueAt(
                    row,
                    "GroupRejectionCount"
                ) or 0
            )

            duf_scrap = int(
                rejDS.getValueAt(
                    row,
                    "Duf_OtherStation_RejectionCount"
                ) or 0
            )

            sct1_scrap = int(
                rejDS.getValueAt(
                    row,
                    "Duf_SCT1_RejectionCount"
                ) or 0
            )

            sct2_scrap = int(
                rejDS.getValueAt(
                    row,
                    "Duf_SCT2_RejectionCount"
                ) or 0
            )

            pos_plate_scrap = int(
                rejDS.getValueAt(
                    row,
                    "PositivePlateRejectionCount"
                ) or 0
            )

            neg_plate_scrap = int(
                rejDS.getValueAt(
                    row,
                    "NegativePlateRejectionCount"
                ) or 0
            )

        # --------------------------------------------------
        # Total Rejection
        # Used for Quality Rate calculation
        # --------------------------------------------------
        total_rejection = rejectionCount(
            startDate,
            endDate,
            shift,
            lineKey
        )

        # Protect against None
        if total_rejection is None:
            total_rejection = 0

        total_rejection = float(total_rejection)

        # --------------------------------------------------
        # KPI Calculations
        # --------------------------------------------------

        # Target Quantity
        # Expected production based on runtime and
        # standard cycle time
        target_qty = safeDivide(
            runtime,
            st_ct
        )

        # Actual Quantity
        actual_qty = production

        # --------------------------------------------------
        # Schedule Completion
        # --------------------------------------------------
        sch_comp = safeDivide(
            actual_qty * 100,
            target_qty
        )

        # --------------------------------------------------
        # Availability Rate
        # --------------------------------------------------
        ar = safeDivide(
            sum_act_ct * 100,
            runtime
        )

        # --------------------------------------------------
        # Performance Rate
        # --------------------------------------------------
        pr = safeDivide(
            st_ct * 100,
            avg_act_ct
        )

        # --------------------------------------------------
        # Quality Rate
        # --------------------------------------------------
        qr = safeDivide(
            (production - total_rejection) * 100,
            production
        )

        # --------------------------------------------------
        # OEE
        # --------------------------------------------------
        oee = (
            ar *
            pr *
            qr
        ) / 10000.0

        # --------------------------------------------------
        # Return Data
        # --------------------------------------------------
        return {

            # -----------------------------
            # Basic Information
            # -----------------------------
            "Shift": shift,
            "Line": lineName,

            # -----------------------------
            # Mold / Sector
            # -----------------------------
            "Mold": mold,
            "Sector": sector,

            # -----------------------------
            # Production Parameters
            # -----------------------------
            "Runtime": round(runtime, 2),
            "Production": int(production),

            "TargetQty": round(target_qty),
            "ActualQty": int(actual_qty),

            # -----------------------------
            # KPI Values
            # -----------------------------
            "SchComp": round(sch_comp, 2),
            "AR": round(ar, 2),
            "PR": round(pr, 2),
            "QR": round(qr, 2),
            "OEE": round(oee, 2),

            # -----------------------------
            # Cycle Time Parameters
            # -----------------------------
            "Sum_Act_CT": round(sum_act_ct, 2),
            "St_CT": round(st_ct, 2),
            "Avg_Act_CT": round(avg_act_ct, 2),

            # -----------------------------
            # Rejection Display Values
            # -----------------------------
            "PosPlateScrap": pos_plate_scrap,
            "NegPlateScrap": neg_plate_scrap,
            "GroupScrap": group_scrap,
            "DufScrap": duf_scrap,
            "SCT1Scrap": sct1_scrap,
            "SCT2Scrap": sct2_scrap,

            # -----------------------------
            # Rejection Used for QR
            # -----------------------------
            "TotalRejection": round(
                total_rejection,
                2
            )
        }

    except Exception as e:

        # --------------------------------------------------
        # Error Logging
        # --------------------------------------------------
        logger.error(
            "Error generating KPI Report for {} Shift {} : {}".format(
                line,
                shift,
                str(e)
            )
        )

        return {}
# =========================================================
# Author: Nikhil Farande
# Date: 25-06-2026
# Desc: Get all report KPIs for a custom period (week/month/etc.)
#       Same KPI math as generateShiftReport, but aggregated
#       day-by-day over a date range instead of a single shift,
#       and without Mold/Sector breakdown.
# =========================================================
def generatePeriodReport(startDate, endDate, line, shift='All', periodLabel='Custom'):
    """
    Generate KPI report for a single production line over a date range.

    Parameters:
        startDate   : Period Start DateTime (e.g. '2026-06-15 06:10:00')
        endDate     : Period End DateTime   (e.g. '2026-06-22 06:10:00')
        line        : Line Number (1-8)
        shift       : Shift (A/B/C) or 'All' to aggregate every shift in range
        periodLabel : Label for the returned report, e.g. 'Week' or 'Month'

    Returns:
        Dictionary containing all calculated KPI values for the period.
    """

    logger = system.util.getLogger("KPI_Report")

    # helper to avoid divide-by-zero / None errors in KPI math
    def safeDivide(numerator, denominator):
        try:
            if denominator in (0, None):
                return 0.0
            return float(numerator) / float(denominator)
        except:
            return 0.0

    try:

        # --------------------------------------------------
        # Line Information
        # --------------------------------------------------
        line = int(line)
        lineKey = "ABD2_L{}_COS".format(line)  # table/key name used for rejection lookup
        lineName = "Line {}".format(line)      # display name used for parameterized queries

        # which shifts to loop through per day
        shiftsToQuery = ['A', 'B', 'C'] if shift == 'All' else [shift]

        # --------------------------------------------------
        # Build list of calendar days covered by the period
        # --------------------------------------------------
        dayCursor = system.date.parse(startDate, "yyyy-MM-dd HH:mm:ss") \
            if isinstance(startDate, (str, unicode)) else startDate
        endCursor = system.date.parse(endDate, "yyyy-MM-dd HH:mm:ss") \
            if isinstance(endDate, (str, unicode)) else endDate

        dayList = []
        cursor = dayCursor
        while system.date.isBefore(cursor, endCursor):
            dayList.append(cursor)
            cursor = system.date.addDays(cursor, 1)

        if len(dayList) == 0:
            # endDate <= startDate, nothing to iterate
            logger.warn("generatePeriodReport: empty date range for Line {} ({} to {})".format(
                line, startDate, endDate))
            return {}

        # --------------------------------------------------
        # Loop each day x each shift, pulling shift-level params
        # and accumulating the additive figures
        # --------------------------------------------------
        runtime_total = 0.0
        production_total = 0.0
        sum_act_ct_total = 0.0
        st_ct_values = []  # collected to average later (see note above)

        for dayDate in dayList:
            for shiftCode in shiftsToQuery:

                params = {
                    "Date": dayDate,
                    "Shift": shiftCode,
                    "Line": lineName
                }

                ds = system.db.execQuery(
                    "KPI/Report/Get_ShiftParameters",
                    params
                )

                data = ds #system.dataset.toPyDataSet(ds)

                if len(data) == 0:
                    # no production that shift/day - skip, don't treat as error
                    continue

                row = data[0]

                runtime_total += float(row["Runtime"] or 0)
                production_total += float(row["Production"] or 0)
                sum_act_ct_total += float(row["Sum_Act_CT"] or 0)

                st_ct_val = float(row["St_CT"] or 0)
                
                
                if st_ct_val > 0:
                    st_ct_values.append(st_ct_val)

        # roll up the rate-based figures correctly instead of summing them
        st_ct = (sum(st_ct_values) / len(st_ct_values)) if st_ct_values else 0.0
        avg_act_ct = safeDivide(sum_act_ct_total, production_total)
        
       
        runtime = runtime_total
        production = production_total
        sum_act_ct = sum_act_ct_total
        

        # --------------------------------------------------
        # Rejection Details (Display Purpose Only)
        # Single call - query handles the whole date range directly
        # --------------------------------------------------
        rejParams = {
            "database": 'localhost',
            "lineKey": (line + 4),
            "shift": shift,
            "startDate": startDate,
            "endDate": endDate
        }

        rejDS = system.db.execQuery(
            "KPI/Rejection/Get_ReportRejectionCount_Report",
            rejParams
        )

        rejData = rejDS #system.dataset.toPyDataSet(rejDS)

        group_scrap = 0
        duf_scrap = 0
        sct1_scrap = 0
        sct2_scrap = 0
        pos_plate_scrap = 0
        neg_plate_scrap = 0

        if len(rejData) > 0:

            rejRow = rejData[0]

            group_scrap = int(rejRow["GroupRejectionCount"] or 0)
            duf_scrap = int(rejRow["Duf_OtherStation_RejectionCount"] or 0)
            sct1_scrap = int(rejRow["Duf_SCT1_RejectionCount"] or 0)
            sct2_scrap = int(rejRow["Duf_SCT2_RejectionCount"] or 0)
            pos_plate_scrap = int(rejRow["PositivePlateRejectionCount"] or 0)
            neg_plate_scrap = int(rejRow["NegativePlateRejectionCount"] or 0)

        # --------------------------------------------------
        # Total Rejection (For QR Calculation Only)
        # Single call - rejectionCount already takes a start/end range
        # --------------------------------------------------
        total_rejection = rejectionCount(
            startDate,
            endDate,
            shift,
            lineKey
        )
        

        # --------------------------------------------------
        # KPI Calculations
        # --------------------------------------------------
        target_qty = safeDivide(runtime, st_ct)  # expected output based on standard cycle time

        actual_qty = production

        sch_comp = safeDivide(actual_qty * 100, target_qty)  # schedule completion %

        ar = safeDivide(sum_act_ct * 100, runtime)  # Availability Rate

        pr = safeDivide(st_ct * 100, avg_act_ct)  # Performance Rate

        qr = safeDivide(
            (production - total_rejection) * 100,
            production
        )  # Quality Rate

        oee = (ar * pr * qr) / 10000.0  # combine AR/PR/QR (each in %) into OEE %

        # --------------------------------------------------
        # Return Data
        # --------------------------------------------------
        return {

            "Period": periodLabel,
            "StartDate": startDate,
            "EndDate": endDate,
            "Shift": shift,
            "Line": lineName,
            "DaysInPeriod": len(dayList),

            "Runtime": round(runtime, 2),
            "Production": int(production),

            "TargetQty": round(target_qty),
            "ActualQty": int(actual_qty),

            "SchComp": round(sch_comp, 2),
            "AR": round(ar, 2),
            "PR": round(pr, 2),
            "QR": round(qr, 2),
            "OEE": round(oee, 2),

            "Sum_Act_CT": round(sum_act_ct, 2),
            "St_CT": round(st_ct, 2),
            "Avg_Act_CT": round(avg_act_ct, 2),

            # Display Values
            "PosPlateScrap": pos_plate_scrap,
            "NegPlateScrap": neg_plate_scrap,
            "GroupScrap": group_scrap,
            "DufScrap": duf_scrap,
            "SCT1Scrap": sct1_scrap,
            "SCT2Scrap": sct2_scrap,

            # KPI Calculation Value
            "TotalRejection": round(total_rejection, 2)
        }

    except Exception as e:
        logger.error(
            "Error generating {} KPI Report for {} Shift {} : {}".format(
                periodLabel,
                line,
                shift,
                str(e)
            )
        )

        return {}
        
        
        
        
def get_line_number(tag_name):
    """
    Extract the line number from a UDT instance name like 'L00', 'L01', etc.
    'L00' -> 1, 'L01' -> 2, 'L07' -> 8  (i.e. zero-indexed name -> 1-indexed line number)

    Parameters:
        tag_name : Name of the tag/UDT instance, e.g. 'L00'

    Returns:
        Integer line number, or None if the name doesn't match the expected pattern.
    """
    try:
        # strip the leading 'L' and convert the remaining digits to int
        numeric_part = tag_name[1:]  # 'L00' -> '00'
        return int(numeric_part) + 1  # zero-indexed -> 1-indexed line number
    except (ValueError, IndexError):
        return None


def get_line_numbers(parent_path):
    """
    Browses the given parent path for UDT instances and returns the
    discovered line numbers, sorted ascending.

    Parameters:
        parent_path : Tag path to browse, e.g.
                       '[default]Edge Nodes_Shift/AREML_Shift/ABD2/P02/SEC02'

    Returns:
        Sorted list of line numbers, e.g. [1, 2, 3, 4, 5, 6, 7, 8]
    """
    line_data = system.tag.browse(parent_path, {'tagType': 'UdtInstance'}).getResults()

    line_numbers = []
    for lines in line_data:
        line_num = get_line_number(lines['name'])
        if line_num is not None:
            line_numbers.append(line_num)

    line_numbers.sort()
    return line_numbers


# =========================================================
# Author: Nikhil Farande
# Date: 25-06-2026
# Desc: Build a single dataset of shift KPIs across all lines,
#       with a totals row appended at the bottom.
# =========================================================
def generateShiftReportDataset(startDate, endDate, shift, parent_path):
    """
    Loops generateShiftReport across all lines discovered under parent_path
    for a given shift, and builds a single Ignition dataset with a
    totals row appended.

    Parameters:
        startDate   : Shift Start DateTime
        endDate     : Shift End DateTime
        shift       : Shift (A/B/C)
        parent_path : Tag path to browse for line UDT instances, e.g.
                       '[default]Edge Nodes_Shift/AREML_Shift/ABD2/P02/SEC02'

    Returns:
        Ignition Dataset with one row per line plus a totals row.
    """

    logger = system.util.getLogger("KPI_Report")

    headers = [
        "Shift", "Line", "Mold", "Sector",
        "TargetQty", "ActualQty", "SchComp",
        "OEE", "AR", "PR", "QR",
        "PosPlateScrap", "NegPlateScrap",
        "GroupScrap", "DufScrap", "SCT1Scrap", "SCT2Scrap"
    ]

    rows = []

    # discover line numbers dynamically instead of hardcoding a range
    line_numbers = get_line_numbers(parent_path)

    if not line_numbers:
        logger.warn("generateShiftReportDataset: no lines found under {}".format(parent_path))
        return system.dataset.toDataSet(headers, rows)

    # running totals for the summary row at the bottom
    sum_target = 0.0
    sum_actual = 0.0
    sum_pos = 0
    sum_neg = 0
    sum_group = 0
    sum_duf = 0
    sum_sct1 = 0
    sum_sct2 = 0

    # weighted-average accumulators for OEE/AR/PR/QR (weighted by ActualQty)
    weighted_oee_num = 0.0
    weighted_ar_num = 0.0
    weighted_pr_num = 0.0
    weighted_qr_num = 0.0
    weight_total = 0.0

    for line in line_numbers:

        report = generateShiftReport(startDate, endDate, shift, line)

        if not report:
            # no data at all for this line/shift - fully blank row
            rows.append([
                shift, line, None, None,
                None, None, 0,
                None, None, None, None,
                None, None, None, None, None, None
            ])
            continue

        target_qty = report.get("TargetQty", 0) or 0
        actual_qty = report.get("ActualQty", 0) or 0
        sch_comp = report.get("SchComp", 0) or 0
        oee = report.get("OEE")
        ar = report.get("AR")
        pr = report.get("PR")
        qr = report.get("QR")

        pos_scrap = report.get("PosPlateScrap", 0) or 0
        neg_scrap = report.get("NegPlateScrap", 0) or 0
        group_scrap = report.get("GroupScrap", 0) or 0
        duf_scrap = report.get("DufScrap", 0) or 0
        sct1_scrap = report.get("SCT1Scrap", 0) or 0
        sct2_scrap = report.get("SCT2Scrap", 0) or 0

        rows.append([
            shift, line,
            report.get("Mold") or None,
            report.get("Sector") or None,
            target_qty, actual_qty, sch_comp,
            oee, ar, pr, qr,
            pos_scrap, neg_scrap, group_scrap, duf_scrap, sct1_scrap, sct2_scrap
        ])

        # accumulate totals
        sum_target += target_qty
        sum_actual += actual_qty
        sum_pos += pos_scrap
        sum_neg += neg_scrap
        sum_group += group_scrap
        sum_duf += duf_scrap
        sum_sct1 += sct1_scrap
        sum_sct2 += sct2_scrap

        # only fold OEE/AR/PR/QR into the weighted average if the line
        # actually produced something - avoids diluting the average with idle lines
        if actual_qty > 0 and oee is not None:
            weighted_oee_num += oee * actual_qty
            weighted_ar_num += ar * actual_qty
            weighted_pr_num += pr * actual_qty
            weighted_qr_num += qr * actual_qty
            weight_total += actual_qty

    # --------------------------------------------------
    # Build totals row
    # --------------------------------------------------
    total_sch_comp = round((sum_actual * 100.0 / sum_target), 2) if sum_target > 0 else 0

    total_oee = round(weighted_oee_num / weight_total, 2) if weight_total > 0 else None
    total_ar = round(weighted_ar_num / weight_total, 2) if weight_total > 0 else None
    total_pr = round(weighted_pr_num / weight_total, 2) if weight_total > 0 else None
    total_qr = round(weighted_qr_num / weight_total, 2) if weight_total > 0 else None

    totals_row = [
        "Shift-{} Total".format(shift), None, None, None,
        int(sum_target), int(sum_actual), total_sch_comp,
        total_oee, total_ar, total_pr, total_qr,
        sum_pos, sum_neg, sum_group, sum_duf, sum_sct1, sum_sct2
    ]

    rows.append(totals_row)

    return system.dataset.toDataSet(headers, rows)
    
    
    
    
    

# =========================================================
# Author: Nikhil Farande
# Date: 25-06-2026
# Desc: Build a single dataset of period (week/month/custom) KPIs
#       across all lines, with a totals row appended at the bottom.
# =========================================================
def generatePeriodReportDataset(startDate, endDate, parent_path, shift='All', periodLabel='Custom'):
    """
    Loops generatePeriodReport across all lines discovered under parent_path
    for a given date range, and builds a single Ignition dataset with a
    totals row appended.

    Parameters:
        startDate   : Period Start DateTime (e.g. '2026-06-15 06:10:00')
        endDate     : Period End DateTime   (e.g. '2026-06-22 06:10:00')
        parent_path : Tag path to browse for line UDT instances, e.g.
                       '[default]Edge Nodes_Shift/AREML_Shift/ABD2/P02/SEC02'
        shift       : Shift (A/B/C) or 'All' to aggregate every shift in range
        periodLabel : Label for the report, e.g. 'Week' or 'Month'

    Returns:
        Ignition Dataset with one row per line plus a totals row.
    """

    logger = system.util.getLogger("KPI_Report")

    # no Mold/Sector here - generatePeriodReport doesn't compute them
    headers = [
        "Period", "Shift", "Line",
        "TargetQty", "ActualQty", "SchComp",
        "OEE", "AR", "PR", "QR",
        "PosPlateScrap", "NegPlateScrap",
        "GroupScrap", "DufScrap", "SCT1Scrap", "SCT2Scrap"
    ]

    rows = []

    # discover line numbers dynamically instead of hardcoding a range
    line_numbers = get_line_numbers(parent_path)

    if not line_numbers:
        logger.warn("generatePeriodReportDataset: no lines found under {}".format(parent_path))
        return system.dataset.toDataSet(headers, rows)

    # running totals for the summary row at the bottom
    sum_target = 0.0
    sum_actual = 0.0
    sum_pos = 0
    sum_neg = 0
    sum_group = 0
    sum_duf = 0
    sum_sct1 = 0
    sum_sct2 = 0

    # weighted-average accumulators for OEE/AR/PR/QR (weighted by ActualQty)
    weighted_oee_num = 0.0
    weighted_ar_num = 0.0
    weighted_pr_num = 0.0
    weighted_qr_num = 0.0
    weight_total = 0.0

    for line in line_numbers:

        report = generatePeriodReport(
            startDate, endDate, line,
            shift=shift, periodLabel=periodLabel
        )

        if not report:
            # no data at all for this line/period - fully blank row
            rows.append([
                periodLabel, shift, line,
                None, None, 0,
                None, None, None, None,
                None, None, None, None, None, None
            ])
            continue

        target_qty = report.get("TargetQty", 0) or 0
        actual_qty = report.get("ActualQty", 0) or 0
        sch_comp = report.get("SchComp", 0) or 0
        oee = report.get("OEE")
        ar = report.get("AR")
        pr = report.get("PR")
        qr = report.get("QR")

        pos_scrap = report.get("PosPlateScrap", 0) or 0
        neg_scrap = report.get("NegPlateScrap", 0) or 0
        group_scrap = report.get("GroupScrap", 0) or 0
        duf_scrap = report.get("DufScrap", 0) or 0
        sct1_scrap = report.get("SCT1Scrap", 0) or 0
        sct2_scrap = report.get("SCT2Scrap", 0) or 0

        rows.append([
            periodLabel, shift, line,
            target_qty, actual_qty, sch_comp,
            oee, ar, pr, qr,
            pos_scrap, neg_scrap, group_scrap, duf_scrap, sct1_scrap, sct2_scrap
        ])

        # accumulate totals
        sum_target += target_qty
        sum_actual += actual_qty
        sum_pos += pos_scrap
        sum_neg += neg_scrap
        sum_group += group_scrap
        sum_duf += duf_scrap
        sum_sct1 += sct1_scrap
        sum_sct2 += sct2_scrap

        # only fold OEE/AR/PR/QR into the weighted average if the line
        # actually produced something - avoids diluting the average with idle lines
        if actual_qty > 0 and oee is not None:
            weighted_oee_num += oee * actual_qty
            weighted_ar_num += ar * actual_qty
            weighted_pr_num += pr * actual_qty
            weighted_qr_num += qr * actual_qty
            weight_total += actual_qty

    # --------------------------------------------------
    # Build totals row
    # --------------------------------------------------
    total_sch_comp = round((sum_actual * 100.0 / sum_target), 2) if sum_target > 0 else 0

    total_oee = round(weighted_oee_num / weight_total, 2) if weight_total > 0 else None
    total_ar = round(weighted_ar_num / weight_total, 2) if weight_total > 0 else None
    total_pr = round(weighted_pr_num / weight_total, 2) if weight_total > 0 else None
    total_qr = round(weighted_qr_num / weight_total, 2) if weight_total > 0 else None

    totals_row = [
        "{}-{} Total".format(periodLabel, shift), None, None,
        int(sum_target), int(sum_actual), total_sch_comp,
        total_oee, total_ar, total_pr, total_qr,
        sum_pos, sum_neg, sum_group, sum_duf, sum_sct1, sum_sct2
    ]

    rows.append(totals_row)

    return system.dataset.toDataSet(headers, rows)