import sys
db_error = "sql query error"
script_error = "script error"
g_logger = system.util.getLogger('get_script')
g_traceability = 'Traceability' #'Traceability'  
g_daq = 'localhost'#'localhost_Dev' 

def tag_paths(plant_id, section):
	line_items = ['OEE', 'Performance','Availability', 'Quality','Production','Uptime']
	base_path = '[AREML]{plant_id}/KPIPlant{item}' if not section \
	            else '[AREML]{plant_id}/{section}/KPISec{item}'
	return [
	    base_path.format(plant_id=plant_id, section=section, item=item)
	    for item in line_items
	    ]

class Production:
	'''
	Handles Calculation and storage of production KPI's at one minute frequence. 
	
	Attributes: 
		Shift: Current Shift Code (A/B/C)
		Shift Start Date: Start datetime of the shift
		end date: end date time which now(current time when the execution was triggered) 
	'''
	def __init__(self, date):
	    """
	    Class constructor for Production Class
	    
	    Args: 
	    	date(str): Datetime for which to calculate the KPI
	    """
	    self.shift = Utility.Date.shift(date).get('ShiftName')
	    self.start_date = Utility.Date.datetimeStringFormat(Utility.Date.shift(date).get('StartDateTime'))
	    self.end_date = Utility.Date.datetimeStringFormat(date)
	    self.shift_end_date = Utility.Date.datetimeStringFormat(Utility.Date.shift(date).get('EndDateTime'))
	
	
	def uptime_lx_cos(self, table_name):
	    """
	    Formula:
	    	uptime = Sum of Cycle_Time / (End Datetime - Start Datetime)
	    Args:
	    	table_name (str): DB table to query for the cycle time 
	    """
	    start_date_time = self.start_date
	    end_date_time = self.end_date
	    path = "KPI/Get/Uptime_Lx_COS"
	    params = {
	        'startDate': start_date_time,
	        'endDate': end_date_time,
	        'tableName': str(table_name)
	    }
	    try:
	        result = system.db.execQuery(path, params)
	        sum_of_cycletime = result.getValueAt(0,0)
	        time_difference = system.date.secondsBetween(Utility.Date.parseDate(start_date_time), Utility.Date.parseDate(end_date_time))
	        if time_difference >= 0 and sum_of_cycletime!= None :
	            return round(sum_of_cycletime /time_difference, 2)
	        else:
	            return 0
	    except:
#	        method_name = Utility.Constants.methodName
#	        error = Utility.Methods.error_log(method_name, db_error)
	        return 0
	        
	def downtime_lx_cos(self, table_name):
	    """
	    Formul
	    	downtime = Sum of Cycle_Time / (End Datetime - Start Datetime)
	    Args: 
	    	table_name(str): DB table to query 
	    """
	    start_date_time = self.start_date
	    end_date_time = self.end_date
	    path = "KPI/Get/Uptime_Lx_COS"
	    params = {
	        'startDate': start_date_time,
	        'endDate': end_date_time,
	        'tableName': str(table_name)
	    }
	    try:
	        result = system.db.execQuery(path, params)
	        sum_of_cycletime = result.getValueAt(0,0)
	        time_difference = system.date.secondsBetween(Utility.Date.parseDate(start_date_time), Utility.Date.parseDate(end_date_time))
	        if time_difference >= 0 and sum_of_cycletime!= None :
	            return round((float(time_difference)-float(sum_of_cycletime))/60.0, 2)
	        else:
	            return 0
	    except:
#	        method_name = Utility.Constants.methodName
#	        error = Utility.Methods.error_log(method_name, db_error)
	        return 0
	        
	def downtime_Bwx(self, table_name):
	    """
	    Formul
	    	downtime = Sum of Cycle_Time / (End Datetime - Start Datetime)
	    Args: 
	    	table_name(str): DB table to query 
	    """
	    start_date_time = self.start_date
	    end_date_time = self.end_date
	    path = "KPI/Get/Get_Downtime_BWx"
	    params = {
	        'startTime': start_date_time,
	        'endTime': end_date_time,
	        'tablename': str(table_name)
	    }
	    try:
	        result = system.db.execQuery(path, params)
	        status = result.getValueAt(0,0)
	        return status
	        
	    except:
#	        method_name = Utility.Constants.methodName
#	        error = Utility.Methods.error_log(method_name, db_error)
	        return 0
#	def bwx_machine_status(self):
#	    """
#	    Update machine status for BW2, BW3, BW4 only.
#	    BW2 -> L01, BW3 -> L02, BW4 -> L03
#	    Writes 'Running' or 'Down' to the corresponding tag.
#	    """
#	    # Base identifiers
#	    bwx_tables = ["ABD2_BW2", "ABD2_BW3", "ABD2_BW4"]
#	    line_numbers = ["1", "2", "3"]  # L01, L02, L03
#	
#	    bwx_base_tag_path = '[default]Edge Nodes/AREML/ABD2/P02/SEC01/SUBSEC02/L0{line_no}'
#	
#	    for table_name, line_no in zip(bwx_tables, line_numbers):
#	        bwx_line_id = table_name
#	        bwx_tag_path = bwx_base_tag_path.format(line_no=line_no)
#	        machine_status_tag = bwx_tag_path + '/kpi_line_machine_status'
#	
#	        # Get status from existing function
#	        try:
#	            status = self.downtime_Bwx(bwx_line_id)
#	        except Exception as e:
#	            print "Error getting downtime for {}: {}".format(bwx_line_id, e)
#	            status = "Unknown"
#	
#	        # Write status to tag
#	        try:
#	            system.tag.writeBlocking([machine_status_tag], [status])
#	            print "BWX Status Written:", bwx_line_id, " -> ", status
#	        except Exception as e:
#	            print "Tag write failed:", machine_status_tag, e
#######################################################################################################################################
	def scheduled_planned_downtime_lx(self, line, sectionKey, subSectionKey):
		'''
		'''
		shift = self.shift
		shift_startdate = self.start_date
		path = 'KPI/DowntimeSchedule/Get_PlannedDowntime_Shift'
		db = system.db.execQuery(path, {'shift':shift, 'shiftStr':shift, 'line':line, 'startDate':shift_startdate, 'SectionKey':sectionKey, 'SubSectionKey':subSectionKey})
		total_time = 0 
		row_count = db.getRowCount()
		for i in range(row_count):
			dt_type = db.getValueAt(i,'type')
			value = db.getValueAt(i,'dt')  or 0
			
			total_time+=value 
#			if dt_type.upper() in ('VARIANTCHANGE','TYPECHANGE','PM'):
#				params = {
#					'shift':shift, 
#					'line':line, 
#					'type':dt_type,
#					'value':value
#					}
#				st_time = system.db.execScalar('KPI/DowntimeSchedule/Get_PlannedDowntime_Master', params)
#				if st_time:
#					total_time+=st_time 
#				
#			else:
#				total_time+=value
		
		return total_time

	def Availability_Lx_COS(self, table_name, planned_downtime = 0.0):
	    """
	    Formula = Uptime% + Planned downtime%
	    """
	    try:
	        start_date_time = self.start_date
	        end_date_time = self.end_date
	        planned_downtime = 0
	        sum_of_cycletime = self.uptime_lx_cos(table_name)
	        time_difference = system.date.secondsBetween(Utility.Date.parseDate(start_date_time), Utility.Date.parseDate(end_date_time))
	        if time_difference >= 0:
	            return round((sum_of_cycletime + planned_downtime), 2)
	            	
	        else:
	            return 0
	    except:
#	        method_name = Utility.Constants.methodName
#	        error = Utility.Methods.error_log(method_name, script_error)
	        return 0
	
	def Performance_Lx_COS(self, table_name, standard_cycle_time=22):
	    """
	    Formula = avg(Standard Cycle Time)/avg(Average of Cycle_Time)
	    """
	    try:
			start_date_time = self.start_date
			end_date_time = self.end_date
			path = "KPI/Get/Performance_Lx_COS"
			params = {
			'database':g_daq,
			    'startDate': start_date_time,
			    'endDate': end_date_time,
			    'tableName': str(table_name)
			}
			try:
			    result = system.db.execQuery(path, params)
			    avg_cycletime = result[0][0] or 0
			    if avg_cycletime ==0:
			    	return 0,0,0,0
			    total_cycle_time = result[0][1] or 0
			    count = result[0][2] or 0
			except:
#			    method_name = Utility.Constants.methodName
			    
#			    g_logger.info(str(sys.exc_info()))
#			    Utility.Methods.error_log('testing',str(sys.exc_info()))
#			    error = Utility.Methods.error_log(method_name, db_error)
			    return 0,0,0,0
			if result:
				
				return round(standard_cycle_time/avg_cycletime , 4), total_cycle_time, count, avg_cycletime #rounded value changed from 2 to 4 - akash
			else:
				return 0,0,0,0 
	
	    except:
	    	
#	        method_name = Utility.Constants.methodName
#	        error = Utility.Methods.error_log(method_name, script_error)
	        return 0
	def quality_lx_cos(self,table_name, line):
#	    """
#	    Formula = placeholder
#	    """
#	    return 1
#	    
	    """
#	    Formula
#	    Quality = (Production - total_reject_count ) / Production
#	    total_reject_count = duf_rejection_count + (group_rejection_count / 6)
	    """
	    assy_prod = self.assy_production(line)
	    rejection_count =  self.rejectionCount(table_name)
	    group_rejection = rejection_count.get('Group') if rejection_count.get('Group') else 0
	    duf_rejection = rejection_count.get('DUF') if rejection_count.get('DUF') else 0
	    total_reject_count = max(0,  duf_rejection + (group_rejection / 6.0))
	    quality = 1
	    if assy_prod <= 0:
	    	return quality, total_reject_count
#	    quality = int((float(assy_prod - total_reject_count) / assy_prod) * 100) / 100.0
	    quality = round((assy_prod - total_reject_count) / float(assy_prod), 4)
	    return quality , total_reject_count
	    
	############## type and varient change count capture - Author: Sidharth 18/11/2025 Rev0 ###################
	
	def changeover_count (self,line):
		action_date = self.start_date
		shift = self.shift
		path = "KPI/DowntimeSchedule/Get_ChangeoverCount"
		params={'actionDate' : action_date,
				'shift' : shift,
				'line' : line}
		try:
			result  = system.db.execQuery(path,params)
			variantChangeCount = int(result[0]['variantChangeCount'])
			typeChangeCount = int(result[0]['typeChangeCount'])
			return variantChangeCount,typeChangeCount
			
		except:
			return 0,0
			
	
	def oee_lx_cos(self, table_name):
	    """
	    Formula = A * P * Q
	    """
	    availability = self.Availability_Lx_COS(table_name)
	    performance = self.Performance_Lx_COS(table_name)
	    quality = self.quality_lx_cos(table_name)[0]
		
	    return availability * performance * quality
	
	def Uptime_BWx(self, table_name):
	    """
	    Formula = Sum of Uptime / Total Time
	    """
	    try:
	        start_date_time = self.start_date
	        end_date_time = self.end_date
	        path = "KPI/Get/Uptime_BWx"
	        params = {
	            'startDate': start_date_time,
	            'endDate': end_date_time,
	            'tableName': str(table_name)
	        }
	        try:
	            result = system.db.execQuery(path, params)
	            uptime = result.getValueAt(0, 'UptimeSeconds')
	            time_difference = system.date.minutesBetween(Utility.Date.parseDate(start_date_time), Utility.Date.parseDate(end_date_time))
	            time_difference *= 60
	            if time_difference >= 0:
	                if uptime:
	                    
	                    return round(float(uptime) /float( time_difference), 2)
	                return 0.0
	            else:
	                return 0.0
	        except:
#	            method_name = Utility.Constants.methodName
#	            error = Utility.Methods.error_log(method_name, script_error)
	            return 0
	    except:
#	        method_name = Utility.Constants.methodName
#	        error = Utility.Methods.error_log(method_name, script_error)
	        return 0
	def asg_cycle_time(self, table_name):
	    """
	    Formula = Throughput / min
	    """
	    try:
	        start_date_time = self.start_date
	        end_date_time = self.end_date
	        path = "KPI/Get/asg_cycle_time"
	        params = {
	            'startDate': start_date_time,
	            'endDate': end_date_time,
	            'tableName': str(table_name)
	        }
	        
	        result = system.db.execQuery(path, params)
	        cycletime = result[0][0]
	        if cycletime:
	        	return cycletime
	        else:
	        	return 0
	    except:
#	    	method_name = Utility.Constants.methodName
#	    	error = Utility.Methods.error_log(method_name, script_error)
	    	return 0 
	        
	
	def performance_bwx(self, line, processName='Catcher'):
	    """
	    """
	    # ============================================================
	    # Database connection names
	    # ============================================================
	    ppmDatabase = g_traceability
	    recipeDatabase = g_daq
	    shiftDate = self.start_date
	    endDate = self.end_date
	    shift = self.shift
	    time_difference = system.date.minutesBetween(Utility.Date.parseDate(shiftDate), Utility.Date.parseDate(endDate))
	    lineName = "Line_0{}".format(line)
	    planned_downtime = self.scheduled_planned_downtime_lx(line,1,2)
	    total_downtime = self.assy_downtime(line)[0]
	    effective_time = (time_difference*(480-planned_downtime)/480)
	    
	    logger = system.util.getLogger('pasting_kpi')
	    
	    
	    total_downtime_catcher = 0
	    total_downtimes_query_path = 'KPI/Get/Get_Total_Downtime'
	    params = {
	    	'line': 'Line 0{}'.format(line),
	    	'shiftStart': shiftDate,
	    	'shift' : shift
	    }
	    
	    total_downtime = system.db.execQuery(total_downtimes_query_path, params)
	    if total_downtime.getRowCount() > 0:
			process_col = total_downtime.getColumnIndex('ProcessName')
			downtime_col = total_downtime.getColumnIndex('TotalDowntimeInMin')
			for row in range(total_downtime.getRowCount()):
				process_name = total_downtime.getValueAt(row, process_col)
				if process_name == 'Catcher':
					downtime_value = total_downtime.getValueAt(row, downtime_col)
					total_downtime_catcher = downtime_value if downtime_value is not None else 0
					break
				
	    
	    available_time = time_difference - total_downtime_catcher
	    #print 'total_downtime_catcher is {}  and ava time is {}'.format(total_downtime_catcher,available_time)
	    
	    actual_production = 0
	    path = "KPI/Get/Get_Pasting_Production_Details"
	    params = {
            'line': 'Line_0{}'.format(line),
            'shiftStart': shiftDate,
            'shift':shift
        }
	    result1 = system.db.execQuery(path,params)
	    if result1.getRowCount():
	    	actual_production = result1[0]['Ending_Count']
	    	
	    actual_ppm = round(actual_production/available_time,2)
	    
	    #print "actual ppm is {} and actual Production {}".format(actual_ppm, actual_production)
	    
	    
	    path = 'KPI/Get/Get_Production_PerPlate'
	    params = {
	    	'line': 'Line_0{}'.format(line),
	    	'shiftStart': shiftDate,
	    	'shift': shift
	    }
	    
	    production_per_plate = system.db.execQuery(path, params)
	    
	    total_production = 0
	    total = 0
	    
	    for row in production_per_plate:
	    	running_type = row['Running_Type']
	    	print 'running_type {}'.format(running_type)
	    	path = 'KPI/Get/Get_PlateDetails'
	    	params = {
	    		'section': 'PLP',
	    		'line': line,
	    		'plateType': running_type
	    	}
	    	plate_details = system.db.execQuery(path, params)
	    	max_value = 0
	    	if plate_details.getRowCount() > 0:
	    		max_value = plate_details[0]['max_value']
    		production = row['Production_Count']
    		total_production += production
    		total += (production * max_value)
    		
    		#print '{} max value is {} production {} total {}'.format(running_type,max_value,production,total)
	    
	    target_ppm = 0
	    if total_production > 0:
	    	target_ppm = round(total/total_production,4)
	    
	    targetProduction = target_ppm * available_time
	    
	    print "available time {} target ppm {} target production {} and total downtime is {}".format(available_time,target_ppm,targetProduction,total_downtime_catcher)
	    
	    #print('target ppm {} target production {}'.format(target_ppm,targetProduction))
	    
	    	
	    	
	    	

	
	    # ============================================================
	    # 1. GET RECIPE/RUNNING TYPE COUNTS FROM PPM
	    # ============================================================
	
	    ppmQuery = 'ABD2/Plate_Prep/GetRecipeTypeCount'
#	    """
#	        SELECT
#	            Running_Type,
#	            COUNT(*) AS Running_Type_Count
#	        FROM PLP_Catcher_Production_1Min
#	        WHERE LOWER(REPLACE(REPLACE(Line, '_', ''), ' ', '')) =
#	              LOWER(REPLACE(REPLACE(?, '_', ''), ' ', ''))
#	          AND CAST(Shift_Date AS DATE) =
#	              CAST(? AS DATE)
#	          AND Shift = ?
#	          AND LOWER(Process_Name) = LOWER(?)
#	        GROUP BY Running_Type
#	        ORDER BY Running_Type
#	    """
	
	    ppmArgs = {
	        'lineName':lineName,
	        'shiftDate':shiftDate,
	        'shift':shift,
	        'processName':processName
	    }
	
	    ppmData = system.db.execQuery(
	        ppmQuery,
	        ppmArgs        
	    )
	    
	    
		
	    # ============================================================
	    # 2. IF NO PPM DATA, RETURN ZERO RESULT
	    # ============================================================
	
	    if not ppmData:
	        return {
	            "Line": lineName,
	            "Shift": shift,
	            "ShiftDate": shiftDate,
	            "TotalMinutes": 0,
	            "TotalProduction": 0.0,
	            "ActualPPM": 0.0,
	            "TargetPPM": 0.0,
	            "WeightedStandard": 0.0,
	            "PR_Percentage": 0.0
	        }
	
	    # ============================================================
	    # 3. GET ONLY RECIPES FOUND IN PPM DATA
	    # ============================================================
	
	    recipeList = []
	   
	
	    for row in ppmData:
	
	        if row["Running_Type"] is not None:
	
	            recipe = str(
	                row["Running_Type"]
	            ).strip()
	            
	
	            if recipe not in recipeList:
	                recipeList.append(recipe)
	
	    # ============================================================
	    # 4. BUILD PARAMETERIZED IN CLAUSE
	    # ============================================================
	
	    if recipeList:
	
	        
	        placeholders = ",".join(recipeList)
	
	        recipeQuery = 'ABD2/Plate_Prep/GetPlateTypeDetails'
#	        """
#	            SELECT
#	                part_number,
#	                part_description,
#	                plate_type,
#	                max_value
#	            FROM PLP_Mst_PlateTypes
#	            WHERE section = ?
#	              AND line_number = ?
#	              AND enabled = 1
#	              AND plate_type IN (%s)
#	        """ % placeholders
	
	        
	        recipeArgs = {
	            'section':"PLP",
	            'line':line,
	            'recipeList':placeholders
	        }
	
	        #recipeArgs.extend(recipeList)
	
	       
	        recipeData = system.db.execQuery(
	            recipeQuery,
	            recipeArgs
	        )
	        
	
	    else:
	        recipeData = []
	
	    # ============================================================
	    # 5. CREATE RECIPE LOOKUP
	    # ============================================================
	
	    recipeLookup = {}
	
	    for row in recipeData:
	
	        if row["part_number"] is None:
	            continue
	
	        if row["max_value"] is None:
	            continue
	
	        plateType = str(
	            row["plate_type"]
	        ).strip()
	
	        recipeLookup[plateType] = {
	            "description": row["part_description"],
	            "part_number": row["part_number"],
	            "stdPPM": float(row["max_value"])
	        }
	
	    # ============================================================
	    # 6. CALCULATE TARGET PPM
	    # ============================================================
	
	    totalMinutes = 0
	    weightedStandard = 0.0
	
	    for row in ppmData:
	
	        if row["Running_Type"] is None:
	            continue
	
	        runningType = str(
	            row["Running_Type"]
	        ).strip()
	
	        runningTypeCount = int(
	            row["Running_Type_Count"]
	        ) 
	        
	        # Recipe not found in master
	        if runningType not in recipeLookup:
	            continue
	
	        stdPPM = recipeLookup[runningType]["stdPPM"]
	
	        totalMinutes += runningTypeCount
	
	        weightedStandard += (
	            stdPPM * runningTypeCount
	        )
	        
	
	    # ============================================================
	    # 7. TARGET / STANDARD PPM
	    # ============================================================
	
	    
	    if totalMinutes > 0:
	
	        targetPPM = (
	            weightedStandard /
	            float(totalMinutes)
	        )
	
	    else:
	
	        targetPPM = 0.0
	
	    # ============================================================
	    # 8. GET ACTUAL PRODUCTION
	    # ============================================================
	
	    actualQuery = 'ABD2/Plate_Prep/GetActualProduction'
#	    """
#	        SELECT
#	            SUM(Production_Count) AS Total_Production,
#	            COUNT(*) AS Production_Minutes
#	        FROM PLP_Catcher_Production_1Min
#	        WHERE LOWER(REPLACE(REPLACE(Line, '_', ''), ' ', '')) =
#	              LOWER(REPLACE(REPLACE(?, '_', ''), ' ', ''))
#	          AND CAST(Shift_Date AS DATE) =
#	              CAST(? AS DATE)
#	          AND Shift = ?
#	          AND LOWER(Process_Name) = LOWER(?)
#	          AND Production_Count <> 0
#	    """
	
	    actualArgs = {
	        'lineName':lineName,
	        'shiftDate':shiftDate,
	        'shift':shift,
	        'processName':processName
	    }
	
	    actualData = system.db.execQuery(
	        actualQuery,
	        actualArgs
	    )
	
	    # ============================================================
	    # 9. ACTUAL PPM
	    # ============================================================
	
	    totalProduction = 0.0
	    productionMinutes = 0
	
	    if actualData:
	
	        if actualData[0]["Total_Production"] is not None:
	
	            totalProduction = float(
	                actualData[0]["Total_Production"]
	            )
	
	        if actualData[0]["Production_Minutes"] is not None:
	
	            productionMinutes = int(actualData[0]["Production_Minutes"])
#	            productionMinutes = int(actualData[0]["Production_Minutes"] ) - total_downtime
	            print productionMinutes
	
	    if productionMinutes > 0:
	
	        actualPPM = (
	            totalProduction /
	            float(productionMinutes)
	        )
	
	    else:
	
	        actualPPM = 0.0
	
	    # ============================================================
	    # 10. PR
	    # ============================================================
	
	    
	    if targetPPM > 0:
	
	        PR = (
	            actual_ppm /
	            target_ppm
	        )

	        #target_production = effective_time * targetPPM 
	
	    else:
	
	        PR = 0.0
	        target_production = 0
	
	    # ============================================================
	    # 11. RETURN ALL DATA
	    # ============================================================
	
	    
	    #logger.error("target production is {} for line is {} running in project {}".format(targetProduction,line,system.project.getProjectName()))
	    
	    result = {
	        "Line": lineName,
	        "Shift": shift,
	        "ShiftDate": shiftDate,
	
	        "TotalMinutes": totalMinutes,
	        "ProductionMinutes": productionMinutes,
	
	        "TotalProduction": round(
	            totalProduction,
	            2
	        ),
	
	        "ActualPPM": round(
	            actual_ppm,
	            2
	        ),
	
	        "TargetPPM": round(
	            target_ppm,
	            2
	        ),
	
	        "WeightedStandard": round(
	            weightedStandard,
	            2
	        ),
	
	        "PR_Percentage": round(
	            PR,
	            4
	        ),
	        "Target_production" : targetProduction,
	        "RecipeList": recipeList,
	        "RecipeLookup": recipeLookup
	    }
	    
	    return result
	        
	
	def availability_bwx(self, line, action_date, sectionKey, subSectionKey):
	    """
	    Formula = Uptime% + Planned downtime%
	    """
	    try:
	        start_date_time = self.start_date
	        end_date_time = self.end_date
	        shift = self.shift
	        planned_downtime = self.scheduled_planned_downtime_lx(line,1,2)
	        lineKey = int(line)
	        line = 'Line 0{}'.format(line)
	        no_schedule = system.db.execQuery(
			    'KPI/Get/Get_Planned_Schedule_Rev1',
			    {'Line': lineKey, 'Shift':shift, 'actionDate':action_date, 'SectionKey' : sectionKey, 'SubSectionKey' : subSectionKey}
			)[0][0]
	        if no_schedule is None :
	        	no_schedule = 0
	        totalDowntime = 0
	        time_difference = system.date.secondsBetween(Utility.Date.parseDate(start_date_time), Utility.Date.parseDate(end_date_time))
	        availability = 0
	        runtime = time_difference * (1-(no_schedule/28800))
	        
	        
	        path = "KPI/Get/Get_Total_Downtime"
	        params = {
			    'line': line,
			    'shiftStart': start_date_time,
			    'shift':shift
			}
	        
	        try:
				result1 = system.db.execQuery(path,params)
				if result1.getRowCount():
					for rowIndex in range(result1.getRowCount()):
						processName = result1.getValueAt(rowIndex,"ProcessName")
						if processName == 'Catcher':
							totalDowntime = result1.getValueAt(rowIndex,"TotalDowntimeInMin")
							if totalDowntime == None or totalDowntime == '':
								totalDowntime = 0
	        except Exception as e:
				print e
				
	        ava_time = time_difference - (totalDowntime * 60)
	        
	        if ava_time > 0 and runtime > 0 :
	        	availability = round(ava_time/runtime,4)
	        return availability,ava_time,runtime

	    except Exception as e:

	        print e
	        return 0,0,0
	
	def plp_production(self, line):
	    """
	    Formula: Sum of all BWx production
	    """
	    try:
	        start_date_time = self.start_date
	        end_date_time = self.end_date
	        path = "KPI/Get/PLP_Production"
	        bw_sum = 0
	        table_name = 'ABD2_BW%s' % line
	        params = {
	            'startDate': start_date_time,
	            'endDate': end_date_time,
	            'tableName': str(table_name)
	        }
	        result = system.db.execQuery(path, params)
	        val = result.getValueAt(0, 0) if result else 0
	        if val == None:
	        	val = 0 
	        bw_sum += val
	        return val
	
	    except:
#	        method_name = Utility.Constants.methodName
#	        error = Utility.Methods.error_log(method_name, script_error)
	        return 0
	        
	############Created by Sid, 03-10-2025 #########################
	def plp_bwx_std_cycletime(self,line,plate_type):
		start_date_time = self.start_date
		path = "ABD2/Plate_Prep/Get_StdCycleTime"
		params = { 
					'plateType': plate_type,
					'line_id' : line,
					'startTime' : start_date_time
					}
		try:
			result1 = system.db.execQuery(path,params)
			std_cycle_time = result1.getValueAt(0,"std_cycle_time") if result1 else 0
			target_production = result1.getValueAt(0,"target_production") if result1 else 0
			
			return std_cycle_time, target_production
		except:
#			method_name = Utility.Constants.methodName
#			error = Utility.Methods.error_log(method_name, script_error)
			return 0
			
	############Created by Sid, 03-10-2025 #########################
	def plp_bwx_platetype(self,line):
		start_date_time = self.start_date
		path = "ABD2/Plate_Prep/Get_PlateType"
		params = {
		    'shiftStart': start_date_time,
		    'lineID': line
		}
		try:
			result1 = system.db.execQuery(path,params)
			plate_type = result1.getValueAt(0,0)
			bunch_qty = result1.getValueAt(0,1)
			
			return plate_type, bunch_qty
		except:
#			method_name = Utility.Constants.methodName
#			error = Utility.Methods.error_log(method_name, db_error)
			return 'null',0
	
	def quality_bwx(self,line):
	    """
	    Formula = placeholder
	    """
	    lineKey = line
	    shiftStart = self.start_date
	    shiftEnd = self.shift_end_date
	    line = 'Line_0{}'.format(line)
	    shift = self.shift
	    section = 1
	    subSection = 2
	    actual = 0
	    rejection = 0
	    quality = 1
	    
	    
	    path = "KPI/Get/Get_Pasting_Production_Details"
	    params = {
		    'line': line,
		    'shiftStart': shiftStart,
		    'shift':shift
		}
	    try:
			result1 = system.db.execQuery(path,params)
			if result1.getRowCount():
				actual = result1[0]['Ending_Count']
	    except Exception as e:
			print e
		
	    path = "KPI/Get/Get_RejectionCount"
	    params = {
		    'section': section,
		    'subSection': subSection,
		    'shiftStart':shiftStart,
		    'shift':shift,
		    'line':lineKey
		}
	    try:
			result2 = system.db.execQuery(path,params)
			if result2.getRowCount():
				rejection = result2[0]['TotalRejectionCount']
				if rejection == None or rejection =='':
					rejection = 0
	    except Exception as e:
			print e

	    if actual > 0:
	    	
	    	
	    	quality = round(float(actual)/float(actual+rejection),4)
	    	
	    
	    return actual,rejection,quality
	
	def oee_bwx(self, table_name):
	    """
	    Formula = A * P * Q
	    """
	    availability = self.availability_bwx(table_name)
	    performance = self.performance_bwx(table_name)
	    quality = self.quality_bwx(table_name)
	
	    return availability * performance * quality
	    
	def assy_std_cycletime(self, line):
		shift = self.shift
		temp_start_date = system.date.midnight(system.date.parse(self.start_date))
		battery_part_no = system.db.execQuery('KPI/Get/Get_BatteryPartNumber', {'database':g_traceability,'datetime':self.start_date, 'line':line, 'shift':shift}).getColumnAsList(0)
		ovl_std = 0
		std_cycletime = 0
		mold_id = None 
		item_code = None 
		battery_count = len(battery_part_no)
		for b_type in battery_part_no:
			std_cycletime_data =system.db.execQuery('KPI/Get/Get_StdCycleTime',{'line_id':line,'item_code':b_type})
			if std_cycletime_data:
				std_cycletime = std_cycletime_data.getValueAt(0,'cycle_time')
				mold_id = std_cycletime_data.getValueAt(0, 'mold_id')
				item_code = std_cycletime_data.getValueAt(0, 'item_code')
			else:
				std_cycletime = std_cycletime
			ovl_std+=std_cycletime
		if battery_part_no:
			avg= ovl_std/battery_count
		else:
			avg =0
		Previous_Mold_Data =system.db.execQuery('KPI/Get/Get_Previous_Mold',{'Line':line,'Mold':mold_id})
		if Previous_Mold_Data and Previous_Mold_Data.getRowCount() > 0:
			Previous_mold_id = Previous_Mold_Data.getValueAt(0, 'mold_id')	
		else:
			Previous_mold_id = None
		
		return ovl_std, avg, battery_count, std_cycletime,mold_id, item_code,Previous_mold_id

	def assy_mold_id (self, line):
		try:
			battery_path = "KPI/Get/GET_BATTERY_ID"
			params = {
			    'line_number': line,'shiftStart':self.start_date
				}
			
			result = system.db.execScalar(battery_path, params)
			
			battery_id = result
			path = "KPI/Get/GET_MOLD"
			params1 = {
			'battery_id': battery_id
			}
			mold = system.db.execScalar(path, params1)
			mold_id = mold
			return mold_id, battery_id
		except:
		    import sys
		    script_error = sys.exc_info()
#		    method_name = Utility.Constants.methodName
#		    error = Utility.Methods.error_log(method_name, script_error)
		    return 'error'
	###########################################################################
	
	def plate_inv_bfr_cos(self, table_name,production_count,mold_pl_count=100):
		"""
		Formula = plate count - (production count * moldwise plate count)
		"""
		start_date_time = self.start_date
		end_date_time = self.end_date
		path = "KPI/Get/Assy_Plate_Count"
		params = {
		    'startDate': start_date_time,
		    'endDate': end_date_time,
		    'tableName': str(table_name)
		}
		
		try:
		    result = system.db.execQuery(path, params)
		    plate_count = int(result[0][0])
		    
		    plate_inv =plate_count-(production_count*mold_pl_count)
		    return plate_inv
		except:
#		    method_name = Utility.Constants.methodName
#		    error = Utility.Methods.error_log(method_name, script_error)
		    return 0 # error
	###########################################################################
	
	def afr_paste_plate_wt(self, table_name):
		"""
		Formula = plate count - (production count * moldwise plate count)
		"""
		start_date_time = self.start_date
		end_date_time = self.end_date
		path = "KPI/Get/Plp_after_pastePlateWt"
		params = {
		    'startDate': start_date_time,
		    'endDate': end_date_time,
		    'tableName': str(table_name)
		}
		
		try:
			result = system.db.execQuery(path, params) 
			if result:
			    plate_count = (result[0][0])*1000.0
			    
			    return round(plate_count,2)
			return 0 
		except:
#		    method_name = Utility.Constants.methodName
#		    error = Utility.Methods.error_log(method_name, script_error)
		    return 0           
	#########################################################################
	
	def assy_production(self, line):
		"""
		Formula: To be implemented
		"""
		sec = 0 
		start_date_time = self.start_date
		end_date_time = self.end_date
		shift = self.shift
		path = "KPI/Get/Assy_Production"
		params = {
		'database':g_traceability,
		    'startDate': start_date_time,
		    'shift': shift, 
		    'line': line
		    
		}
		result = system.db.execQuery(path, params)
		if result:
			result = result.getValueAt(0,0)
			s_path = 'ABD2/Assembly/Get_Scanned_rejects'
			params= { 'date': self.start_date ,
					'shift': self.shift ,
					'linekey': line }
			scanned_rejects = system.db.execQuery(s_path, params).getValueAt(0,0)
			if scanned_rejects:
				result_out = result - scanned_rejects
			else:
				result_out = result
		else:
			result_out = 0
		return result_out
	###############################################################################
	def assy_production_lost(self,table_name):
	    query = 'KPI/BreakdownTracker/Get_ProductionLost'
	    ds = system.db.execQuery(query,{'tableName':table_name,'shiftStart':self.start_date})
	    if ds:
	    	return ds[0][0],ds[0][1]
	    else:
	    	return 0 ,0
	    
	###############################################################################
	def rejectionCount(self, line_id):
		shift_start = self.start_date 
		shift_end = self.end_date
		shift = self.shift
		path = "KPI/Rejection/Get_RejectionCount_Rev1"
		params = {'lineid' :line_id, 
				'shiftStart': shift_start,
				'shiftEnd': shift_end,
				'shift':shift}
		result = system.db.execQuery(path, params)
		new_dict = {}
		pyData = result #system.dataset.toPyDataSet(result)
		for i in pyData:
			new_dict[i[1]] = i[0]
		return new_dict
	
	#######################f
	def scaled_planned_downtime(self,time_difference_global):
		"""
		Formula : for planned downtime to calculate avaialibilty 
		
		(Elapse_time / Total_Shifttime ) * No_scheduled_downtime
		
		time_difference_global = system.date.secondsBetween(Utility.Date.parseDate(self.start_date), Utility.Date.parseDate(self.end_date))
		"""
		total_shifttime = system.date.minutesBetween(system.date.parse(self.start_date), system.date.parse(self.shift_end_date))
		planned_downtme = 0
		return planned_downtme
	
	
	def plp_kpi(self, standard_cycle_time = 22,shift_tag = 'Edge Nodes/AREML'):
	    """
	    Function: plp_kpi
	
	    Calculates and writes KPIs (OEE, Performance, Quality, Availability, Uptime, and Production)
	    for Plate Preparation (PLP) lines and the overall PLP section.
	
	    Returns:
	        None"""

	    plp_base_line_id = 'ABD2_BW{line}'  # PLP line identifier
	    plp_base_tag_path = '[default]{shift_tag}/ABD2/P02/SEC01/SUBSEC02/L0{line_no}'  
	
	    ovl_tags = [
	        '[default]{shift_tag}/ABD2/P02/SEC01/kpi_sec_oee',
	        '[default]{shift_tag}/ABD2/P02/SEC01/kpi_sec_performance',
	        '[default]{shift_tag}/ABD2/P02/SEC01/kpi_sec_quality',
	        '[default]{shift_tag}/ABD2/P02/SEC01/kpi_sec_availability',
	        '[default]{shift_tag}/ABD2/P02/SEC01/kpi_sec_uptime'
	    ]
	    
	    
#	    #put_obj = ABD2.KPI.Put.Production(self.end_date)
#	
	    subsec_production = 0
	    no_line = 4
	    ovl_plp_availability = 0.0
	    ovl_plp_quality = 0
	    ovl_plp_uptime = 0.0
	    ovl_plp_cycletime = 0.0
	    ovl_plp_actualCount = 0
	    ovl_plp_rejectionCount = 0
	    
	    for line in range(1, no_line + 1):
	        plp_tag_path = plp_base_tag_path.format(shift_tag=shift_tag,line_no=line - 1)
	        plp_line_id = plp_base_line_id.format(line=line)
	        
	        # --- Availability ---
	        plp_avail_path = plp_tag_path + '/kpi_line_availability'
	        plp_availabletime_path = plp_tag_path + '/kpi_line_availabletime'
	        plp_runtime_path = plp_tag_path + '/kpi_line_runtime'
	        plp_availability,plp_availabletime,plp_runtime = self.availability_bwx(line)
	        ovl_plp_availability += plp_availability
	        
	        # --- Uptime ---
	        plp_uptime_path = plp_tag_path + '/kpi_line_uptime'
	        plp_uptime = plp_availability  #self.Uptime_BWx(plp_line_id)
	        ovl_plp_uptime = float(ovl_plp_uptime) + float(plp_uptime)	        
	        
	        # --- Quality ---
	        plp_quality_path = plp_tag_path + '/kpi_line_quality'
	        plp_actualCount,plp_rejectionCount,plp_quality = self.quality_bwx(line)
	        ovl_plp_quality += plp_quality
	        
	        # --- Production ---
	        plp_prod_path = plp_tag_path + '/kpi_line_production'
	        plp_production = plp_actualCount #self.plp_production(line)
	        subsec_production += plp_production
	       
	       # --- After paste plate weight ---
#	        after_paste_pw = self.afr_paste_plate_wt(plp_line_id)
#	        #put_obj.put_after_paste_plate_wt(plp_line_id, after_paste_pw)
	        # --- ASG cycle time ---
#	        plp_cycle_time = self.asg_cycle_time(plp_line_id)
	
	        # --- Plate type ---
#	        plate_data = self.plp_bwx_platetype(line)
#	        plate_type = plate_data[0]
#	        bunch_qty = plate_data[1]
#	        print "platetype: ", plate_type
#	        print "bunch_qty: ", bunch_qty
	
	        # --- Standard cycle time and target production ---
	        plp_trg_production_path = plp_tag_path + '/kpi_line_trgproduction'
#	        data = self.plp_bwx_std_cycletime(line, plate_type)
#	        std_cycle_time = data[0]
#	        target_production = data[1]
	
	        # --- Performance ---
#	        if bunch_qty is not None and std_cycle_time is not None:
#	            standard_cycle_time = bunch_qty * float(std_cycle_time or 0)
#	        else:
#	            standard_cycle_time = 0.0
#	        plp_performance, p_cycletime = self.performance_bwx(plp_line_id, standard_cycle_time)
#	        ovl_plp_cycletime += p_cycletime
	        plp_performance = 0
	        plp_performance_path = plp_tag_path + '/kpi_line_performance'
	
	        # --- OEE ---
	        plp_oee_path = plp_tag_path + '/kpi_line_oee'
	        plp_oee = plp_availability * plp_performance * plp_quality
	
	        # --- Insert into KPI value table ---
#	        #put_obj.putUptime_BWx(plp_line_id, plp_uptime)
#	        #put_obj.putPerformance_BWx(plp_line_id, plp_performance) 
#	        #put_obj.putAvailability_BWx(plp_line_id, plp_availability)
#	        #put_obj.putQuality_BWx(plp_line_id, plp_quality)
#	        #put_obj.putOEE_BWx(plp_line_id, plp_oee)
#	        #put_obj.putProduction_Plp(plp_line_id, plp_production)
#	        #put_obj.put_plp_cycle_time(plp_line_id, plp_cycle_time)
#	
	        # --- Write line-level KPIs to tags ---
	        system.tag.writeBlocking(
	            [plp_uptime_path, plp_performance_path, plp_avail_path,
	             plp_quality_path, plp_oee_path, plp_prod_path,plp_availabletime_path,plp_runtime_path], # plp_trg_production_path],
	            [plp_uptime, plp_performance, plp_availability,
	             plp_quality, plp_oee, plp_production,plp_availabletime,plp_runtime] #target_production]
	        )
	        
	
	        # --- NEW: BWX Machine Status Updates (dynamic) ---
	        # Automatically map: BW1 -> L00, BW2 -> L01, BW3 -> L02, ...
