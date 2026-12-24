###############Created - Mohan########
#######created on - 21-07-2026,for parsing date##################
def parse_time(ts):
    if isinstance(ts, datetime):
        return system.date.convert(datetime=ts)
    elif isinstance(ts, JavaDate):
        return ts
    elif isinstance(ts, (int, float)):
        return system.date.fromMillis(int(ts))
    elif isinstance(ts, (str, unicode)):
        try:
            return system.date.parse(ts, "yyyy-MM-dd HH:mm:ss")
        except:
            return None
    return None
# Script to generate the COS graph 
def getCosGraph(entity, line, shiftStart, shift):
	d1 = system.db.execQuery('KPI/Trends/cos_cycle_time_DAQ', parameters = {'shiftStart':shiftStart, 'entity':entity})
	d2 = system.db.execQuery('KPI/Trends/Standard_Cycle_time', parameters = {'shiftStart':shiftStart,'entity':line, 'shift':shift})
	d3 = system.db.execQuery('KPI/Trends/Itemcode_To_CycleTime', parameters = {'entity': line})
	print d2
	from java.util import Date as JavaDate
	from datetime import datetime
	
	def parse_time(ts):
		if isinstance(ts, datetime):
			return system.date.convert(datetime=ts)
		elif isinstance(ts, JavaDate):
			return ts
		elif isinstance(ts, (int, float)):
			return system.date.fromMillis(int(ts))
		return None
	
	# Convert incoming datasets to PyDataSets
	standard_cycle_time = 0.0
	bottle_neck_cycle_time = 0.0
	dataB = d2 #system.dataset.toPyDataSet(d2)  # Battery_Part_No + timestamps
	dataA = d1 #system.dataset.toPyDataSet(d1)  # cycle_time + timestamps
	dataC = d3 #system.dataset.toPyDataSet(d3)  # Standard_Cycle_Time lookup by Battery_Part_No
	
	# Convert to list of dicts
	dataA_list = [{col: row[col] for col in dataA.getColumnNames()} for row in dataA]
	dataB_list = [{col: row[col] for col in dataB.getColumnNames()} for row in dataB]
	dataC_list = [{col: row[col] for col in dataC.getColumnNames()} for row in dataC]
	
	# Prepare sorted battery data
	battery_data = sorted(
		[
			{
				'timestamp': parse_time(row.get('time_stamp')),
				'Battery_Part_No': row.get('Battery_Part_No')
			}
			for row in dataB_list if parse_time(row.get('time_stamp')) is not None
		],
		key=lambda x: x['timestamp']
	)
	
	# Prepare sorted cycle data
	cycle_data = sorted(
		[
			{
				'timestamp': parse_time(row.get('time_stamp')),
				'cycle_time': row.get('cycle_time')
			}
			for row in dataA_list if parse_time(row.get('time_stamp')) is not None
		],
		key=lambda x: x['timestamp']
	)
	
	# Build lookup for Standard_Cycle_Time based on normalized Battery_Part_No
	standard_cycle_lookup = {
		str(row.get('Itemcode')).strip().upper(): {
        'cycle_time': row.get('cycle_time'),
        'bottle_neck_cycle_time': row.get('bottle_neck_cycle_time')
    	}
		for row in dataC_list if row.get('Itemcode') is not None
	}
	
	# Merge cycle_time with nearest previous Battery_Part_No and standard cycle time
	merged_data = []
	j = 0
	
	for cycle in cycle_data:
		cycle_time = cycle['timestamp']
	
		while j + 1 < len(battery_data) and battery_data[j + 1]['timestamp'] <= cycle_time:
			j += 1
		
		battery = battery_data[j] if battery_data and battery_data[j]['timestamp'] <= cycle_time else None
		battery_part_no = battery['Battery_Part_No'] if battery else None
	
		# Normalize part number for lookup
		battery_part_no_key = str(battery_part_no).strip().upper() if battery_part_no else None
		#standard_cycle_time = standard_cycle_lookup.get(battery_part_no_key)
		if standard_cycle_lookup.get(battery_part_no_key) ==None:
			standard_cycle_time = standard_cycle_time
		else: 
			standard_cycle_time_data = standard_cycle_lookup.get(battery_part_no_key)
			standard_cycle_time =standard_cycle_time_data["cycle_time"]
			bottle_neck_cycle_time = standard_cycle_time_data["bottle_neck_cycle_time"]
		Normal_Limit = standard_cycle_time + (standard_cycle_time * 0.05)
		High_Limit = standard_cycle_time + (standard_cycle_time * 0.1)
		Max_Values = [row['cycle_time'] for row in merged_data if row.get('cycle_time') is not None]
		HH_Limit = float(max(Max_Values)) if Max_Values else 50.0
		if HH_Limit >= 50.0:
			HH_Limit =HH_Limit
		else: HH_Limit = 50.0
		
		if (float(cycle['cycle_time']) > High_Limit):
			color_code = '#FF0000'
		elif (float(cycle['cycle_time']) > Normal_Limit):
			color_code = '#FFF000'
		else:
			color_code = '#00FF00'
	
			
		
	
		merged_data.append({
			'time_stamp': cycle_time,
			'cycle_time': cycle['cycle_time'],
			'Battery_Part_No': battery_part_no,
			'Standard_Cycle_Time': standard_cycle_time,
			'Bottle_Neck_Cycle_Time':bottle_neck_cycle_time,
			'Normal_Limit': Normal_Limit,
			'High_Limit' : High_Limit,
			'HH_Limit' :HH_Limit,
			'color_code':color_code
			
		})

	# Build and return dataset
	columns = ['time_stamp', 'cycle_time', 'Battery_Part_No', 'Standard_Cycle_Time','Bottle Neck Cycle Time', 'Normal_Limit', 'High_Limit', 'HH_Limit','color_code']
	data_rows = [
		[
			row['time_stamp'],
			row['cycle_time'],
			row['Battery_Part_No'],
			row['Standard_Cycle_Time'],
			row['Bottle_Neck_Cycle_Time'],
			row['Normal_Limit'],
			row['High_Limit'],
			row['HH_Limit'],
			row['color_code']
		]
		for row in merged_data
	]
	
	return system.dataset.toDataSet(columns, data_rows)


