# =========================================================
# ABD2 KPI Report Module
# =========================================================

def safe_div(numerator, denominator, default=0.0):
    try:
        if denominator in (0, None) or float(denominator) == 0.0:
            return default
        return float(numerator) / float(denominator)
    except Exception:
        return default


# =========================================================
# Desc: Get plates scrap/count metrics for a line and shift period
# =========================================================
def platesreport(linekey, startDate, endDate, shift, production):

    path   = 'ABD2/Report/Get_PartNumber'
    params = {
        'startDate': startDate,
        'endDate'  : endDate,
        'shift'    : shift,
        'Linename' : linekey
    }
    part_dataset = system.db.execQuery(path, params)
    values_list  = [part_dataset.getValueAt(row, "part") for row in range(part_dataset.rowCount)]
    parts        = ",".join([str(v) for v in values_list])

    platesperbattery = system.db.execQuery(
        'ABD2/Report/Get_PlatesperBattery',
        {'partNo': parts}
    )

    if platesperbattery.getRowCount() > 0:
        neg_per_battery = platesperbattery.getValueAt(0, "negplateperbattery")
        pos_per_battery = platesperbattery.getValueAt(0, "posplateperbattery")
    else:
        neg_per_battery = 0
        pos_per_battery = 0

    data = system.db.execQuery(
        "ABD2/Report/Get_ReportRejectionCount",
        {'startDate': startDate, 'endDate': endDate, 'lineKey': linekey, 'shift': None}
    )

    GroupRejectionCount         = data.getValueAt(0, 'GroupRejectionCount')
    Duf_SCT2_RejectionCount     = data.getValueAt(0, 'Duf_SCT2_RejectionCount')
    Duf_SCT1_RejectionCount     = data.getValueAt(0, 'Duf_SCT1_RejectionCount')
    Duf_OtherStation_RejCount   = data.getValueAt(0, 'Duf_OtherStation_RejectionCount')
    PositivePlateRejectionCount = data.getValueAt(0, 'PositivePlateRejectionCount')
    NegativePlateRejectionCount = data.getValueAt(0, 'NegativePlateRejectionCount')


    if production > 0:
        posplates_count = (
            (production * pos_per_battery)
            + (GroupRejectionCount * pos_per_battery / 6.0)
            + PositivePlateRejectionCount
        )
        negplates_count = (
            (production * neg_per_battery)
            + (GroupRejectionCount * neg_per_battery / 6.0)
            + NegativePlateRejectionCount
        )
    else:
        posplates_count = 0
        negplates_count = 0

    posplates_scrap       = safe_div(PositivePlateRejectionCount, posplates_count)
    negplates_scrap       = safe_div(NegativePlateRejectionCount, negplates_count)
    posplates_scrap_count = int(PositivePlateRejectionCount)
    negplates_scrap_count = int(NegativePlateRejectionCount)

    gr_scrap      = GroupRejectionCount
    gr_scrap_perc = safe_div(gr_scrap, (production * 6 + gr_scrap)) if production > 0 else 0

    duf_scrap      = Duf_SCT2_RejectionCount + Duf_OtherStation_RejCount
    duf_scrap_perc = safe_div(duf_scrap, production)

    sct1_scrap      = Duf_SCT1_RejectionCount
    sct1_scrap_perc = safe_div(sct1_scrap, production)

    sct2_scrap      = Duf_SCT2_RejectionCount
    sct2_scrap_perc = safe_div(sct2_scrap, production)

    headers = [
        "posplates_count", "negplates_count",
        "posplates_scrap", "negplates_scrap",
        "gr_scrap", "gr_scrap_perc",
        "duf_scrap", "duf_scrap_perc",
        "sct1_scrap", "sct1_scrap_perc",
        "sct2_scrap", "sct2_scrap_perc",
        "posplates_scrap_count", "negplates_scrap_count"
    ]
    rows = [[
        posplates_count, negplates_count,
        posplates_scrap, negplates_scrap,
        gr_scrap, gr_scrap_perc,
        duf_scrap, duf_scrap_perc,
        sct1_scrap, sct1_scrap_perc,
        sct2_scrap, sct2_scrap_perc,
        posplates_scrap_count, negplates_scrap_count
    ]]
    return system.dataset.toDataSet(headers, rows)


# =========================================================
# Desc: Get the running molds in a line for a time period
# =========================================================
def mold_running(start, end, shift, line):

    linekey = line + 4
    path    = 'ABD2/Report/Get_PartNumber'
    params  = {
        'startDate': start,
        'endDate'  : end,
        'shift'    : shift,
        'Linename' : linekey
    }
    part_dataset = system.db.execQuery(path, params)
    item_list    = [part_dataset.getValueAt(row, "part") for row in range(part_dataset.rowCount)]

    mold_data   = []
    sector_data = []
    sector      = ''

    for item in item_list:
        mold_t = system.db.execQuery(
            'ABD2/Report/get_mold_frm_itemcode',
            {'item_code': item}
        )
        if mold_t.getRowCount() > 0:
            mold_val = mold_t.getValueAt(0, 0)
            if mold_val not in mold_data:
                mold_data.append(str(mold_val))
            sec_val = mold_t.getValueAt(0, 1)
            if sector != sec_val:
                sector = sec_val
                sector_data.append(str(sector))
        else:
            mold_data.append('No Record')
            sector_data.append('No Record')

    return {'Mold': mold_data, 'Sector': sector_data}


# =========================================================
# Desc: Get rejection count (weighted) for a line and period
# =========================================================
# =========================================================
def rejectionCount(start, end, shift, line_id):

    params = {
        'lineid': line_id,
        'shiftStart': start,
        'shiftEnd': end,
        'shift': shift
    }

    result = system.db.execQuery(
        'ABD2/Report/Get_RejectionCount_Rev1',
        params
    )

    rejection_map = {}

    if result is None or result.getRowCount() == 0:
        return 0

    for row in range(result.getRowCount()):

        value = result.getValueAt(row, 0)
        key = result.getValueAt(row, 1)

        rejection_map[key] = value

    group_rejection = rejection_map.get('Group', 0)
    duf_rejection = rejection_map.get('DUF', 0)

    rejection_count = max(
        0,
        duf_rejection + (group_rejection / 6.0)
    )

    return rejection_count
# =========================================================
# Desc: Extract the line number from a UDT tag name like 'L00'
# =========================================================
def get_line_number(tag_name):
    try:
        return int(tag_name[1:]) + 1
    except (ValueError, IndexError):
        return None


# =========================================================
# Desc: Browse parent_path for UDT instances, return sorted line numbers
# =========================================================
def get_line_numbers(parent_path):
    line_data    = system.tag.browse(parent_path, {'tagType': 'UdtInstance'}).getResults()
    line_numbers = [get_line_number(l['name']) for l in line_data if get_line_number(l['name']) is not None]
    line_numbers.sort()
    return line_numbers


# =========================================================
# Desc: Generate KPI report dict for a single line / single shift
# =========================================================
def generateShiftReport(startDate, endDate, shift, line):

    logger = system.util.getLogger("KPI_Report")

    try:

        # --------------------------------------------------
        # Line Information
        # --------------------------------------------------
        line = int(line)
        lineKey = "ABD2_L{}_COS".format(line)
        lineName = "Line {}".format(line)

        # --------------------------------------------------
        # Shift Parameters
        # --------------------------------------------------
        ds = system.db.execQuery(
            "ABD2/Report/Get_ShiftParameters",
            {
                "Date": startDate,
                "Shift": shift,
                "Line": lineName
            }
        )

        # No toPyDataSet()
        if ds is None or ds.getRowCount() == 0:
            return {}

        row = 0

        # --------------------------------------------------
        # Production Parameters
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

        mold = ", ".join(
            moldInfo.get("Mold", [])
        )

        sector = ", ".join(
            moldInfo.get("Sector", [])
        )

        # --------------------------------------------------
        # Rejection Details
        # --------------------------------------------------
        rejDS = system.db.execQuery(
            "ABD2/Report/Get_ReportRejectionCount_Report",
            {
                "lineKey": (line + 4),
                "shift": shift,
                "startDate": startDate,
                "endDate": endDate
            }
        )

        # --------------------------------------------------
        # Initialize Scrap Values
        # --------------------------------------------------
        group_scrap = 0
        duf_scrap = 0
        sct1_scrap = 0
        sct2_scrap = 0
        pos_plate_scrap = 0
        neg_plate_scrap = 0

        # No toPyDataSet()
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
        # --------------------------------------------------
        total_rejection = rejectionCount(
            startDate,
            endDate,
            shift,
            lineKey
        )

        if total_rejection is None:
            total_rejection = 0

        # --------------------------------------------------
        # KPI Calculations
        # --------------------------------------------------
        actual_qty = production

        target_qty = safe_div(
            runtime,
            st_ct
        )

        sch_comp = safe_div(
            actual_qty * 100,
            target_qty
        )

        ar = safe_div(
            sum_act_ct * 100,
            runtime
        )

        pr = safe_div(
            st_ct * 100,
            avg_act_ct
        )

        if production > 0:
            qr = safe_div(
                (production - total_rejection) * 100,
                production
            )
        else:
            qr = 100.0

        oee = (
            ar *
            pr *
            qr
        ) / 10000.0

        # --------------------------------------------------
        # Return Report
        # --------------------------------------------------
        return {

            "Shift": shift,
            "Line": lineName,

            "Mold": mold,
            "Sector": sector,

            "Runtime": round(runtime, 2),
            "Production": int(production),

            "TargetQty": round(target_qty),
            "ActualQty": int(production),

            "SchComp": round(sch_comp, 2),

            "AR": round(ar, 2),
            "PR": round(pr, 2),
            "QR": round(qr, 2),
            "OEE": round(oee, 2),

            "Sum_Act_CT": round(sum_act_ct, 2),
            "St_CT": round(st_ct, 2),
            "Avg_Act_CT": round(avg_act_ct, 2),

            "PosPlateScrap": pos_plate_scrap,
            "NegPlateScrap": neg_plate_scrap,

            "GroupScrap": group_scrap,
            "DufScrap": duf_scrap,

            "SCT1Scrap": sct1_scrap,
            "SCT2Scrap": sct2_scrap,

            "TotalRejection": round(
                total_rejection,
                2
            )
        }

    except Exception as e:

        logger.error(
            "generateShiftReport Line {} Shift {}: {}".format(
                line,
                shift,
                str(e)
            )
        )

        return {}


