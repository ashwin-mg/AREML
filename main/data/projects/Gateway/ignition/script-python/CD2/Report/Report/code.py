def	report_data (parent_path,shift = False, daily = True):
	date = system.date.now()
	a_startDate = system.date.addDays(date, -1)
	daily = True
	
	### Call the Class Production and pass the parameters ** daily should be true for Daily report ####
	obj = CD2.Get.Production(system.date.addMinutes(a_startDate, -10), True, daily)
	
	overAll = []
	sl_no = 1
	header = ['Sl No','Machine','Production', 'Trg Production', 'Performance', 'Availability','Quality','OEE', 'Mold Name','Cavity','cycle_count','Avg Cycle Time','Std Cycle Time']
	parent = system.tag.browse('[default]Edge Nodes/AREML/CD2/P05', {'tagType': 'udtinstance'})
	
	### Populate global data dictionary consumed by the ignition report ###
	data['startdate']=obj.start_date
	data['enddate']=obj.end_date
	data['shift'] = obj.shift_name
	data['Shift'] = obj.shift_name
	
	### Iterate through each production line  ###
	for t in parent:
		lineName = t['name']
		linePath = str(t['fullPath'])
		line = system.tag.read(linePath +'/kpi_line_name').value
		machineTags = system.tag.browse(linePath)
		
		### Browse all machines within the current production line ###
		for m in machineTags:
			machinePath = str(m['fullPath'])
			machine = m['name']
			print machinePath
			### Ensure Machine in Use, Skip processing if not in use ###
			in_use = system.tag.read(machinePath+'/in_use').value
			if in_use:   
				recipe  = system.tag.read(machinePath+'/meta_recipes').value
				tableName = system.tag.read(machinePath+'/parameters.tableName').value
				machineName = system.tag.read(machinePath+'/kpi_machine_Name').value
				recipe = obj.fetch_available_recipes(tableName)
				machine_name = machineName.strip()
				
				### Fetch Basic production performance ####
				prod_data = obj.get_performance_production_rev1(tableName, line, machine)
				row = []
				production = prod_data[1]
				
				### If no Production skip the machine ###
				if not production:
					continue
				
				### Calculate other KPIs ###
				k = obj.common_KPIs_CD2_rev1(table_name= tableName,line_name = line, machine_id = machine)
				production  = k.get('production')
				trg_production = k.get('trg_production')
				performance = round(k.get('performance'),2)
				availability = round(k.get('availability'),2)
				quality = round(k.get('quality'),2)
				oee = round(k.get('oee'),2)
				
				avg_std_cycleTime = round(prod_data[5],2)
				avg_cycleTime = prod_data[4]
				
				params = {
				'startdatetime' :obj.start_date,
				'enddatetime' : obj.end_date,
				'table_name' : tableName}
				
				### Query to fetch the machine downtime ###
				downtime_query = (
				    "SELECT ISNULL(ROUND(CAST(SUM(DowntimeSeconds) AS float) / 60.0, 2), 0.0) AS downtime "
				    "FROM CD2_DowntimeTracker dt "
				    "LEFT JOIN CD2_Line l ON dt.LineKey = l.LineKey "
				    "LEFT JOIN CD2_Machines m ON dt.MachineKey = m.MachineKey "
				    "WHERE StartTime BETWEEN ? AND ? "
				    "AND m.MachineName = ? "
				    "AND ("
				    "    dt.Parent IS NOT NULL "
				    "    OR NOT EXISTS ("
				    "        SELECT 1 "
				    "        FROM CD2_DowntimeTracker c "
				    "        WHERE c.Parent = dt.DowntimeID"
				    "    )"
				    ")"
				)
				d_result = system.db.runPrepQuery(downtime_query,[obj.start_date, obj.end_date,machineName], 'localhost')
				major_downtime = d_result.getValueAt(0,0)
				
				### Initialize strings for concatenating multiple recipe properties into single column ###
				recipes = ''
				cavity_data = ''
				m_cycle_count_data = ''
				m_std_cycle_data =''
				m_cycletime_data = ''
				row1=[]
				
				### Determine data retrievel process based on whether a valid recipe is available in machine table ###
				if (str(recipe).strip() == '' or str(recipe).strip() =='NA' or recipe is None) :
					
					### Scenario 1 : No valid recipe found in machine table , check in Changeover SOP records ###
					sop_path = 'CD2/KPI/Get/Get_mold_data frm_SOP'
					sop_params = {'starttime':obj.start_date,
								'endtime': obj.end_date,
								'machineID':machine,
								'lineName': line}
					
					try:
						
						recipe_name = 'NA'
						sop_recipe_data = system.db.execQuery(sop_path, sop_params)
						
						### Reset Counts ###
						production = 0
						prod_CTavg = 0.0
						prod_std = 0.0
						cycle_count = 0
						trg_production = 0
						total_runtime = 0.0
						
						### Iterate through the Recipe/Mold available in SOP records ###
						for r in sop_recipe_data:
							recipe_name = str(r['mold_name'])
							recipe_run = recipe_name
							
							### Formatting delimated strings if multiple molds were run ###
							if recipes and len(recipes)>0:
								recipes = str(recipes) + ";  "
								cavity_data = cavity_data + ";  "
								m_cycle_count_data = str(m_cycle_count)+ "; "
								m_std_cycle_data = str(m_std_cycle_data)+"; "
								m_cycletime_data = str(m_cycletime_data)+"; "
							
							### fetch the meta datas like Std cycleTime, Cavity  for the recipe/mold ###
							meta = obj.get_meta_data(line, machine,recipe_name)
							std_cycle_time = meta[3]
							cavity = meta[2]
							
							### Runtime for each recipe run in the shift/day is fetched along with start and end datetime ###
							runtime = r['runtime']*60.0
							startdatetime = r['starttime']
							enddatetime = r['endtime']
							
							### Get Excact cycleTime and Cycle count per recipe based on the runtime of the recipe in SOP ###
							prod_path = 'CD2/KPI/Get/Get_Perfx_Prod'
							prod_params = {'startdatetime':startdatetime,
							'enddatetime': enddatetime,
							'table_name':tableName}
							
							result = system.db.execQuery(prod_path,prod_params)
							cycle_count_m = result.getValueAt(0,'Production')
							avg_cycletime_m = result.getValueAt(0,'AverageCycleTime')
							
							### Accumulate Production, Cycle count, Cycle time and Std Cycle time ###
							prod_CTavg += avg_cycletime_m * cycle_count_m
							production += (cavity*cycle_count_m)
							prod_std += (std_cycle_time * cycle_count_m)
							cycle_count += cycle_count_m
							total_runtime += runtime
							trg_production += int((runtime/std_cycle_time)*cavity)
							m_cycle_count = cycle_count_m
							
							### Append the data to show in 1 column ###
							recipes= recipes + str(recipe_run)+' = '+ str(m_cycle_count)
							cavity_data = cavity_data + str(cavity)
							m_cycle_count_data = m_cycle_count_data + str(m_cycle_count)
							m_std_cycle_data = m_std_cycle_data + str(std_cycle_time)
							m_cycletime_data = m_cycletime_data +str(avg_cycletime_m)
							
						### Compute Finalized, Weighted average based on aggregated parameters ###
						avg_cycle_time = round((prod_CTavg/cycle_count),2)
						avg_std_cycle_time = round((prod_std/cycle_count),2)
						if prod_CTavg > 0:
							performance = round((prod_std/prod_CTavg),2)
						else:
							performance = 0.0
						
					except:
						recipe_name = 'NA'
						avg_cycle_time = 0.0
						avg_std_cycle_time = 0.0
						performance = 0.0
					
					recipe = recipe_name
					
					### Append overall summary average if multiple mold/recipe were run ###
					if m_std_cycle_data.count(';')>0:
						
						m_std_cycle_data = m_std_cycle_data + "; "+ "Avg= " + str(avg_std_cycleTime)
						m_cycletime_data = m_cycletime_data + "; "+"Avg= " + str(round(avg_cycleTime,2))
					
					### Compose the final row dataset fro Scenario 1 ###
					oee = performance * availability * quality 
					row.append(sl_no)
					row.append(str(machineName))
					row.append(production)
					row.append(trg_production)
					row.append(performance)
					row.append(availability)
					row.append(quality)
					row.append(oee)
					row.append(recipes)
					row.append(cavity_data)
					row.append(m_cycle_count_data)
					row.append(m_cycletime_data)
					row.append(m_std_cycle_data)

				else:
					### Scenario 2 : Valide recipe was logged in machine table ###
					path1 = 'CD2/KPI/Get/Get_Recipe_Runtime'
					path2 = 'CD2/KPI/Get/Get_Perfx_Prod'
					recipe_runtime_data = system.db.execQuery(path1,params)
					mold_data = system.db.execQuery(path2, params)
					
					### Iterate through mold available in table ###
					for m_data in mold_data:
						if recipes and len(recipes)>0:
							recipes = str(recipes) + ";  "
							cavity_data = cavity_data + ";  "
							m_cycle_count_data = str(m_cycle_count)+ "; "
							m_std_cycle_data = str(m_std_cycle_data)+"; "
							m_cycletime_data = str(m_cycletime_data)+"; "
						recipe_run = m_data['MoldName']
						m_cycle_count = m_data['Production']
						m_cycle_time = m_data['AverageCycleTime']
						
						try:
							### Pull meta data like Cavity and Std cycle time ###
							meta1 = obj.get_meta_data(line,machine,recipe_run)
							cavity_run = meta1[2]
							m_std_cycle_time = meta1[3]
						except:
							cavity_run = 1
							m_std_cycle_time = 50.0
						
						recipes= recipes + str(recipe_run)+' = '+ str(m_cycle_count)
						cavity_data= cavity_data + str(cavity_run)
						m_cycle_count_data = m_cycle_count_data + str(m_cycle_count)
						m_std_cycle_data = m_std_cycle_data + str(m_std_cycle_time)
						m_cycletime_data = m_cycletime_data +str(m_cycle_time)
					
					### Append Overall Summary if multiple Molds have Run ###
					if m_std_cycle_data.count(';')>0:
						m_std_cycle_data = m_std_cycle_data + "; "+ "Avg= " + str(avg_std_cycleTime)
						m_cycletime_data = m_cycletime_data + "; "+"Avg= " + str(round(avg_cycleTime,2))
					
					oee = performance * availability * quality
					
					### Compose the final row dataset for Scenario 2 ###
					row.append(sl_no)
					row.append(str(machineName))
					row.append(production)
					row.append(trg_production)
					row.append(performance)
					row.append(availability)
					row.append(quality)
					row.append(oee)
					row.append(recipes)
					row.append(cavity_data)
					row.append(m_cycle_count_data)
					row.append(m_cycletime_data)
					row.append(m_std_cycle_data)
				
				### Commit machine summary to table ###
				overAll.append(row)
				sl_no += 1
				
	print header
	temp_data = system.dataset.toDataSet(header,overAll)
	
	