def getCosGraphTs(entity, line):
	shift_detail = Utility.Date.shift(system.date.now())
	shift  = shift_detail.get('ShiftName')
	shiftStart = shift_detail.get('StartDateTime')
	shiftStart = Utility.Date.datetimeStringFormat(shiftStart)
	d1 = system.db.execQuery('KPI/Trends/cos_cycle_time_DAQ', parameters = {'shiftStart':shiftStart, 'entity':entity})
	d2 = system.db.execQuery('KPI/Trends/Standard_Cycle_time', parameters = {'shiftStart':shiftStart,'entity':line, 'shift':shift})
	d3 = system.db.execQuery('KPI/Trends/Itemcode_To_CycleTime', parameters = {'entity': line})
	from java.util import Date as JavaDate
	from datetime import datetime
	

	
	def parse_time(ts):
		if isinstance(ts, datetime):
			return system.date.convert(datetime=ts)
		elif isinstance(ts, JavaDate):
			return ts
		elif isinstance(ts, (int, float)):
			return system.date.fromMillis(int(ts))
		return None
	
	# Convert incoming datasets to PyDataSets
	standard_cycle_time = 0.0
	bottle_neck_cycle_time = 0.0
	dataB = d2 #system.dataset.toPyDataSet(d2)  # Battery_Part_No + timestamps
	dataA = d1 #system.dataset.toPyDataSet(d1)  # cycle_time + timestamps
	dataC = d3 #system.dataset.toPyDataSet(d3)  # Standard_Cycle_Time lookup by Battery_Part_No
	
	# Convert to list of dicts
	dataA_list = [{col: row[col] for col in dataA.getColumnNames()} for row in dataA]
	dataB_list = [{col: row[col] for col in dataB.getColumnNames()} for row in dataB]
	dataC_list = [{col: row[col] for col in dataC.getColumnNames()} for row in dataC]
	
	# Prepare sorted battery data
	battery_data = sorted(
		[
			{
				'timestamp': parse_time(row.get('time_stamp')),
				'Battery_Part_No': row.get('Battery_Part_No')
			}
			for row in dataB_list if parse_time(row.get('time_stamp')) is not None
		],
		key=lambda x: x['timestamp']
	)
	
	# Prepare sorted cycle data
	cycle_data = sorted(
		[
			{
				'timestamp': parse_time(row.get('time_stamp')),
				'cycle_time': row.get('cycle_time')
			}
			for row in dataA_list if parse_time(row.get('time_stamp')) is not None
		],
		key=lambda x: x['timestamp']
	)
	
	# Build lookup for Standard_Cycle_Time based on normalized Battery_Part_No
	standard_cycle_lookup = {
#		str(row.get('Itemcode')).strip().upper(): row.get('cycle_time')
		str(row.get('Itemcode')).strip().upper(): {
        'cycle_time': row.get('cycle_time'),
        'bottle_neck_cycle_time': row.get('bottle_neck_cycle_time')
    	}
		for row in dataC_list if row.get('Itemcode') is not None
	}
	
	# Merge cycle_time with nearest previous Battery_Part_No and standard cycle time
	merged_data1 = []
	merged_data2 = []
	merged_data3 = []
	st_dt = []
	
	j = 0
	high_count = 0 
	normal_count = 0 
	for cycle in cycle_data:
		cycle_time = cycle['timestamp']
	
		while j + 1 < len(battery_data) and battery_data[j + 1]['timestamp'] <= cycle_time:
			j += 1
		
		battery = battery_data[j] if battery_data and battery_data[j]['timestamp'] <= cycle_time else None
		battery_part_no = battery['Battery_Part_No'] if battery else None
	
		# Normalize part number for lookup
		battery_part_no_key = str(battery_part_no).strip().upper() if battery_part_no else None
		#standard_cycle_time = standard_cycle_lookup.get(battery_part_no_key)
		if standard_cycle_lookup.get(battery_part_no_key) !=None:
			standard_cycle_time_data = standard_cycle_lookup.get(battery_part_no_key)
			standard_cycle_time =standard_cycle_time_data["cycle_time"]
			if standard_cycle_time is not None:
				standard_cycle_time=standard_cycle_time
			else:
				standard_cycle_time = 0.0
			bottle_neck_cycle_time = standard_cycle_time_data["bottle_neck_cycle_time"]
			if bottle_neck_cycle_time is not None:
				bottle_neck_cycle_time = bottle_neck_cycle_time
			else:
				bottle_neck_cycle_time = 0.0
		
		else: 
			standard_cycle_time = standard_cycle_time
			bottle_neck_cycle_time = bottle_neck_cycle_time
		Normal_Limit = standard_cycle_time + (standard_cycle_time * 0.05)
		High_Limit = standard_cycle_time + (standard_cycle_time * 0.1)
#		Max_Values = [row['cycle_time'] for row in merged_data if row.get('cycle_time') is not None]
#		HH_Limit = float(max(Max_Values)) if Max_Values else 50.0
#		if HH_Limit >= 50.0:
#			HH_Limit =HH_Limit
#		else: HH_Limit = 50.0



#		if cycle_time > High_Limit:
#			high_count+= 1
#		if cycle_time > Normal_Limit and cycle_time <= High_Limit:
#			normal_count+=1
		HH_Limit = 50.0
		if (float(cycle['cycle_time']) > High_Limit):
			merged_data1.append({
				'time_stamp': cycle_time,
				'cycle_time': cycle['cycle_time'],
				'Battery_Part_No': battery_part_no,
				'Standard_Cycle_Time': standard_cycle_time,
				'Normal_Limit': Normal_Limit,
				'High_Limit' : High_Limit,
				'HH_Limit' :HH_Limit})
			high_count+= 1
#			color_code = '#FF0000'
		elif (float(cycle['cycle_time']) > Normal_Limit):
#			color_code = '#FFF000'
			merged_data2.append({
				'time_stamp': cycle_time,
				'cycle_time': cycle['cycle_time'],
				'Battery_Part_No': battery_part_no,
				'Standard_Cycle_Time': standard_cycle_time,
				'Normal_Limit': Normal_Limit,
				'High_Limit' : High_Limit,
				'HH_Limit' :HH_Limit})
			normal_count+=1
		else:
#			color_code = '#00FF00'
			merged_data3.append({
				'time_stamp': cycle_time,
				'cycle_time': cycle['cycle_time'],
				'Battery_Part_No': battery_part_no,
				'Standard_Cycle_Time': standard_cycle_time,
				'Normal_Limit': Normal_Limit,
				'High_Limit' : High_Limit,
				'HH_Limit' :HH_Limit
				
			})
	
		st_dt.append({'time_stamp':cycle_time, 'Standard_Cycle_Time':standard_cycle_time,'bottle_neck_cycle_time':bottle_neck_cycle_time})	
		
	


	# Build and return dataset
	columns1 = ['time_stamp', 'Higher Cycle Time', 'Battery_Part_No', 'Standard_Cycle_Time', 'Normal_Limit', 'High_Limit', 'HH_Limit']
	data_rows1 = [
		[
			row['time_stamp'],
			row['cycle_time'],
			row['Battery_Part_No'],
			row['Standard_Cycle_Time'],
			row['Normal_Limit'],
			row['High_Limit'],
			row['HH_Limit']
		]
		for row in merged_data1
	]
	columns2 = ['time_stamp', 'Within_5to10%_Cycle_Time', 'Battery_Part_No', 'Standard_Cycle_Time', 'Normal_Limit', 'High_Limit', 'HH_Limit']
	data_rows2 = [
	[
		row['time_stamp'],
		row['cycle_time'],
		row['Battery_Part_No'],
		row['Standard_Cycle_Time'],
		row['Normal_Limit'],
		row['High_Limit'],
		row['HH_Limit']
	]
	for row in merged_data2
]
	columns3 = ['time_stamp', 'Observed Cycle Time', 'Battery_Part_No', 'Standard_Cycle_Time', 'Normal_Limit', 'High_Limit', 'HH_Limit']
	data_rows3 = [
	[
		row['time_stamp'],
		row['cycle_time'],
		row['Battery_Part_No'],
		row['Standard_Cycle_Time'],
		row['Normal_Limit'],
		row['High_Limit'],
		row['HH_Limit']
	]
	for row in merged_data3
]
	data_rows4 = [
	[
		row['time_stamp'],
		row['Standard_Cycle_Time'],
		row['bottle_neck_cycle_time']

	]
	for row in st_dt
]
	m1 =  system.dataset.toDataSet(columns1, data_rows1)
	m2 =  system.dataset.toDataSet(columns2,  data_rows2)
	m3 =  system.dataset.toDataSet(columns3,  data_rows3)
	st =  system.dataset.toDataSet(['time_stamp','Standard_Cycle_Time','BottleNeck_Cycle_Time'], data_rows4)
	return m1,m2,m3,st,high_count, normal_count


def getCosGraphTs2(entity, line):
	shift_detail = Utility.Date.shift(system.date.now())
	shift  = shift_detail.get('ShiftName')
	shiftStart = shift_detail.get('StartDateTime')
	shiftStart = Utility.Date.datetimeStringFormat(shiftStart)
	d1 = system.db.execQuery('KPI/Trends/cos_cycle_time_DAQ', parameters = {'shiftStart':shiftStart, 'entity':entity})
	d2 = system.db.execQuery('KPI/Trends/Standard_Cycle_time', parameters = {'shiftStart':shiftStart,'entity':line, 'shift':shift})
	d3 = system.db.execQuery('KPI/Trends/Itemcode_To_CycleTime', parameters = {'entity': line})
	print d2
	from java.util import Date as JavaDate
	from datetime import datetime
	

	
	def parse_time(ts):
		if isinstance(ts, datetime):
			return system.date.convert(datetime=ts)
		elif isinstance(ts, JavaDate):
			return ts
		elif isinstance(ts, (int, float)):
			return system.date.fromMillis(int(ts))
		return None
	
	# Convert incoming datasets to PyDataSets
	standard_cycle_time = 0.0
	bottle_neck_cycle_time = 0.0
	dataB = d2 #system.dataset.toPyDataSet(d2)  # Battery_Part_No + timestamps
	dataA = d1 #system.dataset.toPyDataSet(d1)  # cycle_time + timestamps
	dataC = d3 #system.dataset.toPyDataSet(d3)  # Standard_Cycle_Time lookup by Battery_Part_No
	
	# Convert to list of dicts
	dataA_list = [{col: row[col] for col in dataA.getColumnNames()} for row in dataA]
	dataB_list = [{col: row[col] for col in dataB.getColumnNames()} for row in dataB]
	dataC_list = [{col: row[col] for col in dataC.getColumnNames()} for row in dataC]
	
	# Prepare sorted battery data
	battery_data = sorted(
		[
			{
				'timestamp': parse_time(row.get('time_stamp')),
				'Battery_Part_No': row.get('Battery_Part_No')
			}
			for row in dataB_list if parse_time(row.get('time_stamp')) is not None
		],
		key=lambda x: x['timestamp']
	)
	
	# Prepare sorted cycle data
	cycle_data = sorted(
		[
			{
				'timestamp': parse_time(row.get('time_stamp')),
				'cycle_time': row.get('cycle_time')
			}
			for row in dataA_list if parse_time(row.get('time_stamp')) is not None
		],
		key=lambda x: x['timestamp']
	)
	
	# Build lookup for Standard_Cycle_Time based on normalized Battery_Part_No
	standard_cycle_lookup = {
#		str(row.get('Itemcode')).strip().upper(): row.get('cycle_time')
		str(row.get('Itemcode')).strip().upper(): {
        'cycle_time': row.get('cycle_time'),
        'bottle_neck_cycle_time': row.get('bottle_neck_cycle_time')
    	}
		for row in dataC_list if row.get('Itemcode') is not None
	}
	
	# Merge cycle_time with nearest previous Battery_Part_No and standard cycle time
	merged_data1 = []
	merged_data2 = []
	merged_data3 = []
	st_dt = []
	
	j = 0
	high_count = 0 
	normal_count = 0 
	for cycle in cycle_data:
		cycle_time = cycle['timestamp']
	
		while j + 1 < len(battery_data) and battery_data[j + 1]['timestamp'] <= cycle_time:
			j += 1
		
		battery = battery_data[j] if battery_data and battery_data[j]['timestamp'] <= cycle_time else None
		battery_part_no = battery['Battery_Part_No'] if battery else None
	
		# Normalize part number for lookup
		battery_part_no_key = str(battery_part_no).strip().upper() if battery_part_no else None
		#standard_cycle_time = standard_cycle_lookup.get(battery_part_no_key)
		try:
			standard_cycle_time_data = standard_cycle_lookup.get(battery_part_no_key)
			standard_cycle_time =standard_cycle_time_data["cycle_time"]
			if standard_cycle_time == None:
				standard_cycle_time = 0.0
				bottle_neck_cycle_time = 0.0
			else:
				standard_cycle_time =standard_cycle_time_data["cycle_time"]
				bottle_neck_cycle_time = standard_cycle_time_data["bottle_neck_cycle_time"]
		except:
			standard_cycle_time = 0.0
			bottle_neck_cycle_time = 0.0
		Normal_Limit = standard_cycle_time + (standard_cycle_time * 0.05)
		High_Limit = standard_cycle_time + (standard_cycle_time * 0.1)