#	        bwx_line_id = 'ABD2_BW{}'.format(line)
#	        bwx_tag_line = "L0{}".format(line - 1)  # BW1->L00, BW2->L01, ...
#	        bwx_tag_path = '[default]Edge Nodes/AREML/ABD2/P02/SEC01/SUBSEC02/{}'.format(bwx_tag_line)
#	        machine_status_tag = bwx_tag_path + '/kpi_line_machine_status'
#	
#	        try:
#	            status = self.downtime_Bwx(bwx_line_id)
#	        except Exception as e:
#	            print "Error getting downtime for {}: {}".format(bwx_line_id, e)
#	            status = "Unknown"
#	
#	        try:
#	            system.tag.writeBlocking([machine_status_tag], [status])
#	            print "BWX Status Written:", bwx_line_id, " -> ", status
#	        except Exception as e:
#	            print "Tag write failed:", machine_status_tag, e
	###############################################################################
	
	
	
	def pasting_kpi(self, standard_cycle_time = 22, sectionKey = 1, subSectionKey = 2, shift_tag = 'Edge Nodes/AREML'):
	    """
	 	Function: plp_kpi
	
	    Calculates and writes KPIs (OEE, Performance, Quality, Availability, Uptime, and Production)
	    for Plate Preparation (PLP) lines and the overall PLP section.
	
	    Returns:
	        None"""

	    pasting_base_line_id = 'ABD2_BW{line}'  
	    pasting_base_tag_path = '[default]{shift_tag}/ABD2/P02/SEC01/SUBSEC02/L0{line_no}'
	
	    ovl_pasting_tags = [
	        '[default]{}/ABD2/P02/SEC01/SUBSEC02/kpi_subsec_oee'.format(shift_tag),
	        '[default]{}/ABD2/P02/SEC01/SUBSEC02/kpi_subsec_performance'.format(shift_tag),
	        '[default]{}/ABD2/P02/SEC01/SUBSEC02/kpi_subsec_quality'.format(shift_tag),
	        '[default]{}/ABD2/P02/SEC01/SUBSEC02/kpi_subsec_availability'.format(shift_tag)
        ]
	    
	    subsec_production = 0
	    no_line = 4
	    ovl_pasting_availability = 0.0
	    ovl_pasting_availableTime = 0.0
	    ovl_pasting_runtime = 0.0
	    ovl_pasting_quality = 0
	    ovl_pasting_uptime = 0.0
	    ovl_pasting_cycletime = 0.0
	    ovl_pasting_actualCount = 0
	    ovl_pasting_rejectionCount = 0
	    ovl_pasting_actualPPM = 0
	    ovl_pasting_targetPPM = 0
	    ovl_pasting_targetProduction = 0
	    ovl_pasting_performance = 0.0
	    ovl_pasting_oee = 0.0
	    
	        
	    
	    for line in range(1, no_line + 1):
	        pasting_tag_path = pasting_base_tag_path.format(shift_tag=shift_tag,line_no=line - 1)
	        pasting_line_id = pasting_base_line_id.format(line=line)
	        
	        # --- Availability ---
	        shift = self.shift
	        shift_date = system.date.parse(self.start_date)
	        if self.shift == 'A':
	        	action_date = system.date.addDays(system.date.midnight(shift_date), -1)
	        else:
	        	action_date = system.date.midnight(shift_date)

	        scheduled_planned_downtime = self.scheduled_planned_downtime_lx(line,sectionKey,subSectionKey)

	        pasting_scheduled_downtime_path = pasting_tag_path + '/kpi_scheduled_downtime'
	        
	        pasting_avail_path = pasting_tag_path + '/kpi_line_availability'
	        pasting_availabletime_path = pasting_tag_path + '/kpi_line_availabletime'
	        pasting_runtime_path = pasting_tag_path + '/kpi_line_runtime'
	        pasting_availability,pasting_availabletime,pasting_runtime = self.availability_bwx(line, action_date, sectionKey, subSectionKey)
	        ovl_pasting_availability += pasting_availability
	        ovl_pasting_runtime += pasting_runtime
	        ovl_pasting_availableTime += pasting_availabletime
	        
	        # --- Uptime ---
	        pasting_uptime_path = pasting_tag_path + '/kpi_line_uptime'
	        pasting_uptime = pasting_availability
	        ovl_pasting_uptime = float(ovl_pasting_uptime) + float(pasting_uptime)
	        
	        # --- Quality ---
	        pasting_quality_path = pasting_tag_path + '/kpi_line_quality'
	        pasting_rejectionCount_path = pasting_tag_path + '/kpi_line_rejectioncount'
	        pasting_actualCount,pasting_rejectionCount,pasting_quality = self.quality_bwx(line)
	        ovl_pasting_quality += pasting_quality
	        ovl_pasting_actualCount += pasting_actualCount
	        ovl_pasting_rejectionCount += pasting_rejectionCount	        
	        
	        # --- Production ---
	        pasting_prod_path = pasting_tag_path + '/kpi_line_production'
	        pasting_production = pasting_actualCount 
	        subsec_production += pasting_production
	        
	        # --- Performance ---
#	        
	        pasting_performance_data = self.performance_bwx(line, processName='Catcher')
	        pasting_performance = pasting_performance_data.get('PR_Percentage',1)
	        
	        pasting_actualPPM = pasting_performance_data.get('ActualPPM',0)
	        pasting_targetPPM = pasting_performance_data.get('TargetPPM',0)
	        pasting_PPMCount = pasting_performance_data.get('TotalMinutes',0)
	        pasting_targetProduction = int(pasting_performance_data.get('Target_production',0))
	        
	        
	        pasting_trg_production_path = pasting_tag_path + '/kpi_line_trgproduction'
	        pasting_stdppm_path = pasting_tag_path + '/kpi_line_stdppm'
	        pasting_actualppm_path = pasting_tag_path + '/kpi_line_actualppm'
	        pasting_ppmcount_path = pasting_tag_path + '/kpi_line_ppmcount'
	        pasting_performance_path = pasting_tag_path + '/kpi_line_performance'
	        
	        ovl_pasting_targetPPM += pasting_targetPPM
	        ovl_pasting_actualPPM += pasting_actualPPM
	        ovl_pasting_targetProduction += pasting_targetProduction	        
	
	        # --- OEE ---
	        pasting_oee_path = pasting_tag_path + '/kpi_line_oee'
	        pasting_oee = pasting_availability * pasting_performance * pasting_quality
	        
	        # --- Write line-level KPIs to tags ---
	        
	        #return pasting_uptime, pasting_performance, pasting_availability,pasting_quality, pasting_oee, pasting_production, pasting_targetProduction,pasting_availabletime,pasting_runtime
	        
	        
	        system.tag.writeBlocking(
	            [pasting_uptime_path, pasting_performance_path, pasting_avail_path,pasting_scheduled_downtime_path,
	             pasting_quality_path, pasting_oee_path, pasting_prod_path, pasting_trg_production_path,pasting_availabletime_path,pasting_runtime_path,pasting_rejectionCount_path,pasting_stdppm_path,pasting_actualppm_path,pasting_ppmcount_path],
	            [pasting_uptime, pasting_performance, pasting_availability,scheduled_planned_downtime,
	             pasting_quality, pasting_oee, pasting_production, pasting_targetProduction,pasting_availabletime,pasting_runtime,pasting_rejectionCount,pasting_targetPPM,pasting_actualPPM,pasting_PPMCount]
	        )
	        
	        # Inserting data into the hourly table
	        try:
	        	path = 'ABD2/Plate_Prep/Insert_HourlyData'
	        	params = {
	        		'section': 1,
	        		'subSection':2,
	        		'line': "Line_0{}".format(line),
	        		'targetProduction': pasting_targetProduction,
	        		'shift':self.shift,
	        		'actualProduction':pasting_production,
	        		'actionDate':self.start_date
	        	}
	        	system.db.execUpdate(path, params)
        	except Exception as e:
        		print e

	    ovl_pasting_quality = round((float(ovl_pasting_actualCount)/float(ovl_pasting_actualCount+ovl_pasting_rejectionCount)),4)
	    ovl_pasting_availability = round((ovl_pasting_availableTime/ovl_pasting_runtime),4)
	    ovl_pasting_performance = round((ovl_pasting_actualPPM /ovl_pasting_targetPPM),4)
	    ovl_pasting_oee = round((ovl_pasting_availability*ovl_pasting_performance*ovl_pasting_quality),4)
	    
	    
	    system.tag.writeBlocking(
            ovl_pasting_tags,
            [
	            ovl_pasting_oee,
	            ovl_pasting_performance,
	            ovl_pasting_quality,
	            ovl_pasting_availability
            ]
        )	    

	def assy_kpi(self, no_line=8,shift_tag = 'Edge Nodes/AREML', sectionKey = 2, subSectionKey = None):
		"""
		Calculates and writes assembly line KPIs for multiple lines ( deafulted to 8 lines)
		
		Parameters: 
			no_line: number of assembly line.
		Return:
			None
		"""
		total_shift_time = 28800
		asy_base_line_id = 'ABD2_L{line}_COS'  # assembly
		asy_base_bms_line_id = 'ABD2_L{line}_BMS'  # assembly BMS
		asy_base_tag_path = '[default]{shift_tag}/ABD2/P02/SEC02/L0{line_no}'  # linelevel
		
		current_time = system.date.toMillis(system.date.now())
		
		path = '[default]{shift_tag}/ABD2/P02'  # plant level
		ovl_tags_base = [
		    '[default]{shift_tag}/ABD2/P02/SEC02/kpi_sec_oee',
		    '[default]{shift_tag}/ABD2/P02/SEC02/kpi_sec_performance',
		    '[default]{shift_tag}/ABD2/P02/SEC02/kpi_sec_quality',
		    '[default]{shift_tag}/ABD2/P02/SEC02/kpi_sec_availability',
		    '[default]{shift_tag}/ABD2/P02/SEC02/kpi_sec_uptime',
		    '[default]{shift_tag}/ABD2/P02/SEC02/kpi_sec_production',
		    '[default]{shift_tag}/ABD2/P02/SEC02/kpi_sec_trgproduction',
		    '[default]{shift_tag}/ABD2/P02/SEC02/kpi_sec_avg_std_cycle_time',
		    '[default]{shift_tag}/ABD2/P02/SEC02/kpi_sec_cycle_count'
#		    '[default]{shift_tag}/ABD2/P02//SEC02/kpi_sec_cos_cycle_time
		]
		ovl_tags = [item.format(shift_tag = shift_tag) for item in ovl_tags_base]
		# assembly accumulators
		la_uptime = 0
		la_availability = 0
		la_quality = 0
		la_reject_count = 0
		la_performance = 0
		la_production = 0
		la_trgproduction = 0
		
		asy_cycletime = 0
		asy_std_cycletime = 0
		asy_total_cycle_count = 0
		total_std_battery_count = 0
		assy_target_production = 0
		total_reject_count = 0
		
#		#put_obj = ABD2.KPI.Put.Production(self.end_date)
		tag_paths =[]
		tag_values = []
		sec_prod = 0
		sec_trgproduction = 0
#		logger = system.util.getLogger('get_assy_kpi')
		
		time_difference = system.date.secondsBetween(Utility.Date.parseDate(self.start_date), Utility.Date.parseDate(self.end_date))
		time_difference_global = system.date.secondsBetween(Utility.Date.parseDate(self.start_date), Utility.Date.parseDate(self.end_date))
		
		la_runtime = 0   # initialize accumulator
#		la_cycletime = 0 #old
		la_avilabletime = 0
		downtime = 0
		uptime = 0
		availability = 0
		for line in range(1, no_line + 1):
#			print line
			ovl_std_cycletime, avg_std_cycle_time, std_battery_count, std_cycletime,current_mold, current_battery_id,Previous_mold = self.assy_std_cycletime(line)
			asy_std_cycletime += ovl_std_cycletime
			total_std_battery_count += std_battery_count
			
			
			asy_tag_path = asy_base_tag_path.format(line_no=line - 1, shift_tag = shift_tag)
			asy_line_id = asy_base_line_id.format(line=line)
			asy_bms_line_id = asy_base_bms_line_id.format(line=line)
			
			scheduled_planned_downtime = self.scheduled_planned_downtime_lx(line, sectionKey, subSectionKey)
			
			performance, a_cycletime, a_total_count, avg_cycletime = self.Performance_Lx_COS(asy_line_id, avg_std_cycle_time)
			
			asy_cycletime += a_cycletime
			
			asy_total_cycle_count += a_total_count
			la_performance += performance
			line_id = int(asy_line_id.split('_')[1].replace('L', ''))
			
			
#			now = system.date.now()
#			hour = system.date.getHour24(now)
#			minute = system.date.getMinute(now)
#			
#			current_minutes = hour * 60 + minute
#			
#			# Shift boundaries
#			shift_A_start = 6 * 60 + 10    # 06:10
#			shift_B_start = 14 * 60 + 10   # 14:10
#			shift_C_start = 22 * 60 + 10   # 22:10
			
			shift = self.shift
			shift_date = system.date.parse(self.start_date)
			if self.shift == 'A':
			    
			    action_date = system.date.addDays(system.date.midnight(shift_date), -1)
			
			else:
			    
			    action_date = system.date.midnight(shift_date)
			    
			
			No_Scheduled_Downtime_ds = system.db.execQuery(
			    'KPI/Get/Get_Planned_Schedule_Rev1',
			    {'Line': line_id, 'Shift':shift, 'actionDate':action_date, 'SectionKey' : sectionKey, 'SubSectionKey' : subSectionKey}
			)
			if No_Scheduled_Downtime_ds.getRowCount() > 0 and No_Scheduled_Downtime_ds[0][0]:
			    			    No_Scheduled_Downtime = (No_Scheduled_Downtime_ds[0][0] *60.0)
			
			else:
			    No_Scheduled_Downtime = 0
			Runtime = time_difference_global *(1- (No_Scheduled_Downtime/28800))  ### Scaled the No schedule to Elapsed time ####
			
#			la_runtime = 0   # initialize accumulator
#			la_cycletime = 0
			la_runtime += (Runtime or 0)
			
			# availability
#			availability = self.Availability_Lx_COS(asy_line_id)
			if time_difference_global>0 and Runtime>0: #and a_cycletime!= None 
				# Query to all downtime from the Downtime tracker.
				totalDowntime = system.db.execQuery(
				    'KPI/BreakdownTracker/Get_All_Downtime',
				    {'Line': line_id + 4, 'Shift':shift, 'ShiftStart':self.start_date, 'ShiftEnd':self.end_date, 'SectionKey' : sectionKey, 'SubSectionKey' : subSectionKey}
				)
				totalDowntime = totalDowntime.getValueAt(0, "TotalDowntimeMinutes") 
				if totalDowntime is None:
				    totalDowntime = 0
				availableTime = time_difference_global - (totalDowntime * 60)
				availability = round(availableTime/Runtime,4)
				uptime = availableTime/time_difference_global