# This function returning the total target production from Tag History - On:09-04-2026 - Nikhil

def get_Target_Production(tag_path, start_date, end_date):

    # -------------------------------------------------
    # 1. FIX TAG PATH
    # -------------------------------------------------
    old_prefix = "[default]Edge Nodes/AREML"
    new_prefix = "[default]Edge Nodes_Shift/AREML_Shift"

    if tag_path.startswith(old_prefix):
        tag_path = tag_path.replace(old_prefix, new_prefix, 1)

    # -------------------------------------------------
    # 2. CHECK TIME DIFFERENCE
    # -------------------------------------------------
    # Ensure dates are java.util.Date
    start_date = system.date.parse(start_date, "yyyy-MM-dd HH:mm:ss")
    end_date = system.date.parse(end_date, "yyyy-MM-dd HH:mm:ss")
    diff_sec = system.date.secondsBetween(start_date, end_date)
    diff_hours = diff_sec / 3600.0

    shift_end_dates = []

    # -------------------------------------------------
    # CASE 1 : LESS THAN 9 HOURS
    # -------------------------------------------------
    if diff_hours < 9:

        single_end = system.date.setTime(
            end_date,
            system.date.getHour24(end_date),
            18,   # force minutes = 18
            0
        )

        shift_end_dates.append(single_end)

    # -------------------------------------------------
    # CASE 2 : NORMAL SHIFT LOGIC
    # -------------------------------------------------
    else:

        SHIFT_OFFSET_MIN = 20    #changed by Avin 18 to 20 on 27-04-2026
        effective_end = system.date.addMinutes(end_date, SHIFT_OFFSET_MIN)

        prod_day = system.date.setTime(
            system.date.midnight(start_date), 6, 0, 0
        )

        if start_date < prod_day:
            prod_day = system.date.addDays(prod_day, -1)

        while prod_day < effective_end:

            s1 = system.date.setTime(prod_day, 14, 20, 0)  #changed by Avin 18 to 20 on 27-04-2026
            s2 = system.date.setTime(prod_day, 22, 20, 0)  #changed by Avin 18 to 20 on 27-04-2026
            s3 = system.date.setTime(
                system.date.addDays(prod_day, 1), 6, 20, 0  #changed by Avin 18 to 20 on 27-04-2026
            )

            for shift_end in [s1, s2, s3]:
                if start_date < shift_end <= effective_end:
                    shift_end_dates.append(shift_end)

            prod_day = system.date.addDays(prod_day, 1)

    shift_end_dates.sort()

    # -------------------------------------------------
    # 3. QUERY HISTORY & SUM VALUES
    # -------------------------------------------------
    total = 0

    for enddate in shift_end_dates:

        dataset = system.tag.queryTagHistory(
            paths=[tag_path],
            endDate=enddate,
            aggregationMode="LastValue",
            includeBoundingValues=True
        )

        if dataset.getRowCount() > 0:
            value = dataset.getValueAt(dataset.getRowCount()-1, 1)

            if value is not None:
                total += value

    return int(total)
    
    
    