#		Max_Values = [row['cycle_time'] for row in merged_data if row.get('cycle_time') is not None]
#		HH_Limit = float(max(Max_Values)) if Max_Values else 50.0
#		if HH_Limit >= 50.0:
#			HH_Limit =HH_Limit
#		else: HH_Limit = 50.0



#		if cycle_time > High_Limit:
#			high_count+= 1
#		if cycle_time > Normal_Limit and cycle_time <= High_Limit:
#			normal_count+=1
		HH_Limit = 50.0
		if (float(cycle['cycle_time']) > High_Limit):
			merged_data1.append({
				'time_stamp': cycle_time,
				'cycle_time': cycle['cycle_time'],
				'Battery_Part_No': battery_part_no,
				'Standard_Cycle_Time': standard_cycle_time,
				'Normal_Limit': Normal_Limit,
				'High_Limit' : High_Limit,
				'HH_Limit' :HH_Limit})
			high_count+= 1
#			color_code = '#FF0000'
		elif (float(cycle['cycle_time']) > Normal_Limit):
#			color_code = '#FFF000'
			merged_data2.append({
				'time_stamp': cycle_time,
				'cycle_time': cycle['cycle_time'],
				'Battery_Part_No': battery_part_no,
				'Standard_Cycle_Time': standard_cycle_time,
				'Normal_Limit': Normal_Limit,
				'High_Limit' : High_Limit,
				'HH_Limit' :HH_Limit})
			normal_count+=1
		else:
#			color_code = '#00FF00'
			merged_data3.append({
				'time_stamp': cycle_time,
				'cycle_time': cycle['cycle_time'],
				'Battery_Part_No': battery_part_no,
				'Standard_Cycle_Time': standard_cycle_time,
				'Normal_Limit': Normal_Limit,
				'High_Limit' : High_Limit,
				'HH_Limit' :HH_Limit
				
			})
	
		st_dt.append({'time_stamp':cycle_time, 'Standard_Cycle_Time':standard_cycle_time,'bottle_neck_cycle_time':bottle_neck_cycle_time})	
		
	

	print st_dt
	# Build and return dataset
	columns1 = ['time_stamp', 'Higher Cycle Time', 'Battery_Part_No', 'Standard_Cycle_Time', 'Normal_Limit', 'High_Limit', 'HH_Limit']
	data_rows1 = [
		[
			row['time_stamp'],
			row['cycle_time'],
			row['Battery_Part_No'],
			row['Standard_Cycle_Time'],
			row['Normal_Limit'],
			row['High_Limit'],
			row['HH_Limit']
		]
		for row in merged_data1
	]
	columns2 = ['time_stamp', 'Within_5to10%_Cycle_Time', 'Battery_Part_No', 'Standard_Cycle_Time', 'Normal_Limit', 'High_Limit', 'HH_Limit']
	data_rows2 = [
	[
		row['time_stamp'],
		row['cycle_time'],
		row['Battery_Part_No'],
		row['Standard_Cycle_Time'],
		row['Normal_Limit'],
		row['High_Limit'],
		row['HH_Limit']
	]
	for row in merged_data2
]
	columns3 = ['time_stamp', 'Observed Cycle Time', 'Battery_Part_No', 'Standard_Cycle_Time', 'Normal_Limit', 'High_Limit', 'HH_Limit']
	data_rows3 = [
	[
		row['time_stamp'],
		row['cycle_time'],
		row['Battery_Part_No'],
		row['Standard_Cycle_Time'],
		row['Normal_Limit'],
		row['High_Limit'],
		row['HH_Limit']
	]
	for row in merged_data3
]
	data_rows4 = [
	[
		row['time_stamp'],
		row['Standard_Cycle_Time'],
		row['bottle_neck_cycle_time']

	]
	for row in st_dt
]
	try:
		m1 =  system.dataset.toDataSet(columns1, data_rows1)
		m2 =  system.dataset.toDataSet(columns2,  data_rows2)
		m3 =  system.dataset.toDataSet(columns3,  data_rows3)
		st =  system.dataset.toDataSet(['time_stamp','Standard_Cycle_Time','BottleNeck_Cycle_Time'], data_rows4)
		return m1,m2,m3,st,high_count, normal_count
	except :
		pass
		

##### New Logic -Author Sidharth 18-11-2025 Rev1#####
#########modified by - Mohan,FOR mismatch within21-07-2026###################

def getCosGraphTs_Rev1(entity, line):
	shift_detail = Utility.Date.shift(system.date.now())
	shift  = shift_detail.get('ShiftName')
	shiftStart = shift_detail.get('StartDateTime')
	shiftStart = Utility.Date.datetimeStringFormat(shiftStart)
	d1 = system.db.execQuery('KPI/Trends/cos_cycle_time_DAQ', parameters = {'shiftStart':shiftStart, 'entity':entity})
	d2 = system.db.execQuery('KPI/Trends/Standard_Cycle_time', parameters = {'shiftStart':shiftStart,'entity':line, 'shift':shift})
	d3 = system.db.execQuery('KPI/Trends/Itemcode_To_CycleTime', parameters = {'entity': line})
	print list(d3.getColumnNames())
	from java.util import Date as JavaDate
	from datetime import datetime