#				print uptime
				#uptime = a_cycletime/time_difference_global
				
			else:
				availableTime = 0
				availability = 0
				uptime = 0
				totalDowntime = 0
#			la_cycletime += (a_cycletime or 0)#old
			la_avilabletime += (availableTime or 0)
			la_uptime += uptime
			
#			#put_obj.putAvailability_Lx_COS(asy_line_id, availability)
			
			# quality
			
#			quality = self.quality_lx_cos(asy_line_id)
			quality, total_reject_count = self.quality_lx_cos(asy_line_id,line)
#			quality = self.quality_lx_cos(asy_line_id,line)
#			print "Line : Quality " , quality ,"Line",line
			la_quality += quality
			la_reject_count += total_reject_count
			
#			#put_obj.putQuality_Lx_COS(asy_line_id, quality)
			
			# machine Status
			machine_data = system.db.execQuery('KPI/Get/Get_Machine_status_Assy_new',{'tableName':asy_line_id,'shiftStart':self.start_date})
#			machine_data = system.db.execQuery('KPI/Get/Machine_Status_Assy',{'tableName':asy_line_id,'shiftStart':self.start_date})
			present_status = str(system.tag.read(asy_tag_path + '/kpi_line_status').value)
			if machine_data:
				machine_status = machine_data[0][0]   # machine_data[0][2] OLDER SCRIPT WILL BE REMOVED 
				if machine_status == 'Down' and present_status!='Down':
					downtime_initiated = machine_data[0][1]
					system.tag.writeAsync(asy_tag_path + '/downtime_start_time',downtime_initiated)
#					system.util.invokeAsynchronous(Utility.Mtalkz.send_status, [line,downtime_initiated])
	#				Utility.Mtalkz.send_status(line,downtime_initiated)
			else:
				machine_status = system.tag.read(asy_tag_path + '/kpi_line_status').value
#			logger.info(str(machine_status))
			
			# Target Production
#			time_difference = system.date.secondsBetween(Utility.Date.parseDate(self.start_date), Utility.Date.parseDate(self.end_date))
			if avg_std_cycle_time > 0:
				mul_factor = time_difference*(total_shift_time - (scheduled_planned_downtime*60))/total_shift_time
				assy_target_production = round(mul_factor / avg_std_cycle_time)
				
			else:
			    assy_target_production = 0
#			#put_obj.putTrgProduction_Assy(asy_line_id, assy_target_production)
			la_trgproduction += assy_target_production
			sec_trgproduction += assy_target_production
			
			# oee
			oee = availability * performance * quality
#			#put_obj.putOEE_Lx_COS(asy_line_id, oee)
			
			# production
			asy_prod = self.assy_production(line)
#			#put_obj.putProduction_Assy(asy_line_id, asy_prod)
			la_production += asy_prod
			sec_prod += asy_prod
			
			#Calcualation for Avg CT.
			avg_cycletime = availableTime / asy_prod if availableTime > 0 and asy_prod > 0 else 0
			
			#Calculation of PR.
			performance = avg_std_cycle_time / avg_cycletime if avg_cycletime > 0 and avg_std_cycle_time > 0 else 0
			
			
			# current Mold type
			#		    current_mold,current_battery_id = self.assy_mold_id(line)
#			#put_obj.put_MoldID_Assy(asy_line_id, current_mold)
#			#put_obj.put_BatteryID_Assy(asy_line_id, current_battery_id)
			
			# Average Cycle Time
#			#put_obj.put_cos_cycletime_assy(asy_line_id, avg_cycletime)
			
			# Plate Inventory Before Cos
			
			###### Temperorly disabled by Sid 05/11/2025 ###################
#			plate_inv_bfr_cos_val = self.plate_inv_bfr_cos(asy_bms_line_id, asy_prod, 1)
#			#put_obj.put_plateinv_bfr_cos(asy_line_id, plate_inv_bfr_cos_val)
			
			
			
			# assembly_production_lost 
			prod_lost_temp,recorded_downtime_sec = self.assy_production_lost(asy_line_id)
			prod_lost = prod_lost_temp if prod_lost_temp else 0
			recorded_downtime = recorded_downtime_sec/60.0 if recorded_downtime_sec else 0.0 
#			#put_obj.putProductionLost_Assy(asy_line_id, prod_lost)
			
			#assembly_recorded_microstopage
			micro_stopage = 0 if (totalDowntime - recorded_downtime)< 0 else (totalDowntime - recorded_downtime)
			
			#assembly_micro_production_lost 
			if avg_std_cycle_time > 0:
				micro_prod_lost = (micro_stopage*60.0)/avg_std_cycle_time
			else:
				micro_prod_lost = 0
			# rejection Count 
			rejection_count = self.rejectionCount(asy_line_id)
			group_rejection = rejection_count.get('Group') if rejection_count.get('Group') else 0
			duf_rejection = rejection_count.get('DUF') if rejection_count.get('DUF') else 0
			plate_rejection = rejection_count.get('+ve Plate') if rejection_count.get('+ve Plate') else 0
			plate_nve_rejection = rejection_count.get('-ve Plate') if rejection_count.get('-ve Plate') else 0
			
			# tag write
			asy_uptime_path = asy_tag_path + '/kpi_line_uptime'
			asy_performance_path = asy_tag_path + '/kpi_line_performance'
			asy_avail_path = asy_tag_path + '/kpi_line_availability'
			asy_quality_path = asy_tag_path + '/kpi_line_quality'
			asy_oee_path = asy_tag_path + '/kpi_line_oee'
			asy_prod_path = asy_tag_path + '/kpi_line_production'
			asy_trgproduction_path = asy_tag_path + '/kpi_line_trgproduction'
			asy_moldid_path = asy_tag_path + '/kpi_line_currentmold'
			asy_cycletime_path = asy_tag_path + '/kpi_line_cos_cycle_time'
			asy_plateinv_bfr_cos_path = asy_tag_path + '/kpi_line_plate_inv_before_cos'
			asy_line_status = asy_tag_path + '/kpi_line_status'
			asy_downtime_path = asy_tag_path + '/kpi_line_downtime'
			asy_std_cycletime_path = asy_tag_path + '/kpi_line_std_cycletime'
			asy_production_lost_path = asy_tag_path + '/kpi_line_production_lost'
			asy_recorded_dt_path = asy_tag_path + '/kpi_recorded_downtime'
			asy_microstopage_path = asy_tag_path + '/kpi_recorded_microstoppage'
			asy_microprod_tag_path = asy_tag_path + '/kpi_line_micro_prod_lost'
			asy_group_rejection_count_tagpath = asy_tag_path + '/kpi_line_group_rejection_count'
			asy_duf_rejection_count_tagpath = asy_tag_path + '/kpi_line_duf_rejection_count'
			asy_plates_rejection_count_tagpath = asy_tag_path + '/kpi_line_pve_plates_rejection_count'
			asy_planned_downtime_lx_tagpath = asy_tag_path + '/kpi_scheduled_downtime'
			asy_plates_nve_rejection_count_tagpath = asy_tag_path + '/kpi_line_nve_plates_rejection_count'
			asy_sum_of_cycle_time=asy_tag_path +'/kpi_line_total_cycle_time'
			asy_runtime=asy_tag_path+'/kpi_line_runtime'
			asy_previousmold=asy_tag_path +'/kpi_line_previousmold'
			asy_cycle_count=asy_tag_path +'/kpi_line_cycle_count'
			asy_bottleneck_cycletime = asy_tag_path + '/kpi_line_bottleneck_cycletime'
			asy_total_availabletime = asy_tag_path + '/kpi_line_total_availabletime'

#			system.tag.writeBlocking(
#			    [asy_uptime_path, asy_performance_path, asy_avail_path, asy_quality_path,
#			     asy_oee_path, asy_prod_path, asy_trgproduction_path, asy_moldid_path,
#			     asy_cycletime_path, asy_line_status,asy_downtime_path,
#			     asy_std_cycletime_path, asy_production_lost_path,asy_recorded_dt_path,
#			     asy_microstopage_path, asy_microprod_tag_path, asy_group_rejection_count_tagpath, 
#			     asy_duf_rejection_count_tagpath, asy_plates_rejection_count_tagpath, asy_planned_downtime_lx_tagpath,asy_plates_nve_rejection_count_tagpath],
#			    [uptime, performance, availability, quality, oee, asy_prod,
#			     assy_target_production, current_mold, avg_cycletime, machine_status, downtime,std_cycletime, prod_lost, recorded_downtime,
#			     micro_stopage, micro_prod_lost, group_rejection, duf_rejection, plate_rejection, scheduled_planned_downtime,plate_nve_rejection]
#			)

			
			system.tag.writeBlocking(
			    [asy_uptime_path, asy_performance_path, asy_avail_path, asy_quality_path, asy_oee_path,
			     asy_prod_path, asy_trgproduction_path, asy_moldid_path,
			     asy_cycletime_path, asy_downtime_path,
			     asy_std_cycletime_path, asy_production_lost_path, asy_recorded_dt_path,
			     asy_microstopage_path, asy_microprod_tag_path, asy_group_rejection_count_tagpath, 
			     asy_duf_rejection_count_tagpath, asy_plates_rejection_count_tagpath, asy_planned_downtime_lx_tagpath,asy_plates_nve_rejection_count_tagpath,asy_sum_of_cycle_time,asy_runtime,asy_previousmold,asy_cycle_count,asy_bottleneck_cycletime, asy_total_availabletime],
			    [uptime, performance, availability, quality , oee, asy_prod,
			     assy_target_production, current_mold, avg_cycletime, totalDowntime, avg_std_cycle_time, prod_lost, recorded_downtime,
			     micro_stopage, micro_prod_lost, group_rejection, duf_rejection, plate_rejection, scheduled_planned_downtime,plate_nve_rejection,a_cycletime,Runtime,Previous_mold,a_total_count,std_cycletime, availableTime]
			)

# (done to have the updated time for the tag) not in use right now! - akash

#			try:
#				
#				paths = [
#				asy_uptime_path,
#				asy_performance_path,
#				asy_avail_path,
#				asy_quality_path,
#				asy_oee_path,
#				asy_prod_path,
#				asy_trgproduction_path,
#				asy_moldid_path,
#				asy_cycletime_path,
#				asy_downtime_path,
#				asy_std_cycletime_path,
#				asy_production_lost_path,
#				asy_recorded_dt_path,
#				asy_microstopage_path,
#				asy_microprod_tag_path,
#				asy_group_rejection_count_tagpath,
#				asy_duf_rejection_count_tagpath,
#				asy_plates_rejection_count_tagpath,
#				asy_planned_downtime_lx_tagpath,
#				asy_plates_nve_rejection_count_tagpath,
#				asy_sum_of_cycle_time,
#				asy_runtime]
#				
#				for fullPath in paths:
#				
#				    splitPath = fullPath.rsplit("/",1)
#				    basePath = splitPath[0]
#				    tagName = splitPath[1]
#				
#				    config = [{
#				        "name": tagName,
#				        "documentation": current_time
#				    }]
#				
#				    system.tag.configure(basePath, config, "m")
#			except Exception as e:
#			    system.util.getLogger("DocUpdate").warn("Skipping tag: " + str(fullPath) + " Error: " + str(e))
			
			
			#removed quality tag writing asy_quality_path : quality
		
		# section assembly summary
		asy_line_id = 'P02_SEC02'
		if total_std_battery_count and asy_total_cycle_count != 0:
			sec_avg_std_cycle_time = round(asy_std_cycletime / total_std_battery_count, 2)
			sec_avg_cycle_time = round(la_avilabletime / sec_prod, 4)
			a_performance = round(sec_avg_std_cycle_time / sec_avg_cycle_time, 4)  # Round value changed to 4  from 2 - Avin
		else:
			sec_avg_std_cycle_time = 0
			sec_avg_cycle_time = 0
			a_performance = 0
#		#put_obj.putPerformance_Lx_COS(asy_line_id, a_performance)
#		la_availability = (la_cycletime/la_runtime)
#		a_availability = round(la_availability / no_line, 2)
		a_availability = round(la_avilabletime/la_runtime,4)

#		#put_obj.putAvailability_Lx_COS(asy_line_id, a_availability)
		a_quality = round((sec_prod - la_reject_count) / float(sec_prod), 4)
#		a_quality = round(la_quality / no_line, 2)
#		print la_quality
	
#		#put_obj.putQuality_Lx_COS(asy_line_id, a_quality)
#		a_uptime = round(la_avilabletime / (time_difference_global * no_line), 4)
		a_uptime = round(la_uptime / no_line, 2)
#		#put_obj.putuptime_lx_cos(asy_line_id, a_uptime)
		
		a_production = sec_prod
#		#put_obj.putProduction_Assy(asy_line_id, a_production)
		
#		#put_obj.putTrgProduction_Assy(asy_line_id, sec_trgproduction)
		
		asy_oee = a_performance * a_quality * a_availability
#		print "Sec Availitbility:" ,a_availability
#		print "Sec Performance" , a_performance
#		print "Sec Quality" , a_quality		
#		print "Sec OEE" , asy_oee
		#put_obj.putOEE_Assy(asy_line_id,asy_oee)
		
		values = [asy_oee, a_performance, a_quality, a_availability, a_uptime, a_production, sec_trgproduction,sec_avg_std_cycle_time, asy_total_cycle_count]
#		values = [asy_oee, a_performance, a_availability, a_uptime, a_production, sec_trgproduction, sec_avg_std_cycle_time]
		system.tag.writeBlocking(ovl_tags, values)
		
		try:
			