def report_data_rev1 (r_date,parent_path, shift = False, daily = True):
	
	# Create a production object based on the calculated start date
	obj = CD2.Get.Production(r_date, shift, daily)
	# Defines the dataset header structure for the resulting report
	header = ['Sl No', 'Machine', 'Production', 'Trg Production', 'Performance', 'Availability', 'Quality', 'OEE', 'Mold Name', 'Cavity', 'cycle_count', 'Avg Cycle Time', 'Std Cycle Time']
	overAll = []
	sl_no = 1

	# Query downtime for ALL machines at once and store in a dictionary outside the loop
	bulk_downtime_query = (
	    "SELECT m.MachineName, "
	    "ISNULL(ROUND(CAST(SUM(DowntimeSeconds) AS float) / 60.0, 2), 0.0) AS downtime "
	    "FROM CD2_DowntimeTracker dt "
	    "LEFT JOIN CD2_Line l ON dt.LineKey = l.LineKey "
	    "LEFT JOIN CD2_Machines m ON dt.MachineKey = m.MachineKey "
	    "WHERE StartTime BETWEEN ? AND ? "
	    "AND ("
	    "    dt.Parent IS NOT NULL "
	    "    OR NOT EXISTS ("
	    "        SELECT 1 "
	    "        FROM CD2_DowntimeTracker c "
	    "        WHERE c.Parent = dt.DowntimeID"
	    "    )"
	    ") "
	    "GROUP BY m.MachineName"
	)
	try:
		bulk_d_result = system.db.runPrepQuery(bulk_downtime_query, [obj.start_date, obj.end_date], 'localhost')
		# Create a dictionary map of MachineName -> Downtime for instant O(1) lookup inside the loop
		# bulk_d_result has columns: [0] = MachineName, [1] = downtime
		downtime_map = {row[0]: row[1] for row in bulk_d_result}
	except e:
		
		downtime_map = {}
	
	# Start gathering plant context: browse all production lines
	parent = system.tag.browse(parent_path, {'tagType': 'udtinstance'})
	
	# Iterate dynamically through each production line
	for t in parent:
		lineName = t['name']
		linePath = str(t['fullPath'])
		line = system.tag.read(linePath + '/kpi_line_name').value
		
		# Browse all machines within the current production line
		machineTags = system.tag.browse(linePath)
		
		for m in machineTags:
			machinePath = str(m['fullPath'])
			machine = m['name']
			
			# Ensure the machine is in use; skip processing for inactive machines
			in_use = system.tag.read(machinePath + '/in_use').value
			if in_use:
				recipe = system.tag.read(machinePath + '/meta_recipes').value
				tableName = system.tag.read(machinePath + '/parameters.tableName').value
				machineName = system.tag.read(machinePath + '/kpi_machine_Name').value
				recipe = obj.fetch_available_recipes(tableName)

				machine_name = machineName.strip()
				
				# Fetch basic production performance statistics (counts, standard rates, etc.)
				prod_data = obj.get_performance_production_rev1(tableName, line, machine)
				
				row = []
				production = prod_data[1]
				
				# If no production occurred, skip appending this machine to the report
				if not production:
					continue
				
				# Calculate high-level Key Performance Indicators (OEE factors)
				k = obj.common_KPIs_CD2_rev1(table_name=tableName, line_name=line, machine_id=machine)
				production = k.get('production')
				trg_production = k.get('trg_production')
				performance = round(k.get('performance'), 2)
				availability = round(k.get('availability'), 2)
				quality = round(k.get('quality'), 2)
				oee = round(k.get('oee'), 2)
				
				avg_std_cycleTime = round(prod_data[5], 2)
				avg_cycleTime = prod_data[4]
				
				params = {
					'startdatetime': obj.start_date,
					'enddatetime': obj.end_date,
					'table_name': tableName
				}
				
				# Look up the major downtime instantly from the pre-computed dictionary
				major_downtime = downtime_map.get(machineName, 0.0)
				
				# Initialize arrays instead of static strings
				recipes = []
				cavity_data = []
				m_cycle_count_data = []
				m_std_cycle_data = []
				m_cycletime_data = []
				
				# Determine data retrieval approach based on whether a valid recipe was logged directly to the tag
				if str(recipe).strip() == '' or str(recipe).strip() == 'NA' or recipe is None:
					
					# SCENARIO A: No valid recipe found; fall back to historical SOP records
					sop_path = 'CD2/KPI/Get/Get_mold_data frm_SOP'
					sop_params = {
						'starttime': obj.start_date,
						'endtime': obj.end_date,
						'machineID': machine,
						'lineName': line
					}

					try:
						recipe_name = 'NA'
						sop_recipe_data = system.db.execQuery(sop_path, sop_params)
						
						# Reset counts for manual aggregation using SOP timeline
						production = 0
						prod_CTavg = 0.0
						prod_std = 0.0
						cycle_count = 0
						trg_production = 0
						total_runtime = 0.0
						
						# Iterate through the historical molds that ran during this timeframe
						for r in sop_recipe_data:
							recipe_name = str(r['mold_name'])
							recipe_run = recipe_name
							
							meta = obj.get_meta_data(line, machine, recipe_name)
							std_cycle_time = meta[3]
							cavity = meta[2]
							runtime = r['runtime'] * 60.0
							startdatetime = r['starttime']
							enddatetime = r['endtime']
							
							# Get exact production yield per historical run boundary
							prod_path = 'CD2/KPI/Get/Get_Perfx_Prod'
							prod_params = {
								'startdatetime': startdatetime,
								'enddatetime': enddatetime,
								'table_name': tableName
							}
							result = system.db.execQuery(prod_path, prod_params)
							if result.getRowCount()>0:
								cycle_count_m = result.getValueAt(0, 'Production')
								avg_cycletime_m = result.getValueAt(0, 'AverageCycleTime')
							else:
								cycle_count_m = 0
								avg_cycletime_m = 0.0
							
							# Accumulate yield and cycle counts for overall calculation
							prod_CTavg += avg_cycletime_m * cycle_count_m
							production += (cavity * cycle_count_m)
							prod_std += (std_cycle_time * cycle_count_m)
							cycle_count += cycle_count_m
							total_runtime += runtime
							trg_production += round((runtime / std_cycle_time) * cavity,0)
							m_cycle_count = cycle_count_m
							
							# append to array #
							recipes.append(str(recipe_run) + ' = ' + str(m_cycle_count))
							cavity_data.append(str(cavity))
							m_cycle_count_data.append(str(m_cycle_count))
							m_std_cycle_data.append(str(std_cycle_time))
							m_cycletime_data.append(str(avg_cycletime_m))
						
						# Compute finalized, weighted averages based on aggregated components
						if cycle_count > 0:
							avg_cycle_time = round((prod_CTavg / cycle_count), 2)
							avg_std_cycle_time = round((prod_std / cycle_count), 2)
							if prod_CTavg > 0:
								performance = round((prod_std / prod_CTavg), 2)
						else:
							avg_cycle_time = 0
							avg_std_cycle_time = 0
							performance = 0

					except:
						
						recipe_name = 'NA'
						avg_cycle_time = 0
						avg_std_cycle_time = 0
						performance = 0
				
				else:
					# SCENARIO B: Valid recipe was logged directly against machine properties
					path1 = 'CD2/KPI/Get/Get_Recipe_Runtime'
					path2 = 'CD2/KPI/Get/Get_Perfx_Prod'
					
					recipe_runtime_data = system.db.execQuery(path1, params)
					mold_data = system.db.execQuery(path2, params)
					
					# Iterate through molds correctly attributed to the recipe runtime
					for m_data in mold_data:
						recipe_run = m_data['MoldName']
						m_cycle_count = m_data['Production']
						m_cycle_time = m_data['AverageCycleTime']
						
						try:
							# Pull standard machine capabilities mapped per recipe and line
							meta1 = obj.get_meta_data(line, machine, recipe_run)
							cavity_run = meta1[2]
							m_std_cycle_time = meta1[3]
						except :
							cavity_run = 1
							m_std_cycle_time = 0
						
						# append to array
						recipes.append(str(recipe_run) + ' = ' + str(m_cycle_count))
						cavity_data.append(str(cavity_run))
						m_cycle_count_data.append(str(m_cycle_count))
						m_std_cycle_data.append(str(m_std_cycle_time))
						m_cycletime_data.append(str(m_cycle_time))
				
				
				# Compute finals safely unconditionally once data is gathered
				oee = round(performance * availability * quality,2)
				
				# Generate formatted strings using the ".join" method
				m_std_str = "; ".join(m_std_cycle_data)
				m_cycle_str = "; ".join(m_cycletime_data)
				
				# Append averages conditionally
				if len(m_std_cycle_data) > 1:
					m_std_str += "; Avg= " + str(avg_std_cycleTime)
					m_cycle_str += "; Avg= " + str(round(avg_cycleTime, 2))

				#added to update the target production - Nikhil
				if daily:
					trg_production_path  = machinePath + '/kpi_machine_trgproduction'
					trg_production_count = CD2.Report.Report.get_Target_Production(trg_production_path, obj.start_date, obj.end_date)
					trg_production       = trg_production_count
				# Define standard layout single row mapping
				row.append(sl_no)
				row.append(str(machineName))
				row.append(str(production))
				row.append(str(trg_production))
				row.append(str(performance))
				row.append(str(availability))
				row.append(str(quality))
				row.append(str(oee))
				row.append("; ".join(recipes))
				row.append("; ".join(cavity_data))
				row.append("; ".join(m_cycle_count_data))
				row.append(m_cycle_str)
				row.append(m_std_str)
				
				# Commit machine summary to complete table listing row collection
				overAll.append(row)
				sl_no += 1
	
	# Convert raw structure to dataset
	print header
	temp_data = system.dataset.toDataSet(header, overAll)
	
	# Pass the final Dataset via the parameter Dictionary mapped to visually report
	return temp_data,obj.start_date, obj.end_date, obj.shift_name

### Updated Report Script - Avin kumar - 07/07/2026

def report_data_rev2(r_date,parent_path, shift = False, daily = True):
	
	# Create a production object based on the calculated start date
	obj = CD2.Get.Production(r_date, shift, daily)
	# Defines the dataset header structure for the resulting report
