def safe_div(numerator, denominator):
	try:
		return float(numerator) / float(denominator) if denominator else 0.0
	except Exception:
		return 0.0
		
def assy_production(line,shift,start_date):
		"""
		Formula: To be implemented
		"""
		sec = 0 
		path = "KPI/Get/Assy_Production"
		params = {
		'database':ABD2.KPI.Get.g_traceability,
		    'startDate': start_date,
		    'shift': shift, 
		    'line': line
		}
		result = system.db.execQuery(path, params)
		if result:
			result = result.getValueAt(0,0)
			s_path = 'ABD2/Assembly/Get_Scanned_rejects'
			params= { 'date': start_date ,
					'shift': shift ,
					'linekey': line }
			scanned_rejects = system.db.execQuery(s_path, params).getValueAt(0,0)
			if scanned_rejects:
				result_out = result - scanned_rejects
			else:
				result_out = result
		else:
			result_out = 0
		return result_out

# Function that used for get reject params values for report
def scheduled_planned_downtime(startdate,shift,line):
	path = 'KPI/DowntimeSchedule/Get_PlannedDowntime_Shift'
	db = system.db.execQuery(path, {'shift':shift, 'shiftStr':shift, 'line':line, 'startDate':startdate})
	total_time = 0 
	row_count = db.getRowCount()
	for i in range(row_count):
		dt_type = db.getValueAt(i,'type')
		value = (db.getValueAt(i, 'dt') or 0) * 60
		
		total_time+=value 
		
	return total_time

def platesreport(linekey, start, shift, production):

    path = 'KPI/Rejection/Get_PN'
    params = {
    	'database':ABD2.KPI.Get.g_traceability,
        'startDate': start,
        'Linename': linekey
    }

    part_dataset = system.db.execQuery(path, params)

    values_list = [
        part_dataset.getValueAt(row, "part")
        for row in range(part_dataset.rowCount)
    ]

    parts = ",".join([str(v) for v in values_list])

    platesperbattery = system.db.execQuery(
        'KPI/Rejection/Get_PlatesperBattery',
        {'partNo': parts}
    )

    # Negative and Positive plates per battery
    if platesperbattery.getRowCount() > 0:
        neg_battery_per_battery = platesperbattery.getValueAt(0, "negplateperbattery")
        pos_battery_per_battery = platesperbattery.getValueAt(0, "posplateperbattery")
    else:
        neg_battery_per_battery = 0
        pos_battery_per_battery = 0

    data = system.db.execQuery(
        "KPI/Rejection/Get_ReportRejectionCount",
        {
            'shiftDate': start,
            'lineKey': linekey,
            'shift': shift
        }
    )

    GroupRejectionCount = data.getValueAt(0, 'GroupRejectionCount')
    Duf_SCT2_RejectionCount = data.getValueAt(0, 'Duf_SCT2_RejectionCount')
    Duf_OtherStation_RejectionCount = data.getValueAt(0, 'Duf_OtherStation_RejectionCount')
    PositivePlateRejectionCount = data.getValueAt(0, 'PositivePlateRejectionCount')
    NegativePlateRejectionCount = data.getValueAt(0, 'NegativePlateRejectionCount')
    if production >0:
	    posplates_count = (
	        (production * pos_battery_per_battery)
	        + (GroupRejectionCount * pos_battery_per_battery / 6.0)
	        + PositivePlateRejectionCount
	    )
	
	    negplates_count = (
	        (production * neg_battery_per_battery)
	        + (GroupRejectionCount * neg_battery_per_battery / 6.0)
	        + NegativePlateRejectionCount
	    )
    else:
    	posplates_count = 0
    	negplates_count = 0