#			paths = [
#			asy_oee,
#			a_performance,
#			a_availability,
#			a_uptime,
#			a_production,
#			sec_trgproduction,
#			sec_avg_std_cycle_time
#			]
			
			for fullPath in ovl_tags:
			
			    splitPath = fullPath.rsplit("/",1)
			    basePath = splitPath[0]
			    tagName = splitPath[1]
			
			    config = [{
			        "name": tagName,
			        "documentation": current_time
			    }]
			
			    system.tag.configure(basePath, config, "m")
		except Exception as e:
		    system.util.getLogger("DocUpdate").warn("Skipping tag: " + str(fullPath) + " Error: " + str(e))
	def assy_production_pasting(self, line):
		"""
		Returns target production for Catcher process.
		
		Line mapping:
		1 -> Line 03
		2 -> Line 05
		3 -> Line 06
		4 -> Line 07
		"""
		
		line_mapping = {
			1: 'Line 01',
			2: 'Line 02',
			3: 'Line 03',
			4: 'Line 04'
		}
		
		try:
			line_num = int(line)
		except:
			return 0
		
		if line_num not in line_mapping:
			return 0
		
		path = "KPI/Get/Assy_Production_Pasting"
		
		params = {
			'startDate': self.start_date,
			'shift': self.shift,
			'line': line_mapping[line_num]
		}
		
		result = system.db.execQuery(path, params)
		
		if result and result.getRowCount() > 0:
			target = result.getValueAt(0, 0)
			
			if target is None:
				target = 0
		else:
			target = 0
		
		return target
	def assy_trg_production(self, line):
		"""
		Returns target production for Catcher process.
		
		Line mapping:
		1 -> Line 03
		2 -> Line 05
		3 -> Line 06
		4 -> Line 07
		"""
		
		line_mapping = {
			1: 'Line 01',
			2: 'Line 02',
			3: 'Line 03',
			4: 'Line 04'
		}
		
		try:
			line_num = int(line)
		except:
			return 0
		
		if line_num not in line_mapping:
			return 0
		
		path = "KPI/Get/Assy_Trg_Production"
		
		params = {
			'startDate': self.start_date,
			'shift': self.shift,
			'line': line_mapping[line_num]
		}
		
		result = system.db.execQuery(path, params)
		
		if result and result.getRowCount() > 0:
			target = result.getValueAt(0, 0)
			
			if target is None:
				target = 0
		else:
			target = 0
		
		return target
	def assy_downtime(self, line):
		"""
		Returns total downtime and micro stoppage in minutes
		for Catcher process.
		"""
	
		line_mapping = {
			1: 'Line 01',
			2: 'Line 02',
			3: 'Line 03',
			4: 'Line 04'
		}
	
		try:
			line_num = int(line)
		except:
			return [0, 0]
	
		if line_num not in line_mapping:
			return [0, 0]
	
		path = "KPI/Get/Assy_Downtime"
	
		params = {
			'startDate': self.start_date,
			'shift': self.shift,
			'line': line_mapping[line_num]
		}
	
		result = system.db.execQuery(path, params)
	
		if result and result.getRowCount() > 0:
			total_downtime = result.getValueAt(0, 0)
			micro_stoppage = result.getValueAt(0, 1)
	
			if total_downtime is None:
				total_downtime = 0
	
			if micro_stoppage is None:
				micro_stoppage = 0
		else:
			total_downtime = 0
			micro_stoppage = 0
	
		return [total_downtime, micro_stoppage]
	def assy_itemcode(self,line):
		"Returns The Itemcode according to line and shift"
		line_mapping={
		    1:'Line 01',
		    2:'Line 02',
		    3:'Line 03',
		    4:'Line 04'
		}
		try:
			line_num=int(line)
		except:
			return[0,0]
		path = "KPI/Get/Assy_ItemCode_Pasting"
		params={
		    'startDate':self.start_date,
		    'shift':self.shift,
		    'line':line_mapping[line_num]
		}
		result = system.db.execQuery(path, params)
		if result and result.getRowCount() > 0:
			item_code = result.getValueAt(0,0)
		else:
			item_code = None
		return item_code
	def assy_pasting_linestatus(self,line):
		"returns Line Status and writes to tag"
		line_mapping ={
		    1: 'Line-01',
		    2: 'Line-02',
		    3: 'Line-03',
		    4: 'Line-04',
		}
		try:
			line_num = int(line)
		except:
			return[0,0]
		path = "KPI/Get/Assy_Line_Pasting _status"
		params={
		    'Date':self.start_date,
		    'Shift':self.shift,
		    'Line':line_mapping[line_num]
		}
		result = system.db.execQuery(path, params)
		if result and result.getRowCount() > 0:
			status = result.getValueAt(0,0)
		else:
			status = None
		return status
####################################################################################################
# Author : Sidharth V, Date: 19-12-2025 10:00 
# Description: Script to update the Shfit meta datas of Assembly line
# function called at every shift change

def assy_meta_update(date,shift_code):
	parent_path = '[default]Edge Nodes/AREML/ABD2/P02/SEC02'
#		supervisor_tagPath = 'line_supervisor'
	lines = system.tag.browse(parent_path, {'tagType':'UdtInstance'}).getResults()
#	shift_code = system.tag.read('[default]Edge Nodes/AREML/ABD2/shift_short').value
	start_datetime = system.date.parse(Utility.Date.datetimeStringFormat(Utility.Date.shift(date).get('StartDateTime')))
	d1 = system.date.getDayOfMonth(start_datetime)
	month = system.date.getMonth(start_datetime)+1
	
	
	for line in lines:
		line_path = line.get('fullPath')
		line_id = line.get('name')
		sup_path = str(line_path) +'/line_supervisor'
		line_num = int(''.join(filter(str.isdigit, str(line_id))))+1
		q_path = 'ABD2/Assembly/get_line_supervisor'
		params = {'line': line_num,
					'shift_code': shift_code,
					'day': d1,
					'month': month}
		try:
			supervisor_data = system.db.execQuery(q_path,params)
			supervisor_name = supervisor_data.getValueAt(0,0)
		except:
			supervisor_name = 'No Record'
		
		system.tag.writeBlocking(sup_path, supervisor_name)
		
	shift_parent_path = '[default]Edge Nodes_Shift/AREML_Shift/ABD2/P02/SEC02'
	shift_lines = system.tag.browse(shift_parent_path, {'tagType':'UdtInstance'}).getResults()
	for line in shift_lines:
		line_path = line.get('fullPath')
		line_id = line.get('name')
		sup_path = str(line_path) +'/line_supervisor'
		line_num = int(''.join(filter(str.isdigit, str(line_id))))+1
		q_path = 'ABD2/Assembly/get_line_supervisor'
		params = {'line': line_num,
					'shift_code': shift_code,
					'day': d1,
					'month': month}
		try:
			supervisor_data = system.db.execQuery(q_path,params)
			supervisor_name = supervisor_data.getValueAt(0,0)
		except:
			supervisor_name = 'No Record'
		
		system.tag.writeBlocking(sup_path, supervisor_name)
#####################################################################################################################
# Author: S Anil Kumar
# Timestamp: 13/08/2025
# Modified By: 
# Description: Script to get the energy consumption for plateprep 
#####################################################################################################################
def ems_plp():
    try:
		section_production = system.db.execQuery('KPI/Get/PLP_Production_Section_ems')[0][0]
		path = 'KPI/Get/Ems_Plp'
		result = system.db.execQuery(path)
		energy = result.getValueAt(0, 0)
		if section_production > 0:
			if energy:
				energy_cons = round((energy / section_production),2)
				return energy_cons
				
			return 0 
		else:
			return 0
    except:
            import sys
            script_error = sys.exc_info()
            method_name = Utility.Constants.methodName
            error = Utility.Methods.error_log(method_name, script_error)
            return error

#####################################################################################################################
# Author: S Anil Kumar
# Timestamp: 13/08/2025
# Modified By: 
# Description: Script to get the energy consumption of plate prep at the section level
#####################################################################################################################
def ems_plp_section(section_name,section_id, section_productions):
	try:
            path = 'KPI/Get/Ems_Plp_Section'
            tag_path = '[default]Edge Nodes/AREML/ABD2/P02/SEC0%s'%section_id
            start_date_time = self.start_date
            
            params = {'date': start_date_time,
            		'section_name': section_name}

            result = system.db.execQuery(path, params)
            energy = result.getValueAt(0, 0)
#            section_production = float(system.tag.read(tag_path).value)
            section_production  = system.db.execQuery('KPI/Get/Assy_Production_Section_ems')[0][0]
            energy_cons = round(energy / section_production,2)
            return energy_cons
	except:
	        script_error = sys.exc_info()
	        method_name = Utility.Constants.methodName
	        error = Utility.Methods.error_log(method_name, script_error)
	        return error

#####################################################################################################################
# Author: S Anil Kumar
# Timestamp: 13/08/2025
# Modified By: 
# Description: Script to get the energy consumption for Assembly 
#####################################################################################################################
def ems_assembly():
    try:
    	section_production = system.db.execQuery('KPI/Get/Assy_Production_Section_ems')[0][0]
        path = 'KPI/Get/Ems_Assembly'
        result = system.db.execQuery(path)
        energy = result.getValueAt(0, 0)
        if section_production and energy:
        	energy_cons = round(energy / section_production,2)
        	return round(energy_cons,2)
        return 0 
    except:
            script_error = sys.exc_info()
            print sys.exc_info()
            method_name = Utility.Constants.methodName
            error = Utility.Methods.error_log(method_name, script_error)
            return error
#####################################################################################################################
# Author: S Anil Kumar
# Timestamp: 13/08/2025
# Modified By: 
# Description: Script that writes the energy consumption values to the respective tags 
#####################################################################################################################
def writeEnergyConsumption():
	
	# Define tag paths
	tag_paths = {
	    'P02_SEC01': '[default]Edge Nodes/AREML/ABD2/P02/SEC01/kpi_sec_energy_consumption',
	    'P02_SEC02': '[default]Edge Nodes/AREML/ABD2/P02/SEC02/kpi_sec_energy_consumption',
	    'P02': '[default]Edge Nodes/AREML/ABD2/P02/kpi_plant_energy_consumption'
	}
	
	# Create KPI Put object
	obj = ABD2.KPI.Put.Production(system.date.now())
	
	# Get energy consumption per section
	sec1_energy = ABD2.KPI.Get.ems_plp()
	sec2_energy = ABD2.KPI.Get.ems_assembly()
	
	# Calculate plant-level energy consumption
	plant_energy = sec1_energy + sec2_energy
	
	# Push to DB
	obj.Put_EnergyConsumption(sec1_energy, entity_key='P02_SEC01')
	obj.Put_EnergyConsumption(sec2_energy, entity_key='P02_SEC02')
	obj.Put_EnergyConsumption(plant_energy, entity_key='P02')
	
	# Write to tags
	tags = [tag_paths['P02_SEC01'], tag_paths['P02_SEC02'], tag_paths['P02']]
	values = [sec1_energy, sec2_energy, plant_energy]
	system.tag.writeBlocking(tags, values)

#####################################################################################################################
# Author: S Anil Kumar
# Timestamp: 13/08/2025
# Modified By: 
# Description: Script that gives the best cycle time which is being displayed in the cos screen 
#####################################################################################################################
def get_best_cycletime(current_part_number, line, pre_pn = None):
	logger = system.util.getLogger("BestCycleTime")
	logger.info(
	    "Called: PN=%s Line=%s Time=%s"
	    % (current_part_number, line, system.date.now())
	)
	now = system.date.now()
	line = int(line.split(' ')[1])
	line_id ='ABD2_L{line}_COS'.format(line = line)
	result  = system.db.execQuery('KPI/Andons/BestCycleTime/Get_Previous_PN',{'lineId':line,'previousPN':pre_pn})
	
	if len(result)>0:
		pnId = result.getValueAt(0, 'id')
		last_part_number = result.getValueAt(0, 'partnumber')
		pre_start_time = result.getValueAt(0,'starttime')
		if current_part_number != last_part_number:
			cycleTime = system.db.execQuery('KPI/Andons/BestCycleTime/Get_Avg_CycleTime',{
			'startTime':pre_start_time, 
			'endTime':now,
			'tableName':line_id})[0][0]
			system.db.execUpdate("KPI/Andons/BestCycleTime/Update_PN", {'endTime':now, 'cycleTime':cycleTime, 'pnId':pnId})
			system.db.execUpdate("KPI/Andons/BestCycleTime/Insert_PN", {'partnumber':current_part_number, 'lineId':line})
	else:
		
		system.db.execUpdate("KPI/Andons/BestCycleTime/Insert_PN", {'partnumber':current_part_number, 'lineId':line})

#####################################################################################################################
# Author: S Anil Kumar
# Timestamp: 13/08/2025
# Modified By:
# Description: Script that inserts the standard cycle time for the mold/ itemcode 

#####################################################################################################################
#def refresh_cycletime_shift_old():
#	pn_ds = system.db.execQuery('KPI/Andons/BestCycleTime/Get_PN_List')
#	row_count = pn_ds.getRowCount()
#	now = system.date.now()
#	logger = system.util.getLogger("BestCycleTime_Refresh_Shift")
#	logger.info("Refresh from cycle time shift")
#	if row_count>0:
#		for row in range(row_count):
#			pn = pn_ds.getValueAt(row, 'partnumber')
#			pn_id =pn_ds.getValueAt(row, 'id')
#			line = pn_ds.getValueAt(row, 'lineid')
#			line_id ='ABD2_L{line}_COS'.format(line = line)
#			start_time  =pn_ds.getValueAt(row, 'starttime')
#			cycleTime = system.db.execQuery('KPI/Andons/BestCycleTime/Get_Avg_CycleTime',{
#			'startTime':start_time,
#			'endTime':now,
#			'tableName':line_id})[0][0]
#			system.db.execUpdate("KPI/Andons/BestCycleTime/Update_PN", {'endTime':now, 'cycleTime':cycleTime, 'pnId':pn_id})
#			system.db.execUpdate("KPI/Andons/BestCycleTime/Insert_PN", {'partnumber':pn, 'lineId':line})