#	header = ['Sl No', 'Machine', 'Production', 'Trg Production', 'Performance', 'Availability', 'Quality', 'OEE', 'Mold Name', 'Cavity', 'cycle_count', 'Avg Cycle Time', 'Std Cycle Time']
	#New Header
	header = ['Sl No','Machine','Line','Part Number','Avg Cycle Time','Std Cycle Time',
   				'Target Production','Production','Gap','Perc Comp','Accepted','In Process','Startup','Availability','Performance','Quality','OEE','Mold Name','Cavity','Cycle Count',
   				 # Unplanned Loss
      			'MC BD','Auxiliary BD','Mold BD','Other Loss','Startup Loss','Change Over','Break','MC Cleaning','Waiting for Instruction','Quality BD','Lack of Material','No Reason Updated','Unplanned Total',
   				 # Planned Loss
     			'Shutdown','Not Scheduled','PM','NPD Trial','Power Cut','JH','Communication Meeting','Planned Total' ] 	 
	
	overAll = []
	sl_no = 1

	# Query downtime for ALL machines at once and store in a dictionary outside the loop
	bulk_downtime_query = (
	    "SELECT m.MachineName, "
	    "ISNULL(ROUND(CAST(SUM(DowntimeSeconds) AS float) / 60.0, 2), 0.0) AS downtime "
	    "FROM CD2_DowntimeTracker dt "
	    "LEFT JOIN CD2_Line l ON dt.LineKey = l.LineKey "
	    "LEFT JOIN CD2_Machines m ON dt.MachineKey = m.MachineKey "
	    "WHERE StartTime BETWEEN ? AND ? "
	    "AND ("
	    "    dt.Parent IS NOT NULL "
	    "    OR NOT EXISTS ("
	    "        SELECT 1 "
	    "        FROM CD2_DowntimeTracker c "
	    "        WHERE c.Parent = dt.DowntimeID"
	    "    )"
	    ") "
	    "GROUP BY m.MachineName"
	)
	try:
		bulk_d_result = system.db.runPrepQuery(bulk_downtime_query, [obj.start_date, obj.end_date], 'localhost')
		# Create a dictionary map of MachineName -> Downtime for instant O(1) lookup inside the loop
		# bulk_d_result has columns: [0] = MachineName, [1] = downtime
		downtime_map = {row[0]: row[1] for row in bulk_d_result}
	except e:
		
		downtime_map = {}
	try: 
		path = 'CD2/KPI/Report/Get_Downtimedata'
		params = {'startdate':obj.start_date,'enddate':obj.end_date}
		downtime_data = system.db.execQuery(path, params)
		downtime_lookup = {}
		for r in downtime_data:
			key = (str(r["LineName"]), str(r["Machine"]))
			downtime_lookup[key] = r
	except : 
		downtime_data = []
		downtime_lookup = {}
		
	try: 
		
		path = 'CD2/KPI/Report/Get_Itemcode'
		params = {'startdatetime':obj.start_date,'enddatetime':obj.end_date}
		item_dataset = system.db.execQuery(path, params)
		
		# Temp: If data isnt available in the New ChangeOverSop data Check for old database
		
		if not item_dataset:
			path = 'CD2/KPI/Report/Get_Itemcode_Old_SOP'
			params = {'startdatetime':obj.start_date,'enddatetime':obj.end_date}
			item_dataset = system.db.execQuery(path, params)
		item_lookup = {}
		for row in item_dataset:
			key = (str(row["LineName"]), str(row["MachineName"]))
			if key not in item_lookup:
				item_lookup[key] = []
			if row["Itemcode"] not in item_lookup[key]:
				item_lookup[key].append(str(row["Itemcode"]))
		
#		path = 'CD2/KPI/Report/Get_Itemcode_Old_SOP'
#		params = {'startdatetime':obj.start_date,'enddatetime':obj.end_date}
#		item_dataset = system.db.execQuery(path, params)
#		#system.dataset.toPyDataSet(item_dataset)
#		for row in item_dataset:
#			key = (str(row["LineName"]), str(row["MachineName"]))
#			if key not in item_lookup:
#				item_lookup[key] = []
#			if row["Itemcode"] not in item_lookup[key]:
#				item_lookup[key].append(str(row["Itemcode"]))
	except : 
		item_dataset = []
		item_lookup = {}
	
	try:
		if shift == True:
			shiftname = obj.shift_name
		else:
			shiftname = ''
		path = 'CD2/KPI/Report/Get_Rejectiondata'
		params = {'date': obj.start_date, 'shift': shiftname}
		
		prod_rejection_data = system.db.execQuery(path, params)
		prod_rejection_lookup = {}
		#system.dataset.toPyDataSet(prod_rejection_data)
		for row in prod_rejection_data:
			key = (str(row["LineName"]), str(row["MachineName"]))
			rejectionType = str(row["RejectionType"]).strip()
			totalRejection = int(row["TotalRejection"] or 0)
			if key not in prod_rejection_lookup:
				prod_rejection_lookup[key] = {}
			prod_rejection_lookup[key][rejectionType] = prod_rejection_lookup[key].get(rejectionType, 0) + totalRejection
	except : 
		prod_rejection_data = []
		prod_rejection_lookup = {}
	
	# Start gathering plant context: browse all production lines
	parent = system.tag.browse(parent_path, {'tagType': 'udtinstance'})
	
	# Initializing variable to store aggregate value
	total_temp_production  = 0
	total_temp_trg_production  = 0
	
	total_temp_avg_std_cycleTime = 0
	total_temp_avg_cycleTime = 0
	total_temp_uptime = 0
	total_temp_runtime = 0
	total_temp_rejects = 0
	
#	total_temp_availability = 0
#	total_temp_performance = 0
#	total_temp_quality = 0
#	total_temp_oee = 0
	
	total_temp_accepted  = 0
	total_temp_inprocess  = 0
	total_temp_startup  = 0
	total_temp_gap  = 0

	total_temp_comp = 0
	
	total_temp_mc_bd = 0
	total_temp_auxiliary_bd = 0
	total_temp_mold_bd = 0
	total_temp_other_loss = 0
	total_temp_startup_loss = 0
	total_temp_change_over = 0
	total_temp_break = 0
	total_temp_mc_cleaning = 0
	total_temp_waiting_for_instruction = 0
	total_temp_quality_bd = 0
	total_temp_lack_of_material = 0
	total_temp_no_reason_updated = 0
	total_temp_unplanned_total = 0
	total_temp_shutdown = 0
	total_temp_pm = 0
	total_temp_not_scheduled = 0
	total_temp_npd_trial = 0
	total_temp_power_cut = 0
	total_temp_jh = 0
	total_temp_communication_meeting = 0
	total_temp_planned_total = 0
	
	# Iterate dynamically through each production line
	for t in parent:
		lineName = t['name']
		linePath = str(t['fullPath'])
		line = system.tag.read(linePath + '/kpi_line_name').value
		
		# Browse all machines within the current production line
		machineTags = system.tag.browse(linePath)
		
		for m in machineTags:
			machinePath = str(m['fullPath'])
			machine = m['name']
			
			# Ensure the machine is in use; skip processing for inactive machines
			in_use = system.tag.read(machinePath + '/in_use').value
			if in_use:
				recipe = system.tag.read(machinePath + '/meta_recipes').value
				tableName = system.tag.read(machinePath + '/parameters.tableName').value
				machineName = system.tag.read(machinePath + '/kpi_machine_Name').value
				recipe = obj.fetch_available_recipes(tableName)

				machine_name = machineName.strip()
				# Fetch basic production performance statistics (counts, standard rates, etc.)
				prod_data = obj.get_performance_production_rev1(tableName, line, machine)
				
				row = []
				production = prod_data[1]
				
				# If no production occurred, skip appending this machine to the report
#				if not production:
#					continue
				
				# Calculate high-level Key Performance Indicators (OEE factors)
				k = obj.common_KPIs_CD2_rev1(table_name=tableName, line_name=line, machine_id=machine)
				production = k.get('production')
				trg_production = k.get('trg_production')
				performance = round(k.get('performance'), 2)
				availability = round(k.get('availability'), 2)
				quality = round(k.get('quality'), 2)
				oee = round(k.get('oee'), 2)
				
				uptime = k.get('uptime')
				runtime = k.get('runtime')
				rejects = k.get('rejects')
				
				avg_std_cycleTime = round(prod_data[5], 2)
				avg_cycleTime = prod_data[4]
				
				params = {
					'startdatetime': obj.start_date,
					'enddatetime': obj.end_date,
					'table_name': tableName
				}
				
				# Look up the major downtime instantly from the pre-computed dictionary
				major_downtime = downtime_map.get(machineName, 0.0)
				
				# Initialize arrays instead of static strings
				recipes = []
				cavity_data = []
				m_cycle_count_data = []
				m_tot_cycle_count = 0
				m_std_cycle_data = []
				m_cycletime_data = []
				
				# Determine data retrieval approach based on whether a valid recipe was logged directly to the tag
				if str(recipe).strip() == '' or str(recipe).strip() == 'NA' or recipe is None:
					
					# SCENARIO A: No valid recipe found; fall back to historical SOP records
					sop_path = 'CD2/KPI/Get/Get_mold_data frm_SOP'
					sop_params = {
						'starttime': obj.start_date,
						'endtime': obj.end_date,
						'machineID': machine,
						'lineName': line
					}

					try:
						recipe_name = 'NA'
						sop_recipe_data = system.db.execQuery(sop_path, sop_params)
						
						# Reset counts for manual aggregation using SOP timeline
						production = 0
						prod_CTavg = 0.0
						prod_std = 0.0
						cycle_count = 0
						trg_production = 0
						total_runtime = 0.0
						
						# Iterate through the historical molds that ran during this timeframe
						for r in sop_recipe_data:
							recipe_name = str(r['mold_name'])
							recipe_run = recipe_name
							
							meta = obj.get_meta_data(line, machine, recipe_name)
							std_cycle_time = meta[3]
							cavity = meta[2]
							runtime = r['runtime'] * 60.0
							startdatetime = r['starttime']
							enddatetime = r['endtime']
							
							# Get exact production yield per historical run boundary
							prod_path = 'CD2/KPI/Get/Get_Perfx_Prod'
							prod_params = {
								'startdatetime': startdatetime,
								'enddatetime': enddatetime,
								'table_name': tableName
							}
							result = system.db.execQuery(prod_path, prod_params)
							if result.getRowCount()>0:
								cycle_count_m = result.getValueAt(0, 'Production')
								avg_cycletime_m = result.getValueAt(0, 'AverageCycleTime')
							else:
								cycle_count_m = 0
								avg_cycletime_m = 0.0
							
							# Accumulate yield and cycle counts for overall calculation
							prod_CTavg += avg_cycletime_m * cycle_count_m
							production += (cavity * cycle_count_m)
							prod_std += (std_cycle_time * cycle_count_m)
							cycle_count += cycle_count_m
							total_runtime += runtime