#    posplates_scrap = safe_div(PositivePlateRejectionCount, posplates_count)
#    negplates_scrap = safe_div(NegativePlateRejectionCount, negplates_count)
#    
    posplates_scrap = (PositivePlateRejectionCount/ posplates_count) if posplates_count > 0 else 0
    negplates_scrap = (NegativePlateRejectionCount/negplates_count) if posplates_count > 0 else 0
    
    posplates_scrap_count = int(PositivePlateRejectionCount)
    negplates_scrap_count = int(NegativePlateRejectionCount)

    gr_scrap = GroupRejectionCount
   
    duf_scrap = Duf_SCT2_RejectionCount + Duf_OtherStation_RejectionCount
    duf_scrap_perc = safe_div(duf_scrap, production)

    sct2_scrap = Duf_SCT2_RejectionCount
    sct2_scrap_perc = safe_div(sct2_scrap, production)
    if production > 0:
	    gr_scrap_perc = safe_div(gr_scrap, (production * 6 + gr_scrap))
    else : 
    	gr_scrap_perc = 0

    headers = [
        "posplates_count", "negplates_count",
        "posplates_scrap", "negplates_scrap",
        "gr_scrap", "gr_scrap_perc",
        "duf_scrap", "duf_scrap_perc",
        "sct2_scrap", "sct2_scrap_perc",
        "posplates_scrap_count", "negplates_scrap_count"
    ]

    rows = [[
        posplates_count,
        negplates_count,
        posplates_scrap,
        negplates_scrap,
        gr_scrap,
        gr_scrap_perc,
        duf_scrap,
        duf_scrap_perc,
        sct2_scrap,
        sct2_scrap_perc,
        posplates_scrap_count,
        negplates_scrap_count
    ]]

    return system.dataset.toDataSet(headers, rows)

######## Author Sidharth V Created on 05/01/2026 ################
def mold_running(start, line):
	'Returns the running molds in a line'
	linekey = line+4
	shift_data = Utility.Date.shift(start)
	shift = shift_data['ShiftName']
	path = 'KPI/Report/Get_PN'
	params = {
		'database':ABD2.KPI.Get.g_traceability,
        'startDate': start,
        'Linename': linekey,
        'shift' :shift
    }
	part_dataset = system.db.execQuery(path, params)

	item_list = [
        part_dataset.getValueAt(row, "part")
        for row in range(part_dataset.rowCount)
    ]
	mold_data = []
	mold= ''
	sector_data = []
	sector = ''
	for item in item_list:
		path = 'ABD2/Assembly/get_mold_frm_itemcode'
		params= { 'item_code': item}
		mold_t = system.db.execQuery(path, params)
		
		if mold_t.getRowCount() > 0:
			
			if mold_t.getValueAt(0,0) not in mold_data:
				mold = mold_t.getValueAt(0,0)
				mold_data.append(str(mold))
			else:
				pass
			if sector != mold_t.getValueAt(0,1):
				sector = mold_t.getValueAt(0,1)
				sector_data.append(str(sector))
		else:
			mold = 'No Record'
			sector = 'No Record'
			mold_data.append(str(mold))
			sector_data.append(str(sector))
	return {'Mold':mold_data, 'Sector':sector_data}

##### Author: Akash Created on 16-07-2026  ################
def insert_shift_level_data(shiftLevelParams):
	for row in shiftLevelParams:
		params = {
			'Date':        row[0],
			'Shift':       row[1],
			'Line':        row[2],
			'Sum_Act_CT':  row[3],
			'Runtime':     row[4],
			'St_CT':       row[5],
			'Production':  row[6],
			'Avg_Act_CT':  row[7],
			'High_Count':  row[8],
			'Normal_Count':  row[9],
			'Cycle_Count':  row[10],
			'Planned_Downtime': row[11]
		}

		system.db.execUpdate('ABD2/Assembly/InsertProductionData', params)
		logger = system.util.getLogger("Test Duplicate")
		
		logger.info("Shift Data is stored")
	