def refresh_cycletime_shift():
	basePath = "[default]Edge Nodes/AREML/ABD2/P02/SEC02/"
	# Browse all line folders
	results = system.tag.browse(basePath)
	data = []
	for item in results.getResults():
	    if item["hasChildren"]:
	        lineName = str(item["name"])  # L00, L01, L02...
	        # Convert L00 -> 1, L01 -> 2, L02 -> 3
	        lineId = int(lineName[1:]) + 1
	        # Read item_code tag
	        tagPath = basePath + lineName + "/item_code"
	        itemCode = system.tag.readBlocking([tagPath])[0].value
	        timestamp = system.tag.readBlocking([tagPath])[0].timestamp
	        data.append({
	            "LineID": lineId,
	            "ItemCode": itemCode,
	            "timestamp":timestamp
	        })
	
	
	for row in data:
		lineId = row["LineID"]
		itemCode = row["ItemCode"]
		data_top = system.db.execQuery('KPI/Andons/BestCycleTime/Get_PN_List_Top', {
			'partnumber':itemCode,
			'line':lineId
		})
		if data_top.getRowCount():
			start_time = data_top.getValueAt(0, 'starttime')
			line_id ='ABD2_L{line}_COS'.format(line = lineId)
			pn_id =data_top.getValueAt(0, 'id')
			now = system.date.now()
			cycleTime = system.db.execQuery('KPI/Andons/BestCycleTime/Get_Avg_CycleTime',{
			'startTime':start_time, 
			'endTime':now,
			'tableName':line_id})[0][0]
			system.db.execUpdate("KPI/Andons/BestCycleTime/Update_PN", {'endTime':now, 'cycleTime':cycleTime, 'pnId':pn_id})
			system.db.execUpdate("KPI/Andons/BestCycleTime/Insert_PN", {'partnumber':itemCode, 'lineId':lineId})






#####################################################################################################################
# Author: S Anil Kumar
# Timestamp: 13/08/2025
# Modified By: Avin kumar	05/01/2026
# Description: Script that inserts the standard cycle time for the mold/ itemcode 
#####################################################################################################################
def refresh_downtime_tracking(equipments):
	for equipment in equipments:
		for line in range(9):
			tableName = 'ABD2_L{}_{}'.format(line, equipment)
			open_downtime = system.db.execQuery('KPI/BreakdownTracker/Get_OpenDowntime', {'lineName':tableName})
			if open_downtime.getRowCount() == 0:
				continue
			if open_downtime.getRowCount()>0:
				logger = system.util.getLogger('refreshing_downtime')
				end_time = open_downtime[0]['endTime']
				if end_time == None or end_time =='Null' or not end_time:
					section_key = open_downtime[0]['sectionKey']
					subsection_key = open_downtime[0]['subsectionKey']
					line_key = open_downtime[0]['linekey']
					downtime_id = open_downtime[0]['downtimeid']
					last_shift = open_downtime[0]['shift']
					equipment_key = open_downtime[0]['equipmentKey']
					current_shift = Utility.Date.currnetShift().get('ShiftName')
					newShift = system.db.execQuery('Utility/getCurrentShift')
					shift_end = newShift[0]['StartDateTime']
					current_shift = newShift[0]['ShiftName']
					item_code = open_downtime[0]['ItemCode']
					std_cycle_time = open_downtime[0]['StdCycleTime']
					update_query = system.db.execUpdate("KPI/BreakdownTracker/Update_Data", {
					 
					 "EndTime"  :shift_end,
					 "DowntimeID" : downtime_id}
					 ) 
#					logger.info(str({
#					 "EndTime"  :shift_end,
#					 "DowntimeID" : downtime_id}))
					SourceId = None
					insert_query = 	system.db.execUpdate("KPI/BreakdownTracker/Insert_Data", {
					 "Sectionkey" :section_key,
					 "SubsecKey"  :subsection_key,
					 "LineKey"  :line_key,
					 "EquipmentKey"  :equipment_key,
					 "StartTime"  :shift_end,
					 "EndTime" :None,
					 "Shift"  : current_shift,
					 "ItemCode":item_code, 
					 "StdCycleTime":std_cycle_time,
					 "SourceId"     : SourceId}
					 )
#					logger.info(str({
#					 "Sectionkey" :section_key,
#					 "SubsecKey"  :subsection_key,
#					 "LineKey"  :line_key,
#					 "EquipmentKey"  :equipment_key,
#					 "StartTime"  :shift_end,
#					 "Shift"  : current_shift,
#					 "ItemCode":item_code, 
#					 "StdCycleTime":std_cycle_time}))

def refresh_downtime_tracking_new():
    logger = system.util.getLogger('refreshing_downtime')
    
    for line in range(9):
        tableName = 'Assy_COS_L{}'.format(line)
        
        open_downtime = system.db.execQuery(
            'KPI/BreakdownTracker/Get_OpenDowntime_new', 
            {'lineName': tableName}
        )
        
        print("Checking -> Table: %s | Rows: %s" % (tableName, open_downtime.getRowCount()))
        
        if open_downtime.getRowCount() > 0:
            end_time = open_downtime.getValueAt(0, 'endtime')
            
            if end_time is None or end_time == 'Null' or not end_time:
                
                section_key    = open_downtime.getValueAt(0, 'sectionKey')
                subsection_key = open_downtime.getValueAt(0, 'subsectionKey')
                line_key       = open_downtime.getValueAt(0, 'linekey')
                downtime_id    = open_downtime.getValueAt(0, 'downtimeid')
                last_shift     = open_downtime.getValueAt(0, 'shift')
                equipment_key  = open_downtime.getValueAt(0, 'equipmentKey')
                item_code      = open_downtime.getValueAt(0, 'ItemCode')
                std_cycle_time = open_downtime.getValueAt(0, 'StdCycleTime')
                
                newShift      = system.db.execQuery('Utility/getCurrentShift')
                shift_end     = newShift.getValueAt(0, 'StartDateTime')
                current_shift = newShift.getValueAt(0, 'ShiftName')
                
                if last_shift != current_shift:
                    logger.info("[%s] Shift changed %s -> %s | Closing downtime ID: %s" 
                                % (tableName, last_shift, current_shift, downtime_id))
                    
                    # Close existing open downtime
                    system.db.execUpdate(
                        "KPI/BreakdownTracker/Update_Data", 
                        {
                            "EndTime"    : shift_end,
                            "DowntimeID" : downtime_id
                        }
                    )
                    logger.info("[%s] Closed downtime ID %s at: %s" 
                                % (tableName, downtime_id, shift_end))
                    
                    # Insert new downtime for new shift
                    SourceId = None
                    system.db.execUpdate(
                        "KPI/BreakdownTracker/Insert_Data", 
                        {
                            "Sectionkey"   : section_key,
                            "SubsecKey"    : subsection_key,
                            "LineKey"      : line_key,
                            "EquipmentKey" : equipment_key,
                            "StartTime"    : shift_end,
                            "EndTime"      : None,
                            "Shift"        : current_shift,
                            "ItemCode"     : item_code,
                            "StdCycleTime" : std_cycle_time,
                            "SourceId"     : SourceId
                        }
                    )
                    logger.info("[%s] Inserted new downtime | Shift: %s | StartTime: %s" 
                                % (tableName, current_shift, shift_end))
                else:
                    print("[%s] Same shift (%s) — skipping downtime ID: %s" 
                          % (tableName, current_shift, downtime_id))
            else:
                print("[%s] End time already set (%s) — skipping." 
                      % (tableName, end_time))
        else:
            print("[%s] No open downtime found." % tableName)

#####################################################################################################################
# Author: S Anil Kumar
# Timestamp: 01/08/2025
# Modified By: Mohan 
#Timestamp : 21/04/2026
# Modified description :in this change we are dealing with one more edge case where we added one more condition where the if last_time < shift_start_time
# Description: Script Fetches the downtime and inserts the downtime into the downtimetracking screen
#####################################################################################################################

def getDowntime(tableName, std_cycle_time, item_code, status):
	import sys
	logger = system.util.getLogger('Machine Status')
	path = '[default]Edge Nodes/AREML/Shift[0,2]'
	shift_start_time = system.tag.readBlocking([path])[0].value

	try:
		if 'COS' in tableName.split('_'):
			key_list = system.db.execQuery('KPI/BreakdownTracker/Get_Equipment_Dt', {'equipment': 'Cast On Strap'})
			equipment_key = key_list[0]['equipmentKey']
			section_key = key_list[0]['sectionKey']
			subsection_key = key_list[0]['subsectionKey']
		else:
			return

		if tableName != 'Assy_COS_L8':
			ds = system.db.execQuery('KPI/BreakdownTracker/Get_LatestCosTime_up', {'tableName': tableName})
		else:
			ds = system.db.execQuery('KPI/BreakdownTracker/Get_LatestCos8Time_up')

		last_time = ds[0][0]
		last_shift = Utility.Date.shift(last_time).get('ShiftName')
		current_shift = Utility.Date.shift(shift_start_time).get('ShiftName')
		time_dif = system.date.minutesBetween(last_time, system.date.now())

		if tableName != 'Assy_COS_L8':
			line_key = system.db.runPrepQuery('select linekey from line where lineId= ?', [tableName], 'Localhost_Read')
		else:
			line_key = 12

		if status == 'Down':
			if last_time < shift_start_time:
				sub_last = last_time
				last_shift_sub_last = Utility.Date.shift(sub_last).get('ShiftName')
				last_time = shift_start_time
				SourceId = None
				system.db.execUpdate(
					project='AREML',
					path='KPI/BreakdownTracker/Insert_Data',
					parameters={
						"Sectionkey"   : section_key,
						"SubsecKey"    : subsection_key,
						"LineKey"      : line_key,
						"EquipmentKey" : equipment_key,
						"StartTime"    : sub_last,
						"EndTime"      : shift_start_time,
						"Shift"        : last_shift_sub_last,
						"ItemCode"     : item_code,
						"StdCycleTime" : std_cycle_time,
						"SourceId"     : SourceId
					},
					getKey=True
				)

			SourceId = None
			system.db.execUpdate(
				project='AREML',
				path='KPI/BreakdownTracker/Insert_Data',
				parameters={
					"Sectionkey"   : section_key,
					"SubsecKey"    : subsection_key,
					"LineKey"      : line_key,
					"EquipmentKey" : equipment_key,
					"StartTime"    : last_time,
					"EndTime"      : None,
					"Shift"        : current_shift,
					"ItemCode"     : item_code,
					"StdCycleTime" : std_cycle_time,
					"SourceId"     : SourceId
				},
				getKey=True
			)

		else:
			open_downtime = system.db.execQuery('KPI/BreakdownTracker/Get_OpenDowntime', {'lineName': tableName})
			open_rowCount = open_downtime.getRowCount()

			if open_rowCount > 0 and status == 'Running':
				section_key    = open_downtime[0]['sectionkey']
				subsection_key = open_downtime[0]['subsectionkey']
				line_key       = open_downtime[0]['linekey']
				downtime_id    = open_downtime[0]['downtimeid']
				last_shift     = open_downtime[0]['shift']
				equipment_key  = open_downtime[0]['equipmentKey']
				current_shift  = Utility.Date.currnetShift().get('ShiftName')

				system.db.execUpdate(
					"KPI/BreakdownTracker/Update_Data",
					{
						"EndTime"     : last_time,
						"UpdatedTime" : system.date.now(),
						"DowntimeID"  : downtime_id
					}
				)

	except:
		logger.error("getDowntime failed for table='{}', status='{}': {}".format(
			tableName, status, str(sys.exc_info())
		))
def getDowntimenew(tableName, std_cycle_time, item_code, status):
	import sys
	logger = system.util.getLogger('Machine Status')
	path = '[default]Edge Nodes/AREML/Shift[0,2]'
	shift_start_time = system.tag.readBlocking([path])[0].value

	try:
		if 'COS' in tableName.split('_'):
			key_list = system.db.execQuery('KPI/BreakdownTracker/Get_Equipment_Dt', {'equipment': 'Cast On Strap'})
			equipment_key = key_list[0]['equipmentKey']
			section_key = key_list[0]['sectionKey']
			subsection_key = key_list[0]['subsectionKey']
		else:
			return

		ds = system.db.execQuery('KPI/BreakdownTracker/Get_LatestCosTime_up_new', {'tableName': tableName})
		last_time = ds[0][0]
		last_shift = Utility.Date.shift(last_time).get('ShiftName')
		current_shift = Utility.Date.shift(shift_start_time).get('ShiftName')
		time_dif = system.date.minutesBetween(last_time, system.date.now())

		if tableName == 'Assy_COS_L8':
		    line_key = 12
		elif tableName == 'Assy_COS_L7':
		    line_key = 11
		elif tableName == 'Assy_COS_L6':
		    line_key = 10
		elif tableName == 'Assy_COS_L5':
		    line_key = 9
		elif tableName == 'Assy_COS_L4':
		    line_key = 8
		elif tableName == 'Assy_COS_L3':
		    line_key = 7
		elif tableName == 'Assy_COS_L2':
		    line_key = 6
		elif tableName == 'Assy_COS_L1':
		    line_key = 5

		if status == 'Down':
			if last_time < shift_start_time:
				sub_last = last_time
				last_shift_sub_last = Utility.Date.shift(sub_last).get('ShiftName')
				last_time = shift_start_time
				SourceId = None
				system.db.execUpdate(
					project='AREML',
					path='KPI/BreakdownTracker/Insert_Data',
					parameters={
						"Sectionkey"   : section_key,
						"SubsecKey"    : subsection_key,
						"LineKey"      : line_key,
						"EquipmentKey" : equipment_key,
						"StartTime"    : sub_last,
						"EndTime"      : shift_start_time,
						"Shift"        : last_shift_sub_last,
						"ItemCode"     : item_code,
						"StdCycleTime" : std_cycle_time,
						"SourceId"     : SourceId
					},
					getKey=True
				)

			SourceId = None
			system.db.execUpdate(
				project='AREML',
				path='KPI/BreakdownTracker/Insert_Data',
				parameters={
					"Sectionkey"   : section_key,
					"SubsecKey"    : subsection_key,
					"LineKey"      : line_key,
					"EquipmentKey" : equipment_key,
					"StartTime"    : last_time,
					"EndTime"      : None,
					"Shift"        : current_shift,
					"ItemCode"     : item_code,
					"StdCycleTime" : std_cycle_time,
					"SourceId"     : SourceId
				},
				getKey=True
			)

		else:
			open_downtime = system.db.execQuery('KPI/BreakdownTracker/Get_OpenDowntime_new', {'lineName': tableName})
			open_rowCount = open_downtime.getRowCount()

			if open_rowCount > 0 and status == 'Running':
				section_key    = open_downtime[0]['sectionkey']
				subsection_key = open_downtime[0]['subsectionkey']
				line_key       = open_downtime[0]['linekey']
				downtime_id    = open_downtime[0]['downtimeid']
				last_shift     = open_downtime[0]['shift']
				equipment_key  = open_downtime[0]['equipmentKey']
				current_shift  = Utility.Date.currnetShift().get('ShiftName')

				system.db.execUpdate(
					"KPI/BreakdownTracker/Update_Data",
					{
						"EndTime"     : last_time,
						"DowntimeID"  : downtime_id
					}
				)

	except:
		logger.error("getDowntime failed for table='{}', status='{}': {}".format(
			tableName, status, str(sys.exc_info())
		))		