#							print lineName,machineName,recipe_name,runtime,std_cycle_time,cavity
							trg_production += round((runtime / std_cycle_time) * cavity,0)
							m_cycle_count = cycle_count_m
							
							# append to array #
							recipes.append(str(recipe_run) + ' = ' + str(m_cycle_count))
							cavity_data.append(str(cavity))
							m_cycle_count_data.append(str(m_cycle_count))
							m_tot_cycle_count += m_cycle_count
							m_std_cycle_data.append(str(std_cycle_time))
							m_cycletime_data.append(str(avg_cycletime_m))
						
						# Compute finalized, weighted averages based on aggregated components
						if cycle_count > 0:
							avg_cycle_time = round((prod_CTavg / cycle_count), 2)
							avg_std_cycle_time = round((prod_std / cycle_count), 2)
							if prod_CTavg > 0:
								performance = round((prod_std / prod_CTavg), 2)
						else:
							avg_cycle_time = 0
							avg_std_cycle_time = 0
							performance = 0

					except:
						print 'except'
						recipe_name = 'NA'
						avg_cycle_time = 0
						avg_std_cycle_time = 0
						performance = 0
				
				else:
					# SCENARIO B: Valid recipe was logged directly against machine properties
					
					path1 = 'CD2/KPI/Get/Get_Recipe_Runtime'
					path2 = 'CD2/KPI/Get/Get_Perfx_Prod'
					
					recipe_runtime_data = system.db.execQuery(path1, params)
					mold_data = system.db.execQuery(path2, params)
					
					# Iterate through molds correctly attributed to the recipe runtime
					for m_data in mold_data:
						recipe_run = m_data['MoldName']
						m_cycle_count = m_data['Production']
						m_cycle_time = m_data['AverageCycleTime']
						print recipe_run,m_cycle_count,m_cycle_time
						
						try:
							# Pull standard machine capabilities mapped per recipe and line
							meta1 = obj.get_meta_data(line, machine, recipe_run)
							cavity_run = meta1[2]
							m_std_cycle_time = meta1[3]
						except :
							cavity_run = 1
							m_std_cycle_time = 0
						
						# append to array
						recipes.append(str(recipe_run) + ' = ' + str(m_cycle_count))
						cavity_data.append(str(cavity_run))
						m_cycle_count_data.append(str(m_cycle_count))
						m_tot_cycle_count += m_cycle_count
						m_std_cycle_data.append(str(m_std_cycle_time))
						m_cycletime_data.append(str(m_cycle_time))
				
				
				# Compute finals safely unconditionally once data is gathered
				oee = round(performance * availability * quality,2)
				
				# Generate formatted strings using the ".join" method
				m_std_str = "; ".join(m_std_cycle_data)
				m_cycle_str = "; ".join(m_cycletime_data)
				
				# Append averages conditionally
				if len(m_std_cycle_data) > 1:
					m_std_str += "; Avg= " + str(avg_std_cycleTime) 
					m_cycle_str += "; Avg= " + str(round(avg_cycleTime, 2))

				#added to update the target production
				if daily:
					trg_production_path = machinePath + '/kpi_machine_trgproduction'
					trg_production_count = CD2.Report.Report.get_Target_Production(trg_production_path, obj.start_date, obj.end_date)
					trg_production = trg_production_count
					
				dt = downtime_lookup.get((str(line), str(machineName)))
				partnumbers = item_lookup.get((str(line), str(machineName)), [])
				gap = trg_production - production
				compliance = round((float(production) / trg_production) * 100, 2) if trg_production > 0 else 0
				key = (str(line), str(machineName))
				inprocess = prod_rejection_lookup.get(key, {}).get("In Process", 0)
				startup = prod_rejection_lookup.get(key, {}).get("Startup", 0)
				accepted = max(0, production - (inprocess + startup)) if production > 0 else 0
				category = []
				sub_class = []
				
#				for item in recipes:
#					moldName = item.split('=', 1)[0].strip()
#					print moldName
#					if moldName:
#						path = 'CD2/KPI/Report/Get_CategorySubClass'
#						params = {'line':line,'machinename':machineName,'recipe':moldName}
#						data = system.db.execQuery(path, params)
#						if data:
#							category.append(data.getValueAt(0, "Category"))
#							sub_class.append(data.getValueAt(0, "Sub_Class"))
#						else:
#							category.append(" ")
#							sub_class.append(" ")
#						category.append(category)
#						sub_class.append(sub_class)
#					else:
#						category.append(" ")
#						sub_class.append(" ")
#				print line,machineName,category,sub_class
				
				# Define standard layout single row mapping			
				row.append(str(sl_no))
				row.append(str(machineName))
				row.append(str(line))
				row.append(", ".join(partnumbers) or "None")
				row.append(m_cycle_str or "0")
				row.append(m_std_str or "0")
				row.append(int(trg_production))
				row.append(str(production))
				row.append(str(gap))
				row.append(str(compliance))
				row.append(str(accepted))
				row.append(str(inprocess))
				row.append(str(startup))
				row.append(str(availability))
				row.append(str(performance))
				row.append(str(quality))
				row.append(str(oee))
				row.append("; ".join(recipes) or "None")
				row.append("; ".join(cavity_data) or " ")
				row.append("; ".join(m_cycle_count_data) or " ")
				
				# Accumulate values from each machine.
				total_temp_production += production
				total_temp_trg_production += trg_production
				
				total_temp_avg_std_cycleTime += (avg_std_cycleTime * m_tot_cycle_count)
				total_temp_avg_cycleTime += (avg_cycleTime * m_tot_cycle_count)
				total_temp_uptime += uptime
				total_temp_runtime += runtime
				total_temp_rejects += rejects
				
				total_temp_accepted += accepted
				total_temp_inprocess += inprocess
				total_temp_startup += startup
				total_temp_gap += gap
				
				if dt:
					unplanned_total = (
						        dt["M/C B/D"] +
						        dt["Auxiliary B/D"] +
						        dt["Mold B/D"] +
						        dt["Other Loss"] +
						        dt["Startup Loss"] +
						        dt["Change Over"] +
						        dt["Break"] +
						        dt["M/C Cleaning"] +
						        dt["Waiting for Instruction"] +
						        dt["Quality B/D"] +
						        dt["Lack Of Material"] +
						        dt["No Reason Updated"]
						    )
					planned_total = (
				        dt["Shutdown"] +
				        dt["Not Scheduled"] +
				        dt["PM"] +
				        dt["NPD Trial"] +
				        dt["Power Cut"] +
				        dt["JH"] +
				        dt["Communication Meeting/Meeting"]
				    )
					row.extend([dt["M/C B/D"],
						        dt["Auxiliary B/D"],
						        dt["Mold B/D"],
						        dt["Other Loss"],
						        dt["Startup Loss"],
						        dt["Change Over"],
						        dt["Break"],
						        dt["M/C Cleaning"],
						        dt["Waiting for Instruction"],
						        dt["Quality B/D"],
						        dt["Lack Of Material"],
						        dt["No Reason Updated"],
						        unplanned_total,
						        dt["Shutdown"],
						        dt["Not Scheduled"],
						        dt["PM"],
						        dt["NPD Trial"],
						        dt["Power Cut"],
						        dt["JH"],
						        dt["Communication Meeting/Meeting"],
						        planned_total
						    ])
						    
					# Accumulate values from each machine.
					total_temp_mc_bd += dt["M/C B/D"]
					total_temp_auxiliary_bd += dt["Auxiliary B/D"]
					total_temp_mold_bd += dt["Mold B/D"]
					total_temp_other_loss += dt["Other Loss"]
					total_temp_startup_loss += dt["Startup Loss"]
					total_temp_change_over += dt["Change Over"]
					total_temp_break += dt["Break"]
					total_temp_mc_cleaning += dt["M/C Cleaning"]
					total_temp_waiting_for_instruction += dt["Waiting for Instruction"]
					total_temp_quality_bd += dt["Quality B/D"]
					total_temp_lack_of_material += dt["Lack Of Material"]
					total_temp_no_reason_updated += dt["No Reason Updated"]
					total_temp_unplanned_total += unplanned_total
					total_temp_shutdown += dt["Shutdown"]
					total_temp_pm += dt["PM"]
					total_temp_not_scheduled += dt["Not Scheduled"]
					total_temp_npd_trial += dt["NPD Trial"]
					total_temp_power_cut += dt["Power Cut"]
					total_temp_jh += dt["JH"]
					total_temp_communication_meeting += dt["Communication Meeting/Meeting"]
					total_temp_planned_total += planned_total
						    
				else:
					row.extend([0.0] * 21)
					
				# Commit machine summary to complete table listing row collection
				overAll.append(row)
				sl_no += 1
				
	# calculating the weighted avg
	tot_ar = round(total_temp_uptime / total_temp_runtime if total_temp_runtime else 0 , 2)
	tot_pr = round(total_temp_avg_std_cycleTime / total_temp_avg_cycleTime, 2)
	tot_qr = round((total_temp_production - total_temp_rejects) / float(total_temp_production) if total_temp_production else 1, 2)
	tot_oee = round(tot_ar * tot_pr * tot_qr, 2)
	tot_comp = round((float(total_temp_production) / total_temp_trg_production) * 100 if total_temp_trg_production else 0, 2)
				
	# Append Total row
	total_row = []
	
	total_row.append("Total") # Sl. No
	total_row.append("") # Machine Name
	total_row.append("") # Line
	total_row.append("") # Part Numbers
	total_row.append("") # Molds and Cycle Count
	total_row.append("") # Standard Cycle
	total_row.append(int(total_temp_trg_production))
	total_row.append(str(total_temp_production))
	total_row.append(str(total_temp_gap))
	total_row.append(str(tot_comp))
	total_row.append(str(total_temp_accepted))
	total_row.append(str(total_temp_inprocess))
	total_row.append(str(total_temp_startup))
	total_row.append(str(tot_ar))
	total_row.append(str(tot_pr))
	total_row.append(str(tot_qr))
	total_row.append(str(tot_oee))
	total_row.append("") # Recipes
	total_row.append("") # Cavity
	total_row.append("") # Mold Cycle Count
	
	total_row.extend([
		round(total_temp_mc_bd, 2),
		round(total_temp_auxiliary_bd, 2),
		round(total_temp_mold_bd, 2),
		round(total_temp_other_loss, 2),
		round(total_temp_startup_loss, 2),
		round(total_temp_change_over, 2),
		round(total_temp_break, 2),
		round(total_temp_mc_cleaning, 2),
		round(total_temp_waiting_for_instruction, 2),
		round(total_temp_quality_bd, 2),
		round(total_temp_lack_of_material, 2),
		round(total_temp_no_reason_updated, 2),
		round(total_temp_unplanned_total, 2),
		round(total_temp_shutdown, 2),
		round(total_temp_not_scheduled, 2),
		round(total_temp_pm, 2),
		round(total_temp_npd_trial, 2),
		round(total_temp_power_cut, 2),
		round(total_temp_jh, 2),
		round(total_temp_communication_meeting, 2),
		round(total_temp_planned_total, 2)
	])
	
	overAll.append(total_row)
	print header
	for row in overAll:
		print("\nMachine:", row[1])   # Machine column
		print(row)
	# Convert raw structure to dataset
	temp_data = system.dataset.toDataSet(header, overAll)
	
	# Pass the final Dataset via the parameter Dictionary mapped to visually report
	return temp_data,obj.start_date, obj.end_date, obj.shift_name
	
	
	
	
	
	
	
	