#	def parse_time(ts):
#		if isinstance(ts, datetime):
#			return system.date.convert(datetime=ts)
#		elif isinstance(ts, JavaDate):
#			return ts
#		elif isinstance(ts, (int, float)):
#			return system.date.fromMillis(int(ts))
#		return None
	def parse_time(ts):
		if isinstance(ts, datetime):
			return system.date.convert(datetime=ts)
		elif isinstance(ts, JavaDate):
			return ts
		elif isinstance(ts, (int, float)):
			return system.date.fromMillis(int(ts))
		elif isinstance(ts, (str, unicode)):
			try:
				return system.date.parse(ts, "yyyy-MM-dd HH:mm:ss")
			except:
				return None
		return None
	#New logic
	headers = ['Battery_Part_No','time_stamp']
#	d4 = system.db.execScalar('KPI/Get/GET_BATTERY_ID', parameters={'line_number': line, 'shiftStart': shiftStart})
#	d4_value = d4.getValueAt(0, 0) if d4.getRowCount() > 0 else None
#	data_temp = [[d4_value, shiftStart]]
	d4 = system.db.execScalar('KPI/Get/GET_BATTERY_ID',parameters={'line_number': line, 'shiftStart': shiftStart})
	#print "d4:", repr(d4)
	#print "shiftStart:", repr(shiftStart)
	data_temp = [[d4, shiftStart]]
	data_a = system.dataset.toDataSet(headers, data_temp)
	init_list = [list(r) for r in system.dataset.toPyDataSet(data_a)]
	std_list = []
	std_list = []

	if d2 is not None and d2.getRowCount() > 0:
	
	    for row_index in range(d2.getRowCount()):
	
	        part = d2.getValueAt(
	            row_index,
	            0
	        )
	
	        ts = d2.getValueAt(
	            row_index,
	            1
	        )
	
	        if hasattr(ts, "getTime"):
	
	            py_dt = system.date.fromMillis(
	                ts.getTime()
	            )
	
	            ts = system.date.format(
	                py_dt,
	                "yyyy-MM-dd HH:mm:ss"
	            )
	
	        std_list.append([
	            part,
	            ts
	        ])
	
	final_data = init_list + std_list
	
	result_temp = system.dataset.toDataSet(
	    headers,
	    final_data
	)

# No toPyDataSet()
# result = result_temp
#	for row in system.dataset.toPyDataSet(d2):
#		part = row[0]
#		ts = row[1]
#		if hasattr(ts, "getTime"):
#			py_dt = system.date.fromMillis(ts.getTime())
#			ts = system.date.format(py_dt, "yyyy-MM-dd HH:mm:ss")
#		std_list.append([part, ts])
#	final_data = init_list + std_list
#	result_temp = system.dataset.toDataSet(headers, final_data)
#	result = system.dataset.toPyDataSet(result_temp)
#	###################### New Logic end


	# Convert incoming datasets to PyDataSets
	standard_cycle_time = 0.0
	bottle_neck_cycle_time = 0.0
	dataB = result_temp #system.dataset.toPyDataSet(result_temp)  # Battery_Part_No + timestamps
	dataA = d1 #system.dataset.toPyDataSet(d1)  # cycle_time + timestamps
#	dataC = system.dataset.toPyDataSet(d3)  # Standard_Cycle_Time lookup by Battery_Part_No
	dataC = d3
	# Convert to list of dicts
	dataA_list = [{col: row[col] for col in dataA.getColumnNames()} for row in dataA]
	dataB_list = [{col: row[col] for col in dataB.getColumnNames()} for row in dataB]
	dataC_list = [{col: row[col] for col in dataC.getColumnNames()} for row in dataC]
	
	# Prepare sorted battery data
	for row in dataB_list[:5]:
		print type(row.get('time_stamp')), row.get('time_stamp')
	battery_data = sorted(
		[
			{
				'timestamp': parse_time(row.get('time_stamp')),
				'Battery_Part_No': row.get('Battery_Part_No')
	 		}
			for row in dataB_list if parse_time(row.get('time_stamp')) is not None
		],
		key=lambda x: x['timestamp']
	)
	raw_count = len([row for row in dataB_list if row.get('time_stamp') is not None])
	parsed_count = len([row for row in dataB_list if parse_time(row.get('time_stamp')) is not None])
	print "raw_count:", raw_count, "parsed_count:", parsed_count
#	battery_data = sorted(
#		[
#			{
#				'timestamp': parse_time(row.get('time_stamp')),
#				'Battery_Part_No': row.get('Battery_Part_No')
#			}
#			for row in dataB_list if row.get('time_stamp') is not None
#		],
#		key=lambda x: x['timestamp']
#	)
	timestamps = [row['timestamp'] for row in battery_data]
	print "total:", len(timestamps), "unique:", len(set(timestamps))
	# Prepare sorted cycle data
	cycle_data = sorted(
		[
			{
				'timestamp': parse_time(row.get('time_stamp')),
				'cycle_time': row.get('cycle_time')
			}
			for row in dataA_list if parse_time(row.get('time_stamp')) is not None
		],
		key=lambda x: x['timestamp']
	)
	first_battery_ts = battery_data[0]['timestamp'] if battery_data else None
	early_cycles = [c for c in cycle_data if first_battery_ts and c['timestamp'] < first_battery_ts]
	print "first_battery_ts:", first_battery_ts
	print "early_cycle_count:", len(early_cycles)
	print "early_cycle_times:", [c['timestamp'] for c in early_cycles]
	# Build lookup for Standard_Cycle_Time based on normalized Battery_Part_No
	standard_cycle_lookup = {
#		str(row.get('Itemcode')).strip().upper(): row.get('cycle_time')
		str(row.get('Itemcode')).strip().upper(): {
        'cycle_time': row.get('cycle_time'),
        'bottle_neck_cycle_time': row.get('bottle_neck_cycle_time')
    	}
		for row in dataC_list if row.get('Itemcode') is not None
	}
	
	# Merge cycle_time with nearest previous Battery_Part_No and standard cycle time
	merged_data1 = []
	merged_data2 = []
	merged_data3 = []
	st_dt = []
	
	j = 0
	high_count = 0 
	normal_count = 0 
	miss_count = 0
	for cycle in cycle_data:
		cycle_time = cycle['timestamp']
		while j + 1 < len(battery_data) and battery_data[j + 1]['timestamp'] <= cycle_time:
			j += 1
		battery = battery_data[j] if battery_data and battery_data[j]['timestamp'] <= cycle_time else None
		battery_part_no = battery['Battery_Part_No'] if battery else None