# =========================================================
# Desc: Generate KPI report dict for a single line over a date range
# =========================================================
def generatePeriodReport(startDate, endDate, line, shift='All', periodLabel='Custom'):

    logger = system.util.getLogger("KPI_Report")

    try:
        line = int(line)
        lineKey = "ABD2_L{}_COS".format(line)
        lineName = "Line {}".format(line)

        shiftsToQuery = (
            ['A', 'B', 'C']
            if shift == 'All'
            else [shift]
        )

        # --------------------------------------------------
        # Convert dates
        # --------------------------------------------------
        dayCursor = (
            system.date.parse(
                startDate,
                "yyyy-MM-dd HH:mm:ss"
            )
            if isinstance(startDate, (str, unicode))
            else startDate
        )

        endCursor = (
            system.date.parse(
                endDate,
                "yyyy-MM-dd HH:mm:ss"
            )
            if isinstance(endDate, (str, unicode))
            else endDate
        )

        # --------------------------------------------------
        # Build day list
        # --------------------------------------------------
        dayList = []

        cursor = dayCursor

        while system.date.isBefore(cursor, endCursor):

            dayList.append(cursor)

            cursor = system.date.addDays(
                cursor,
                1
            )

        if not dayList:

            logger.warn(
                "generatePeriodReport: empty range Line {} ({} to {})".format(
                    line,
                    startDate,
                    endDate
                )
            )

            return {}

        # --------------------------------------------------
        # Initialize totals
        # --------------------------------------------------
        runtime_total = 0.0
        production_total = 0.0
        sum_act_ct_total = 0.0

        st_ct_values = []

        # --------------------------------------------------
        # Get shift parameters
        # --------------------------------------------------
        for dayDate in dayList:

            for shiftCode in shiftsToQuery:

                ds = system.db.execQuery(
                    "ABD2/Report/Get_ShiftParameters",
                    {
                        "Date": dayDate,
                        "Shift": shiftCode,
                        "Line": lineName
                    }
                )

                # --------------------------------------------------
                # No toPyDataSet()
                # Read Dataset directly
                # --------------------------------------------------
                if ds is None or ds.getRowCount() == 0:
                    continue

                row = 0

                runtime_total += float(
                    ds.getValueAt(
                        row,
                        "Runtime"
                    ) or 0
                )

                production_total += float(
                    ds.getValueAt(
                        row,
                        "Production"
                    ) or 0
                )

                sum_act_ct_total += float(
                    ds.getValueAt(
                        row,
                        "Sum_Act_CT"
                    ) or 0
                )

                st_ct_val = float(
                    ds.getValueAt(
                        row,
                        "St_CT"
                    ) or 0
                )

                if st_ct_val > 0:
                    st_ct_values.append(
                        st_ct_val
                    )

        # --------------------------------------------------
        # Calculate aggregated values
        # --------------------------------------------------
        if st_ct_values:

            st_ct = (
                sum(st_ct_values) /
                len(st_ct_values)
            )

        else:

            st_ct = 0.0

        avg_act_ct = safe_div(
            sum_act_ct_total,
            production_total
        )

        runtime = runtime_total
        production = production_total
        sum_act_ct = sum_act_ct_total

        # --------------------------------------------------
        # Rejection Parameters
        # --------------------------------------------------
        rejParams = {
            "lineKey": (line + 4),
            "shift": shift,
            "startDate": startDate,
            "endDate": endDate
        }

        rejDS = system.db.execQuery(
            "ABD2/Report/Get_ReportRejectionCount_Report",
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
        # Read rejection Dataset directly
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
        # --------------------------------------------------
        total_rejection = rejectionCount(
            startDate,
            endDate,
            shift,
            lineKey
        )

        if total_rejection is None:
            total_rejection = 0

        # --------------------------------------------------
        # KPI Calculations
        # --------------------------------------------------
        target_qty = safe_div(
            runtime,
            st_ct
        )

        actual_qty = production

        sch_comp = safe_div(
            actual_qty * 100,
            target_qty
        )

        ar = safe_div(
            sum_act_ct * 100,
            runtime
        )

        pr = safe_div(
            st_ct * 100,
            avg_act_ct
        )

        if production > 0:

            qr = safe_div(
                (production - total_rejection) * 100,
                production
            )

        else:

            qr = 100.0

        oee = (
            ar *
            pr *
            qr
        ) / 10000.0

        # --------------------------------------------------
        # Return Period Report
        # --------------------------------------------------
        return {

            "Period": periodLabel,

            "StartDate": startDate,
            "EndDate": endDate,

            "Shift": shift,
            "Line": lineName,

            "DaysInPeriod": len(dayList),

            "Runtime": round(
                runtime,
                2
            ),

            "Production": int(
                production
            ),

            "TargetQty": round(
                target_qty
            ),

            "ActualQty": int(
                actual_qty
            ),

            "SchComp": round(
                sch_comp,
                2
            ),

            "AR": round(
                ar,
                2
            ),

            "PR": round(
                pr,
                2
            ),

            "QR": round(
                qr,
                2
            ),

            "OEE": round(
                oee,
                2
            ),

            "Sum_Act_CT": round(
                sum_act_ct,
                2
            ),

            "St_CT": round(
                st_ct,
                2
            ),

            "Avg_Act_CT": round(
                avg_act_ct,
                2
            ),

            "PosPlateScrap": pos_plate_scrap,
            "NegPlateScrap": neg_plate_scrap,

            "GroupScrap": group_scrap,
            "DufScrap": duf_scrap,

            "SCT1Scrap": sct1_scrap,
            "SCT2Scrap": sct2_scrap,

            "TotalRejection": round(
                total_rejection,
                2
            )
        }

    except Exception as e:

        logger.error(
            "generatePeriodReport {} Line {} Shift {}: {}".format(
                periodLabel,
                line,
                shift,
                str(e)
            )
        )

        return {}

# =========================================================
# Desc: Build shift KPI dataset across all lines with totals row
# =========================================================
#def generateShiftReportDataset(startDate, endDate, shift, parent_path):
#
#    logger  = system.util.getLogger("KPI_Report")
#    headers = [
#        "Shift", "Line", "Mold", "Sector",
#        "TargetQty", "ActualQty", "SchComp",
#        "OEE", "AR", "PR", "QR",
#        "PosPlateScrap", "NegPlateScrap",
#        "GroupScrap", "DufScrap", "SCT1Scrap", "SCT2Scrap"
#    ]
#    rows         = []
#    line_numbers = get_line_numbers(parent_path)
#    if not line_numbers:
#        logger.warn("generateShiftReportDataset: no lines found under {}".format(parent_path))
#        return system.dataset.toDataSet(headers, rows)
#
#    sum_target = sum_actual = 0.0
#    sum_pos = sum_neg = sum_group = sum_duf = sum_sct1 = sum_sct2 = 0
#    w_oee = w_ar = w_pr = w_qr = w_total = 0.0
#
#    for line in line_numbers:
#        report = generateShiftReport(startDate, endDate, shift, line)
#        if not report:
#            rows.append([shift, line, None, None, None, None, 0, None, None, None, None, None, None, None, None, None, None])
#            continue
#
#        target_qty  = report.get("TargetQty",     0) or 0
#        actual_qty  = report.get("ActualQty",     0) or 0
#        sch_comp    = report.get("SchComp",        0) or 0
#        oee         = report.get("OEE")
#        ar          = report.get("AR")
#        pr          = report.get("PR")
#        qr          = report.get("QR")
#        total_rejection = report.get("TotalRejection", 0) or 0
#        pos_scrap   = report.get("PosPlateScrap",  0) or 0
#        neg_scrap   = report.get("NegPlateScrap",  0) or 0
#        group_scrap = report.get("GroupScrap",     0) or 0
#        duf_scrap   = report.get("DufScrap",       0) or 0
#        sct1_scrap  = report.get("SCT1Scrap",      0) or 0
#        sct2_scrap  = report.get("SCT2Scrap",      0) or 0
#
#        rows.append([
#            shift, line,
#            report.get("Mold") or None, report.get("Sector") or None,
#            target_qty, actual_qty, sch_comp,
#            oee, ar, pr, qr,
#            pos_scrap, neg_scrap, group_scrap, duf_scrap, sct1_scrap, sct2_scrap
#        ])
#
#        sum_target += target_qty
#        sum_actual += actual_qty
#        sum_rejection += total_rejection
#        sum_pos    += pos_scrap
#        sum_neg    += neg_scrap
#        sum_group  += group_scrap
#        sum_duf    += duf_scrap
#        sum_sct1   += sct1_scrap
#        sum_sct2   += sct2_scrap
#
#        if actual_qty > 0 and oee is not None:
#            w_oee   += oee * actual_qty
#            w_ar    += ar  * actual_qty
#            w_pr    += pr  * actual_qty
#            w_qr    += qr  * actual_qty
#            w_total += actual_qty
#
#    total_sch_comp = round((sum_actual * 100.0 / sum_target), 2) if sum_target > 0 else 0
#    total_oee = round(w_oee / w_total, 2) if w_total > 0 else None
#    total_ar  = round(w_ar  / w_total, 2) if w_total > 0 else None
#    total_pr  = round(w_pr  / w_total, 2) if w_total > 0 else None
#    total_qr  = round(safe_div(sum_actual - sum_rejection, sum_actual) * 100.0, 2) if sum_actual > 0 else None
#
#    rows.append([
#        "Shift-{} Total".format(shift), None, None, None,
#        int(sum_target), int(sum_actual), total_sch_comp,
#        total_oee, total_ar, total_pr, total_qr,
#        sum_pos, sum_neg, sum_group, sum_duf, sum_sct1, sum_sct2
#    ])
#    return system.dataset.toDataSet(headers, rows)
def generateShiftReportDataset(startDate, endDate, shift, parent_path):

    logger  = system.util.getLogger("KPI_Report")
    headers = [
        "Shift", "Line", "Mold", "Sector",
        "TargetQty", "ActualQty", "SchComp",
        "OEE", "AR", "PR", "QR",
        "PosPlateScrap", "NegPlateScrap",
        "GroupScrap", "DufScrap", "SCT1Scrap", "SCT2Scrap"
    ]

    rows = []
    line_numbers = get_line_numbers(parent_path)

    if not line_numbers:
        logger.warn("generateShiftReportDataset: no lines found under {}".format(parent_path))
        return system.dataset.toDataSet(headers, rows)

    sum_target = sum_actual = 0.0
    sum_pos = sum_neg = sum_group = sum_duf = sum_sct1 = sum_sct2 = 0

    # Variables for total KPI calculation
    sum_runtime = 0.0
    sum_production = 0.0
    sum_sum_act_ct = 0.0
    sum_rejection = 0.0
    st_ct_values = []

    for line in line_numbers:

        report = generateShiftReport(startDate, endDate, shift, line)

        if not report:
            rows.append([
                shift, line, None, None,
                None, None, 0,
                None, None, None, None,
                None, None, None, None, None, None
            ])
            continue

        target_qty  = report.get("TargetQty",0) or 0
        actual_qty  = report.get("ActualQty",0) or 0
        sch_comp    = report.get("SchComp",0) or 0

        oee = report.get("OEE")
        ar  = report.get("AR")
        pr  = report.get("PR")
        qr  = report.get("QR")

        total_rejection = report.get("TotalRejection",0) or 0

        pos_scrap   = report.get("PosPlateScrap",0) or 0
        neg_scrap   = report.get("NegPlateScrap",0) or 0
        group_scrap = report.get("GroupScrap",0) or 0
        duf_scrap   = report.get("DufScrap",0) or 0
        sct1_scrap  = report.get("SCT1Scrap",0) or 0
        sct2_scrap  = report.get("SCT2Scrap",0) or 0

        rows.append([
            shift,
            line,
            report.get("Mold") or None,
            report.get("Sector") or None,
            target_qty,
            actual_qty,
            sch_comp,
            oee,
            ar,
            pr,
            qr,
            pos_scrap,
            neg_scrap,
            group_scrap,
            duf_scrap,
            sct1_scrap,
            sct2_scrap
        ])

        sum_target += target_qty
        sum_actual += actual_qty

        sum_pos += pos_scrap
        sum_neg += neg_scrap
        sum_group += group_scrap
        sum_duf += duf_scrap
        sum_sct1 += sct1_scrap
        sum_sct2 += sct2_scrap

        # Accumulate raw values
        sum_runtime += report.get("Runtime",0) or 0
        sum_production += report.get("Production",0) or 0
        sum_sum_act_ct += report.get("Sum_Act_CT",0) or 0
        sum_rejection += total_rejection

        st = report.get("St_CT",0) or 0
        if st > 0:
            st_ct_values.append(st)

    # ===== Total KPI Calculation =====

    avg_st_ct = (sum(st_ct_values) / len(st_ct_values)) if st_ct_values else 0.0

    avg_act_ct = safe_div(sum_sum_act_ct, sum_production)

    total_target_qty = safe_div(sum_runtime, avg_st_ct)

    total_sch_comp = round(
        safe_div(sum_production * 100, total_target_qty),
        2
    )

    total_ar = round(
        safe_div(sum_sum_act_ct * 100, sum_runtime),
        2
    )

    total_pr = round(
        safe_div(avg_st_ct * 100, avg_act_ct),
        2
    )

    total_qr = round(
        safe_div((sum_production - sum_rejection) * 100, sum_production),
        2
    )

    total_oee = round(
        (total_ar * total_pr * total_qr) / 10000.0,
        2
    )

    rows.append([
        "Shift-{} Total".format(shift),
        None,
        None,
        None,
        int(total_target_qty),
        int(sum_production),
        total_sch_comp,
        total_oee,
        total_ar,
        total_pr,
        total_qr,
        sum_pos,
        sum_neg,
        sum_group,
        sum_duf,
        sum_sct1,
        sum_sct2
    ])

    return system.dataset.toDataSet(headers, rows)
 

# =========================================================
# Desc: Build period KPI dataset across all lines with totals row
# =========================================================
def generatePeriodReportDataset(startDate, endDate, parent_path, shift='All', periodLabel='Custom'):

    logger  = system.util.getLogger("KPI_Report")
    headers = [
        "Period", "Shift", "Line",
        "TargetQty", "ActualQty", "SchComp",
        "OEE", "AR", "PR", "QR",
        "PosPlateScrap", "NegPlateScrap",
        "GroupScrap", "DufScrap", "SCT1Scrap", "SCT2Scrap"
    ]
    rows         = []
    line_numbers = get_line_numbers(parent_path)
    if not line_numbers:
        logger.warn("generatePeriodReportDataset: no lines found under {}".format(parent_path))
        return system.dataset.toDataSet(headers, rows)

    sum_target = sum_actual = 0.0
    sum_pos = sum_neg = sum_group = sum_duf = sum_sct1 = sum_sct2 = 0
    w_oee = w_ar = w_pr = w_qr = w_total = 0.0

    for line in line_numbers:
        report = generatePeriodReport(startDate, endDate, line, shift=shift, periodLabel=periodLabel)
        if not report:
            rows.append([periodLabel, shift, line, None, None, 0, None, None, None, None, None, None, None, None, None, None])
            continue

        target_qty  = report.get("TargetQty",     0) or 0
        actual_qty  = report.get("ActualQty",     0) or 0
        sch_comp    = report.get("SchComp",        0) or 0
        oee         = report.get("OEE")
        ar          = report.get("AR")
        pr          = report.get("PR")
        qr          = report.get("QR")
        total_rejection = report.get("TotalRejection", 0) or 0
        pos_scrap   = report.get("PosPlateScrap",  0) or 0
        neg_scrap   = report.get("NegPlateScrap",  0) or 0
        group_scrap = report.get("GroupScrap",     0) or 0
        duf_scrap   = report.get("DufScrap",       0) or 0
        sct1_scrap  = report.get("SCT1Scrap",      0) or 0
        sct2_scrap  = report.get("SCT2Scrap",      0) or 0

        rows.append([
            periodLabel, shift, line,
            target_qty, actual_qty, sch_comp,
            oee, ar, pr, qr,
            pos_scrap, neg_scrap, group_scrap, duf_scrap, sct1_scrap, sct2_scrap
        ])

        sum_target += target_qty
        sum_actual += actual_qty
        sum_rejection += total_rejection
        sum_pos    += pos_scrap
        sum_neg    += neg_scrap
        sum_group  += group_scrap
        sum_duf    += duf_scrap
        sum_sct1   += sct1_scrap
        sum_sct2   += sct2_scrap

        if actual_qty > 0 and oee is not None:
            w_oee   += oee * actual_qty
            w_ar    += ar  * actual_qty
            w_pr    += pr  * actual_qty
            w_total += actual_qty

    total_sch_comp = round((sum_actual * 100.0 / sum_target), 2) if sum_target > 0 else 0
    total_oee = round(w_oee / w_total, 2) if w_total > 0 else None
    total_ar  = round(w_ar  / w_total, 2) if w_total > 0 else None
    total_pr  = round(w_pr  / w_total, 2) if w_total > 0 else None
    total_qr  = round(safe_div(sum_actual - sum_rejection, sum_actual) * 100.0, 2) if sum_actual > 0 else None

    rows.append([
        "{}-{} Total".format(periodLabel, shift), None, None,
        int(sum_target), int(sum_actual), total_sch_comp,
        total_oee, total_ar, total_pr, total_qr,
        sum_pos, sum_neg, sum_group, sum_duf, sum_sct1, sum_sct2
    ])
    return system.dataset.toDataSet(headers, rows)

def report_data_v2(start, end, parent_path, period='Shift'):

    shift_data1 = Utility.Date.shift(start)
    shift = str(shift_data1['ShiftName']) if period == 'Shift' else None
    time_diff = system.date.minutesBetween(start, end)

    header = ['Description', 'Unit']
    line_data = system.tag.browse(
        parent_path,
        {'tagType': 'UdtInstance'}
    ).getResults()

    sum_trg_prod = 0

    # --------------------------------------------------
    # Get line names
    # --------------------------------------------------
    line_names = []
    line_id_map = {}

    for idx, lines in enumerate(line_data):

        line_path = lines.get('fullPath')

        line_name = str(
            system.tag.read(
                str(line_path) + '/kpi_line_name'
            ).value
        )

        line_names.append(line_name)
        line_id_map[line_name] = idx + 1

    header.append('Total')

    # --------------------------------------------------
    # Single query for shift-level production data
    # --------------------------------------------------
    raw_ds = system.db.execQuery(
        'ABD2/Report/Get_ShiftData',
        {
            'startDate': start,
            'endDate': end,
            'shift': None
        }
    )

    # --------------------------------------------------
    # Dataset is used directly.
    # No system.dataset.toPyDataSet()
    # --------------------------------------------------
    line_row = {}
    section_row = None

    if raw_ds is not None and raw_ds.getRowCount() > 0:

        for row_index in range(raw_ds.getRowCount()):

            key = str(
                raw_ds.getValueAt(
                    row_index,
                    'Line'
                )
            ).strip()

            if key.lower() == 'section':
                section_row = row_index
            else:
                line_row[key] = row_index

    # --------------------------------------------------
    # Dataset value extraction helper
    # --------------------------------------------------
    def extract(ds, row_index, col, as_type=float):

        try:

            if ds is None or row_index is None:
                return as_type(0)

            value = ds.getValueAt(
                row_index,
                col
            )

            return (
                as_type(value)
                if value
                else as_type(0)
            )

        except Exception:

            return as_type(0)

    # --------------------------------------------------
    # One pass per line
    # --------------------------------------------------
    line_cache = {}

    sec_avail_time = 0
    sec_planned = 0
    sec_changeover = 0
    sec_unplanned = 0

    sec_PlannedPerc = 0
    sec_ChangeoverPerc = 0
    sec_UnPlannedPerc = 0

    for count, lines in enumerate(line_data, start=1):

        line_name = line_names[count - 1]
        line_id = line_id_map[line_name]

        lineKey = count + 4
        tablename = "ABD2_L{}_COS".format(count)

        # --------------------------------------------------
        # Production Metrics
        # --------------------------------------------------
        r = line_row.get(line_name)

        if r is not None:

            production = extract(
                raw_ds,
                r,
                'Production',
                int
            )

            sum_act_ct = extract(
                raw_ds,
                r,
                'Sum_Act_CT'
            )

            runtime = extract(
                raw_ds,
                r,
                'Runtime'
            )

            st_ct = extract(
                raw_ds,
                r,
                'St_CT_Weighted'
            )

            avg_act_ct = extract(
                raw_ds,
                r,
                'Avg_Act_CT_Weighted'
            )

            green_ct_perc = extract(
                raw_ds,
                r,
                'Green_CT_Perc'
            )

            yellow_ct_perc = extract(
                raw_ds,
                r,
                'Yellow_CT_Perc'
            )

            red_ct_perc = extract(
                raw_ds,
                r,
                'Red_CT_Perc'
            )

            daq_count = int(
                extract(
                    raw_ds,
                    r,
                    'Cycle_Count'
                )
            )

        else:

            production = 0
            sum_act_ct = 0.0
            runtime = 0.0
            st_ct = 0.0
            avg_act_ct = 0.0
            green_ct_perc = 0.0
            yellow_ct_perc = 0.0
            red_ct_perc = 0.0
            daq_count = 0

        # --------------------------------------------------
        # KPI Calculations
        # --------------------------------------------------
        total_reject = rejectionCount(
            start,
            end,
            None,
            tablename
        )

        trg_prod = (
            int(safe_div(runtime, st_ct))
            if st_ct > 0
            else 0
        )

        gap = trg_prod - production

        pct_comp = (
            round(
                safe_div(
                    production,
                    trg_prod
                ) * 100.0,
                2
            )
            if trg_prod > 0
            else 100.0
        )

        ar = round(
            safe_div(
                sum_act_ct,
                runtime
            ) * 100.0,
            2
        )

        pr = round(
            safe_div(
                st_ct,
                avg_act_ct
            ) * 100.0,
            2
        )

        qr = (
            round(
                safe_div(
                    production - total_reject,
                    production
                ) * 100.0,
                2
            )
            if production > 0
            else 100.0
        )

        oee = round(
            ar * pr * qr / 10000.0,
            2
        )

        sum_trg_prod += trg_prod

        metrics = {
            'production': production,
            'daq_count': daq_count,
            'trg_prod': trg_prod,
            'gap': gap,
            'pct_comp': pct_comp,
            'ar': ar,
            'pr': pr,
            'qr': qr,
            'oee': oee,
            'st_ct': round(st_ct, 2),
            'avg_act_ct': round(avg_act_ct, 2),
            'total_reject': total_reject,
            'green_ct_perc': round(
                green_ct_perc,
                2
            ),
            'yellow_ct_perc': round(
                yellow_ct_perc,
                2
            ),
            'red_ct_perc': round(
                red_ct_perc,
                2
            )
        }

        # --------------------------------------------------
        # Cycle Time Color
        # --------------------------------------------------
        if avg_act_ct <= st_ct:

            metrics['ct_color'] = "#00B050"

        elif avg_act_ct <= st_ct * 1.025:

            metrics['ct_color'] = "#FFFF00"

        else:

            metrics['ct_color'] = "#FF0000"

        # --------------------------------------------------
        # Downtime Source
        # --------------------------------------------------
        try:

            dt_ds = system.db.execQuery(
                'ABD2/Report/DowntimePerLosstype',
                {
                    'startTime': start,
                    'endTime': end,
                    'shift': None,
                    'lineKey': lineKey
                }
            )

            if dt_ds is None or dt_ds.getRowCount() == 0:
                raise Exception(
                    "No downtime data returned"
                )

            dt_row = 0

            pm = dt_ds.getValueAt(
                dt_row,
                'PM'
            ) or 0

            noSchedule = dt_ds.getValueAt(
                dt_row,
                'No schedule'
            ) or 0

            avail_time = max(
                1,
                time_diff - (
                    pm +
                    noSchedule
                )
            )

            sec_avail_time += avail_time

            planned = sum(
                dt_ds.getValueAt(
                    dt_row,
                    c
                ) or 0
                for c in [
                    'JH',
                    'Shift Handover',
                    'Process Adjustment',
                    'Weekly service',
                    'Communication Meet',
                    'Trials'
                ]
            )

            sec_planned += planned

            changeover = sum(
                dt_ds.getValueAt(
                    dt_row,
                    c
                ) or 0
                for c in [
                    'Mould Change Time',
                    'Varient Change Time'
                ]
            )

            sec_changeover += changeover

            unplanned = sum(
                dt_ds.getValueAt(
                    dt_row,
                    c
                ) or 0
                for c in [
                    'Equipment(M_A)',
                    'Tooling(M_A)',
                    'Mechanical Breakdown (MMBD)',
                    'Electrical Breakdown (EMBD)',
                    'Utilities',
                    'Power Cut',
                    'Lack of Input',
                    'Material handling',
                    'Input Quality',
                    'Micro stoppages',
                    'Others',
                    'Unknown',
                    'DAQ'
                ]
            )

            sec_unplanned += unplanned

            print (
                line_name,
                planned,
                unplanned,
                changeover,
                avail_time,
                sec_avail_time,
                sec_planned,
                sec_changeover,
                sec_unplanned
            )

            dt = {
                'JH': int(
                    dt_ds.getValueAt(
                        dt_row,
                        'JH'
                    ) or 0
                ),

                'PM': int(pm),

                'Shift Handover': int(
                    dt_ds.getValueAt(
                        dt_row,
                        'Shift Handover'
                    ) or 0
                ),

                'Trials': int(
                    dt_ds.getValueAt(
                        dt_row,
                        'Trials'
                    ) or 0
                ),

                'PlannedPerc': round(
                    (planned * 100.0) /
                    avail_time,
                    2
                ),

                'ChangeoverPerc': round(
                    (changeover * 100.0) /
                    avail_time,
                    2
                ),

                'Un-PlannedPerc': round(
                    (unplanned * 100.0) /
                    avail_time,
                    2
                ),

                'Mould Change Time': int(
                    dt_ds.getValueAt(
                        dt_row,
                        'Mould Change Time'
                    ) or 0
                ),

                'Mould Change': int(
                    dt_ds.getValueAt(
                        dt_row,
                        'Mould Change'
                    ) or 0
                ),

                'Process Adjustment': int(
                    dt_ds.getValueAt(
                        dt_row,
                        'Process Adjustment'
                    ) or 0
                ),

                'Weekly service': int(
                    dt_ds.getValueAt(
                        dt_row,
                        'Weekly service'
                    ) or 0
                ),

                'Communication Meet': int(
                    dt_ds.getValueAt(
                        dt_row,
                        'Communication Meet'
                    ) or 0
                ),

                'No Schedule': int(
                    dt_ds.getValueAt(
                        dt_row,
                        'No Schedule'
                    ) or 0
                ),

                'Varient Change Time': int(
                    dt_ds.getValueAt(
                        dt_row,
                        'Varient Change Time'
                    ) or 0
                ),

                'Varient Change': int(
                    dt_ds.getValueAt(
                        dt_row,
                        'Varient Change'
                    ) or 0
                ),

                'Equipment(M_A)': int(
                    dt_ds.getValueAt(
                        dt_row,
                        'Equipment(M_A)'
                    ) or 0
                ),

                'Tooling(M_A)': int(
                    dt_ds.getValueAt(
                        dt_row,
                        'Tooling(M_A)'
                    ) or 0
                ),

                'Mechanical Breakdown (MMBD)': int(
                    dt_ds.getValueAt(
                        dt_row,
                        'Mechanical Breakdown (MMBD)'
                    ) or 0
                ),

                'Electrical Breakdown (EMBD)': int(
                    dt_ds.getValueAt(
                        dt_row,
                        'Electrical Breakdown (EMBD)'
                    ) or 0
                ),

                'Utilities': int(
                    dt_ds.getValueAt(
                        dt_row,
                        'Utilities'
                    ) or 0
                ),

                'Power Cut': int(
                    dt_ds.getValueAt(
                        dt_row,
                        'Power Cut'
                    ) or 0
                ),

                'Lack of Input': int(
                    dt_ds.getValueAt(
                        dt_row,
                        'Lack of Input'
                    ) or 0
                ),

                'Material handling': int(
                    dt_ds.getValueAt(
                        dt_row,
                        'Material handling'
                    ) or 0
                ),

                'Input Quality': int(
                    dt_ds.getValueAt(
                        dt_row,
                        'Input Quality'
                    ) or 0
                ),

                'Others': int(
                    dt_ds.getValueAt(
                        dt_row,
                        'Others'
                    ) or 0
                ),

                'Micro stoppage': int(
                    dt_ds.getValueAt(
                        dt_row,
                        'Micro stoppages'
                    ) or 0
                ),

                'DAQ': int(
                    dt_ds.getValueAt(
                        dt_row,
                        'DAQ'
                    ) or 0
                ),

                'Unknown': int(
                    dt_ds.getValueAt(
                        dt_row,
                        'Unknown'
                    ) or 0
                )
            }

            sec_PlannedPerc = (
                round(
                    (sec_planned * 100.0) /
                    sec_avail_time,
                    2
                )
                if sec_avail_time
                else 0
            )

            sec_ChangeoverPerc = (
                round(
                    (sec_changeover * 100.0) /
                    sec_avail_time,
                    2
                )
                if sec_avail_time
                else 0
            )

            sec_UnPlannedPerc = (
                round(
                    (sec_unplanned * 100.0) /
                    sec_avail_time,
                    2
                )
                if sec_avail_time
                else 0
            )

            print (
                sec_PlannedPerc,
                sec_changeover,
                sec_UnPlannedPerc
            )

        except Exception:

            dt = {
                k: 0
                for k in [
                    'JH',
                    'PM',
                    'Shift Handover',
                    'Trials',
                    'PlannedPerc',
                    'ChangeoverPerc',
                    'Un-PlannedPerc',
                    'Mould Change Time',
                    'Varient Change Time',
                    'Equipment(M_A)',
                    'Tooling(M_A)',
                    'Mechanical Breakdown (MMBD)',
                    'Electrical Breakdown (EMBD)',
                    'Utilities',
                    'Power Cut',
                    'Lack of Input',
                    'Material handling',
                    'Others'
                ]
            }

        # --------------------------------------------------
        # Plates Report
        # --------------------------------------------------
        plates_ds = platesreport(
            lineKey,
            start,
            end,
            shift,
            production
        )

        # --------------------------------------------------
        # Planned / Unplanned Downtime
        # --------------------------------------------------
        try:

            p_ds = system.db.execQuery(
                'ABD2/Report/GetPlannedAndUnplannedDowntime',
                {
                    'StartTime': start,
                    'EndTime': end,
                    'lineKey': lineKey
                }
            )

            if (
                p_ds is not None and
                p_ds.getRowCount() > 0
            ):

                p_row = 0

                planned_val = int(
                    p_ds.getValueAt(
                        p_row,
                        'Planned_Downtime'
                    ) or 0
                )

                unplanned_val = int(
                    p_ds.getValueAt(
                        p_row,
                        'Unplanned_Downtime'
                    ) or 0
                )

                total_dt_val = int(
                    p_ds.getValueAt(
                        p_row,
                        'Total_Downtime'
                    ) or 0
                )

            else:

                planned_val = 0
                unplanned_val = 0
                total_dt_val = 0

        except Exception:

            planned_val = 0
            unplanned_val = 0
            total_dt_val = 0

        # --------------------------------------------------
        # Mold / Sector
        # --------------------------------------------------
        mold_result = mold_running(
            start,
            end,
            shift,
            count
        )

        line_cache[line_name] = {
            'metrics': metrics,
            'dt': dt,
            'plates': plates_ds,
            'plan_dt': {
                'Planned_Downtime': planned_val,
                'Unplanned_Downtime': unplanned_val,
                'Total_Downtime': total_dt_val
            },
            'mold': ", ".join(
                mold_result.get(
                    'Mold',
                    []
                )
            ),
            'sector': ", ".join(
                mold_result.get(
                    'Sector',
                    []
                )
            )
        }

    # --------------------------------------------------
    # Section Total Row
    # --------------------------------------------------
    if section_row is not None:

        sec_production = extract(
            raw_ds,
            section_row,
            'Production',
            int
        )

        sec_daq_count = extract(
            raw_ds,
            section_row,
            'Cycle_Count',
            int
        )

        sec_sum_act_ct = extract(
            raw_ds,
            section_row,
            'Sum_Act_CT'
        )

        sec_runtime = extract(
            raw_ds,
            section_row,
            'Runtime'
        )

        sec_st_ct = extract(
            raw_ds,
            section_row,
            'St_CT_Weighted'
        )

        sec_avg_act_ct = extract(
            raw_ds,
            section_row,
            'Avg_Act_CT_Weighted'
        )

        sec_green_ct_perc = extract(
            raw_ds,
            section_row,
            'Green_CT_Perc'
        )

        sec_yellow_ct_perc = extract(
            raw_ds,
            section_row,
            'Yellow_CT_Perc'
        )

        sec_red_ct_perc = extract(
            raw_ds,
            section_row,
            'Red_CT_Perc'
        )

    else:

        sec_production = 0
        sec_daq_count = 0
        sec_sum_act_ct = 0.0
        sec_runtime = 0.0
        sec_st_ct = 0.0
        sec_avg_act_ct = 0.0
        sec_green_ct_perc = 0.0
        sec_yellow_ct_perc = 0.0
        sec_red_ct_perc = 0.0

    # --------------------------------------------------
    # Section Scrap Calculations
    # --------------------------------------------------
    sec_posplates_scrap_count = sum(
        line_cache[ln]['plates'].getValueAt(
            0,
            'posplates_scrap_count'
        )
        for ln in line_names
    )

    sec_group_scrap = sum(
        line_cache[ln]['plates'].getValueAt(
            0,
            'gr_scrap'
        )
        for ln in line_names
    )

    sec_group_scrap_perc = (
        round(
            safe_div(
                sec_group_scrap * 100.0,
                (sec_production * 6) +
                sec_group_scrap
            ),
            2
        )
        if sec_production > 0
        else 0
    )

    sec_posplates_count = sum(
        line_cache[ln]['plates'].getValueAt(
            0,
            'posplates_count'
        )
        for ln in line_names
    )

    sec_posplates_scrap_perc = round(
        safe_div(
            sec_posplates_scrap_count * 100.0,
            sec_posplates_count
        ),
        2
    )

    sec_negplates_scrap_count = sum(
        line_cache[ln]['plates'].getValueAt(
            0,
            'negplates_scrap_count'
        )
        for ln in line_names
    )

    sec_negplates_count = sum(
        line_cache[ln]['plates'].getValueAt(
            0,
            'negplates_count'
        )
        for ln in line_names
    )

    sec_negplates_scrap_perc = round(
        safe_div(
            sec_negplates_scrap_count * 100.0,
            sec_negplates_count
        ),
        2
    )

    sec_duf_scrap = sum(
        line_cache[ln]['plates'].getValueAt(
            0,
            'duf_scrap'
        )
        for ln in line_names
    )

    sec_sct1_scrap = sum(
        line_cache[ln]['plates'].getValueAt(
            0,
            'sct1_scrap'
        )
        for ln in line_names
    )

    sec_sct2_scrap = sum(
        line_cache[ln]['plates'].getValueAt(
            0,
            'sct2_scrap'
        )
        for ln in line_names
    )

    sec_duf_scrap_perc = (
        round(
            safe_div(
                sec_duf_scrap * 100.0,
                sec_production
            ),
            2
        )
        if sec_production > 0
        else 0
    )

    sec_sct1_scrap_perc = (
        round(
            safe_div(
                sec_sct1_scrap * 100.0,
                sec_production
            ),
            2
        )
        if sec_production > 0
        else 0
    )

    sec_sct2_scrap_perc = (
        round(
            safe_div(
                sec_sct2_scrap * 100.0,
                sec_production
            ),
            2
        )
        if sec_production > 0
        else 0
    )

    # sec_trg_prod = int(safe_div(sec_runtime, sec_st_ct)) if sec_avg_act_ct > 0 else 0

    sec_trg_prod = sum_trg_prod

    sec_gap = sec_trg_prod - sec_production

    sec_pct_comp = (
        round(
            safe_div(
                sec_production,
                sec_trg_prod
            ) * 100.0,
            2
        )
        if sec_trg_prod > 0
        else 100.0
    )

    sec_ar = round(
        safe_div(
            sec_sum_act_ct,
            sec_runtime
        ) * 100.0,
        2
    )

    sec_pr = round(
        safe_div(
            sec_st_ct,
            sec_avg_act_ct
        ) * 100.0,
        2
    )

    active_qrs = [
        line_cache[ln]['metrics']['qr']
        for ln in line_names
        if line_cache[ln]['metrics']['production'] > 0
    ]

    sec_total_production = sum(
        line_cache[ln]['metrics']['production']
        for ln in line_names
    )

    sec_total_reject = sum(
        line_cache[ln]['metrics']['total_reject']
        for ln in line_names
    )

    sec_qr = (
        round(
            safe_div(
                sec_total_production -
                sec_total_reject,
                sec_total_production
            ) * 100.0,
            2
        )
        if sec_total_production > 0
        else 100.0
    )

    sec_oee = round(
        sec_ar *
        sec_pr *
        sec_qr /
        10000.0,
        2
    )

    # --------------------------------------------------
    # Row Builder
    # --------------------------------------------------
    def make_row_metrics(label, unit, key):

        row = [
            label,
            unit
        ]

        total = 0.0

        for ln in line_names:

            row.append(
                str(
                    line_cache[ln]['metrics'][key]
                )
            )

        row.append(
            str(
                line_cache[
                    line_names[-1]
                ]['metrics'][key]
            )
        )

        return row

    def make_row_from_cache(
        label,
        unit,
        extractor,
        is_perc=False
    ):

        row = [
            label,
            unit
        ]

        total_sum = 0.0
        count = 0
        vals = []

        for ln in line_names:

            v = extractor(
                line_cache[ln]
            )

            vals.append(v)
            total_sum += v
            count += 1

        if is_perc:

            total = (
                round(
                    total_sum / count,
                    2
                )
                if count
                else 0.0
            )

        else:

            total = round(
                total_sum,
                2
            )

        for v in vals:

            row.append(
                str(
                    round(v, 2)
                    if isinstance(v, float)
                    else v
                )
            )

        row.append(
            str(total)
        )

        return row

    header = (
        ['Description', 'Unit'] +
        line_names +
        ['Total']
    )

    # --------------------------------------------------
    # Output datasets
    # --------------------------------------------------
    data1 = []
    data2 = []
    data3 = []
    data4 = []
    data5 = []
    data6 = []
    data7 = []
    data8 = []
    data9 = []
    data10 = []
    data11 = []
    data12 = []
    data13 = []
    data14 = []
    data15 = []

    # --------------------------------------------------
    # OEE Block
    # --------------------------------------------------
    for label, unit, key, total_val in [

        ('OEE', '%', 'oee', sec_oee),
        ('AR', '%', 'ar', sec_ar),
        ('PR', '%', 'pr', sec_pr),
        ('QR', '%', 'qr', sec_qr)

    ]:

        row = [
            label,
            unit
        ]

        for ln in line_names:

            row.append(
                str(
                    line_cache[ln]['metrics'][key]
                )
            )

        row.append(
            str(total_val)
        )

        data2.append(row)

    # --------------------------------------------------
    # Production Block
    # --------------------------------------------------
    for label, unit, key, total_val in [

        (
            'Prod-Gap',
            "No's",
            'gap',
            sec_gap
        ),

        (
            'DAQ Count',
            "No's",
            'daq_count',
            sec_daq_count
        ),

        (
            'Target',
            "No's",
            'trg_prod',
            sec_trg_prod
        ),

        (
            'Actual',
            "No's",
            'production',
            sec_production
        ),

        (
            'Sch. Comp',
            '%',
            'pct_comp',
            sec_pct_comp
        )

    ]:

        row = [
            label,
            unit
        ]

        for ln in line_names:

            row.append(
                str(
                    line_cache[ln]['metrics'][key]
                )
            )

        row.append(
            str(total_val)
        )

        data3.append(row)

    # --------------------------------------------------
    # PR row in Cycle Time data
    # --------------------------------------------------
    for row in data2:

        if row[0] == 'PR':

            data7.append(row)

            break

    # --------------------------------------------------
    # Cycle Time
    # --------------------------------------------------
    for label, unit, key, total_val in [

        (
            'STD CT',
            'Sec',
            'st_ct',
            round(sec_st_ct, 2)
        ),

        (
            'ACH CT',
            'Sec',
            'avg_act_ct',
            round(sec_avg_act_ct, 2)
        )

    ]:

        row = [
            label,
            unit
        ]

        for ln in line_names:

            row.append(
                str(
                    line_cache[ln]['metrics'][key]
                )
            )

        row.append(
            str(total_val)
        )

        data7.append(row)

    # --------------------------------------------------
    # Mold / Sector
    # --------------------------------------------------
    for label, field in [
        ('Mold', 'mold'),
        ('Sector', 'sector')
    ]:

        row = [
            label,
            'Name'
        ]

        for ln in line_names:

            row.append(
                str(
                    line_cache[ln][field]
                )
            )

        row.append('')

        data1.append(row)

    # --------------------------------------------------
    # Downtime Row Helper
    # --------------------------------------------------
    def dt_row(
        label,
        unit,
        dt_key,
        is_perc=False,
        total_override=None
    ):

        row = make_row_from_cache(
            label,
            unit,
            lambda c: c['dt'].get(
                dt_key,
                0
            ),
            is_perc=is_perc
        )

        if total_override is not None:

            row[-1] = str(
                round(
                    total_override,
                    2
                )
            )

        return row

    # --------------------------------------------------
    # Plates Row Helper
    # --------------------------------------------------
    def plates_row(
        label,
        unit,
        col,
        is_perc=False,
        total_override=None
    ):

        def _get(c):

            v = c['plates'].getValueAt(
                0,
                col
            )

            return (
                v * 100.0
                if is_perc
                else v
            ) if v else 0

        row = make_row_from_cache(
            label,
            unit,
            _get,
            is_perc=is_perc
        )

        if total_override is not None:

            row[-1] = str(
                round(
                    total_override,
                    2
                )
            )

        return row

    # --------------------------------------------------
    # Planned Downtime Row Helper
    # --------------------------------------------------
    def plan_dt_row(
        label,
        unit,
        key
    ):

        return make_row_from_cache(
            label,
            unit,
            lambda c: c['plan_dt'].get(
                key,
                0
            )
        )

    # --------------------------------------------------
    # Planned Downtime Detail
    # --------------------------------------------------
    for row in data2:

        if row[0] == 'AR':

            data4.append(row)

            break

    data4.append(
        dt_row(
            'Planned Downtime',
            '%',
            'PlannedPerc',
            is_perc=True,
            total_override=sec_PlannedPerc
        )
    )

    data4.append(
        dt_row(
            'JH',
            "Min's",
            'JH'
        )
    )

    data4.append(
        dt_row(
            'Shift Handover',
            "Min's",
            'Shift Handover'
        )
    )

    data4.append(
        dt_row(
            'Process Adjustment',
            "Min's",
            'Process Adjustment'
        )
    )

    data4.append(
        dt_row(
            'Weekly service',
            "Min's",
            'Weekly service'
        )
    )

    data4.append(
        dt_row(
            'Trails',
            "Min's",
            'Trials'
        )
    )

    data4.append(
        dt_row(
            'Communication Meet',
            "Min's",
            'Communication Meet'
        )
    )

    data4.append(
        dt_row(
            'No Schedule',
            "Min's",
            'No Schedule'
        )
    )

    data4.append(
        dt_row(
            'PM',
            "Min's",
            'PM'
        )
    )

    # --------------------------------------------------
    # Changeover Detail
    # --------------------------------------------------
    data5.append(
        dt_row(
            'Change overs',
            '%',
            'ChangeoverPerc',
            is_perc=True,
            total_override=sec_ChangeoverPerc
        )
    )

    data5.append(
        dt_row(
            'M.C.C',
            "Min's",
            'Mould Change'
        )
    )

    data5.append(
        dt_row(
            'M.C.T',
            "No's",
            'Mould Change Time'
        )
    )

    data5.append(
        dt_row(
            'V.C.C',
            "No's",
            'Varient Change Time'
        )
    )

    data5.append(
        dt_row(
            'V.C.T',
            "Min's",
            'Mould Change'
        )
    )

    # --------------------------------------------------
    # Unplanned Downtime Detail
    # --------------------------------------------------
    data6.append(
        dt_row(
            'Un-Planned Downtime',
            '%',
            'Un-PlannedPerc',
            is_perc=True,
            total_override=sec_UnPlannedPerc
        )
    )

    data6.append(
        dt_row(
            'Equipment (M&A)',
            "Min's",
            'Equipment(M_A)'
        )
    )

    data6.append(
        dt_row(
            'Tooling (M&A)',
            "Min's",
            'Tooling(M_A)'
        )
    )

    data6.append(
        dt_row(
            'MMBD',
            "Min's",
            'Mechanical Breakdown (MMBD)'
        )
    )

    data6.append(
        dt_row(
            'EMBD',
            "Min's",
            'Electrical Breakdown (EMBD)'
        )
    )

    data6.append(
        dt_row(
            'UTL',
            "Min's",
            'Utilities'
        )
    )

    data6.append(
        dt_row(
            'Power Cut',
            "Min's",
            'Power Cut'
        )
    )

    data6.append(
        dt_row(
            'Lack of Input',
            "Min's",
            'Lack of Input'
        )
    )

    data6.append(
        dt_row(
            'MH',
            "Min's",
            'Material handling'
        )
    )

    data6.append(
        dt_row(
            'Input Quality',
            "Min's",
            'Input Quality'
        )
    )

    data6.append(
        dt_row(
            'Others',
            "Min's",
            'Others'
        )
    )

    data6.append(
        dt_row(
            'Micro stoppage',
            "Min's",
            'Micro stoppage'
        )
    )

    data6.append(
        dt_row(
            'DAQ',
            "Min's",
            'DAQ'
        )
    )

    data6.append(
        dt_row(
            'No Reasons Updated',
            "Min's",
            'Unknown'
        )
    )

    # --------------------------------------------------
    # Plates
    # --------------------------------------------------
    for row in data2:

        if row[0] == 'QR':

            data8.append(row)

            break

    data8.append(
        plates_row(
            'Pos plate scrap',
            "No's",
            'posplates_scrap_count'
        )
    )

    data8.append(
        plates_row(
            'Pos Plate Scrap %',
            '%',
            'posplates_scrap',
            is_perc=True,
            total_override=sec_posplates_scrap_perc
        )
    )

    data8.append(
        plates_row(
            'Plate Pos Count',
            "No's",
            'posplates_count'
        )
    )

    data9.append(
        plates_row(
            'Neg plate scrap',
            "No's",
            'negplates_scrap_count'
        )
    )

    data9.append(
        plates_row(
            'Neg Plate Scrap %',
            '%',
            'negplates_scrap',
            is_perc=True,
            total_override=sec_negplates_scrap_perc
        )
    )

    data9.append(
        plates_row(
            'Plate Neg Count',
            "No's",
            'negplates_count'
        )
    )

    data10.append(
        plates_row(
            'Group Scrap',
            "No's",
            'gr_scrap'
        )
    )

    data10.append(
        plates_row(
            'Group Scrap %',
            '%',
            'gr_scrap_perc',
            is_perc=True,
            total_override=sec_group_scrap_perc
        )
    )

    data11.append(
        plates_row(
            'Duf Scrap',
            "No's",
            'duf_scrap'
        )
    )

    data11.append(
        plates_row(
            'Duf Scrap %',
            '%',
            'duf_scrap_perc',
            is_perc=True,
            total_override=sec_duf_scrap_perc
        )
    )

    data12.append(
        plates_row(
            'SCT1 Scrap',
            "No's",
            'sct1_scrap'
        )
    )

    data12.append(
        plates_row(
            'SCT1 Scrap %',
            '%',
            'sct1_scrap_perc',
            is_perc=True,
            total_override=sec_sct1_scrap_perc
        )
    )

    data13.append(
        plates_row(
            'SCT2 Scrap',
            "No's",
            'sct2_scrap'
        )
    )

    data13.append(
        plates_row(
            'SCT2 Scrap %',
            '%',
            'sct2_scrap_perc',
            is_perc=True,
            total_override=sec_sct2_scrap_perc
        )
    )

    # --------------------------------------------------
    # Planned / Unplanned Totals
    # --------------------------------------------------
    data14.append(
        plan_dt_row(
            'Total_Downtime',
            'Mins',
            'Total_Downtime'
        )
    )

    data14.append(
        plan_dt_row(
            'Planned_Downtime',
            'Mins',
            'Planned_Downtime'
        )
    )

    data14.append(
        plan_dt_row(
            'Unplanned_Downtime',
            'Mins',
            'Unplanned_Downtime'
        )
    )

    # --------------------------------------------------
    # Single day / Period
    # --------------------------------------------------
    is_single_day = (
        system.date.daysBetween(
            start,
            end
        ) == 1
    )

    if is_single_day:

        shift_headers = [
            "Shift",
            "Line",
            "Mold",
            "Sector",
            "TargetQty",
            "ActualQty",
            "SchComp",
            "OEE",
            "AR",
            "PR",
            "QR",
            "PosPlateScrap",
            "NegPlateScrap",
            "GroupScrap",
            "DufScrap",
            "SCT1Scrap",
            "SCT2Scrap"
        ]

        shift_total_headers = [
            "Shift",
            "Line",
            "Mold",
            "Sector",
            "TargetQty",
            "ActualQty",
            "SchComp",
            "OEE",
            "AR",
            "PR",
            "QR",
            "PosPlateScrap",
            "NegPlateScrap",
            "GroupScrap",
            "DufScrap",
            "SCT1Scrap",
            "SCT2Scrap"
        ]

    else:

        shift_headers = [
            "Shift",
            "Line",
            "TargetQty",
            "ActualQty",
            "SchComp",
            "OEE",
            "AR",
            "PR",
            "QR",
            "PosPlateScrap",
            "NegPlateScrap",
            "GroupScrap",
            "DufScrap",
            "SCT1Scrap",
            "SCT2Scrap"
        ]

        shift_total_headers = [
            "Shift",
            "Line",
            "TargetQty",
            "ActualQty",
            "SchComp",
            "OEE",
            "AR",
            "PR",
            "QR",
            "PosPlateScrap",
            "NegPlateScrap",
            "GroupScrap",
            "DufScrap",
            "SCT1Scrap",
            "SCT2Scrap"
        ]

    # --------------------------------------------------
    # Shift Reports
    # --------------------------------------------------
    line_numbers = get_line_numbers(
        parent_path
    )

    shift_datasets = {}

    for shiftCode in ['A', 'B', 'C']:

        sum_target = 0.0
        sum_actual = 0.0

        sum_pos = 0
        sum_neg = 0
        sum_group = 0
        sum_duf = 0
        sum_sct1 = 0
        sum_sct2 = 0

        w_oee = 0.0
        w_ar = 0.0
        w_pr = 0.0
        w_qr = 0.0
        w_total = 0.0

        line_rows = []

        sum_total_rejection = 0

        for line in line_numbers:

            line = str(line)

            if is_single_day:

                report = generateShiftReport(
                    start,
                    end,
                    shiftCode,
                    line
                )

            else:

                report = generatePeriodReport(
                    start,
                    end,
                    line,
                    shift=shiftCode,
                    periodLabel=shiftCode
                )

            if not report:

                if is_single_day:

                    line_rows.append([
                        shiftCode,
                        line,
                        None,
                        None,
                        None,
                        None,
                        0,
                        None,
                        None,
                        None,
                        None,
                        0,
                        0,
                        0,
                        0,
                        0,
                        0
                    ])

                else:

                    line_rows.append([
                        shiftCode,
                        line,
                        None,
                        None,
                        0,
                        None,
                        None,
                        None,
                        None,
                        0,
                        0,
                        0,
                        0,
                        0,
                        0
                    ])

                continue

            target_qty = (
                report.get(
                    "TargetQty",
                    0
                ) or 0
            )

            actual_qty = (
                report.get(
                    "ActualQty",
                    0
                ) or 0
            )

            sch_comp = (
                report.get(
                    "SchComp",
                    0
                ) or 0
            )

            oee = (
                report.get(
                    "OEE",
                    0
                ) or 0
            )

            ar = report.get("AR")
            pr = report.get("PR")
            qr = report.get("QR")

            pos_scrap = (
                report.get(
                    "PosPlateScrap",
                    0
                ) or 0
            )

            neg_scrap = (
                report.get(
                    "NegPlateScrap",
                    0
                ) or 0
            )

            group_scrap = (
                report.get(
                    "GroupScrap",
                    0
                ) or 0
            )

            duf_scrap = (
                report.get(
                    "DufScrap",
                    0
                ) or 0
            )

            sct1_scrap = (
                report.get(
                    "SCT1Scrap",
                    0
                ) or 0
            )

            sct2_scrap = (
                report.get(
                    "SCT2Scrap",
                    0
                ) or 0
            )

            runtime = (
                report.get(
                    "Runtime",
                    0
                ) or 0
            )

            total_rejection = (
                report.get(
                    "TotalRejection",
                    0
                ) or 0
            )

            sum_total_rejection += total_rejection

            if is_single_day:

                line_rows.append([
                    shiftCode,
                    line,
                    report.get("Mold") or 'No Record',
                    report.get("Sector") or 'No Record',
                    str(target_qty),
                    str(actual_qty),
                    str(sch_comp),
                    str(oee),
                    str(ar),
                    str(pr),
                    str(qr),
                    pos_scrap,
                    neg_scrap,
                    group_scrap,
                    duf_scrap,
                    sct1_scrap,
                    sct2_scrap
                ])

            else:

                line_rows.append([
                    shiftCode,
                    line,
                    str(target_qty),
                    str(actual_qty),
                    str(sch_comp),
                    str(oee),
                    str(ar),
                    str(pr),
                    str(qr),
                    pos_scrap,
                    neg_scrap,
                    group_scrap,
                    duf_scrap,
                    sct1_scrap,
                    sct2_scrap
                ])

            sum_target += target_qty
            sum_actual += actual_qty

            sum_pos += pos_scrap
            sum_neg += neg_scrap
            sum_group += group_scrap
            sum_duf += duf_scrap
            sum_sct1 += sct1_scrap
            sum_sct2 += sct2_scrap

            if actual_qty > 0 and oee is not None:

                w_oee += oee * actual_qty
                w_ar += ar * actual_qty
                w_pr += pr * actual_qty
                w_qr += qr * actual_qty

                w_total += actual_qty

        # --------------------------------------------------
        # Section Shift Parameters
        # --------------------------------------------------
        section = 'Section'

        ds = system.db.execQuery(
            "ABD2/Report/Get_ShiftParameters",
            {
                "Date": start,
                "Shift": shiftCode,
                "Line": section
            }
        )

        # --------------------------------------------------
        # Direct Dataset access
        # No toPyDataSet()
        # --------------------------------------------------
        if ds is not None and ds.getRowCount() > 0:

            row = 0

            sec_sum_act_ct = (
                ds.getValueAt(
                    row,
                    "Sum_Act_CT"
                ) or 0
            )

            sec_cycle_count = (
                ds.getValueAt(
                    row,
                    "Cycle_Count"
                ) or 0
            )

            sec_std_ct = (
                ds.getValueAt(
                    row,
                    "St_CT"
                ) or 0
            )

            sec_avg_ct = (
                ds.getValueAt(
                    row,
                    "Avg_Act_CT"
                ) or 0
            )

            sec_runtime = (
                ds.getValueAt(
                    row,
                    "Runtime"
                ) or 0
            )

            sec_production_count = (
                ds.getValueAt(
                    row,
                    "Production"
                ) or 0
            )

        else:

            sec_sum_act_ct = 0
            sec_cycle_count = 0
            sec_std_ct = 0
            sec_avg_ct = 0
            sec_runtime = 0
            sec_production_count = 0

        # --------------------------------------------------
        # Section KPI Calculations
        # --------------------------------------------------
        total_sch_comp = (
            round(
                (
                    sec_production_count *
                    100.0 /
                    sum_target
                ),
                2
            )
            if sum_target > 0
            else 0
        )

        total_ar = (
            round(
                (
                    sec_sum_act_ct /
                    sec_runtime
                ) * 100,
                2
            )
            if sec_runtime > 0
            else 0
        )

        total_pr = (
            round(
                (
                    sec_std_ct /
                    sec_avg_ct
                ) * 100,
                2
            )
            if sec_avg_ct > 0
            else 0
        )

        total_qr = (
            round(
                (
                    (
                        sec_production_count -
                        sum_total_rejection
                    ) /
                    sec_production_count
                ) * 100,
                2
            )
            if sec_production_count > 0
            else 100
        )

        total_oee = round(
            (
                total_ar *
                total_pr *
                total_qr
            ) / 10000,
            2
        )

        # --------------------------------------------------
        # Total Row
        # --------------------------------------------------
        if is_single_day:

            total_row = [[
                "Shift",
                "{}".format(shiftCode),
                "Total",
                "",
                str(sum_target),
                str(sum_actual),
                str(total_sch_comp),
                str(total_oee),
                str(total_ar),
                str(total_pr),
                str(total_qr),
                sum_pos,
                sum_neg,
                sum_group,
                sum_duf,
                sum_sct1,
                sum_sct2
            ]]

        else:

            total_row = [[
                "Shift - {} Total".format(
                    shiftCode
                ),
                "",
                str(sum_target),
                str(sum_actual),
                str(total_sch_comp),
                str(total_oee),
                str(total_ar),
                str(total_pr),
                str(total_qr),
                sum_pos,
                sum_neg,
                sum_group,
                sum_duf,
                sum_sct1,
                sum_sct2
            ]]

        # --------------------------------------------------
        # Create shift datasets
        # --------------------------------------------------
        shift_datasets[shiftCode] = (
            system.dataset.toDataSet(
                shift_headers,
                line_rows
            ),
            system.dataset.toDataSet(
                shift_total_headers,
                total_row
            )
        )

    # --------------------------------------------------
    # Shift A / B / C Results
    # --------------------------------------------------
    result17 = shift_datasets['A'][1]
    result19 = shift_datasets['B'][1]
    result21 = shift_datasets['C'][1]

    result16 = system.dataset.appendDataset(
        shift_datasets['A'][0],
        shift_datasets['A'][1]
    )

    result18 = system.dataset.appendDataset(
        shift_datasets['B'][0],
        shift_datasets['B'][1]
    )

    result20 = system.dataset.appendDataset(
        shift_datasets['C'][0],
        shift_datasets['C'][1]
    )

    # --------------------------------------------------
    # Return all datasets
    # --------------------------------------------------
    return (
        system.dataset.toDataSet(
            header,
            data1
        ),

        system.dataset.toDataSet(
            header,
            data2
        ),

        system.dataset.toDataSet(
            header,
            data3
        ),

        system.dataset.toDataSet(
            header,
            data4
        ),

        system.dataset.toDataSet(
            header,
            data5
        ),

        system.dataset.toDataSet(
            header,
            data6
        ),

        system.dataset.toDataSet(
            header,
            data7
        ),

        system.dataset.toDataSet(
            header,
            data8
        ),

        system.dataset.toDataSet(
            header,
            data9
        ),

        system.dataset.toDataSet(
            header,
            data10
        ),

        system.dataset.toDataSet(
            header,
            data11
        ),

        system.dataset.toDataSet(
            header,
            data12
        ),

        system.dataset.toDataSet(
            header,
            data13
        ),

        system.dataset.toDataSet(
            header,
            data14
        ),

        system.dataset.toDataSet(
            header,
            data15
        ),

        result16,
        result17,
        result18,
        result19,
        result20,
        result21
    )