# Backup version	
def report_data_rev3(r_date,parent_path, shift = False, daily = True):
	
	# Create a production object based on the calculated start date
	obj = CD2.Get.Production(r_date, shift, daily)
	# Defines the dataset header structure for the resulting report
#	header = ['Sl No', 'Machine', 'Production', 'Trg Production', 'Performance', 'Availability', 'Quality', 'OEE', 'Mold Name', 'Cavity', 'cycle_count', 'Avg Cycle Time', 'Std Cycle Time']
	#New Header
	header = ['Sl No','Machine','Line','Part Number','Avg Cycle Time','Std Cycle Time',
   				'Target Production','Production','Gap','Perc Comp','Accepted','In Process','Startup','Availability','Performance','Quality','OEE','Mold Name','Cavity','Cycle Count',
   				 # Unplanned Loss
      			'MC BD','Auxiliary BD','Mold BD','Other Loss','Startup Loss','Change Over','Break','MC Cleaning','Waiting for Instruction','Quality BD','Lack of Material','No Reason Updated','Unplanned Total',
   				 # Planned Loss
     			'Shutdown','Not Scheduled','PM','NPD Trial','Power Cut','JH','Communication Meeting','Planned Total' ] 	 
	
	overAll = []
	sl_no = 1

	# Query downtime for ALL machines at once and store in a dictionary outside the loop
	bulk_downtime_query = (
	    "SELECT m.MachineName, "
	    "ISNULL(ROUND(CAST(SUM(DowntimeSeconds) AS float) / 60.0, 2), 0.0) AS downtime "
	    "FROM CD2_DowntimeTracker dt "
	    "LEFT JOIN CD2_Line l ON dt.LineKey = l.LineKey "
	    "LEFT JOIN CD2_Machines m ON dt.MachineKey = m.MachineKey "
	    "WHERE StartTime BETWEEN ? AND ? "
	    "AND ("
	    "    dt.Parent IS NOT NULL "
	    "    OR NOT EXISTS ("
	    "        SELECT 1 "
	    "        FROM CD2_DowntimeTracker c "
	    "        WHERE c.Parent = dt.DowntimeID"
	    "    )"
	    ") "
	    "GROUP BY m.MachineName"
	)
	try:
		bulk_d_result = system.db.runPrepQuery(bulk_downtime_query, [obj.start_date, obj.end_date], 'localhost')
		# Create a dictionary map of MachineName -> Downtime for instant O(1) lookup inside the loop
		# bulk_d_result has columns: [0] = MachineName, [1] = downtime
		downtime_map = {row[0]: row[1] for row in bulk_d_result}
	except e:
		
		downtime_map = {}
	try: 
		path = 'CD2/KPI/Report/Get_Downtimedata'
		params = {'startdate':obj.start_date,'enddate':obj.end_date}
		downtime_data = system.db.execQuery(path, params)
		downtime_lookup = {}
		for r in downtime_data:
			key = (str(r["LineName"]), str(r["Machine"]))
			downtime_lookup[key] = r
	except : 
		downtime_data = []
		downtime_lookup = {}
		
	try: 
		path = 'CD2/KPI/Report/Get_Itemcode'
		params = {'startdatetime':obj.start_date,'enddatetime':obj.end_date}
		item_dataset = system.db.execQuery(path, params)
		item_lookup = {}
		#system.dataset.toPyDataSet(item_dataset)
		for row in item_dataset:
			key = (str(row["LineName"]), str(row["MachineName"]))
			if key not in item_lookup:
				item_lookup[key] = []
			if row["Itemcode"] not in item_lookup[key]:
				item_lookup[key].append(str(row["Itemcode"]))
	except : 
		item_dataset = []
		item_lookup = {}
	
	try:
		if shift == True:
			shiftname = obj.shift_name
		else:
			shiftname = ''
		path = 'CD2/KPI/Report/Get_Rejectiondata'
		params = {'date': obj.start_date, 'shift': shiftname}
		
		prod_rejection_data = system.db.execQuery(path, params)
		prod_rejection_lookup = {}
		#system.dataset.toPyDataSet(prod_rejection_data)
		for row in prod_rejection_data:
			key = (str(row["LineName"]), str(row["MachineName"]))
			rejectionType = str(row["RejectionType"]).strip()
			totalRejection = int(row["TotalRejection"] or 0)
			if key not in prod_rejection_lookup:
				prod_rejection_lookup[key] = {}
			prod_rejection_lookup[key][rejectionType] = prod_rejection_lookup[key].get(rejectionType, 0) + totalRejection
	except : 
		prod_rejection_data = []
		prod_rejection_lookup = {}
	
	# Start gathering plant context: browse all production lines
	parent = system.tag.browse(parent_path, {'tagType': 'udtinstance'})
	
	# Initializing variable to store aggregate value
	total_temp_production  = 0
	total_temp_trg_production  = 0
	
	total_temp_avg_std_cycleTime = 0
	total_temp_avg_cycleTime = 0
	total_temp_uptime = 0
	total_temp_runtime = 0
	total_temp_rejects = 0
	