#		battery = battery_data[j] if battery_data else None #and battery_data[j]['timestamp'] <= cycle_time else None
#		battery_part_no = battery['Battery_Part_No'] if battery else None
#		while j + 1 < len(battery_data): #and battery_data[j + 1]['timestamp'] <= cycle_time:
#			j += 1
		# Normalize part number for lookup
		battery_part_no_key = str(battery_part_no).strip().upper() if battery_part_no else None
		print standard_cycle_lookup.keys()
		print battery_part_no_key
		#standard_cycle_time = standard_cycle_lookup.get(battery_part_no_key)
		if standard_cycle_lookup.get(battery_part_no_key) !=None:
			standard_cycle_time_data = standard_cycle_lookup.get(battery_part_no_key)
			standard_cycle_time =standard_cycle_time_data["cycle_time"]
			if standard_cycle_time is not None:
				miss_count += 1
				print "MISS:" , battery_part_no_key
				standard_cycle_time=standard_cycle_time
			else:
				standard_cycle_time = 0.0
			bottle_neck_cycle_time = standard_cycle_time_data["bottle_neck_cycle_time"]
			if bottle_neck_cycle_time is not None:
				bottle_neck_cycle_time = bottle_neck_cycle_time
			else:
				bottle_neck_cycle_time = 0.0
		
		else: 
			standard_cycle_time = standard_cycle_time
			bottle_neck_cycle_time = bottle_neck_cycle_time
		Normal_Limit = standard_cycle_time + (standard_cycle_time * 0.05)
		High_Limit = standard_cycle_time + (standard_cycle_time * 0.1)
#		Max_Values = [row['cycle_time'] for row in merged_data if row.get('cycle_time') is not None]
#		HH_Limit = float(max(Max_Values)) if Max_Values else 50.0
#		if HH_Limit >= 50.0:
#			HH_Limit =HH_Limit
#		else: HH_Limit = 50.0



#		if cycle_time > High_Limit:
#			high_count+= 1
#		if cycle_time > Normal_Limit and cycle_time <= High_Limit:
#			normal_count+=1
		HH_Limit = 50.0
		if (float(cycle['cycle_time']) > High_Limit):
			merged_data1.append({
				'time_stamp': cycle_time,
				'cycle_time': cycle['cycle_time'],
				'Battery_Part_No': battery_part_no,
				'Standard_Cycle_Time': standard_cycle_time,
				'Normal_Limit': Normal_Limit,
				'High_Limit' : High_Limit,
				'HH_Limit' :HH_Limit})
			high_count+= 1
#			color_code = '#FF0000'
		elif (float(cycle['cycle_time']) > Normal_Limit):
#			color_code = '#FFF000'
			merged_data2.append({
				'time_stamp': cycle_time,
				'cycle_time': cycle['cycle_time'],
				'Battery_Part_No': battery_part_no,
				'Standard_Cycle_Time': standard_cycle_time,
				'Normal_Limit': Normal_Limit,
				'High_Limit' : High_Limit,
				'HH_Limit' :HH_Limit})
			normal_count+=1
		else:
#			color_code = '#00FF00'
			merged_data3.append({
				'time_stamp': cycle_time,
				'cycle_time': cycle['cycle_time'],
				'Battery_Part_No': battery_part_no,
				'Standard_Cycle_Time': standard_cycle_time,
				'Normal_Limit': Normal_Limit,
				'High_Limit' : High_Limit,
				'HH_Limit' :HH_Limit
				
			})
	
		st_dt.append({'time_stamp':cycle_time, 'Standard_Cycle_Time':standard_cycle_time,'bottle_neck_cycle_time':bottle_neck_cycle_time})	
		
	

	print st_dt
	print "total misses:", miss_count
	# Build and return dataset
	columns1 = ['time_stamp', 'Higher Cycle Time', 'Battery_Part_No', 'Standard_Cycle_Time', 'Normal_Limit', 'High_Limit', 'HH_Limit']
	data_rows1 = [
		[
			row['time_stamp'],
			row['cycle_time'],
			row['Battery_Part_No'],
			row['Standard_Cycle_Time'],
			row['Normal_Limit'],
			row['High_Limit'],
			row['HH_Limit']
		]
		for row in merged_data1
	]
	columns2 = ['time_stamp', 'Within_5to10%_Cycle_Time', 'Battery_Part_No', 'Standard_Cycle_Time', 'Normal_Limit', 'High_Limit', 'HH_Limit']
	data_rows2 = [
	[
		row['time_stamp'],
		row['cycle_time'],
		row['Battery_Part_No'],
		row['Standard_Cycle_Time'],
		row['Normal_Limit'],
		row['High_Limit'],
		row['HH_Limit']
	]
	for row in merged_data2
]
	columns3 = ['time_stamp', 'Observed Cycle Time', 'Battery_Part_No', 'Standard_Cycle_Time', 'Normal_Limit', 'High_Limit', 'HH_Limit']
	data_rows3 = [
	[
		row['time_stamp'],
		row['cycle_time'],
		row['Battery_Part_No'],
		row['Standard_Cycle_Time'],
		row['Normal_Limit'],
		row['High_Limit'],
		row['HH_Limit']
	]
	for row in merged_data3
]
	data_rows4 = [
	[
		row['time_stamp'],
		row['Standard_Cycle_Time'],
		row['bottle_neck_cycle_time']

	]
	for row in st_dt
]
	m1 =  system.dataset.toDataSet(columns1, data_rows1)
	m2 =  system.dataset.toDataSet(columns2,  data_rows2)
	m3 =  system.dataset.toDataSet(columns3,  data_rows3)
	st =  system.dataset.toDataSet(['time_stamp','Standard_Cycle_Time','BottleNeck_Cycle_Time'], data_rows4)
	return m1,m2,m3,st,high_count, normal_count