#### Author: Akash Created on 16-07-2026   #########################################################
def report_data(start, end, tags, parent_path):

    # example tags = [('Supervisor', {'tag_path':'line_supervisor','unit':'Name','source':'history'})]
    # parent_path = '[default]Edge Nodes_Shift/AREML_Shift/ABD2/P02/SEC02'

    shift_data1 = Utility.Date.shift(start)
    shift = str(shift_data1['ShiftName'])
    shift_enddate = shift_data1['EndDateTime']

    time_diff = system.date.minutesBetween(start, end)

    data1 = []
    header = ['Description', 'UOM']

    line_data = system.tag.browse(
        parent_path,
        {'tagType': 'UdtInstance'}
    ).getResults()

    currentDate = system.date.format(
        start,
        "yyyy-MM-dd"
    )

    total_high_count = 0
    total_normal_count = 0
    sec_cycle_count = 0

    print start, shift_enddate, shift, end

    # --------------------------------------------------
    # Build per-line metric buckets
    # plus one extra bucket for Section row
    # --------------------------------------------------
    lineMetrics = {}

    for lines in line_data:

        line_path = lines.get('fullPath')

        line_name = str(
            system.tag.read(
                str(line_path) + '/kpi_line_name'
            ).value
        )

        lineMetrics[line_name] = {
            'Sum_Act_CT': None,
            'Runtime': None,
            'St_CT': None,
            'Production': None,
            'Avg_Act_CT': None,
            'Normal_Count': None,
            'High_Count': None,
            'Cycle_Count': None,
            'Planned_Downtime': None
        }

    lineMetrics['Section'] = {
        'Sum_Act_CT': None,
        'Runtime': None,
        'St_CT': None,
        'Production': None,
        'Avg_Act_CT': None,
        'Normal_Count': None,
        'High_Count': None,
        'Cycle_Count': None,
        'Planned_Downtime': None
    }

    # --------------------------------------------------
    # Process each tag
    # --------------------------------------------------
    for tag, tag_value in tags:

        tag_path = tag_value.get('tag_path')
        tag_source = tag_value.get('source')
        tag_unit = tag_value.get('unit')

        row = [tag, tag_unit]

        total_temp = 0
        count = 0
        total_temp1 = 0
        prod_temp = 0
        cycle_count_temp = 0
        sec_cycle_count = 0

        # --------------------------------------------------
        # Process each line
        # --------------------------------------------------
        for lines in line_data:

            value_temp = 0
            count += 1

            line_path = lines.get('fullPath')

            line_name = str(
                system.tag.read(
                    str(line_path) + '/kpi_line_name'
                ).value
            )

            path = str(line_path) + '/' + str(tag_path)

            entity = 'ABD2_L{}_COS'.format(count)

            if len(header) < len(line_data) + 2:
                header.append(line_name)

            # --------------------------------------------------
            # History Source
            # --------------------------------------------------
            if tag_source == 'history':

                path = str(line_path) + '/' + str(tag_path)

                if tag_unit == 'Name' and tag_path == 'line_supervisor':

                    raw_value = system.tag.queryTagHistory(
                        [path],
                        endDate=shift_enddate,
                        rangeMinutes=-1,
                        returnSize=0,
                        aggregationMode='LastValue'
                    ).getValueAt(0, 1)

                elif tag_unit == 'Name':

                    raw_value = system.tag.queryTagHistory(
                        [path],
                        endDate=end,
                        rangeMinutes=-1,
                        returnSize=0,
                        aggregationMode='LastValue'
                    ).getValueAt(0, 1)

                elif tag == 'Runtime' or tag == 'Total Actual Cycle Time':

                    raw_value = system.tag.queryTagHistory(
                        [path],
                        endDate=end,
                        rangeMinutes=-1,
                        returnSize=0,
                        aggregationMode='LastValue'
                    ).getValueAt(0, 1)

                else:

                    raw_value = system.tag.queryTagHistory(
                        [path],
                        endDate=end,
                        rangeMinutes=-1,
                        returnSize=-1,
                        aggregationMode='LastValue'
                    ).getValueAt(0, 1)

                raw_value = raw_value if raw_value else 0

                # --------------------------------------------------
                # Number of Pieces
                # --------------------------------------------------
                if tag_unit == 'NoS':

                    value_temp = int(raw_value)

                    if tag == 'Actual':
                        lineMetrics[line_name]['Production'] = value_temp

                    total_temp += value_temp

                # --------------------------------------------------
                # Performance
                # --------------------------------------------------
                elif tag_unit == '%' and tag_path == 'kpi_line_performance':

                    value_temp = round(
                        float(raw_value) * 100.0,
                        2
                    )

                    total_temp1 += value_temp

                    sec_path = parent_path + '/kpi_sec_performance'

                    sec_pr = system.tag.queryTagHistory(
                        [sec_path],
                        endDate=end,
                        rangeMinutes=-1,
                        returnSize=-1,
                        aggregationMode='LastValue'
                    ).getValueAt(0, 1)

                    total_temp = round(
                        (sec_pr * 100),
                        2
                    )

                # --------------------------------------------------
                # Availability
                # --------------------------------------------------
                elif tag_unit == '%' and tag_path == 'kpi_line_availability':

                    value_temp = round(
                        float(raw_value) * 100.0,
                        2
                    )

                    total_temp1 += value_temp

                    sec_path = parent_path + '/kpi_sec_availability'

                    sec_av = system.tag.queryTagHistory(
                        [sec_path],
                        endDate=end,
                        rangeMinutes=-1,
                        returnSize=-1,
                        aggregationMode='LastValue'
                    ).getValueAt(0, 1)

                    total_temp = round(
                        (sec_av * 100),
                        2
                    )

                # --------------------------------------------------
                # OEE
                # --------------------------------------------------
                elif tag_unit == '%' and tag_path == 'kpi_line_oee':

                    value_temp = round(
                        float(raw_value) * 100.0,
                        2
                    )

                    total_temp1 += value_temp

                    sec_path = parent_path + '/kpi_sec_oee'

                    sec_oee = system.tag.queryTagHistory(
                        [sec_path],
                        endDate=end,
                        rangeMinutes=-1,
                        returnSize=-1,
                        aggregationMode='LastValue'
                    ).getValueAt(0, 1)

                    total_temp = round(
                        (sec_oee * 100),
                        2
                    )

                # --------------------------------------------------
                # Other Percentage Values
                # --------------------------------------------------
                elif tag_unit == '%':

                    value_temp = round(
                        float(raw_value) * 100.0,
                        2
                    )

                    total_temp1 += value_temp

                    total_temp = round(
                        (total_temp1 / float(count)),
                        2
                    )

                # --------------------------------------------------
                # Cycle Time
                # --------------------------------------------------
                elif tag_unit == 'Sec':

                    value_temp = round(
                        float(raw_value),
                        2
                    )

                    # ----------------------------------------------
                    # Standard Cycle Time
                    # ----------------------------------------------
                    if tag == 'STD CT':

                        path = str(line_path) + '/kpi_line_production'

                        lineProd = system.tag.queryTagHistory(
                            [path],
                            endDate=end,
                            rangeMinutes=-1,
                            returnSize=0,
                            aggregationMode='LastValue'
                        ).getValueAt(1, 1)

                        prod_temp += lineProd

                        total_temp1 += (
                            value_temp * lineProd
                        )

                        total_temp = (
                            round(
                                (total_temp1 / prod_temp),
                                2
                            )
                            if prod_temp
                            else 0
                        )

                        lineMetrics[line_name]['St_CT'] = value_temp

                    # ----------------------------------------------
                    # Actual Cycle Time
                    # ----------------------------------------------
                    elif tag == 'ACH CT':

                        path = str(line_path) + '/kpi_line_cycle_count'

                        cycle_count = system.tag.queryTagHistory(
                            [path],
                            endDate=end,
                            rangeMinutes=-1,
                            returnSize=0,
                            aggregationMode='LastValue'
                        ).getValueAt(0, 1)

                        cycle_count_temp += cycle_count

                        total_temp1 += (
                            value_temp * cycle_count
                        )

                        total_temp = (
                            round(
                                (total_temp1 / cycle_count_temp),
                                2
                            )
                            if cycle_count_temp
                            else 0
                        )

                        lineMetrics[line_name]['Avg_Act_CT'] = round(
                            value_temp,
                            2
                        )

                    # ----------------------------------------------
                    # Total Actual Cycle Time
                    # ----------------------------------------------
                    elif tag == 'Total Actual Cycle Time':

                        lineMetrics[line_name]['Sum_Act_CT'] = value_temp

                        total_temp += value_temp

                    # ----------------------------------------------
                    # Runtime
                    # ----------------------------------------------
                    elif tag == 'Runtime':

                        lineMetrics[line_name]['Runtime'] = value_temp

                        total_temp += value_temp

                # --------------------------------------------------
                # Name
                # --------------------------------------------------
                elif tag_unit == 'Name':

                    value_temp = str(raw_value)
                    total_temp = ''

                # --------------------------------------------------
                # Other Numeric Values
                # --------------------------------------------------
                else:

                    value_temp = int(raw_value)
                    total_temp += value_temp

                value = str(value_temp)
                total = str(total_temp)

            # --------------------------------------------------
            # History 2 Source
            # --------------------------------------------------
            elif tag_source == 'history2':

                path = str(line_path) + '/' + str(tag_path)

                value_temp1 = int(
                    system.tag.queryTagHistory(
                        [str(line_path) + '/High_Count'],
                        endDate=shift_enddate,
                        rangeMinutes=-1,
                        returnSize=0,
                        aggregationMode='LastValue'
                    ).getValueAt(0, 1)
                )

                value_temp2 = int(
                    system.tag.queryTagHistory(
                        [str(line_path) + '/Normal_Count'],
                        endDate=shift_enddate,
                        rangeMinutes=-1,
                        returnSize=0,
                        aggregationMode='LastValue'
                    ).getValueAt(0, 1)
                )

                value_temp3 = int(
                    system.tag.queryTagHistory(
                        [str(line_path) + '/kpi_line_cycle_count'],
                        endDate=end,
                        rangeMinutes=-1,
                        returnSize=0,
                        aggregationMode='LastValue'
                    ).getValueAt(0, 1)
                )

                sec_cycle_count += value_temp3

                if tag == 'DAQ Count':

                    value_temp = value_temp3

                elif tag == '% Green CT':

                    value_temp = (
                        (
                            value_temp3 -
                            value_temp2 -
                            value_temp1
                        ) / value_temp3
                        if value_temp3
                        else 0
                    )

                    total_temp1 += (
                        value_temp3 -
                        value_temp2 -
                        value_temp1
                    )

                    lineMetrics[line_name]['High_Count'] = value_temp1
                    lineMetrics[line_name]['Normal_Count'] = value_temp2
                    lineMetrics[line_name]['Cycle_Count'] = value_temp3

                    total_high_count += value_temp1
                    total_normal_count += value_temp2

                elif tag == '% Yellow CT':

                    value_temp = (
                        value_temp2 / value_temp3
                        if value_temp3
                        else 0
                    )

                    total_temp1 += value_temp2

                elif tag == '% Red CT':

                    value_temp = (
                        value_temp1 / value_temp3
                        if value_temp3
                        else 0
                    )

                    total_temp1 += value_temp1

                if tag == 'DAQ Count':

                    total_temp = sec_cycle_count

                else:

                    total_temp = (
                        total_temp1 / sec_cycle_count
                        if sec_cycle_count
                        else 0
                    )

            # --------------------------------------------------
            # Calculated Production
            # --------------------------------------------------
            elif tag_source == 'calc_prod':

                prod_path = str(line_path) + '/kpi_line_production'

                trg_prod_path = (
                    str(line_path) +
                    '/kpi_line_trgproduction'
                )

                production = int(
                    system.tag.queryTagHistory(
                        [prod_path],
                        endDate=end,
                        rangeMinutes=-1,
                        returnSize=-1,
                        aggregationMode='LastValue'
                    ).getValueAt(0, 1)
                )

                trg_production = int(
                    system.tag.queryTagHistory(
                        [trg_prod_path],
                        endDate=end,
                        rangeMinutes=-1,
                        returnSize=-1,
                        aggregationMode='LastValue'
                    ).getValueAt(0, 1)
                )

                if tag == '%Comp':

                    if trg_production > 0:

                        comp = (
                            float(production) /
                            float(trg_production)
                        ) * 100.0

                    else:

                        comp = 100.0

                    total_temp1 += comp

                    value_temp = round(
                        comp,
                        2
                    )

                    total_temp = round(
                        (
                            total_temp1 /
                            float(count)
                        ),
                        2
                    )

                else:

                    gap = int(
                        trg_production -
                        production
                    )

                    value_temp = gap

                    total_temp += gap

                    total_temp = int(total_temp)

                total = str(total_temp)
                value = str(value_temp)

            # --------------------------------------------------
            # Downtime Source
            # --------------------------------------------------
            elif tag_source == 'dt_source':

                params = {
                    'startTime': start,
                    'endTime': end,
                    'shift': shift,
                    'lineKey': count + 4
                }

                path = 'ABD2/Assembly/DowntimePerLosstype'

                try:

                    raw_value = system.db.execQuery(
                        path,
                        params
                    ).getValueAt(
                        0,
                        tag_path
                    )

                    raw_value = (
                        raw_value
                        if raw_value
                        else 0
                    )

                except:

                    raw_value = 0

                value_temp = int(raw_value)

                total_temp += value_temp

                value = str(value_temp)
                total = str(total_temp)

            # --------------------------------------------------
            # Function 1
            # --------------------------------------------------
            elif tag_source == 'function1':

                prod_path = (
                    str(line_path) +
                    '/kpi_line_production'
                )

                production = int(
                    system.tag.queryTagHistory(
                        [prod_path],
                        endDate=end,
                        rangeMinutes=-1,
                        returnSize=-1,
                        aggregationMode='LastValue'
                    ).getValueAt(0, 1)
                )

                linekey = 4 + count

                f_result = platesreport(
                    linekey,
                    start,
                    shift,
                    production
                )

                raw_value = f_result.getValueAt(
                    0,
                    tag_path
                )

                if tag_unit == '%':

                    value_temp = round(
                        raw_value * 100.0,
                        2
                    )

                    total_temp1 += value_temp

                    total_temp = round(
                        (
                            total_temp1 /
                            float(count)
                        ),
                        2
                    )

                else:

                    value_temp = int(raw_value)

                    total_temp += value_temp

                total = str(total_temp)
                value = str(value_temp)

            # --------------------------------------------------
            # Function 2
            # --------------------------------------------------
            elif tag_source == 'function2':

                m_result = mold_running(
                    start,
                    count
                )

                raw_value = m_result[
                    str(tag_path)
                ]

                total = ''

                value = str(raw_value)

                value = value.strip(
                    "[]"
                ).replace(
                    "'",
                    ""
                )

            # --------------------------------------------------
            # Planned Downtime
            # --------------------------------------------------
            elif tag == 'Planned Downtime':

                value_temp = (
                    ABD2.report_test.scheduled_planned_downtime(
                        start,
                        shift,
                        count
                    )
                )

                value_temp = (
                    value_temp
                    if value_temp
                    else 0
                )

                # Store line value
                lineMetrics[line_name][
                    'Planned_Downtime'
                ] = value_temp

                total_temp += value_temp

                value = str(value_temp)
                total = str(total_temp)

            else:

                value = ''
                total = ''

            row.append(value)

        # --------------------------------------------------
        # Store Section-Level Values
        # --------------------------------------------------
        if tag == 'Actual':

            lineMetrics['Section'][
                'Production'
            ] = total_temp

        elif tag == 'STD CT':

            lineMetrics['Section'][
                'St_CT'
            ] = total_temp

        elif tag == 'ACH CT':

            lineMetrics['Section'][
                'Avg_Act_CT'
            ] = round(
                total_temp,
                2
            )

        elif tag == 'Total Actual Cycle Time':

            lineMetrics['Section'][
                'Sum_Act_CT'
            ] = total_temp

        elif tag == 'Runtime':

            lineMetrics['Section'][
                'Runtime'
            ] = total_temp

        elif tag == '% Green CT':

            lineMetrics['Section'][
                'High_Count'
            ] = total_high_count

            lineMetrics['Section'][
                'Normal_Count'
            ] = total_normal_count

            lineMetrics['Section'][
                'Cycle_Count'
            ] = sec_cycle_count

        elif tag == 'Planned Downtime':

            lineMetrics['Section'][
                'Planned_Downtime'
            ] = total_temp

        row.append(total)
        data1.append(row)

    # --------------------------------------------------
    # Add Total Column
    # --------------------------------------------------
    header.append('Total')

    # --------------------------------------------------
    # Build shift-level data
    # --------------------------------------------------
    shiftLevelParams = []

    for line_name, m in lineMetrics.items():

        shiftLevelParams.append([
            currentDate,
            shift,
            line_name,
            m['Sum_Act_CT'],
            m['Runtime'],
            m['St_CT'],
            m['Production'],
            m['Avg_Act_CT'],
            m['High_Count'],
            m['Normal_Count'],
            m['Cycle_Count'],
            m['Planned_Downtime']
        ])

    print 'Inserted', shiftLevelParams

    # --------------------------------------------------
    # Insert shift-level data
    # --------------------------------------------------
    insert_shift_level_data(
        shiftLevelParams
    )

    # --------------------------------------------------
    # Create final Dataset
    #
    # IMPORTANT:
    # No system.dataset.toPyDataSet()
    # --------------------------------------------------
    result = system.dataset.toDataSet(
        header,
        data1
    )

    return result
	

