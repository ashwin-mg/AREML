def safe_div(numerator, denominator):
	try:
		return float(numerator) / float(denominator) if denominator else 0.0
	except Exception:
		return 0.0

# Function to get production for the past data.
def assy_production(line,shift,start_date):
		"""
		Formula: Tracebility count - Scanned Reject
		return: Actual production count.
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
def scheduled_planned_downtime(startdate,shift,line, sectionKey, subSectionKey):
	path = 'KPI/DowntimeSchedule/Get_PlannedDowntime_Shift'
	db = system.db.execQuery(path, {'shift':shift, 'shiftStr':shift, 'line':line, 'startDate':startdate, 'SectionKey':sectionKey, 'SubSectionKey':subSectionKey})
	total_time = 0 
	row_count = db.getRowCount()
	for i in range(row_count):
		dt_type = db.getValueAt(i,'type')
		value = (db.getValueAt(i, 'dt') or 0) * 60
		
		total_time+=value 
		
	return total_time


# Function that used for get reject params values for report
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
    
    if production > 0:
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
    posplates_scrap = (PositivePlateRejectionCount/posplates_count) if posplates_count > 0 else 0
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
		print item , mold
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
			'Cycle_Count':  row[8],
			'Planned_Downtime': row[9],
			'Total_Availabletime': row[10]
		}

		system.db.execUpdate('ABD2/Assembly/InsertProductionData_test', params)

##### Author: Sidharth V Created on 07-01-2025 ################
def report_data (start,end,tags,parent_path):
	logger = system.util.getLogger("ABD2.Assembly.ReportData")
	logger.info("===== report_data() START =====")
	logger.info("parent_path=%s, start=%s, end=%s" % (parent_path, str(start), str(end)))

	shift_data1 = Utility.Date.shift(start)
	shift = str(shift_data1['ShiftName'])
	shift_enddate = shift_data1['EndDateTime']
	print shift_data1,shift,shift_enddate
	time_diff = system.date.minutesBetween(start, end)
	data1 = []
	header = ['Description','UOM']

	weighted_percentage_config = {
	    "duf_scrap_perc":  { "numerator_column": "duf_scrap","denominator_type": "production" },
	    "sct2_scrap_perc": { "numerator_column": "sct2_scrap","denominator_type": "production" },
	    "gr_scrap_perc":   { "numerator_column": "gr_scrap", "denominator_type": "group_scrap" },
	    "posplates_scrap": { "numerator_column": "posplates_scrap_count", "denominator_column": "posplates_count" },
	    "negplates_scrap": { "numerator_column": "negplates_scrap_count", "denominator_column": "negplates_count"}
    }

	line_data = system.tag.browse(parent_path, {'tagType':'UdtInstance'}).getResults()
	logger.info("system.tag.browse(%s) returned %d UDT instances" % (parent_path, len(line_data)))
	for i, ld in enumerate(line_data):
		logger.info("  browse result[%d]: fullPath=%s" % (i, str(ld.get('fullPath'))))

	first_tag_processed = False

	for tag,tag_value in tags:
		tag_path = tag_value.get('tag_path')
		tag_source = tag_value.get('source')
		tag_unit = tag_value.get('unit')
		row=[tag,tag_unit]
		total_temp = 0
		count = 0
		total_temp1 = 0
		total_prod = 0
		sec_prod = 0
		weighted_total_numerator = 0.0
		weighted_total_denominator = 0.0

		for lines in line_data:
			value_temp = 0
			count += 1
			line_path = lines.get('fullPath')

			name_tag_path = str(line_path)+'/kpi_line_name'
			name_qv = system.tag.read(name_tag_path)
			if not first_tag_processed:
				logger.info("  kpi_line_name read: path=%s, value=%s, quality=%s"
							% (name_tag_path, str(name_qv.value), str(name_qv.quality)))
			line_name = str(name_qv.value)

			if len(header) < len(line_data)+2:
				if line_name == 'None' or not name_qv.quality.isGood():
					logger.warn("  Line name resolved to 'None' or bad quality for path=%s (quality=%s) - falling back to Line%d"
								% (name_tag_path, str(name_qv.quality), count))
					line_name = 'Line ' + str(count)
				header.append(line_name)

			if tag_source =='history':
				path = str(line_path) +'/'+ str(tag_path)
				calculations = ['LastValue']
				if tag_unit == 'Name' and tag_path == 'line_supervisor':
#					print path
					raw_value= system.tag.queryTagHistory([path], endDate = shift_enddate, rangeMinutes = -1, returnSize= 0,aggregationMode='LastValue').getValueAt(0,1)
#					print end
					print raw_value

				elif tag_unit == 'Name':
#					print path
					raw_value= system.tag.queryTagHistory([path], endDate = end, rangeMinutes = -1, returnSize= 0,aggregationMode='LastValue').getValueAt(0,1)
#					print end
					print raw_value
				else:
					raw_value = system.tag.queryTagHistory([path], endDate = end, rangeMinutes = -1, returnSize= -1,aggregationMode='LastValue').getValueAt(0,1)
				raw_value= raw_value if raw_value else 0
				if tag_unit == 'NoS':
					value_temp = int(raw_value) 
					total_temp += value_temp

				elif tag_unit == '%' and tag_path == 'kpi_line_performance':
					value_temp = round(float(raw_value)*100.0,2) 
					total_temp1 += value_temp
					sec_path = parent_path + '/kpi_sec_performance'
					sec_pr = system.tag.queryTagHistory([sec_path], endDate = end, rangeMinutes = -1, returnSize= -1,aggregationMode='LastValue').getValueAt(0,1)
					total_temp = round((sec_pr *100),2)
				elif tag_unit == '%' and tag_path == 'kpi_line_availability':
					value_temp = round(float(raw_value)*100.0,2) 
					total_temp1 += value_temp
					sec_path = parent_path + '/kpi_sec_availability'
					sec_av = system.tag.queryTagHistory([sec_path], endDate = end, rangeMinutes = -1, returnSize= -1,aggregationMode='LastValue').getValueAt(0,1)
					total_temp = round((sec_av *100),2)
				elif tag_unit == '%' and tag_path == 'kpi_line_quality':
					value_temp = round(float(raw_value)*100.0,2) 
					total_temp1 += value_temp
					sec_path = parent_path + '/kpi_sec_quality'
					sec_qr = system.tag.queryTagHistory([sec_path], endDate = end, rangeMinutes = -1, returnSize= -1,aggregationMode='LastValue').getValueAt(0,1)
					total_temp = round((sec_qr *100),2)

				elif tag_unit == '%' and tag_path == 'kpi_line_oee':
					value_temp = round(float(raw_value)*100.0,2) 
					total_temp1 += value_temp
					sec_path = parent_path + '/kpi_sec_oee'
					sec_oee = system.tag.queryTagHistory([sec_path], endDate = end, rangeMinutes = -1, returnSize= -1,aggregationMode='LastValue').getValueAt(0,1)
					total_temp = round((sec_oee *100),2)

				elif tag_unit == '%':
					value_temp = round(float(raw_value)*100.0,2) 
					total_temp1 += value_temp
					total_temp = round((total_temp1/float(count)),2)
				elif tag_unit == 'Sec' and (tag_path == 'kpi_line_std_cycletime' or tag_path == 'kpi_line_cos_cycle_time'):
					value_temp = round(float(raw_value),2)
					line_prod_path = str(line_path) + '/kpi_line_production'
					line_prod = system.tag.queryTagHistory([line_prod_path], endDate = end, rangeMinutes = -1, returnSize= -1,aggregationMode='LastValue').getValueAt(0,1)
					total_temp1 += (value_temp * line_prod)
					total_prod += line_prod
					total_temp = round((total_temp1/total_prod),2) if total_prod > 0 else 0

#				#remove if not required - not affecting anyting.
#				elif tag_unit == 'Sec':
#					value_temp = round(float(raw_value),2)
#					total_temp1 += value_temp
#					total_temp = round((total_temp1/float(count)),2)
				elif tag_unit == 'Name':
					value_temp = str(raw_value)
					total_temp = ''
				else:
					value_temp = int(raw_value) 
					total_temp += value_temp
				value = str(value_temp)

				total = str(total_temp)
			elif tag_source == 'calc_prod':
				prod_path = str(line_path) +'/kpi_line_production'
				trg_prod_path = str(line_path) +'/kpi_line_trgproduction'
				production= int(system.tag.queryTagHistory([prod_path], endDate = end, rangeMinutes = -1, returnSize=-1,aggregationMode='LastValue').getValueAt(0,1))
				trg_production= int(system.tag.queryTagHistory([trg_prod_path], endDate = end, rangeMinutes = -1, returnSize=-1,aggregationMode='LastValue').getValueAt(0,1))
				if tag == '%Comp':
					if trg_production > 0:
						comp = (float(production)/float(trg_production))*100.0
					else:
						comp = 100.0

					prod_sec_path = parent_path + '/kpi_sec_production'
					trg_sec_path = parent_path + '/kpi_sec_trgproduction'
					total_production = system.tag.queryTagHistory([prod_sec_path], endDate = end, rangeMinutes = -1, returnSize= -1,aggregationMode='LastValue').getValueAt(0,1)
					total_trg_production = system.tag.queryTagHistory([trg_sec_path], endDate = end, rangeMinutes = -1, returnSize= -1,aggregationMode='LastValue').getValueAt(0,1)
					total_temp = (round(float(total_production)/float(total_trg_production),4)) * 100
					value_temp = round(comp,2)
				else:
					gap = int(trg_production - production)
					value_temp = gap
					total_temp += gap
					total_temp = int(total_temp)
				total = str(total_temp)
				value = str(value_temp)
			elif tag_source == 'dt_source':
				params= {'startTime' : start,
							'endTime' :end,
							'shift': shift,
							'lineKey': count+4}
				path = 'ABD2/Assembly/DowntimePerLosstype'
				try:
					raw_value = system.db.execQuery(path,params).getValueAt(0,tag_path)
					raw_value = raw_value if raw_value else 0
				except:
					raw_value = 0
				value_temp = int(raw_value) 
				total_temp += value_temp

				value = str(value_temp)
				total = str(total_temp)
			elif tag_source == 'function1':
				prod_path = str(line_path) +'/kpi_line_production'
				production = int(system.tag.queryTagHistory([prod_path], endDate = end, rangeMinutes = -1, returnSize=-1,aggregationMode='LastValue').getValueAt(0,1))
				linekey = 4 + count
				sec_prod += production
				f_result = platesreport(linekey,start,shift,production)
				raw_value = f_result.getValueAt(0,tag_path)
				if tag_unit == "%":
					value_temp = round(raw_value * 100.0, 2)
					if tag_path in weighted_percentage_config:
						config = weighted_percentage_config[tag_path]
						weighted_total_numerator += float(f_result.getValueAt(0, config["numerator_column"]))
						if config.get("denominator_type") == "production":
							weighted_total_denominator = sec_prod

						elif config.get("denominator_type") == "group_scrap":
							gr_scrap = f_result.getValueAt(0, "gr_scrap")
#							weighted_total_numerator += gr_scrap
							weighted_total_denominator += (production * 6 + gr_scrap)
							print weighted_total_numerator,weighted_total_denominator

						else:
							weighted_total_denominator += float(f_result.getValueAt(0, config["denominator_column"]))

						total_temp = round((weighted_total_numerator / weighted_total_denominator)*100,2) if weighted_total_denominator else 0
					else:
						total_temp1 += value_temp
						total_temp = round(total_temp1 / float(count), 2)
				else:
					value_temp = int(raw_value)
					total_temp += value_temp
				total = str(total_temp)
				value = str(value_temp)

			elif tag_source == 'function2':
				m_result = mold_running(start, count)
				raw_value = m_result[str(tag_path)]

				total = ''

				value = str(raw_value)
				value = value.strip("[]").replace("'","")

			else:
				value = ''
				total = ''
			row.append(value)
		row.append(total)
		data1.append(row)
		first_tag_processed = True

	header.append('Total')
	logger.info("Final header: %s" % str(header))
	result = system.dataset.toDataSet(header, data1)
	logger.info("===== report_data() END: %d rows, %d cols =====" % (len(data1), len(header)))
	result1 = result
	return result

##### Author: Akash Created on 01-09-2026  ################
# function to log the shift parameter

def store_shift_kpi_data(start, end, tags, parent_path, sectionKey, subSectionKey):
	"example tags = [('Supervisor', {'tag_path':'line_supervisor','unit':'Name','source':'history'})]"
	"parent_path = '[default]Edge Nodes_Shift/AREML_Shift/ABD2/P02/SEC02'"
	
 
	#test
	print parent_path
	shift_data = Utility.Date.shift(start)
	shift = str(shift_data['ShiftName'])
	shift_enddate = shift_data['EndDateTime'] #Kept for getting the past data.

	line_data = system.tag.browse(parent_path, {'tagType': 'UdtInstance'}).getResults()
	#test
	print line_data
	currentDate = system.date.format(start, "yyyy-MM-dd")

	sec_cycle_count = 0 #remove if not used
 
	# Build per-line metric buckets, plus one extra bucket for the Section row
	lineMetrics = {}
	for lines in line_data:
		#test
		print lines
		line_path = lines.get('fullPath')
		line_name = str(system.tag.read(str(line_path) + '/kpi_line_name').value)
		lineMetrics[line_name] = {
			'Sum_Act_CT': None,
			'Runtime':    None,
			'St_CT':      None,
			'Production': None,
			'Avg_Act_CT': None,
			'Cycle_Count':  None,
			'Planned_Downtime': None,
			'Available_Time': None
		}
	lineMetrics['Section'] = {
		'Sum_Act_CT': None,
		'Runtime':    None,
		'St_CT':      None,
		'Production': None,
		'Avg_Act_CT': None,
		'Cycle_Count':  None,
		'Planned_Downtime': None,
		'Available_Time': None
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
			#test
			print lines
			
			value_temp = 0
			count += 1 
			line_path = lines.get('fullPath')
			line_name = str(system.tag.read(str(line_path) + '/kpi_line_name').value)
#			path = str(line_path) + '/' + str(tag_path)# remove if not required
			entity = 'ABD2_L{}_COS'.format(count) #for getting past data
 
			#test
			print tag
			print lines
			if tag_source == 'history':
				path = str(line_path) + '/' + str(tag_path)

				if tag == 'Runtime' or tag == 'Total Actual Cycle Time' or tag == 'Available Time':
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
					
					#test
					print tag_unit

					
					value_temp = round(float(raw_value), 2)  # Float conversion done by Avin
					#test
					print value_temp
					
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
						path = str(line_path) + '/kpi_line_production'
						lineProd = system.tag.queryTagHistory(
							[path], endDate=end, rangeMinutes=-1,
							returnSize=0, aggregationMode='LastValue').getValueAt(1, 1)
						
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
						

						prod_temp += lineProd
						total_temp1 += value_temp * lineProd
						total_temp = round((total_temp1 / prod_temp), 2) if prod_temp else 0
						lineMetrics[line_name]['Avg_Act_CT'] = round(value_temp, 2)
					elif tag == 'Total Actual Cycle Time':
						lineMetrics[line_name]['Sum_Act_CT'] = value_temp
						total_temp += value_temp
					elif tag == 'Runtime':
						lineMetrics[line_name]['Runtime'] = value_temp
						total_temp += value_temp
					elif tag == 'Available Time':
						lineMetrics[line_name]['Available_Time'] = value_temp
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
				value_temp = scheduled_planned_downtime(start,shift,count, sectionKey, subSectionKey) #update path once changed to the report file.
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
		elif tag == 'Available Time':
			lineMetrics['Section']['Available_Time'] = total_temp
		elif tag == 'DAQ Count': # Update the naming.
			lineMetrics['Section']['Cycle_Count'] = total_temp
		
		elif tag == 'Planned Downtime':
			lineMetrics['Section']['Planned_Downtime'] = total_temp		
 
	# Build one row per line (plus the Section row) for the parameters to store in the DB (After Each shift).
	shiftLevelParams = []
	for line_name, m in lineMetrics.items():
		shiftLevelParams.append([
			currentDate, shift, line_name,
			m['Sum_Act_CT'], m['Runtime'], m['St_CT'], m['Production'], m['Avg_Act_CT'], m['Cycle_Count'],m['Planned_Downtime'], m['Available_Time']
		])
	insert_shift_level_data(shiftLevelParams)