#	total_temp_availability = 0
#	total_temp_performance = 0
#	total_temp_quality = 0
#	total_temp_oee = 0
	
	total_temp_accepted  = 0
	total_temp_inprocess  = 0
	total_temp_startup  = 0
	total_temp_gap  = 0

	total_temp_comp = 0
	
	total_temp_mc_bd = 0
	total_temp_auxiliary_bd = 0
	total_temp_mold_bd = 0
	total_temp_other_loss = 0
	total_temp_startup_loss = 0
	total_temp_change_over = 0
	total_temp_break = 0
	total_temp_mc_cleaning = 0
	total_temp_waiting_for_instruction = 0
	total_temp_quality_bd = 0
	total_temp_lack_of_material = 0
	total_temp_no_reason_updated = 0
	total_temp_unplanned_total = 0
	total_temp_shutdown = 0
	total_temp_pm = 0
	total_temp_not_scheduled = 0
	total_temp_npd_trial = 0
	total_temp_power_cut = 0
	total_temp_jh = 0
	total_temp_communication_meeting = 0
	total_temp_planned_total = 0
	
	# Iterate dynamically through each production line
	for t in parent:
		lineName = t['name']
		linePath = str(t['fullPath'])
		line = system.tag.read(linePath + '/kpi_line_name').value
		
		# Browse all machines within the current production line
		machineTags = system.tag.browse(linePath)
		
		for m in machineTags:
			machinePath = str(m['fullPath'])
			machine = m['name']
			
			# Ensure the machine is in use; skip processing for inactive machines
			in_use = system.tag.read(machinePath + '/in_use').value
			if in_use:
				recipe = system.tag.read(machinePath + '/meta_recipes').value
				tableName = system.tag.read(machinePath + '/parameters.tableName').value
				machineName = system.tag.read(machinePath + '/kpi_machine_Name').value
				recipe = obj.fetch_available_recipes(tableName)

				machine_name = machineName.strip()
				# Fetch basic production performance statistics (counts, standard rates, etc.)
				prod_data = obj.get_performance_production_rev1(tableName, line, machine)
				
				row = []
				production = prod_data[1]
				
				# If no production occurred, skip appending this machine to the report
#				if not production:
#					continue
				
				# Calculate high-level Key Performance Indicators (OEE factors)
				k = obj.common_KPIs_CD2_rev1(table_name=tableName, line_name=line, machine_id=machine)
				production = k.get('production')
				trg_production = k.get('trg_production')
				performance = round(k.get('performance'), 2)
				availability = round(k.get('availability'), 2)
				quality = round(k.get('quality'), 2)
				oee = round(k.get('oee'), 2)
				
				uptime = k.get('uptime')
				runtime = k.get('runtime')
				rejects = k.get('rejects')
				
				avg_std_cycleTime = round(prod_data[5], 2)
				avg_cycleTime = prod_data[4]
				
				params = {
					'startdatetime': obj.start_date,
					'enddatetime': obj.end_date,
					'table_name': tableName
				}
				
				# Look up the major downtime instantly from the pre-computed dictionary
				major_downtime = downtime_map.get(machineName, 0.0)
				
				# Initialize arrays instead of static strings
				recipes = []
				cavity_data = []
				m_cycle_count_data = []
				m_tot_cycle_count = 0
				m_std_cycle_data = []
				m_cycletime_data = []
				
				# Determine data retrieval approach based on whether a valid recipe was logged directly to the tag
				if str(recipe).strip() == '' or str(recipe).strip() == 'NA' or recipe is None:
					
					# SCENARIO A: No valid recipe found; fall back to historical SOP records
					sop_path = 'CD2/KPI/Get/Get_mold_data frm_SOP'
					sop_params = {
						'starttime': obj.start_date,
						'endtime': obj.end_date,
						'machineID': machine,
						'lineName': line
					}

					try:
						recipe_name = 'NA'
						sop_recipe_data = system.db.execQuery(sop_path, sop_params)
						
						# Reset counts for manual aggregation using SOP timeline
						production = 0
						prod_CTavg = 0.0
						prod_std = 0.0
						cycle_count = 0
						trg_production = 0
						total_runtime = 0.0
						
						# Iterate through the historical molds that ran during this timeframe
						for r in sop_recipe_data:
							recipe_name = str(r['mold_name'])
							recipe_run = recipe_name
							
							meta = obj.get_meta_data(line, machine, recipe_name)
							std_cycle_time = meta[3]
							cavity = meta[2]
							runtime = r['runtime'] * 60.0
							startdatetime = r['starttime']
							enddatetime = r['endtime']
							
							# Get exact production yield per historical run boundary
							prod_path = 'CD2/KPI/Get/Get_Perfx_Prod'
							prod_params = {
								'startdatetime': startdatetime,
								'enddatetime': enddatetime,
								'table_name': tableName
							}
							result = system.db.execQuery(prod_path, prod_params)
							if result.getRowCount()>0:
								cycle_count_m = result.getValueAt(0, 'Production')
								avg_cycletime_m = result.getValueAt(0, 'AverageCycleTime')
							else:
								cycle_count_m = 0
								avg_cycletime_m = 0.0
							
							# Accumulate yield and cycle counts for overall calculation
							prod_CTavg += avg_cycletime_m * cycle_count_m
							production += (cavity * cycle_count_m)
							prod_std += (std_cycle_time * cycle_count_m)
							cycle_count += cycle_count_m
							total_runtime += runtime
#							print lineName,machineName,recipe_name,runtime,std_cycle_time,cavity
							trg_production += round((runtime / std_cycle_time) * cavity,0)
							m_cycle_count = cycle_count_m
							
							# append to array #
							recipes.append(str(recipe_run) + ' = ' + str(m_cycle_count))
							cavity_data.append(str(cavity))
							m_cycle_count_data.append(str(m_cycle_count))
							m_tot_cycle_count += m_cycle_count
							m_std_cycle_data.append(str(std_cycle_time))
							m_cycletime_data.append(str(avg_cycletime_m))
						
						# Compute finalized, weighted averages based on aggregated components
						if cycle_count > 0:
							avg_cycle_time = round((prod_CTavg / cycle_count), 2)
							avg_std_cycle_time = round((prod_std / cycle_count), 2)
							if prod_CTavg > 0:
								performance = round((prod_std / prod_CTavg), 2)
						else:
							avg_cycle_time = 0
							avg_std_cycle_time = 0
							performance = 0

					except:
						print 'except'
						recipe_name = 'NA'
						avg_cycle_time = 0
						avg_std_cycle_time = 0
						performance = 0
				
				else:
					# SCENARIO B: Valid recipe was logged directly against machine properties
					
					path1 = 'CD2/KPI/Get/Get_Recipe_Runtime'
					path2 = 'CD2/KPI/Get/Get_Perfx_Prod'
					
					recipe_runtime_data = system.db.execQuery(path1, params)
					mold_data = system.db.execQuery(path2, params)
					
					# Iterate through molds correctly attributed to the recipe runtime
					for m_data in mold_data:
						recipe_run = m_data['MoldName']
						m_cycle_count = m_data['Production']
						m_cycle_time = m_data['AverageCycleTime']
						print recipe_run,m_cycle_count,m_cycle_time
						
						try:
							# Pull standard machine capabilities mapped per recipe and line
							meta1 = obj.get_meta_data(line, machine, recipe_run)
							cavity_run = meta1[2]
							m_std_cycle_time = meta1[3]
						except :
							cavity_run = 1
							m_std_cycle_time = 0
						
						# append to array
						recipes.append(str(recipe_run) + ' = ' + str(m_cycle_count))
						cavity_data.append(str(cavity_run))
						m_cycle_count_data.append(str(m_cycle_count))
						m_tot_cycle_count += m_cycle_count
						m_std_cycle_data.append(str(m_std_cycle_time))
						m_cycletime_data.append(str(m_cycle_time))
				
				
				# Compute finals safely unconditionally once data is gathered
				oee = round(performance * availability * quality,2)
				
				# Generate formatted strings using the ".join" method
				m_std_str = "; ".join(m_std_cycle_data)
				m_cycle_str = "; ".join(m_cycletime_data)
				
				# Append averages conditionally
				if len(m_std_cycle_data) > 1:
					m_std_str += "; Avg= " + str(avg_std_cycleTime) 
					m_cycle_str += "; Avg= " + str(round(avg_cycleTime, 2))

				#added to update the target production
				if daily:
					trg_production_path = machinePath + '/kpi_machine_trgproduction'
					trg_production_count = CD2.Report.Report.get_Target_Production(trg_production_path, obj.start_date, obj.end_date)
					trg_production = trg_production_count
					
				dt = downtime_lookup.get((str(line), str(machineName)))
				partnumbers = item_lookup.get((str(line), str(machineName)), [])
				gap = trg_production - production
				compliance = round((float(production) / trg_production) * 100, 2) if trg_production > 0 else 0
				key = (str(line), str(machineName))
				inprocess = prod_rejection_lookup.get(key, {}).get("In Process", 0)
				startup = prod_rejection_lookup.get(key, {}).get("Startup", 0)
				accepted = max(0, production - (inprocess + startup)) if production > 0 else 0
				category = []
				sub_class = []
				