##################################################### test #########################################################

def report_data_test(start, end, tags, parent_path):
	"example tags = [('Supervisor', {'tag_path':'line_supervisor','unit':'Name','source':'history'})]"
	"parent_path = '[default]Edge Nodes_Shift/AREML_Shift/ABD2/P02/SEC02'"
	
 
	shift_data = Utility.Date.shift(start)
	shift = str(shift_data['ShiftName'])
	shift_enddate = shift_data['EndDateTime'] #Kept for getting the past data.

	line_data = system.tag.browse(parent_path, {'tagType': 'UdtInstance'}).getResults()
	currentDate = system.date.format(start, "yyyy-MM-dd")

	sec_cycle_count = 0 #remove if not used
 
	# Build per-line metric buckets, plus one extra bucket for the Section row
	lineMetrics = {}
	for lines in line_data:
		line_path = lines.get('fullPath')
		line_name = str(system.tag.read(str(line_path) + '/kpi_line_name').value)
		lineMetrics[line_name] = {
			'Sum_Act_CT': None,
			'Runtime':    None,
			'St_CT':      None,
			'Production': None,
			'Avg_Act_CT': None,
			'Cycle_Count':  None,
			'Planned_Downtime': None
		}
	lineMetrics['Section'] = {
		'Sum_Act_CT': None,
		'Runtime':    None,
		'St_CT':      None,
		'Production': None,
		'Avg_Act_CT': None,
		'Cycle_Count':  None,
		'Planned_Downtime': None
	}
 
	for tag, tag_value in tags:
		tag_path = tag_value.get('tag_path')
		tag_source = tag_value.get('source')
		tag_unit = tag_value.get('unit')
		total_temp = 0
		count = 0
		total_temp1 = 0
		prod_temp = 0
		cycle_count_temp = 0
		sec_cycle_count = 0
 
		for lines in line_data:
			value_temp = 0
			count += 1 
			line_path = lines.get('fullPath')
			line_name = str(system.tag.read(str(line_path) + '/kpi_line_name').value)
