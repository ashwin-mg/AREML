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
    QADufRejectionCount = data.getValueAt(0, 'QADufRejectionCount') # QA weld sample + Qa depth of melt
    QAGroupRejectionCount = data.getValueAt(0, 'QAGroupRejectionCount') # QA sample groups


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

    gr_scrap      = GroupRejectionCount - QAGroupRejectionCount
#    gr_scrap_perc = safe_div(gr_scrap, (production * 6 + gr_scrap)) if production > 0 else 0
    gr_scrap_perc =  safe_div(gr_scrap / 6.0, production) if production > 0 else 0

    duf_scrap      = (Duf_SCT2_RejectionCount + Duf_OtherStation_RejCount) - QADufRejectionCount
    duf_scrap_perc = safe_div(duf_scrap, production) if production > 0 else 0

    sct1_scrap      = Duf_SCT1_RejectionCount
    sct1_scrap_perc = safe_div(sct1_scrap, production) if production > 0 else 0

    sct2_scrap      = Duf_SCT2_RejectionCount
    sct2_scrap_perc = safe_div(sct2_scrap, production) if production > 0 else 0
    
    qa_duf_scrap = QADufRejectionCount
    qa_group_scrap = QAGroupRejectionCount
    qa_scrap_perc = safe_div(qa_duf_scrap + (qa_group_scrap/6.0),production) if production > 0 else 0

    headers = [
        "posplates_count", "negplates_count",
        "posplates_scrap", "negplates_scrap",
        "gr_scrap", "gr_scrap_perc",
        "duf_scrap", "duf_scrap_perc",
        "sct1_scrap", "sct1_scrap_perc",
        "sct2_scrap", "sct2_scrap_perc",
        "posplates_scrap_count", "negplates_scrap_count",
        "qa_duf_scrap","qa_group_scrap","qa_scrap_perc"
    ]
    rows = [[
        posplates_count, negplates_count,
        posplates_scrap, negplates_scrap,
        gr_scrap, gr_scrap_perc,
        duf_scrap, duf_scrap_perc,
        sct1_scrap, sct1_scrap_perc,
        sct2_scrap, sct2_scrap_perc,
        posplates_scrap_count, negplates_scrap_count,
        qa_duf_scrap,qa_group_scrap,qa_scrap_perc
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
        'lineid'    : line_id,
        'shiftStart': start,
        'shiftEnd'  : end,
        'shift'     : shift
    }

    result = system.db.execQuery(
        'ABD2/Report/Get_RejectionCount_Rev1',
        params
    )
	#system.dataset.toPyDataSet(result)
    rejection_map = {}
    for row in result:
        rejection_map[row[1]] = row[0]

    group_rejection = rejection_map.get('Group', 0)
    duf_rejection = rejection_map.get('DUF', 0)

    rejection_count = max(0, duf_rejection + (group_rejection / 6.0))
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
        line     = int(line)
        lineKey  = "ABD2_L{}_COS".format(line)
        lineName = "Line {}".format(line)

        ds   = system.db.execQuery(
            "ABD2/Report/Get_ShiftParameters",
            {"Date": startDate, "Shift": shift, "Line": lineName, "Period":'Day'}
        )
        data = ds # system.dataset.toPyDataSet(ds)
        if len(data) == 0:
            return {}

        row        = data[0]
        runtime    = float(row["Runtime"]    or 0)
        production = float(row["Production"] or 0)
        sum_act_ct = float(row["Sum_Act_CT"] or 0)
        st_ct      = float(row["St_CT"]      or 0)
        avg_act_ct = float(row["Avg_Act_CT"] or 0)
        target_runtime = float(row["Target_Runtime"] or 0)
        
        target = float(row["Target"] or 0)

        moldInfo = mold_running(startDate, endDate, shift, line)
        mold     = ", ".join(moldInfo.get("Mold",   []))
        sector   = ", ".join(moldInfo.get("Sector", []))

        rejDS   = system.db.execQuery(
            "ABD2/Report/Get_ReportRejectionCount_Report",
            {"lineKey": (line + 4), "shift": shift,
             "startDate": startDate, "endDate": endDate}
        )
        rejData = system.dataset.toPyDataSet(rejDS)

        group_scrap = duf_scrap = sct1_scrap = sct2_scrap = pos_plate_scrap = neg_plate_scrap = 0
        if len(rejData) > 0:
            r               = rejData[0]
            group_scrap     = int(r["GroupRejectionCount"]            or 0)
            duf_scrap       = int(r["Duf_OtherStation_RejectionCount"] or 0)
            sct1_scrap      = int(r["Duf_SCT1_RejectionCount"]        or 0)
            sct2_scrap      = int(r["Duf_SCT2_RejectionCount"]        or 0)
            pos_plate_scrap = int(r["PositivePlateRejectionCount"]    or 0)
            neg_plate_scrap = int(r["NegativePlateRejectionCount"]    or 0)
#            qa_duf_scrap    =int(r["QADufRejectionCount"]   or 0)
#            qa_group_scrap =int(r["QAGroupRejectionCount"]  or 0)
        total_rejection = rejectionCount(startDate, endDate, shift, lineKey)

        actual_qty = production
#        target_qty = safe_div(target_runtime, st_ct)
        target_qty = target
        sch_comp   = safe_div(actual_qty * 100, target_qty)
        ar         = safe_div(sum_act_ct * 100, runtime)
        pr         = safe_div(st_ct * 100, avg_act_ct)
        qr = safe_div((production - total_rejection) * 100, production) if production > 0 else 100.0
        oee        = (ar * pr * qr) / 10000.0

        return {
            "Shift": shift, "Line": lineName, "Mold": mold, "Sector": sector,
            "Runtime": round(runtime, 2), "Production": int(production),
            "TargetQty": round(target_qty), "ActualQty": int(production),
            "SchComp": round(sch_comp, 2),
            "AR": round(ar, 2), "PR": round(pr, 2), "QR": round(qr, 2), "OEE": round(oee, 2),
            "Sum_Act_CT": round(sum_act_ct, 2), "St_CT": round(st_ct, 2), "Avg_Act_CT": round(avg_act_ct, 2),
            "PosPlateScrap": pos_plate_scrap, "NegPlateScrap": neg_plate_scrap,
            "GroupScrap": group_scrap, "DufScrap": duf_scrap,
            "SCT1Scrap": sct1_scrap, "SCT2Scrap": sct2_scrap,
            "TotalRejection": round(total_rejection)
        }

    except Exception as e:
        logger.error("generateShiftReport Line {} Shift {}: {}".format(line, shift, str(e)))
        print str(e)
        return {}


# =========================================================
# Desc: Generate KPI report dict for a single line over a date range
# =========================================================
def generatePeriodReport(startDate, endDate, line, shift='All', periodLabel='Custom'):

    logger = system.util.getLogger("KPI_Report")

    try:
        line           = int(line)
        lineKey        = "ABD2_L{}_COS".format(line)
        lineName       = "Line {}".format(line)
        shiftsToQuery  = ['A', 'B', 'C'] if shift == 'All' else [shift]
        
        dayDiff = system.date.daysBetween(startDate, endDate)
        viewType = ''
        if dayDiff > 7:
        	viewType = 'Month'
        elif dayDiff > 1 and dayDiff < 8:
        	viewType = 'Week'
        else:
        	viewType = 'Day'

        dayCursor = system.date.parse(startDate, "yyyy-MM-dd HH:mm:ss") \
            if isinstance(startDate, (str, unicode)) else startDate
        endCursor = system.date.parse(endDate, "yyyy-MM-dd HH:mm:ss") \
            if isinstance(endDate, (str, unicode)) else endDate

        dayList = []
        cursor  = dayCursor
        while system.date.isBefore(cursor, endCursor):
            dayList.append(cursor)
            cursor = system.date.addDays(cursor, 1)

        if not dayList:
            logger.warn("generatePeriodReport: empty range Line {} ({} to {})".format(line, startDate, endDate))
            return {}

        runtime_total    = 0.0
        production_total = 0.0
        sum_act_ct_total = 0.0
        target_runtime_total = 0.0
        st_ct_values     = []
        tar_qty = 0
        cycle_Count_total = 0
        st_ct_production = 0
        
        #print("day list {}".format(dayList))
        
        ds   = system.db.execQuery(
            "ABD2/Report/Get_ShiftParameters",
            {"Date": startDate, "Shift": shift, "Line": lineName, "Period":viewType}
        )
        data = ds # system.dataset.toPyDataSet(ds)
        r = data[0]

#        for dayDate in dayList:
#            for shiftCode in shiftsToQuery:
#                ds   = system.db.execQuery(
#                    "ABD2/Report/Get_ShiftParameters",
#                    {"Date": dayDate, "Shift": shiftCode, "Line": lineName, "Period":viewType}
#                )
#                data = system.dataset.toPyDataSet(ds)
#                if not data:
#                    continue
#                r = data[0]
#                runtime_total    += float(r["Runtime"]    or 0)
#                production_total += float(r["Production"] or 0)
#                sum_act_ct_total += float(r["Sum_Act_CT"] or 0)
#                st_ct_val         = float(r["St_CT"]      or 0)
#                cycle_Count_total += float(r["Cycle_Count"]      or 0)
#                st_ct_production += float(r["St_CT"]      or 0) * float(r["Production"] or 0)
#                target_runtime_total   += float(r["Target_Runtime"] or 0)
#                tar_qty += float(r["Target_Runtime"] or 0)/float(r["St_CT"]      or 0)
#                 
#                if st_ct_val > 0:
#                    st_ct_values.append(st_ct_val)

        print("st_ct_Production {} production_total {}".format(st_ct_production,production_total))
        st_ct      = float(r["St_CT"]      or 0) #safe_div(st_ct_production, production_total) #(sum(st_ct_values) / len(st_ct_values)) if st_ct_values else 0.0
        avg_act_ct = float(r["Avg_Act_CT"]      or 0) #safe_div(sum_act_ct_total, cycle_Count_total)
        runtime    = float(r["Runtime"]      or 0) #runtime_total
        target_runtime = float(r["Target_Runtime"]      or 0) #target_runtime_total
        production = float(r["Production"]      or 0) #production_total
        sum_act_ct = float(r["Sum_Act_CT"]      or 0) #sum_act_ct_total
#        tar_qty = safe_div(float(r["Target_Runtime"]      or 0),float(r["St_CT"]      or 0)) #float(r["St_CT"]      or 0) * float(r["Production"] or 0)
        
        tar_qty = float(r["Target"]      or 0)
        
        rejParams = {"lineKey": (line + 4), "shift": shift,
                     "startDate": startDate, "endDate": endDate}
        rejDS   = system.db.execQuery("ABD2/Report/Get_ReportRejectionCount_Report", rejParams)
        rejData = rejDS #system.dataset.toPyDataSet(rejDS)

        group_scrap = duf_scrap = sct1_scrap = sct2_scrap = pos_plate_scrap = neg_plate_scrap = 0
        if len(rejData) > 0:
            r               = rejData[0]
            group_scrap     = int(r["GroupRejectionCount"]            or 0)
            duf_scrap       = int(r["Duf_OtherStation_RejectionCount"] or 0)
            sct1_scrap      = int(r["Duf_SCT1_RejectionCount"]        or 0)
            sct2_scrap      = int(r["Duf_SCT2_RejectionCount"]        or 0)
            pos_plate_scrap = int(r["PositivePlateRejectionCount"]    or 0)
            neg_plate_scrap = int(r["NegativePlateRejectionCount"]    or 0)
#            qa_duf_scrap    =int(r["QADufRejectionCount"]   or 0)
#            qa_group_scrap =int(r["QAGroupRejectionCount"]  or 0)

        total_rejection = rejectionCount(startDate, endDate, shift, lineKey)
#        target_qty = safe_div(target_runtime, st_ct)
        target_qty = tar_qty #safe_div(target_runtime, st_ct)
        actual_qty = production
        sch_comp   = safe_div(actual_qty * 100, target_qty)
        ar         = safe_div(sum_act_ct * 100, runtime)
        pr         = safe_div(st_ct * 100, avg_act_ct)
        qr = safe_div((production - total_rejection) * 100, production) if production > 0 else 100.0
        oee        = (ar * pr * qr) / 10000.0

        print("tar {} Act {}".format(target_qty,actual_qty))
        return {
            "Period": periodLabel, "StartDate": startDate, "EndDate": endDate,
            "Shift": shift, "Line": lineName, "DaysInPeriod": len(dayList),
            "Runtime": round(runtime, 2), "Production": int(production),
            "TargetQty": round(target_qty), "ActualQty": int(actual_qty),
            "SchComp": round(sch_comp, 2),
            "AR": round(ar, 2), "PR": round(pr, 2), "QR": round(qr, 2), "OEE": round(oee, 2),
            "Sum_Act_CT": round(sum_act_ct, 2), "St_CT": round(st_ct, 2), "Avg_Act_CT": round(avg_act_ct, 2),
            "PosPlateScrap": pos_plate_scrap, "NegPlateScrap": neg_plate_scrap,
            "GroupScrap": group_scrap, "DufScrap": duf_scrap,
            "SCT1Scrap": sct1_scrap, "SCT2Scrap": sct2_scrap,
            "TotalRejection": round(total_rejection, 2)
        }

    except Exception as e:
        print str(e)
        logger.error("generatePeriodReport {} Line {} Shift {}: {}".format(periodLabel, line, shift, str(e)))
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

def ct_color(avg_act_ct, st_ct):
    if st_ct <= 0:
    	return None
    if avg_act_ct <= st_ct:
    	return "#00B050"      # Green
    elif avg_act_ct <= st_ct * 1.025:
    	return "#FFFF00"      # Yellow
    else:
    	return "#FF0000"      # Red


def mold_details(start,end):
    try:
        path = 'ABD2/Report/Get_MoldSectorDetails'
        params = {
            'startDate': start,
            'endDate': end
        }
        #return system.db.execQuery(path, params)
        dataset =  ABD2.Temp_MoldSector_Details.getMoldChangeoverReport(start, end)
        
        return system.dataset.toPyDataSet(dataset)
        
    except Exception as e:
        logger = system.util.getLogger("Report")
        logger.error("Error in mold_details: %s" % str(e))
        headers = [
            "Line",
            "Mold",
            "Sector",
            "Mold Count",
            "ChangeOver Count"
        ]
        return system.dataset.toDataSet(headers, [])
        
def report_data_v2(start, end, parent_path, period='Shift'):

    shift_data1   = Utility.Date.shift(start)
    shift         = str(shift_data1['ShiftName']) if period == 'Shift' else None
    time_diff     = system.date.minutesBetween(start, end)
    time_diff_sec = system.date.secondsBetween(start, end)
#    is_single_day = system.date.daysBetween(start, end) == 1

    header    = ['Description', 'Unit']
    line_data = system.tag.browse(parent_path, {'tagType': 'UdtInstance'}).getResults()
    sum_trg_prod = 0

    line_names  = []
    line_id_map = {}
    for idx, lines in enumerate(line_data):
        line_path = lines.get('fullPath')
        line_name = str(system.tag.read(str(line_path) + '/kpi_line_name').value)
        line_names.append(line_name)
        line_id_map[line_name] = idx + 1
    header.append('Total')

    # --------------------------------------------------
    # Single query for shift-level production data (all lines)
    # --------------------------------------------------
    raw_ds = system.db.execQuery(
        'ABD2/Report/Get_ShiftData',
        {'startDate': start, 'endDate': end, 'shift': None}
    )
    pds = raw_ds #system.dataset.toPyDataSet(raw_ds)

    line_row    = {}
    section_row = None
    for r in pds:
        key = str(r['Line']).strip()
        if key.lower() == 'section':
            section_row = r
        else:
            line_row[key] = r

    def extract(r, col, as_type=float):
        try:
            v = r[col]
            return as_type(v) if v else as_type(0)
        except Exception:
            return as_type(0)

    # --------------------------------------------------
    # One pass per line: collect dt_source, function1, function3
    # --------------------------------------------------
    line_cache = {}   # line_name -> { 'metrics': {...}, 'dt': {...}, 'plates': dataset, 'planned': {...} }
    sec_avail_time = 0
    sec_planned = 0
    sec_changeover = 0
    sec_unplanned = 0
    sec_PlannedPerc = 0
    sec_ChangeoverPerc = 0
    sec_UnPlannedPerc = 0
    for count, lines in enumerate(line_data, start=1):
        line_name  = line_names[count - 1]
        line_id    = line_id_map[line_name]
        lineKey    = count + 4 
        tablename  = "ABD2_L{}_COS".format(count)
        # --- production metrics ---
        r = line_row.get(line_name)
        if r:
            production = extract(r, 'Production', int)
            sum_act_ct = extract(r, 'Sum_Act_CT')
            availableTime = int(extract(r, 'Total_Availabletime', int))
            runtime    = extract(r, 'Runtime')
            st_ct      = extract(r, 'St_CT_Weighted')
            avg_act_ct = extract(r, 'Avg_Act_CT_Weighted')
            green_ct_perc = extract(r, 'Green_CT_Perc')
            yellow_ct_perc = extract(r,'Yellow_CT_Perc')
            red_ct_perc = extract (r,'Red_CT_Perc')
            daq_count = int(extract(r,'Cycle_Count'))
            target_runtime = int(extract(r,'Target_Runtime'))
            target = int(extract(r,'Target'))
        else:
            production, sum_act_ct, availableTime, runtime, st_ct, avg_act_ct , green_ct_perc, yellow_ct_perc, red_ct_perc,daq_count,target_runtime,target = 0, 0.0, 0.0, 0.0, 0.0, 0.0,0.0,0.0,0.0,0,0.0,0.0
        
        total_reject = rejectionCount(start, end,None,tablename)
        trg_prod = target
#        trg_prod = int(safe_div(target_runtime, st_ct)) if st_ct > 0 else 0
        gap      = trg_prod - production
        pct_comp = round(safe_div(production, trg_prod) * 100.0, 2) if trg_prod > 0 else 100.0
        ar       = round(safe_div(availableTime, runtime)  * 100.0, 2)
        #test
        print 100
        print "ar: %f" % ar
        print "availableTime: %f" % availableTime
        print "runtime: %f" % runtime
        pr       = round(safe_div(st_ct, avg_act_ct)    * 100.0, 2)
        qr       = round(safe_div(production - total_reject, production) * 100.0, 2) if production > 0 else 100.0
#        qr       = round((1 - safe_div(total_reject, total_reject + production)) * 100.0, 2) if (total_reject + production) > 0 else 100.0
        oee      = round(ar * pr * qr / 10000.0, 2)
        sum_trg_prod += trg_prod

        metrics = {
            'production': production, 'daq_count':daq_count,'trg_prod': trg_prod, 'gap': gap,
            'pct_comp': pct_comp, 'ar': ar, 'pr': pr, 'qr': qr, 'oee': oee,'ct_color':ct_color,
            'st_ct': round(st_ct, 2), 'avg_act_ct': round(avg_act_ct, 2),
            'total_reject': total_reject ,'green_ct_perc':round (green_ct_perc,2) ,
            'yellow_ct_perc': round(yellow_ct_perc,2), 'red_ct_perc': round(red_ct_perc,2)
        }
        if avg_act_ct <= st_ct:
        	metrics['ct_color'] = "#00b050"      # Green
        elif avg_act_ct <= st_ct * 1.025:
        	metrics['ct_color'] = "#e4ee66"      # Yellow
        else:
        	metrics['ct_color'] = "#ff0000"      # Red

        # --- dt_source: single query per line covering all downtime tags ---
        try:
            dt_ds   = system.db.execQuery(
                'ABD2/Report/DowntimePerLosstype',
                {'startTime': start, 'endTime': end, 'shift': None, 'lineKey': lineKey}
            )
            pm          = dt_ds.getValueAt(0, 'PM')          or 0
            noSchedule  = dt_ds.getValueAt(0, 'No schedule') or 0
            avail_time  = max(1, time_diff - (pm + noSchedule))
            sec_avail_time += avail_time

            planned     = sum(dt_ds.getValueAt(0, c) or 0 for c in [
                'JH', 'Shift Handover', 'Process Adjustment',
                'Weekly service', 'Communication Meet', 'trials'
            ])
            sec_planned += planned
            changeover  = sum(dt_ds.getValueAt(0, c) or 0 for c in [
                'Mould Change Time', 'Varient Change Time'
            ])
            sec_changeover+= changeover
            unplanned   = sum(dt_ds.getValueAt(0, c) or 0 for c in [
                'Equipment(M_A)', 'Tooling(M_A)',
                'Mechanical Breakdown (MMBD)', 'Electrical Breakdown (EMBD)',
                'Utilities', 'Power Cut', 'Lack of Input', 'Material handling',
                'Input Quality', 'Micro stoppages', 'Others', 'Unknown','DAQ'
            ])
            sec_unplanned += unplanned
            print line_name,planned,unplanned,changeover,avail_time,sec_avail_time,sec_planned,sec_changeover,sec_unplanned

            dt = {
                'JH'            : int(dt_ds.getValueAt(0, 'JH')                         or 0),
                'PM'            : int(pm),
                'Shift Handover': int(dt_ds.getValueAt(0, 'Shift Handover')              or 0),
                'Trials'        : int(dt_ds.getValueAt(0, 'trials')                      or 0),
                'PlannedPerc'   : round((planned    * 100.0) / avail_time, 2),
                'ChangeoverPerc': round((changeover * 100.0) / avail_time, 2),
                'Un-PlannedPerc'   : round((unplanned    * 100.0) / avail_time, 2),
                'Mould Change Time'            : int(dt_ds.getValueAt(0, 'Mould Change Time')            or 0),
                'Mould Change'            : int(dt_ds.getValueAt(0, 'Mould Change')            or 0),
                'Process Adjustment'            : int(dt_ds.getValueAt(0, 'Process Adjustment')            or 0),
                'Weekly service'            : int(dt_ds.getValueAt(0, 'Weekly service')            or 0),
                'Communication Meet'        : int(dt_ds.getValueAt(0, 'Communication Meet')            or 0),
                'No Schedule'        : int(dt_ds.getValueAt(0, 'No Schedule')            or 0),
                'Varient Change Time'          : int(dt_ds.getValueAt(0, 'Varient Change Time')          or 0),
                'Varient Change'          : int(dt_ds.getValueAt(0, 'Varient Change')          or 0),
                'Equipment(M_A)'               : int(dt_ds.getValueAt(0, 'Equipment(M_A)')               or 0),
                'Tooling(M_A)'                 : int(dt_ds.getValueAt(0, 'Tooling(M_A)')                 or 0),
                'Mechanical Breakdown (MMBD)'  : int(dt_ds.getValueAt(0, 'Mechanical Breakdown (MMBD)')  or 0),
                'Electrical Breakdown (EMBD)'  : int(dt_ds.getValueAt(0, 'Electrical Breakdown (EMBD)')  or 0),
                'Utilities'                    : int(dt_ds.getValueAt(0, 'Utilities')                    or 0),
                'Power Cut'                    : int(dt_ds.getValueAt(0, 'Power Cut')                    or 0),
                'Lack of Input'                : int(dt_ds.getValueAt(0, 'Lack of Input')                or 0),
                'Material handling'            : int(dt_ds.getValueAt(0, 'Material handling')            or 0),
                'Input Quality'                : int(dt_ds.getValueAt(0, 'Input Quality')            or 0),
                'Others'                       : int(dt_ds.getValueAt(0, 'Others')                       or 0),
                'Micro stoppage'               : int(dt_ds.getValueAt(0, 'Micro stoppages')                       or 0),
                'DAQ'               : int(dt_ds.getValueAt(0, 'DAQ')                       or 0),
                'Unknown'           :int(dt_ds.getValueAt(0, 'Unknown')                       or 0),
            }
            sec_PlannedPerc = round((sec_planned * 100.0) / sec_avail_time, 2) if sec_avail_time else 0
            sec_ChangeoverPerc = round((sec_changeover * 100.0) / sec_avail_time, 2) if sec_avail_time else 0
            sec_UnPlannedPerc = round((sec_unplanned * 100.0) / sec_avail_time, 2) if sec_avail_time else 0
            print sec_PlannedPerc, sec_changeover, sec_UnPlannedPerc

        except Exception:
            dt = {k: 0 for k in [
			    'JH', 'PM', 'Shift Handover', 'Trials',
			    'PlannedPerc', 'ChangeoverPerc', 'Un-PlannedPerc',
			    'Mould Change Time', 'Varient Change Time',
			    'Equipment(M_A)', 'Tooling(M_A)',
			    'Mechanical Breakdown (MMBD)',
			    'Electrical Breakdown (EMBD)',
			    'Utilities', 'Power Cut',
			    'Lack of Input', 'Material handling',
			    'Others'
			]}

        # --- function1: plates report ---
        plates_ds = platesreport(lineKey, start, end, shift, production)

        # --- function3: planned/unplanned downtime totals ---
        try:
            p_ds = system.db.execQuery(
                'ABD2/Report/GetPlannedAndUnplannedDowntime',
                {'StartTime': start, 'EndTime': end, 'lineKey': lineKey}
            )
            planned_val   = int(p_ds.getValueAt(0, 'Planned_Downtime')   or 0) if p_ds.rowCount > 0 else 0
            unplanned_val = int(p_ds.getValueAt(0, 'Unplanned_Downtime') or 0) if p_ds.rowCount > 0 else 0
            total_dt_val  = int(p_ds.getValueAt(0, 'Total_Downtime')or 0) if p_ds.rowCount > 0 else 0
        except Exception:
            planned_val = unplanned_val = total_dt_val = 0

        # --- mold/sector ---
        mold_result = mold_running(start, end, shift, count)

        line_cache[line_name] = {
            'metrics' : metrics,
            'dt'      : dt,
            'plates'  : plates_ds,
            'plan_dt' : {'Planned_Downtime': planned_val, 'Unplanned_Downtime': unplanned_val, 'Total_Downtime': total_dt_val},
            'mold'    : ", ".join(mold_result.get('Mold',   [])),
            'sector'  : ", ".join(mold_result.get('Sector', [])),
        }
    # --------------------------------------------------
    # Section (total) row
    # --------------------------------------------------
    if section_row:
        sec_production = extract(section_row, 'Production', int)
        sec_daq_count = extract(section_row, 'Cycle_Count', int)
        sec_sum_act_ct = extract(section_row, 'Sum_Act_CT')
        secAvailableTime = extract(section_row, 'Total_Availabletime', int)
        sec_runtime    = extract(section_row, 'Runtime')
        sec_st_ct      = extract(section_row, 'St_CT_Weighted')
        sec_avg_act_ct = extract(section_row, 'Avg_Act_CT_Weighted')
        sec_green_ct_perc  = extract(section_row, 'Green_CT_Perc')
        sec_yellow_ct_perc = extract(section_row, 'Yellow_CT_Perc')
        sec_red_ct_perc    = extract(section_row, 'Red_CT_Perc')
    else:
        sec_production,sec_daq_count, sec_sum_act_ct, secAvailableTime, sec_runtime, sec_st_ct, sec_avg_act_ct = 0,0, 0.0, 0.0, 0.0, 0.0, 0.0
        sec_green_ct_perc = sec_yellow_ct_perc = sec_red_ct_perc = 0.0
    sec_posplates_scrap_count = sum(line_cache[ln]['plates'].getValueAt(0, 'posplates_scrap_count')
    	for ln in line_names)
    sec_group_scrap = sum(
    	line_cache[ln]['plates'].getValueAt(0, 'gr_scrap')
    	for ln in line_names
    	)
    sec_group_scrap_perc = round(safe_div(sec_group_scrap * 100.0,(sec_production * 6) + sec_group_scrap),2) if sec_production > 0 else 0
    sec_posplates_count = sum(line_cache[ln]['plates'].getValueAt(0, 'posplates_count')for ln in line_names)
    sec_posplates_scrap_perc = round(safe_div(sec_posplates_scrap_count * 100.0, sec_posplates_count),2)
    sec_negplates_scrap_count = sum(line_cache[ln]['plates'].getValueAt(0, 'negplates_scrap_count')for ln in line_names)
    sec_negplates_count = sum(line_cache[ln]['plates'].getValueAt(0, 'negplates_count')for ln in line_names)
    sec_negplates_scrap_perc = round(safe_div(sec_negplates_scrap_count * 100.0, sec_negplates_count),2)
    sec_duf_scrap = sum(line_cache[ln]['plates'].getValueAt(0, 'duf_scrap')for ln in line_names)
    sec_sct1_scrap = sum(line_cache[ln]['plates'].getValueAt(0, 'sct1_scrap')for ln in line_names)
    sec_sct2_scrap = sum(line_cache[ln]['plates'].getValueAt(0, 'sct2_scrap')for ln in line_names)
    sec_qa_duf_scrap = sum(line_cache[ln]['plates'].getValueAt(0, 'qa_duf_scrap')for ln in line_names)
    sec_qa_group_scrap = sum(line_cache[ln]['plates'].getValueAt(0, 'qa_group_scrap')for ln in line_names)
    sec_qa_scrap_perc = round(safe_div((sec_qa_duf_scrap + (sec_qa_group_scrap/6.0)) * 100.0, sec_production),2) if sec_production > 0 else 0
    sec_duf_scrap_perc = round(safe_div(sec_duf_scrap * 100.0, sec_production),2) if sec_production > 0 else 0
    sec_sct1_scrap_perc = round(safe_div(sec_sct1_scrap * 100.0, sec_production),2) if sec_production > 0 else 0
    sec_sct2_scrap_perc = round(safe_div(sec_sct2_scrap * 100.0, sec_production),2) if sec_production > 0 else 0
#    sec_trg_prod = int(safe_div(sec_runtime, sec_st_ct)) if sec_avg_act_ct > 0 else 0
    sec_trg_prod = sum_trg_prod
    sec_gap      = sec_trg_prod - sec_production
    sec_pct_comp = round(safe_div(sec_production, sec_trg_prod) * 100.0, 2) if sec_trg_prod > 0 else 100.0
    sec_ar       = round(safe_div(secAvailableTime, sec_runtime)  * 100.0, 2)
    #test
    print "sec_ar: %f" % sec_ar
    print "secAvailableTime: %f" % secAvailableTime
    sec_pr       = round(safe_div(sec_st_ct, sec_avg_act_ct)    * 100.0, 2)
    active_qrs   = [line_cache[ln]['metrics']['qr'] for ln in line_names if line_cache[ln]['metrics']['production'] > 0]
#    sec_qr       = round(safe_div(sum(active_qrs), len(active_qrs)), 2) if active_qrs else 100.0 #current
    sec_total_production = sum(line_cache[ln]['metrics']['production'] for ln in line_names)
    sec_total_reject      = sum(line_cache[ln]['metrics']['total_reject'] for ln in line_names)
    sec_qr = round(safe_div(sec_total_production - sec_total_reject, sec_total_production) * 100.0, 2) if sec_total_production > 0 else 100.0
    sec_oee      = round(sec_ar * sec_pr * sec_qr / 10000.0, 2)

    # --------------------------------------------------
    # Row builder (reads from cache, no extra DB calls)
    # --------------------------------------------------
    def make_row_metrics(label, unit, key):
        row = [label, unit]
        total = 0.0
        for ln in line_names:
            row.append(str(line_cache[ln]['metrics'][key]))
        row.append(str(line_cache[line_names[-1]]['metrics'][key]))  # placeholder; replaced below
        return row

    def make_row_from_cache(label, unit, extractor, is_perc=False):
        """
        extractor(cache_entry) -> numeric value for one line
        Builds the full row and computes total (sum or avg for %).
        """
        row        = [label, unit]
        total_sum  = 0.0
        count      = 0
        vals       = []
        for ln in line_names:
            v = extractor(line_cache[ln])
            vals.append(v)
            total_sum += v
            count     += 1

        if is_perc:
            total = round(total_sum / count, 2) if count else 0.0
        else:
            total = round(total_sum, 2)

        for v in vals:
            row.append(str(round(v, 2) if isinstance(v, float) else v))
        row.append(str(total))
        return row

    header = ['Description', 'Unit'] + line_names + ['Total']

    # datasets
    data1  = []   # Mold / Sector
    data2  = []   # OEE block
    data3  = []   # Production block
    data4  = []   # Planned downtime detail
    data5  = []   # Changeover detail
    data6  = []   # Unplanned downtime detail
    data7  = []   # Cycle time
    data8  = []   # +ve plate scrap
    data9  = []   # -ve plate scrap
    data10 = []   # Group scrap
    data11 = []   # DUF scrap
    data12 = []   # SCT1 scrap
    data13 = []   # SCT2 scrap
    data14 = []   # Planned/Unplanned totals
    data15 = []   # QA (placeholder)

    # --- OEE block ---
    for label, unit, key, total_val in [
        ('OEE', '%', 'oee', sec_oee),
        ('AR',  '%', 'ar',  sec_ar),
        ('PR',  '%', 'pr',  sec_pr),
        ('QR',  '%', 'qr',  sec_qr),
    ]:
        row = [label, unit]
        for ln in line_names:
            row.append(str(line_cache[ln]['metrics'][key]))
        row.append(str(total_val))
        data2.append(row)

    # --- Production block ---
    for label, unit, key, total_val in [
        ('Prod-Gap',            "No's", 'gap',         sec_gap),
        ('DAQ Count',                "No's", 'daq_count',   sec_daq_count),
        ('Target', "No's", 'trg_prod',   sec_trg_prod),
        ('Actual',     "No's", 'production', sec_production),
        ('Sch. Comp',          '%',   'pct_comp',    sec_pct_comp),
    ]:
        row = [label, unit]
        for ln in line_names:
            row.append(str(line_cache[ln]['metrics'][key]))
        row.append(str(total_val))
        data3.append(row)
    header7 = ['Description', 'Unit']
    for ln in line_names:
    	header7.append(ln)
    	header7.append(ln + ' Color')
    header7.append('Total')
    header7.append('Total Color')
    # --- Cycle time (with color columns) ---
    for r in data2:
        if r[0] == 'PR':
            pr_row = [r[0], r[1]]
            for i, ln in enumerate(line_names):
                pr_row.append(r[2 + i])
                pr_row.append(None)
            pr_row.append(r[2 + len(line_names)])
            pr_row.append(None)
            data7.append(pr_row)
            break

    row = ['STD CT', 'Sec']
    for ln in line_names:
        row.append(str(line_cache[ln]['metrics']['st_ct']))
        row.append(None)
    row.append(str(round(sec_st_ct, 2)))
    row.append(None)
    data7.append(row)

    row = ['ACH CT', 'Sec']
    for ln in line_names:
        m = line_cache[ln]['metrics']
        row.append(str(m['avg_act_ct']))
        row.append(m['ct_color'])
    row.append(str(round(sec_avg_act_ct, 2)))
    row.append(ct_color(sec_avg_act_ct, sec_st_ct))
    data7.append(row)


    # --- Mold / Sector ---
    for label, field in [('Mold', 'mold'), ('Sector', 'sector')]:
        row = [label, 'Name']
        for ln in line_names:
            row.append(str(line_cache[ln][field]))
        row.append('')
        data1.append(row)

    def dt_row(label, unit, dt_key, is_perc=False, total_override=None):
	    row = make_row_from_cache(label, unit,
	        lambda c: c['dt'].get(dt_key, 0),
	        is_perc=is_perc)
	    if total_override is not None:
	        row[-1] = str(round(total_override, 2))
	    return row

    # helper for plates rows
    def plates_row(label, unit, col, is_perc=False, total_override=None):
    	def _get(c):
    		v = c['plates'].getValueAt(0, col)
    		return (v * 100.0 if is_perc else v) if v else 0
    	row = make_row_from_cache(label, unit, _get, is_perc=is_perc)
    	if total_override is not None:
    		row[-1] = str(round(total_override, 2))
    	return row
    # helper for plan_dt rows
    def plan_dt_row(label, unit, key):
        return make_row_from_cache(label, unit, lambda c: c['plan_dt'].get(key, 0))

    # --- Planned downtime detail ---
    for row in data2:
		if row[0] == 'AR':
			data4.append(row)
			break
    data4.append(dt_row(
	    'Planned Downtime',
	    '%',
	    'PlannedPerc',
	    is_perc=True,
	    total_override=sec_PlannedPerc
	))
    data4.append(dt_row('JH',             "Min's", 'JH'))
    data4.append(dt_row('Shift Handover', "Min's", 'Shift Handover'))
    data4.append(dt_row('Process Adjustment', "Min's", 'Process Adjustment'))
    data4.append(dt_row('Weekly service', "Min's", 'Weekly service'))
    data4.append(dt_row('Trials',         "Min's", 'Trials'))
    data4.append(dt_row('Communication Meet',         "Min's", 'Communication Meet'))
    data4.append(dt_row('No Schedule',         "Min's", 'No Schedule'))
    data4.append(dt_row('PM',             "Min's", 'PM'))
    # --- Changeover detail ---
    data5.append(dt_row(
	    'Change overs',
	    '%',
	    'ChangeoverPerc',
	    is_perc=True,
	    total_override=sec_ChangeoverPerc
	))
    data5.append(dt_row('M.C.C',         "No's", 'Mould Change'))
    data5.append(dt_row('M.C.T',         "Min's", 'Mould Change Time'))
    data5.append(dt_row('V.C.C',         "No's", 'Varient Change'))
    data5.append(dt_row('V.C.T',         "Min's", 'Varient Change Time'))
    # --- Unplanned downtime detail ---
    data6.append(dt_row(
	    'Un-Planned Downtime',
	    '%',
	    'Un-PlannedPerc',
	    is_perc=True,
	    total_override=sec_UnPlannedPerc
	))
    data6.append(dt_row('Equipment (M&A)', "Min's", 'Equipment(M_A)'))
    data6.append(dt_row('Tooling (M&A)',   "Min's", 'Tooling(M_A)'))
    data6.append(dt_row('MMBD',            "Min's", 'Mechanical Breakdown (MMBD)'))
    data6.append(dt_row('EMBD',            "Min's", 'Electrical Breakdown (EMBD)'))
    data6.append(dt_row('UTL',             "Min's", 'Utilities'))
    data6.append(dt_row('Power Cut',           "Min's", 'Power Cut'))
    data6.append(dt_row('Lack of Input',   "Min's", 'Lack of Input'))
    data6.append(dt_row('MH',             "Min's", 'Material handling'))
    data6.append(dt_row('Input Quality',             "Min's", 'Input Quality'))
    data6.append(dt_row('Others',         "Min's", 'Others'))
    data6.append(dt_row('Micro stoppage',            "Min's", 'Micro stoppage'))
    data6.append(dt_row('DAQ',            "Min's", 'DAQ'))
    data6.append(dt_row('No Reasons Updated',            "Min's", 'Unknown'))

    # --- Plates ---
    for row in data2:
    	if row[0] == 'QR':
    		data8.append(row)
    		break
    data8.append(plates_row('Pos Plate Scrap ','%','posplates_scrap',is_perc=True,total_override=sec_posplates_scrap_perc))
    data8.append(plates_row('Pos Plate Scrap',   "No's", 'posplates_scrap_count'))
    data8.append(plates_row('Pos Plate Count',   "No's", 'posplates_count'))
    
    data9.append(plates_row('Neg Plate Scrap ','%','negplates_scrap',is_perc=True,total_override=sec_negplates_scrap_perc))
    data9.append(plates_row('Neg Plate Scrap',   "No's", 'negplates_scrap_count'))
    data9.append(plates_row('Neg Plate Count',   "No's", 'negplates_count'))

    data10.append(plates_row('Group Scrap ','%','gr_scrap_perc',is_perc=True,total_override=sec_group_scrap_perc))
    data10.append(plates_row('Group Scrap',   "No's", 'gr_scrap'))
    
    data11.append(plates_row('Duf Scrap ','%','duf_scrap_perc',is_perc=True,total_override=sec_duf_scrap_perc))
    data11.append(plates_row('Duf Scrap', "No's", 'duf_scrap'))
    
    data12.append(plates_row('SCT1 Scrap ','%','sct1_scrap_perc',is_perc=True,total_override=sec_sct1_scrap_perc))
    data12.append(plates_row('SCT1 Scrap', "No's", 'sct1_scrap'))
    
    data13.append(plates_row('SCT2 Scrap ','%','sct2_scrap_perc',is_perc=True,total_override=sec_sct2_scrap_perc))
    data13.append(plates_row('SCT2 Scrap', "No's", 'sct2_scrap'))
    # --- Planned/Unplanned totals ---
    data14.append(plan_dt_row('Total_Downtime',     "Min's", 'Total_Downtime'))
    data14.append(plan_dt_row('Planned_Downtime',   "Min's", 'Planned_Downtime'))
    data14.append(plan_dt_row('Unplanned_Downtime', "Min's", 'Unplanned_Downtime'))
    data15.append(plates_row('QA Scrap ','%','qa_scrap_perc',is_perc=True,total_override=sec_qa_scrap_perc))
    data15.append(plates_row('QA Group Scarp', "No's", 'qa_group_scrap'))
    data15.append(plates_row('QA Duf Scrap', "No's", 'qa_duf_scrap'))
    is_single_day = system.date.daysBetween(start, end) == 1

    if is_single_day:
        shift_headers = [
            "Shift", "Line", "Mold", "Sector",
            "TargetQty", "ActualQty", "SchComp",
            "OEE", "AR", "PR", "QR",
            "PosPlateScrap", "NegPlateScrap",
            "GroupScrap", "DufScrap", "SCT1Scrap", "SCT2Scrap"
        ]
        shift_total_headers = [
	        "Shift", "Line", "Mold", "Sector",
	        "TargetQty", "ActualQty", "SchComp",
	        "OEE", "AR", "PR", "QR",
	        "PosPlateScrap", "NegPlateScrap",
	        "GroupScrap", "DufScrap", "SCT1Scrap", "SCT2Scrap"]
    
    else:
        shift_headers = [
            "Shift", "Line",
            "TargetQty", "ActualQty", "SchComp",
            "OEE", "AR", "PR", "QR",
            "PosPlateScrap", "NegPlateScrap",
            "GroupScrap", "DufScrap", "SCT1Scrap", "SCT2Scrap"
        ]
        shift_total_headers = [
	        "Shift", "Line", 
	        "TargetQty", "ActualQty", "SchComp",
	        "OEE", "AR", "PR", "QR",
	        "PosPlateScrap", "NegPlateScrap",
	        "GroupScrap", "DufScrap", "SCT1Scrap", "SCT2Scrap"
        ]
    
    line_numbers   = get_line_numbers(parent_path)
    shift_datasets = {}

    for shiftCode in ['A', 'B', 'C']:
        sum_target = sum_actual = 0.0
        sum_pos = sum_neg = sum_group = sum_duf = sum_sct1 = sum_sct2 = 0
        w_oee = w_ar = w_pr = w_qr = w_total = 0.0
        line_rows = []
        sum_total_rejection = 0

        for line in line_numbers:
            line = str(line)
            if is_single_day:
                report = generateShiftReport(start, end, shiftCode, line)
            else:
                report = generatePeriodReport(start, end, line, shift=shiftCode, periodLabel=shiftCode)

            if not report:
                if is_single_day:
                    line_rows.append([shiftCode, line, None, None, None, None, 0, None, None, None, None, 0, 0, 0, 0, 0, 0])
                else:
                    line_rows.append([shiftCode, line, None, None, 0, None, None, None, None, 0, 0, 0, 0, 0, 0])
                continue

            target_qty  = int(report.get("TargetQty", 0) or 0) #report.get("TargetQty",    0) or 0
            actual_qty  = report.get("ActualQty",    0) or 0
            sch_comp    = report.get("SchComp",       0) or 0
            oee         = report.get("OEE",           0) or 0
            ar          = report.get("AR")
            pr          = report.get("PR")
            qr          = report.get("QR")
            pos_scrap   = report.get("PosPlateScrap", 0) or 0
            neg_scrap   = report.get("NegPlateScrap", 0) or 0
            group_scrap = report.get("GroupScrap",    0) or 0
            duf_scrap   = report.get("DufScrap",      0) or 0
            sct1_scrap  = report.get("SCT1Scrap",     0) or 0
            sct2_scrap  = report.get("SCT2Scrap",     0) or 0
            qa_duf_scrap= report.get("QADufScrap",     0) or 0
            qa_group_scrap= report.get("QAGroupScrap", 0) or 0
            runtime     = report.get("Runtime",       0) or 0
            total_rejection = report.get("TotalRejection",  0) or 0

            sum_total_rejection += total_rejection
            
            if is_single_day:
                line_rows.append([
                    shiftCode, line,
                    report.get("Mold") or 'No Record', report.get("Sector") or 'No Record',
                    str(target_qty),str(actual_qty), str(sch_comp),
                    str(oee), str(ar), str(pr), str(qr),
                    pos_scrap, neg_scrap, group_scrap, duf_scrap, sct1_scrap, sct2_scrap
                ])
            else:
                line_rows.append([
                    shiftCode, line,
                    str(target_qty), str(actual_qty), str(sch_comp),
                    str(oee), str(ar), str(pr), str(qr),
                    pos_scrap, neg_scrap, group_scrap, duf_scrap, sct1_scrap, sct2_scrap
                ])

            sum_target += target_qty
            sum_actual += actual_qty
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
                w_qr    += qr  * actual_qty
                w_total += actual_qty

        
        dayDiff = system.date.daysBetween(start, end)
        viewType = ''
        if dayDiff > 7:
        	viewType = 'Month'
        elif dayDiff > 1 and dayDiff < 8:
        	viewType = 'Week'
        else:
        	viewType = 'Day'
		
        section = 'Section'
        ds   = system.db.execQuery(
            "ABD2/Report/Get_ShiftParameters",
            {"Date": start, "Shift": shiftCode, "Line": section, "Period":viewType}
        )
        data = ds #system.dataset.toPyDataSet(ds)
               
        sec_sum_act_ct =  data[0]["Sum_Act_CT"] if data and len(data) > 0 else 0
        sec_cycle_count = data[0]["Cycle_Count"] if data and len(data) > 0 else 0
        sec_std_ct = data[0]["St_CT"] if data and len(data) > 0 else 0
        sec_avg_ct = data[0]["Avg_Act_CT"] if data and len(data) > 0 else 0
        sec_runtime = data[0]["Runtime"] if data and len(data) > 0 else 0
        sec_production_count = data[0]["Production"] if data and len(data) > 0 else 0
       	
        tota_comp = round((sec_production_count * 100.0 / sum_target), 2) if sum_target > 0 else 0
        total_ar  = round((sec_sum_act_ct  / sec_runtime)*100, 2) if sec_runtime > 0 else 0
        total_pr  = round((sec_std_ct  / sec_avg_ct)*100, 2) if sec_avg_ct > 0 else 0
        total_qr  = round(((sec_production_count -  sum_total_rejection)/ sec_production_count)*100, 2) if sec_production_count > 0 else 100
        total_oee = round((total_ar * total_pr * total_qr ) / 10000, 2)
        
        if is_single_day:
        	total_row = [[
	            "Shift", "{}".format(shiftCode), "Total", "",
	            str(int(sum_target)), str(int(sum_actual)), str(tota_comp),
	            str(total_oee), str(total_ar), str(total_pr), str(total_qr),
	            sum_pos, sum_neg, sum_group, sum_duf, sum_sct1, sum_sct2
	        ]]
        else:
        	total_row = [[
	            "Shift - {} Total".format(shiftCode), "",
	            str(int(sum_target)), str(int(sum_actual)), str(tota_comp),
	            str(total_oee), str(total_ar), str(total_pr), str(total_qr),
	            sum_pos, sum_neg, sum_group, sum_duf, sum_sct1, sum_sct2
	        ]]


        shift_datasets[shiftCode] = (
            system.dataset.toDataSet(shift_headers, line_rows),
            system.dataset.toDataSet(shift_total_headers, total_row)
        )

#    result16 = shift_datasets['A'][0]
    result17 = shift_datasets['A'][1]
#    result18 = shift_datasets['B'][0]
    result19 = shift_datasets['B'][1]
#    result20 = shift_datasets['C'][0]
    result21 = shift_datasets['C'][1]
    result16 = system.dataset.appendDataset(shift_datasets['A'][0], shift_datasets['A'][1])
    result18 = system.dataset.appendDataset(shift_datasets['B'][0], shift_datasets['B'][1])
    result20 = system.dataset.appendDataset(shift_datasets['C'][0], shift_datasets['C'][1])
    result22 = mold_details(start,end)
    return (
        system.dataset.toDataSet(header, data1),
        system.dataset.toDataSet(header, data2),
        system.dataset.toDataSet(header, data3),
        system.dataset.toDataSet(header, data4),
        system.dataset.toDataSet(header, data5),
        system.dataset.toDataSet(header, data6),
        system.dataset.toDataSet(header7, data7),   # was: header
        system.dataset.toDataSet(header, data8),
        system.dataset.toDataSet(header, data9),
        system.dataset.toDataSet(header, data10),
        system.dataset.toDataSet(header, data11),
        system.dataset.toDataSet(header, data12),
        system.dataset.toDataSet(header, data13),
        system.dataset.toDataSet(header, data14),
        system.dataset.toDataSet(header, data15),
        result16, result17, result18, result19, result20, result21,result22
    )
#    for name, ds in [
#    ("data1", data1),
#    ("data2", data2),
#    ("data3", data3),
#    ("data4", data4),
#    ("data5", data5),
#    ("data6", data6),
#    ("data7", data7),
#    ("data8", data8),
#    ("data9", data9),
#    ("data10", data10),
#    ("data11", data11),
#    ("data12", data12),
#    ("data13", data13),
#    ("data14", data14),
#    ("data15", data15),
#    
#    ]:
#    	try:
#    		system.dataset.toDataSet(header, ds)
#    		print name, "OK"
#    	except Exception as e:
#    			print "FAILED:", name
#    			print ds
#    			raise