#				for item in recipes:
#					moldName = item.split('=', 1)[0].strip()
#					print moldName
#					if moldName:
#						path = 'CD2/KPI/Report/Get_CategorySubClass'
#						params = {'line':line,'machinename':machineName,'recipe':moldName}
#						data = system.db.execQuery(path, params)
#						if data:
#							category.append(data.getValueAt(0, "Category"))
#							sub_class.append(data.getValueAt(0, "Sub_Class"))
#						else:
#							category.append(" ")
#							sub_class.append(" ")
#						category.append(category)
#						sub_class.append(sub_class)
#					else:
#						category.append(" ")
#						sub_class.append(" ")
#				print line,machineName,category,sub_class
				
				# Define standard layout single row mapping			
				row.append(str(sl_no))
				row.append(str(machineName))
				row.append(str(line))
				row.append(", ".join(partnumbers) or "None")
				row.append(m_cycle_str or "0")
				row.append(m_std_str or "0")
				row.append(int(trg_production))
				row.append(str(production))
				row.append(str(gap))
				row.append(str(compliance))
				row.append(str(accepted))
				row.append(str(inprocess))
				row.append(str(startup))
				row.append(str(availability))
				row.append(str(performance))
				row.append(str(quality))
				row.append(str(oee))
				row.append("; ".join(recipes) or "None")
				row.append("; ".join(cavity_data) or " ")
				row.append("; ".join(m_cycle_count_data) or " ")
				
				# Accumulate values from each machine.
				total_temp_production += production
				total_temp_trg_production += trg_production
				
				total_temp_avg_std_cycleTime += (avg_std_cycleTime * m_tot_cycle_count)
				total_temp_avg_cycleTime += (avg_cycleTime * m_tot_cycle_count)
				total_temp_uptime += uptime
				total_temp_runtime += runtime
				total_temp_rejects += rejects
				
				total_temp_accepted += accepted
				total_temp_inprocess += inprocess
				total_temp_startup += startup
				total_temp_gap += gap
				
				if dt:
					unplanned_total = (
						        dt["M/C B/D"] +
						        dt["Auxiliary B/D"] +
						        dt["Mold B/D"] +
						        dt["Other Loss"] +
						        dt["Startup Loss"] +
						        dt["Change Over"] +
						        dt["Break"] +
						        dt["M/C Cleaning"] +
						        dt["Waiting for Instruction"] +
						        dt["Quality B/D"] +
						        dt["Lack Of Material"] +
						        dt["No Reason Updated"]
						    )
					planned_total = (
				        dt["Shutdown"] +
				        dt["Not Scheduled"] +
				        dt["PM"] +
				        dt["NPD Trial"] +
				        dt["Power Cut"] +
				        dt["JH"] +
				        dt["Communication Meeting/Meeting"]
				    )
					row.extend([dt["M/C B/D"],
						        dt["Auxiliary B/D"],
						        dt["Mold B/D"],
						        dt["Other Loss"],
						        dt["Startup Loss"],
						        dt["Change Over"],
						        dt["Break"],
						        dt["M/C Cleaning"],
						        dt["Waiting for Instruction"],
						        dt["Quality B/D"],
						        dt["Lack Of Material"],
						        dt["No Reason Updated"],
						        unplanned_total,
						        dt["Shutdown"],
						        dt["Not Scheduled"],
						        dt["PM"],
						        dt["NPD Trial"],
						        dt["Power Cut"],
						        dt["JH"],
						        dt["Communication Meeting/Meeting"],
						        planned_total
						    ])
						    
					# Accumulate values from each machine.
					total_temp_mc_bd += dt["M/C B/D"]
					total_temp_auxiliary_bd += dt["Auxiliary B/D"]
					total_temp_mold_bd += dt["Mold B/D"]
					total_temp_other_loss += dt["Other Loss"]
					total_temp_startup_loss += dt["Startup Loss"]
					total_temp_change_over += dt["Change Over"]
					total_temp_break += dt["Break"]
					total_temp_mc_cleaning += dt["M/C Cleaning"]
					total_temp_waiting_for_instruction += dt["Waiting for Instruction"]
					total_temp_quality_bd += dt["Quality B/D"]
					total_temp_lack_of_material += dt["Lack Of Material"]
					total_temp_no_reason_updated += dt["No Reason Updated"]
					total_temp_unplanned_total += unplanned_total
					total_temp_shutdown += dt["Shutdown"]
					total_temp_pm += dt["PM"]
					total_temp_not_scheduled += dt["Not Scheduled"]
					total_temp_npd_trial += dt["NPD Trial"]
					total_temp_power_cut += dt["Power Cut"]
					total_temp_jh += dt["JH"]
					total_temp_communication_meeting += dt["Communication Meeting/Meeting"]
					total_temp_planned_total += planned_total
						    
				else:
					row.extend([0.0] * 21)
					
				# Commit machine summary to complete table listing row collection
				overAll.append(row)
				sl_no += 1
				
	# calculating the weighted avg
	tot_ar = round(total_temp_uptime / total_temp_runtime if total_temp_runtime else 0 , 2)
	tot_pr = round(total_temp_avg_std_cycleTime / total_temp_avg_cycleTime, 2)
	tot_qr = round((total_temp_production - total_temp_rejects) / float(total_temp_production) if total_temp_production else 1, 2)
	tot_oee = round(tot_ar * tot_pr * tot_qr, 2)
	tot_comp = round((float(total_temp_production) / total_temp_trg_production) * 100 if total_temp_trg_production else 0, 2)
				
	# Append Total row
	total_row = []
	
	total_row.append("Total") # Sl. No
	total_row.append("") # Machine Name
	total_row.append("") # Line
	total_row.append("") # Part Numbers
	total_row.append("") # Molds and Cycle Count
	total_row.append("") # Standard Cycle
	total_row.append(int(total_temp_trg_production))
	total_row.append(str(total_temp_production))
	total_row.append(str(total_temp_gap))
	total_row.append(str(tot_comp))
	total_row.append(str(total_temp_accepted))
	total_row.append(str(total_temp_inprocess))
	total_row.append(str(total_temp_startup))
	total_row.append(str(tot_ar))
	total_row.append(str(tot_pr))
	total_row.append(str(tot_qr))
	total_row.append(str(tot_oee))
	total_row.append("") # Recipes
	total_row.append("") # Cavity
	total_row.append("") # Mold Cycle Count
	
	total_row.extend([
		round(total_temp_mc_bd, 2),
		round(total_temp_auxiliary_bd, 2),
		round(total_temp_mold_bd, 2),
		round(total_temp_other_loss, 2),
		round(total_temp_startup_loss, 2),
		round(total_temp_change_over, 2),
		round(total_temp_break, 2),
		round(total_temp_mc_cleaning, 2),
		round(total_temp_waiting_for_instruction, 2),
		round(total_temp_quality_bd, 2),
		round(total_temp_lack_of_material, 2),
		round(total_temp_no_reason_updated, 2),
		round(total_temp_unplanned_total, 2),
		round(total_temp_shutdown, 2),
		round(total_temp_not_scheduled, 2),
		round(total_temp_pm, 2),
		round(total_temp_npd_trial, 2),
		round(total_temp_power_cut, 2),
		round(total_temp_jh, 2),
		round(total_temp_communication_meeting, 2),
		round(total_temp_planned_total, 2)
	])
	
	overAll.append(total_row)
	print header
	for row in overAll:
		print("\nMachine:", row[1])   # Machine column
		print(row)
	# Convert raw structure to dataset
	temp_data = system.dataset.toDataSet(header, overAll)
	
	# Pass the final Dataset via the parameter Dictionary mapped to visually report
	return temp_data,obj.start_date, obj.end_date, obj.shift_name