#			path = str(line_path) + '/' + str(tag_path)# remove if not required
			entity = 'ABD2_L{}_COS'.format(count) #for getting past data
 
			if tag_source == 'history':
				path = str(line_path) + '/' + str(tag_path)

				if tag == 'Runtime' or tag == 'Total Actual Cycle Time':
					raw_value = system.tag.queryTagHistory(
						[path], endDate=end, rangeMinutes=-1,
						returnSize=0, aggregationMode='LastValue').getValueAt(0, 1)
				else:
					raw_value = system.tag.queryTagHistory(
						[path], endDate=end, rangeMinutes=-1,
						returnSize=-1, aggregationMode='LastValue').getValueAt(0, 1)
				raw_value = raw_value if raw_value else 0 
 
				if tag_unit == 'NoS':
					value_temp = int(raw_value)
					if tag == 'Actual':
						lineMetrics[line_name]['Production'] = value_temp
					total_temp += value_temp 
 
				elif tag_unit == 'Sec':
					value_temp = round(float(raw_value), 2)  # Float conversion done by Avin
					if tag == 'STD CT':
						path = str(line_path) + '/kpi_line_production'
						lineProd = system.tag.queryTagHistory(
							[path], endDate=end, rangeMinutes=-1,
							returnSize=0, aggregationMode='LastValue').getValueAt(1, 1)
						# Past Data 