#####################################################################################################################
# Author: Avin kumar
# Timestamp: 01/08/2025
# Modified By: 
# Description: Function fetches production data for all lines and returns it as a list of dicts.
#####################################################################################################################

def getLineProductionData(tagpath, num_lines=8):
	"""
	Reads actual, target, and line name tag values for each line and returns a structured list.

	Args:
		tagpath (str): Base path of the line tags, e.g., "[default]Plant1"
		num_lines (int): Number of lines to read (default = 8)

	Returns:
		list: A list of dictionaries containing 'actual', 'target', and 'category' keys
	"""
	lines_data = []

	for i in range(0, num_lines):
		lineFolder = "{}/L0{}".format(tagpath, i)
		targetTag = lineFolder + "/kpi_line_trgproduction"
		actualTag = lineFolder + "/kpi_line_production"
		nameTag   = lineFolder + "/Parameters.lineName"
		
		values = system.tag.readBlocking([actualTag, targetTag, nameTag])
		actual = values[0].value
		target = values[1].value
		name   = values[2].value
		
		lines_data.append({
			"actual": actual,
			"target": target,
			"category": "Line " + str(name)
		})

	return lines_data
#####################################################################################################################
# Author:mohan deepak
# Timestamp: 25/12/2025
#####################################################################################################################
def getLineUnplannedDowntimeData(tagpath, num_lines=10):
    """
    Reads unplanned downtime KPI values and line names for each line UDT instance.
    Args:
        tagpath (str): Base path of the line tags,
        num_lines (int): Number of lines to read (default = 10)
    Returns:
        list: A list of dictionaries with 'value' and 'category'
    """
    lines_data = []
    for i in range(0, num_lines):
        lineFolder = "{}/L{}".format(tagpath, str(i).zfill(2))
        downtimeTag = lineFolder + "/kpi_machine_unplanned_downtime"
        nameTag     = lineFolder + "/Parameters.lineName"
        values = system.tag.readBlocking([downtimeTag, nameTag])
        downtime = values[0].value if values[0].quality.isGood() else 0
        name     = values[1].value if values[1].quality.isGood() else "L" + str(i).zfill(2)
        lines_data.append({
            "value": downtime,
            "category": "Line " + str(name)
        }) 
    return lines_data
    
    
#####################################################################################################################
# NEW CODE - Assembly KPI (assy_kpi) Excel export.
# Nothing in the existing script is modified. These are new, module-level functions that CALL the existing
# Production class methods (assy_std_cycletime, scheduled_planned_downtime_lx, assy_production).
# Read-only: nothing is written to tags or the database.
#
# Excel columns: Line | Date | Shift | Availability | Available Time | Runtime | Standard Cycle Time |
#                Actual Cycle Time | Production | Target Production
#
# Usage:  export_assy_kpi_to_excel('2026-11-01')                    # 1-Nov-2026 -> now
#         export_assy_kpi_to_excel('2026-11-01', '2026-11-07')      # 1-Nov -> end of 7-Nov
#
# Notes:  The file is saved to <user home>/Downloads/Assy_KPI_Data.xlsx (overwritten on every run).
#         Date = date on which the shift started. Available Time / Runtime / cycle times are in seconds.
#####################################################################################################################
def assy_kpi_line_data(prod, line, sectionKey = 2, subSectionKey = None):
	"""
	Same formulas as Production.assy_kpi() for ONE line, without any tag/DB writes.

	Args:
		prod: Production object (its start_date / end_date / shift define the period)
		line: assembly line number (1..8)
	Returns:
		dict: availability, available_time, runtime, std_cycle_time, actual_cycle_time,
		      production, target_production
	"""
	
	total_shift_time = 28800.0
	shift = prod.shift
	time_difference = system.date.secondsBetween(Utility.Date.parseDate(prod.start_date), Utility.Date.parseDate(prod.end_date))
	shift_date = system.date.parse(prod.start_date)
	if shift == 'A':
		action_date = system.date.addDays(system.date.midnight(shift_date), -1)
	else:
		action_date = system.date.midnight(shift_date)

	print 'inside assy kpi line data fun start... for shift {} and shift date {} and action date {}'.format(shift,shift_date,action_date)
	# 1. Average standard cycle time (existing method)
	try:
		print 'before avg std cyclee time'
		avg_std_cycle_time = float(prod.assy_std_cycletime(line)[1] or 0)
		print 'after avg std cyclee time'
	except Exception as e:
		g_logger.warn('assy_kpi_line_data: std cycle time failed for line {}: {}'.format(line, e))
		avg_std_cycle_time = 0.0

	# 2. Scheduled planned downtime in minutes (existing method)
	try:
		print 'before schedule downtime'
		scheduled_planned_downtime = float(prod.scheduled_planned_downtime_lx(line, sectionKey, subSectionKey) or 0)
		print 'after schedule downtime'
	except Exception as e:
		g_logger.warn('assy_kpi_line_data: planned downtime failed for line {}: {}'.format(line, e))
		scheduled_planned_downtime = 0.0

	# 3. Runtime = elapsed time scaled by the no-schedule (planned) time
	no_scheduled_downtime = 0.0
	try:
		print 'before schedule ds'
		schedule_ds = system.db.execQuery('KPI/Get/Get_Planned_Schedule_Rev1', {
			'Line': line,
			'Shift': shift,
			'actionDate': action_date,
			'SectionKey': sectionKey,
			'SubSectionKey': subSectionKey
		})
		print 'after schedule ds and row count is {}'.format(schedule_ds.getRowCount())
		if schedule_ds.getRowCount() > 0:
			schedule_value = schedule_ds.getValueAt(0, 0)
			if schedule_value:
				no_scheduled_downtime = float(schedule_value) * 60.0
	except Exception as e:
		g_logger.warn('assy_kpi_line_data: planned schedule failed for line {}: {}'.format(line, e))
	runtime = time_difference * (1 - (no_scheduled_downtime / total_shift_time))

	# 4. Availability = available time / runtime
	available_time = 0.0
	availability = 0.0
	if time_difference > 0 and runtime > 0:
		try:
			downtime_ds = system.db.execQuery('KPI/BreakdownTracker/Get_All_Downtime', {
				'Line': line + 4,
				'Shift': shift,
				'ShiftStart': prod.start_date,
				'ShiftEnd': prod.end_date,
				'SectionKey': sectionKey,
				'SubSectionKey': subSectionKey
			})
			total_downtime = downtime_ds.getValueAt(0, 'TotalDowntimeMinutes') if downtime_ds.getRowCount() > 0 else 0
			if total_downtime is None:
				total_downtime = 0
			available_time = time_difference - (float(total_downtime) * 60.0)
			availability = round(available_time / runtime, 4)
		except Exception as e:
			g_logger.warn('assy_kpi_line_data: downtime failed for line {}: {}'.format(line, e))
			available_time = 0.0
			availability = 0.0

	# 5. Production (existing method)
	try:
		production = prod.assy_production(line) or 0
	except Exception as e:
		g_logger.warn('assy_kpi_line_data: production failed for line {}: {}'.format(line, e))
		production = 0

	# 6. Actual (average) cycle time
	if available_time > 0 and production > 0:
		actual_cycle_time = available_time / float(production)
	else:
		actual_cycle_time = 0.0

	# 7. Target production
	if avg_std_cycle_time > 0:
		mul_factor = time_difference * (total_shift_time - (scheduled_planned_downtime * 60.0)) / total_shift_time
		target_production = int(round(mul_factor / avg_std_cycle_time))
	else:
		target_production = 0

	return {
		'availability': float(availability),
		'available_time': round(float(available_time), 2),
		'runtime': round(float(runtime), 2),
		'std_cycle_time': round(avg_std_cycle_time, 2),
		'actual_cycle_time': round(float(actual_cycle_time), 2),
		'production': int(round(float(production))),
		'target_production': int(target_production)
	}


def export_assy_kpi_to_excel(from_date, to_date = None, no_line = 8, file_name = None):
	"""
	Builds the assy_kpi data for every shift (A/B/C) from 'from_date' up to now (or 'to_date')
	for every assembly line and downloads it as an Excel file.

	Args:
		from_date : str ('yyyy-MM-dd' / 'yyyy-MM-dd HH:mm:ss'), java Date or epoch millis.
		            Shifts that started on/after midnight of this date are reported.
		to_date   : (optional) same types; a date-only value means end of that day. Default = now.
		no_line   : number of assembly lines (default 8, same as assy_kpi).
		file_name : (optional) default Assy_KPI_Data.xlsx (saved in the Downloads folder, overwritten each run)
	Returns:
		str: full path of the Excel file saved in the Downloads folder.
	"""
	max_shifts = 3 * 93   # safety stop: ~3 months of shifts

	print "Start runing script...."
	def _to_date(value, end_of_day = False):
		if value is None:
			return None
		if isinstance(value, (int, long, float)):
			return system.date.fromMillis(long(value))
		if isinstance(value, basestring):
			text = value.strip()
			parsed = system.date.parse(text)
			if end_of_day and len(text) <= 10:
				parsed = system.date.addSeconds(system.date.addDays(system.date.midnight(parsed), 1), -1)
			return parsed
		return value

	now = system.date.now()
	from_dt = _to_date(from_date)
	if from_dt is None:
		raise ValueError('from_date is required')
	start_limit = system.date.midnight(from_dt)

	end_limit = _to_date(to_date, True)
	if end_limit is None or system.date.isAfter(end_limit, now):
		end_limit = now
	if not system.date.isBefore(start_limit, end_limit):
		raise ValueError('from_date must be earlier than to_date / current time')

	headers = ['Line', 'Date', 'Shift', 'Availability', 'Available Time', 'Runtime',
	           'Standard Cycle Time', 'Actual Cycle Time', 'Production', 'Target Production']
	rows = []

	cursor = start_limit
	guard = 0
	while system.date.isBefore(cursor, end_limit) and guard < max_shifts:
		guard += 1
		shift_info = Utility.Date.shift(cursor)
		shift_start = system.date.parse(Utility.Date.datetimeStringFormat(shift_info.get('StartDateTime')))
		shift_end = system.date.parse(Utility.Date.datetimeStringFormat(shift_info.get('EndDateTime')))
		next_cursor = system.date.addSeconds(shift_end, 1)
		if not system.date.isAfter(next_cursor, cursor):
			break   # no forward progress - avoid an endless loop

		# the shift running at midnight of from_date started the day before -> not part of the report
		if system.date.isBefore(shift_start, start_limit):
			cursor = next_cursor
			continue

		# one second before shift end is still inside the shift; clip to end_limit for the running shift
		probe = system.date.addSeconds(shift_end, -1)
		is_partial = False
		if system.date.isAfter(probe, end_limit):
			probe = end_limit
			is_partial = True

		prod = Production(probe)
		if not is_partial:
			prod.end_date = prod.shift_end_date   # use the complete shift

		date_text = system.date.format(shift_start, 'yyyy-MM-dd')
		shift_code = str(prod.shift)

		print 'above line start...'
		for line in range(1, no_line + 1):
			try:
				print 'before geting line data.. for date {} and end {}'.format(shift_start,shift_end)
				d = assy_kpi_line_data(prod, line)
				print 'ater geting line data.. for date {} and end {}'.format(shift_start,shift_end)
			except Exception as e:
				g_logger.error('export_assy_kpi_to_excel failed: shift {} {} line {}: {}'.format(date_text, shift_code, line, e))
				d = {'availability': 0.0, 'available_time': 0.0, 'runtime': 0.0, 'std_cycle_time': 0.0,
				     'actual_cycle_time': 0.0, 'production': 0, 'target_production': 0}
			rows.append([
				'Line {}'.format(line),
				date_text,
				shift_code,
				d['availability'],
				d['available_time'],
				d['runtime'],
				d['std_cycle_time'],
				d['actual_cycle_time'],
				d['production'],
				d['target_production']
			])

		cursor = next_cursor

	# ------------------------------------------------------------ build and download the Excel file
	dataset = system.dataset.toDataSet(headers, rows)
	excel_bytes = system.dataset.toExcel(True, [dataset], False, ['Sheet1'])

	# ------------------------------------------------------------ save into the user's Downloads folder
	import os
	if not file_name:
		file_name = 'Assy_KPI_Data.xlsx'   # same name every run -> the file is updated/overwritten
	downloads_dir = os.path.join(os.path.expanduser('~'), 'Downloads')
	if not os.path.isdir(downloads_dir):
		os.makedirs(downloads_dir)
	file_path = os.path.join(downloads_dir, file_name)

	try:
		system.file.writeFile(file_path, excel_bytes)
	except Exception as write_error:
		# most common reason: the file is open in Excel (locked) -> save a time-stamped copy instead
		g_logger.warn('export_assy_kpi_to_excel: could not write {} ({}). Saving a new copy.'.format(file_path, write_error))
		base, ext = os.path.splitext(file_name)
		file_path = os.path.join(downloads_dir, '{}_{}{}'.format(base, system.date.format(now, 'yyyyMMdd_HHmmss'), ext))
		system.file.writeFile(file_path, excel_bytes)

	print 'Assy KPI Excel saved: {} ({} rows)'.format(file_path, len(rows))
	return file_path