########################## Akash.S ##################################

def toPythonTime(t):
    import datetime
    import time

    if t is None:
        return None

    if isinstance(t, datetime.time):
        return t

    if isinstance(t, datetime.datetime):
        return t.time()

    try:
        if hasattr(t, "getTime"):
            py_dt = datetime.datetime.fromtimestamp(t.getTime() / 1000.0)
            return py_dt.time()
    except:
        pass

    try:
        py = system.date.toPython(t)
        if isinstance(py, datetime.datetime):
            return py.time()
        if isinstance(py, datetime.time):
            return py
    except:
        pass

    try:
        from java.lang import String
        if isinstance(t, basestring) or isinstance(t, String):
            for fmt in ("%H:%M:%S", "%H:%M"):
                try:
                    return datetime.datetime.strptime(t, fmt).time()
                except:
                    pass
            raise TypeError("Cannot parse time string: %s" % t)
    except:
        pass

    raise TypeError("Unsupported time type: %s" % type(t))


def pythonDatetimeToJava(dt):
	from java.util import Calendar
	cal = Calendar.getInstance()
	cal.set(
	    dt.year,
	    dt.month - 1,
	    dt.day,
	    dt.hour,
	    dt.minute,
	    dt.second
	)
	cal.set(Calendar.MILLISECOND, dt.microsecond // 1000)
	return cal.getTime()

def getCosGraphHistorical(entity, line, ShiftName, Date):
#	import datetime
	from datetime import date,datetime
	from java.util import Calendar
#	from java.util import Date

	shiftDetail = system.db.execQuery('Utility/ShiftDetailsByShiftName', parameters = {'ShiftName':ShiftName})
	shift = shiftDetail.getValueAt(0, "ShiftName")
	shiftStart = shiftDetail.getValueAt(0, "StartTime")
	shiftEnd = shiftDetail.getValueAt(0, "EndTime")

#	from datetime import timedelta
	# Normalize Date into a Python date object
	if isinstance(Date, datetime):
		reqDate = Date.date()
	
	elif isinstance(Date, date):
		reqDate = Date
	
	elif isinstance(Date, basestring):
		try:
		    reqDate = datetime.strptime(Date, "%Y-%m-%d").date()
		except:
		    reqDate = datetime.strptime(Date, "%Y-%m-%d %H:%M:%S").date()
	
	else:
		try:
		    reqDate = system.date.toPython(Date).date()
		except:
		    raise TypeError("Unable to convert Date to python date: %s" % Date)


	shiftStartTime = toPythonTime(shiftStart)
	
	shiftEndTime = toPythonTime(shiftEnd)
	
	
	actualShiftStart = datetime.combine(reqDate, shiftStartTime)

	if shiftEndTime <= shiftStartTime:
	    actualShiftEnd = datetime.combine(reqDate + timedelta(days=1), shiftEndTime)
#	    nextDay = system.date.addDays(reqDate, 1)
#	    actualShiftEnd = system.date.setTime(
#			    nextDay,
#			    shiftEndTime.hour,
#			    shiftEndTime.minute,
#			    shiftEndTime.second
#			)
	else:
	    actualShiftEnd = datetime.combine(reqDate, shiftEndTime)
		
	actualShiftStartJava = pythonDatetimeToJava(actualShiftStart)
	actualShiftStartFormatted = system.date.format(actualShiftStartJava, "yyyy-MM-dd HH:mm:ss")
	
	actualShiftEndJava = pythonDatetimeToJava(actualShiftEnd)
	actualShiftEndFormatted = system.date.format(actualShiftEndJava, "yyyy-MM-dd HH:mm:ss")
	
	
	
	
	
	
	d1 = system.db.execQuery('KPI/Trends/cos_cycle_time_DAQ_History', parameters = {'shiftStart':actualShiftStartFormatted, 'shiftEnd':actualShiftEndFormatted, 'entity':entity})
	d2 = system.db.execQuery('KPI/Trends/Standard_Cycle_time', parameters = {'shiftStart':actualShiftStartFormatted,'entity':line, 'shift':shift})
	d3 = system.db.execQuery('KPI/Trends/Itemcode_To_CycleTime', parameters = {'entity': line})
	from java.util import Date as JavaDate
	from datetime import datetime
	

	
	def parse_time(ts):
		if isinstance(ts, datetime):
			return system.date.convert(datetime=ts)
		elif isinstance(ts, JavaDate):
			return ts
		elif isinstance(ts, (int, float)):
			return system.date.fromMillis(int(ts))
		return None
		
	headers = ['Battery_Part_No','time_stamp']
	d4 = system.db.execScalar('KPI/Get/GET_BATTERY_ID',parameters={'line_number': line, 'shiftStart': actualShiftStartFormatted})
	data_temp = [[d4, actualShiftStartFormatted]]
	data_a = system.dataset.toDataSet(headers, data_temp)
	init_list = [list(r) for r in system.dataset.toPyDataSet(data_a)]
	std_list = []
	for row in system.dataset.toPyDataSet(d2):
		part = row[0]
		ts = row[1]
		if hasattr(ts, "getTime"):
			py_dt = system.date.fromMillis(ts.getTime())
			ts = system.date.format(py_dt, "yyyy-MM-dd HH:mm:ss")
		std_list.append([part, ts])
	final_data = init_list + std_list
	result_temp = system.dataset.toDataSet(headers, final_data)

	# Convert incoming datasets to PyDataSets
	standard_cycle_time = 0.0
	bottle_neck_cycle_time = 0.0
	dataB = result_temp #system.dataset.toPyDataSet(result_temp)  # Battery_Part_No + timestamps
	dataA = d1 #system.dataset.toPyDataSet(d1)  # cycle_time + timestamps
	dataC = d3 #system.dataset.toPyDataSet(d3)  # Standard_Cycle_Time lookup by Battery_Part_No
#	dataC = d3
	# Convert to list of dicts
	dataA_list = [{col: row[col] for col in dataA.getColumnNames()} for row in dataA]
	dataB_list = [{col: row[col] for col in dataB.getColumnNames()} for row in dataB]
	dataC_list = [{col: row[col] for col in dataC.getColumnNames()} for row in dataC]
	
	# Prepare sorted battery data
	battery_data = sorted(
		[
			{
				'timestamp': row.get('time_stamp'),
				'Battery_Part_No': row.get('Battery_Part_No')
			}
			for row in dataB_list if row.get('time_stamp') is not None
		],
		key=lambda x: x['timestamp']
	)
	
	# Prepare sorted cycle data
	cycle_data = sorted(
		[
			{
				'timestamp': parse_time(row.get('time_stamp')),
				'cycle_time': row.get('cycle_time')
			}
			for row in dataA_list if parse_time(row.get('time_stamp')) is not None
		],
		key=lambda x: x['timestamp']
	)
	
	# Build lookup for Standard_Cycle_Time based on normalized Battery_Part_No
	standard_cycle_lookup = {
		str(row.get('Itemcode')).strip().upper(): {
        'cycle_time': row.get('cycle_time'),
        'bottle_neck_cycle_time': row.get('bottle_neck_cycle_time')
    	}
		for row in dataC_list if row.get('Itemcode') is not None
	}
	
	# Merge cycle_time with nearest previous Battery_Part_No and standard cycle time
	merged_data1 = []
	merged_data2 = []
	merged_data3 = []
	st_dt = []
	
	j = 0
	high_count = 0 
	normal_count = 0 
	for cycle in cycle_data:
		cycle_time = cycle['timestamp']
		
		battery = battery_data[j] if battery_data else None
		battery_part_no = battery['Battery_Part_No'] if battery else None
		while j + 1 < len(battery_data):
			j += 1
		# Normalize part number for lookup
		battery_part_no_key = str(battery_part_no).strip().upper() if battery_part_no else None

		if standard_cycle_lookup.get(battery_part_no_key) !=None:
			standard_cycle_time_data = standard_cycle_lookup.get(battery_part_no_key)
			standard_cycle_time =standard_cycle_time_data["cycle_time"]
			if standard_cycle_time is not None:
				standard_cycle_time=standard_cycle_time
			else:
				standard_cycle_time = 0.0
			bottle_neck_cycle_time = standard_cycle_time_data["bottle_neck_cycle_time"]
			if bottle_neck_cycle_time is not None:
				bottle_neck_cycle_time = bottle_neck_cycle_time
			else:
				bottle_neck_cycle_time = 0.0
		
		else: 
			standard_cycle_time = standard_cycle_time
			bottle_neck_cycle_time = bottle_neck_cycle_time
		Normal_Limit = standard_cycle_time + (standard_cycle_time * 0.05)
		High_Limit = standard_cycle_time + (standard_cycle_time * 0.1)

		HH_Limit = 50.0
		if (float(cycle['cycle_time']) > High_Limit):
			merged_data1.append({
				'time_stamp': cycle_time,
				'cycle_time': cycle['cycle_time'],
				'Battery_Part_No': battery_part_no,
				'Standard_Cycle_Time': standard_cycle_time,
				'Normal_Limit': Normal_Limit,
				'High_Limit' : High_Limit,
				'HH_Limit' :HH_Limit})
			high_count+= 1
		elif (float(cycle['cycle_time']) > Normal_Limit):
			merged_data2.append({
				'time_stamp': cycle_time,
				'cycle_time': cycle['cycle_time'],
				'Battery_Part_No': battery_part_no,
				'Standard_Cycle_Time': standard_cycle_time,
				'Normal_Limit': Normal_Limit,
				'High_Limit' : High_Limit,
				'HH_Limit' :HH_Limit})
			normal_count+=1
		else:
			merged_data3.append({
				'time_stamp': cycle_time,
				'cycle_time': cycle['cycle_time'],
				'Battery_Part_No': battery_part_no,
				'Standard_Cycle_Time': standard_cycle_time,
				'Normal_Limit': Normal_Limit,
				'High_Limit' : High_Limit,
				'HH_Limit' :HH_Limit
				
			})
	
		st_dt.append({'time_stamp':cycle_time, 'Standard_Cycle_Time':standard_cycle_time,'bottle_neck_cycle_time':bottle_neck_cycle_time})	
		
	columns1 = ['time_stamp', 'Higher Cycle Time', 'Battery_Part_No', 'Standard_Cycle_Time', 'Normal_Limit', 'High_Limit', 'HH_Limit']
	data_rows1 = [
		[
			row['time_stamp'],
			row['cycle_time'],
			row['Battery_Part_No'],
			row['Standard_Cycle_Time'],
			row['Normal_Limit'],
			row['High_Limit'],
			row['HH_Limit']
		]
		for row in merged_data1
	]
	columns2 = ['time_stamp', 'Within_5to10%_Cycle_Time', 'Battery_Part_No', 'Standard_Cycle_Time', 'Normal_Limit', 'High_Limit', 'HH_Limit']
	data_rows2 = [
	[
		row['time_stamp'],
		row['cycle_time'],
		row['Battery_Part_No'],
		row['Standard_Cycle_Time'],
		row['Normal_Limit'],
		row['High_Limit'],
		row['HH_Limit']
	]
	for row in merged_data2
]
	columns3 = ['time_stamp', 'Observed Cycle Time', 'Battery_Part_No', 'Standard_Cycle_Time', 'Normal_Limit', 'High_Limit', 'HH_Limit']
	data_rows3 = [
	[
		row['time_stamp'],
		row['cycle_time'],
		row['Battery_Part_No'],
		row['Standard_Cycle_Time'],
		row['Normal_Limit'],
		row['High_Limit'],
		row['HH_Limit']
	]
	for row in merged_data3
]
	data_rows4 = [
	[
		row['time_stamp'],
		row['Standard_Cycle_Time'],
		row['bottle_neck_cycle_time']

	]
	for row in st_dt
]
	m1 =  system.dataset.toDataSet(columns1, data_rows1)
	m2 =  system.dataset.toDataSet(columns2,  data_rows2)
	m3 =  system.dataset.toDataSet(columns3,  data_rows3)
	st =  system.dataset.toDataSet(['time_stamp','Standard_Cycle_Time','BottleNeck_Cycle_Time'], data_rows4)

	return m1,m2,m3,st,high_count, normal_count