#						lineProd = assy_production(count,shift,start)
						
						prod_temp += lineProd
						total_temp1 += value_temp * lineProd
						total_temp = round((total_temp1 / prod_temp), 2) if prod_temp else 0
						lineMetrics[line_name]['St_CT'] = value_temp
					elif tag == 'ACH CT':
						path = str(line_path) + '/kpi_line_cycle_count'
						cycle_count = system.tag.queryTagHistory(
							[path], endDate=end, rangeMinutes=-1,
							returnSize=0, aggregationMode='LastValue').getValueAt(0, 1)
						
						# Past data
#						path = "KPI/Report/Performance_Lx_COS"
#						params = {'database':'localhost',
#								    'startDate': start,
#								    'endDate': shift_enddate,
#								    'tableName': str(entity)}
#						try:
#							result = system.db.execQuery(path, params)
#							avg_cycletime = result[0][0] or 0
#							if avg_cycletime ==0:
#								value_temp3 = 0
#							cycle_count = result[0][2] or 0
#						except: 
#							cycle_count = 0
						

						cycle_count_temp += cycle_count
						total_temp1 += value_temp * cycle_count
						total_temp = round((total_temp1 / cycle_count_temp), 2) if cycle_count_temp else 0
						lineMetrics[line_name]['Avg_Act_CT'] = round(value_temp, 2)
					elif tag == 'Total Actual Cycle Time':
						lineMetrics[line_name]['Sum_Act_CT'] = value_temp
						total_temp += value_temp
					elif tag == 'Runtime':
						lineMetrics[line_name]['Runtime'] = value_temp
						total_temp += value_temp

			elif tag_source == 'history2': #update the naming.
				
				value_temp = int(system.tag.queryTagHistory(
					[str(line_path) + '/kpi_line_cycle_count'], endDate=end, rangeMinutes=-1,
					returnSize=0, aggregationMode='LastValue').getValueAt(0, 1))
					
				lineMetrics[line_name]['Cycle_Count'] = value_temp
				
				total_temp += value_temp
				
				# For past datas - Avin - 03-07-2026
				
