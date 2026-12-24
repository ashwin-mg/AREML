def report_data_test(start, end, tags, parent_path, period='Shift'):
    """
    period: 'Shift' | 'Daily' | 'Weekly' | 'Monthly'
    """

    shift_data1   = Utility.Date.shift(start)
    shift         = str(shift_data1['ShiftName'])
    shift_enddate = shift_data1['EndDateTime']

    TOTAL_SHIFT_SECONDS = 28800.0

    data1, data4, data5, data6                 = [], [], [], []
    data7, data8, data9, data10, data11, data12 = [], [], [], [], [], []
    data2, data3                               = [], []

    header    = ['Description', 'Unit']
    line_data = system.tag.browse(parent_path, {'tagType': 'UdtInstance'}).getResults()

    # ── Build header and line name list ───────────────────────────────────
    line_names = []
    for lines in line_data:
        line_path = lines.get('fullPath')
        line_name = str(system.tag.read(str(line_path) + '/kpi_line_name').value)
        line_names.append(line_name)
        header.append(line_name)
    header.append('Total')

    # ── SQL: aggregate per Line + Section row ─────────────────────────────
    if period == 'Shift':
        sql = """
            SELECT
                [Line],
                SUM([Sum_Act_CT])                                            AS Sum_Act_CT,
                SUM([Runtime])                                               AS Runtime,
                SUM([Production])                                            AS Production,
                COUNT(*)                                                     AS ShiftCount,
                CASE WHEN SUM([Production]) > 0
                     THEN SUM(CAST([St_CT]      AS FLOAT) * [Production]) / SUM([Production])
                     ELSE 0 END                                              AS St_CT_Weighted,
                CASE WHEN SUM([Production]) > 0
                     THEN SUM(CAST([Avg_Act_CT] AS FLOAT) * [Production]) / SUM([Production])
                     ELSE 0 END                                              AS Avg_Act_CT_Weighted
            FROM [areml].[dbo].[Production_Data_Shift]
            WHERE [Date]  >= ?
              AND [Date]  <  ?
              AND [Shift]  = ?
            GROUP BY [Line]
        """
        params = [start, end, shift]
    else:
        sql = """
            SELECT
                [Line],
                SUM([Sum_Act_CT])                                            AS Sum_Act_CT,
                SUM([Runtime])                                               AS Runtime,
                SUM([Production])                                            AS Production,
                COUNT(*)                                                     AS ShiftCount,
                CASE WHEN SUM([Production]) > 0
                     THEN SUM(CAST([St_CT]      AS FLOAT) * [Production]) / SUM([Production])
                     ELSE 0 END                                              AS St_CT_Weighted,
                CASE WHEN SUM([Production]) > 0
                     THEN SUM(CAST([Avg_Act_CT] AS FLOAT) * [Production]) / SUM([Production])
                     ELSE 0 END                                              AS Avg_Act_CT_Weighted
            FROM [areml].[dbo].[Production_Data_Shift]
            WHERE [Date]  >= ?
              AND [Date]  <  ?
            GROUP BY [Line]
        """
        params = [start, end]

    raw_ds = system.db.runPrepQuery(sql, params, 'localhost')
    pds    = raw_ds # system.dataset.toPyDataSet(raw_ds)

    line_row    = {}
    section_row = None
    for r in pds:
        key = str(r['Line']).strip()
        if key.lower() == 'section':
            section_row = r
        else:
            line_row[key] = r

    # ── Helpers ────────────────────────────────────────────────────────────
    def safe_div(num, den, default=0.0):
        try:
            if den and float(den) != 0.0:
                return float(num) / float(den)
        except:
            pass
        return default

    def extract(r, col, as_type=float):
        try:
            v = r[col]
            return as_type(v) if v else as_type(0)
        except:
            return as_type(0)

    def compute_metrics(production, sum_act_ct, runtime, st_ct, avg_act_ct):
        trg_prod = int(safe_div(runtime, avg_act_ct))   if avg_act_ct > 0 else 0
        gap      = trg_prod - production
        pct_comp = round(safe_div(production, trg_prod) * 100.0, 2) if trg_prod > 0 else 100.0
        ar       = round(safe_div(sum_act_ct, runtime)  * 100.0, 2)
        pr       = round(safe_div(st_ct, avg_act_ct)    * 100.0, 2)
        qr       = 100.0
        oee      = round(ar * pr * qr / 10000.0, 2)
        return {
            'production' : production,
            'trg_prod'   : trg_prod,
            'gap'        : gap,
            'pct_comp'   : pct_comp,
            'ar'         : ar,
            'pr'         : pr,
            'qr'         : qr,
            'oee'        : oee,
            'st_ct'      : round(st_ct, 2),
            'avg_act_ct' : round(avg_act_ct, 2),
        }

    # ── Per-line metrics ───────────────────────────────────────────────────
    metrics = {}
    for line_name in line_names:
        r = line_row.get(line_name)
        if r:
            production = extract(r, 'Production',       int)
            sum_act_ct = extract(r, 'Sum_Act_CT')
            runtime    = extract(r, 'Runtime')
            st_ct      = extract(r, 'St_CT_Weighted')
            avg_act_ct = extract(r, 'Avg_Act_CT_Weighted')
        else:
            production, sum_act_ct, runtime, st_ct, avg_act_ct = 0, 0.0, 0.0, 0.0, 0.0

        metrics[line_name] = compute_metrics(
            production, sum_act_ct, runtime, st_ct, avg_act_ct
        )

    # ── Section metrics — read directly from Section row ──────────────────
    if section_row:
        sec_production = extract(section_row, 'Production',       int)
        sec_sum_act_ct = extract(section_row, 'Sum_Act_CT')
        sec_runtime    = extract(section_row, 'Runtime')
        sec_st_ct      = extract(section_row, 'St_CT_Weighted')
        sec_avg_act_ct = extract(section_row, 'Avg_Act_CT_Weighted')
    else:
        sec_production, sec_sum_act_ct, sec_runtime, sec_st_ct, sec_avg_act_ct = 0, 0.0, 0.0, 0.0, 0.0

    sec_trg_prod = int(safe_div(sec_runtime, sec_avg_act_ct))    if sec_avg_act_ct > 0 else 0
    sec_gap      = sec_trg_prod - sec_production
    sec_pct_comp = round(safe_div(sec_production, sec_trg_prod)  * 100.0, 2) if sec_trg_prod > 0 else 100.0
    sec_ar       = round(safe_div(sec_sum_act_ct, sec_runtime)   * 100.0, 2)
    sec_pr       = round(safe_div(sec_st_ct, sec_avg_act_ct)     * 100.0, 2)

    # QR section = average of line QRs
    active_line_qrs = [metrics[ln]['qr'] for ln in line_names if metrics[ln]['production'] > 0]
    sec_qr  = round(safe_div(sum(active_line_qrs), len(active_line_qrs)), 2) if active_line_qrs else 100.0
    sec_oee = round(sec_ar * sec_pr * sec_qr / 10000.0, 2)

    # ── Row builder ────────────────────────────────────────────────────────
    def make_row(label, unit, key, total_val):
        row = [label, unit]
        for ln in line_names:
            row.append(str(metrics[ln][key]))
        row.append(str(total_val))
        return row

    # ── data2: OEE, AR, PR, QR ────────────────────────────────────────────
    data2.append(make_row('OEE', '%', 'oee', sec_oee))
    data2.append(make_row('AR',  '%', 'ar',  sec_ar))
    data2.append(make_row('PR',  '%', 'pr',  sec_pr))
    data2.append(make_row('QR',  '%', 'qr',  sec_qr))

    # ── data3: Trg Production, Production, Gap, %Comp ─────────────────────
    data3.append(make_row('Trg Production', 'NoS', 'trg_prod',   sec_trg_prod))
    data3.append(make_row('Production',     'NoS', 'production', sec_production))
    data3.append(make_row('Gap',            'NoS', 'gap',        sec_gap))
    data3.append(make_row('%Comp',          '%',   'pct_comp',   sec_pct_comp))

    # ── data7: STD CT, ACH CT ─────────────────────────────────────────────
    data7.append(make_row('STD CT', 'Sec', 'st_ct',      round(sec_st_ct, 2)))
    data7.append(make_row('ACH CT', 'Sec', 'avg_act_ct', round(sec_avg_act_ct, 2)))

    # ── Original tags loop: data1, data4–data6, data8–data12 ──────────────
    SKIP_TAGS = {
        'OEE', 'AR', 'PR', 'QR',
        'Gap', 'Trg Production', 'Production', '%Comp',
        'STD CT', 'ACH CT',
    }

    for tag, tag_value in tags:
        if tag in SKIP_TAGS:
            continue

        tag_path   = tag_value.get('tag_path')
        tag_source = tag_value.get('source')
        tag_unit   = tag_value.get('unit')

        row         = [tag, tag_unit]
        total_temp  = 0
        total_temp1 = 0.0
        count       = 0

        for lines in line_data:
            count += 1
            line_path = lines.get('fullPath')

            if tag_source == 'history':
                path = str(line_path) + '/' + str(tag_path)
                if tag_unit == 'Name' and tag_path == 'line_supervisor':
                    raw_value = system.tag.queryTagHistory(
                        [path], endDate=shift_enddate, rangeMinutes=-1,
                        returnSize=0, aggregationMode='LastValue').getValueAt(0, 1)
                elif tag_unit == 'Name':
                    raw_value = system.tag.queryTagHistory(
                        [path], endDate=end, rangeMinutes=-1,
                        returnSize=0, aggregationMode='LastValue').getValueAt(0, 1)
                else:
                    raw_value = system.tag.queryTagHistory(
                        [path], endDate=end, rangeMinutes=-1,
                        returnSize=-1, aggregationMode='LastValue').getValueAt(0, 1)

                raw_value = raw_value if raw_value else 0

                if tag_unit == 'NoS':
                    value_temp   = int(raw_value)
                    total_temp  += value_temp
                elif tag_unit == '%':
                    value_temp   = round(float(raw_value) * 100.0, 2)
                    total_temp1 += value_temp
                    total_temp   = round(total_temp1 / float(count), 2)
                elif tag_unit == 'Sec':
                    value_temp   = round(float(raw_value), 2)
                    total_temp1 += value_temp
                    total_temp   = round(total_temp1 / float(count), 2)
                elif tag_unit == 'Name':
                    value_temp = str(raw_value)
                    total_temp = ''
                else:
                    value_temp   = int(raw_value)
                    total_temp  += value_temp

                value = str(value_temp)
                total = str(total_temp)

            elif tag_source == 'dt_source':
                params = {
                    'startTime': start,
                    'endTime'  : end,
                    'shift'    : shift,
                    'lineKey'  : count + 4
                }
                path = 'ABD2/Assembly/DowntimePerLosstype'
                try:
                    raw_value = system.db.execQuery(path, params).getValueAt(0, tag_path)
                    raw_value = raw_value if raw_value else 0
                except:
                    raw_value = 0
                value_temp  = int(raw_value)
                total_temp += value_temp
                value = str(value_temp)
                total = str(total_temp)

            elif tag_source == 'function1':
                prod_path  = str(line_path) + '/kpi_line_production'
                production = int(system.tag.queryTagHistory(
                    [prod_path], endDate=end, rangeMinutes=-1,
                    returnSize=-1, aggregationMode='LastValue').getValueAt(0, 1))
                linekey   = 4 + count
                f_result  = platesreport(linekey, start, shift, production)
                raw_value = f_result.getValueAt(0, tag_path)
                if tag_unit == '%':
                    value_temp   = round(raw_value * 100.0, 2)
                    total_temp1 += value_temp
                    total_temp   = round(total_temp1 / float(count), 2)
                else:
                    value_temp   = int(raw_value)
                    total_temp  += value_temp
                total = str(total_temp)
                value = str(value_temp)

            elif tag_source == 'function2':
                m_result  = mold_running(start, count)
                raw_value = m_result[str(tag_path)]
                total     = ''
                value     = str(raw_value).strip("[]").replace("'", "")

            else:
                value = ''
                total = ''

            row.append(value)

        row.append('' if tag_source == 'function2' else str(total_temp))

        if tag in ['Mold', 'Sector']:
            data1.append(row)
        elif tag in ['JH', 'PM', 'Shift Handover', 'Trails']:
            data4.append(row)
        elif tag in ['M.C.C', 'M.C.T', 'V.C.C', 'V.C.T']:
            data5.append(row)
        elif tag in ['Process Adjustment', 'Equipment (M&A)', 'Tooling (M&A)',
                     'MMBD', 'EMBD', 'UTL', 'Lack of Input', 'MH', 'Power',
                     'No Schedule', 'Others', 'No Reasons Updated']:
            data6.append(row)
        elif tag in ['+ve Plate Scrap %', 'Plate +ve Count', '+ve plate scrap']:
            data8.append(row)
        elif tag in ['-ve Plate Scrap %', 'Plate -ve Count', '-ve plate scrap']:
            data9.append(row)
        elif tag in ['Group Scrap', 'Group Scrap %']:
            data10.append(row)
        elif tag in ['Duf Scrap', 'Duf Scrap %']:
            data11.append(row)
        elif tag in ['SCT2 Scrap', 'SCT2 Scrap %']:
            data12.append(row)

    # ── Build and return all 12 datasets ──────────────────────────────────
    result1  = system.dataset.toDataSet(header, data1)
    result2  = system.dataset.toDataSet(header, data2)
    result3  = system.dataset.toDataSet(header, data3)
    result4  = system.dataset.toDataSet(header, data4)
    result5  = system.dataset.toDataSet(header, data5)
    result6  = system.dataset.toDataSet(header, data6)
    result7  = system.dataset.toDataSet(header, data7)
    result8  = system.dataset.toDataSet(header, data8)
    result9  = system.dataset.toDataSet(header, data9)
    result10 = system.dataset.toDataSet(header, data10)
    result11 = system.dataset.toDataSet(header, data11)
    result12 = system.dataset.toDataSet(header, data12)

    return result1, result2, result3, result4, result5, result6, result7, result8, result9, result10, result11, result12