#				value_temp = 0	
#				entity = entity
#				line = count
#				ShiftName = shift
#				Date =  system.date.format(start, "yyyy-MM-dd HH:mm:ss")   
#				data = ABD2.KPI.Trends.getCosGraphHistorical(entity, line, ShiftName, Date)
#				value_temp1 = data[4]
#				value_temp2 = data[5]
#				start_date_time = start
#				end_date_time = shift_enddate
#				table_name = entity
#				path = "KPI/Report/Performance_Lx_COS"
#				params = {
#					'database':'localhost',
#				    'startDate': start_date_time,
#				    'endDate': end_date_time,
#				    'tableName': str(table_name)}
#				try:
#					result = system.db.execQuery(path, params)
#					avg_cycletime = result[0][0] or 0
#					if avg_cycletime ==0:
#						value_temp = 0
#					total_cycle_time = result[0][1] or 0
#					value_temp = result[0][2] or 0
#				except: 
#					value_temp = 0

#				sec_path = parent_path + '/kpi_sec_cycle_count'
#				sec_cycle_count = system.tag.queryTagHistory(
#					[sec_path], endDate=end, rangeMinutes=-1,
#					returnSize=0, aggregationMode='LastValue').getValueAt(0, 1)
				
			elif tag == 'Planned Downtime':
				value_temp = ABD2.report_test.scheduled_planned_downtime(start,shift,count) #update path once changed to the report file.
				value_temp = value_temp if value_temp else 0
				# Store line value
				lineMetrics[line_name]['Planned_Downtime'] = value_temp
				total_temp += value_temp

		# After exiting the line loop, total_temp holds the section-level value for this parameters (to store to DB)(shift level)
		if tag == 'Actual':
			lineMetrics['Section']['Production'] = total_temp
		elif tag == 'STD CT':
			lineMetrics['Section']['St_CT'] = total_temp
		elif tag == 'ACH CT':
			lineMetrics['Section']['Avg_Act_CT'] = round(total_temp, 2)
		elif tag == 'Total Actual Cycle Time':
			lineMetrics['Section']['Sum_Act_CT'] = total_temp
		elif tag == 'Runtime':
			lineMetrics['Section']['Runtime'] = total_temp
		elif tag == 'DAQ Count': # Update the naming.
			lineMetrics['Section']['Cycle_Count'] = total_temp
		
		elif tag == 'Planned Downtime':
			lineMetrics['Section']['Planned_Downtime'] = total_temp		
 
	# Build one row per line (plus the Section row) for the parameters to store in the DB (After Each shift).
	shiftLevelParams = []
	for line_name, m in lineMetrics.items():
		shiftLevelParams.append([
			currentDate, shift, line_name,
			m['Sum_Act_CT'], m['Runtime'], m['St_CT'], m['Production'], m['Avg_Act_CT'], m['High_Count'], m['Normal_Count'], m['Cycle_Count'],m['Planned_Downtime']
		])
	insert_shift_level_data(shiftLevelParams)
