import sys
db_error = "sql query error"
script_error = "script error"
g_logger = system.util.getLogger('get_script')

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
	        result = system.db.runNamedQuery(path, params)
	        sum_of_cycletime = result.getValueAt(0,0)
	        time_difference = system.date.secondsBetween(Utility.Date.parseDate(start_date_time), Utility.Date.parseDate(end_date_time))
	        if time_difference >= 0 and sum_of_cycletime!= None :
	            return round(sum_of_cycletime /time_difference, 2)
	        else:
	            return 0
	    except:
	        method_name = Utility.Constants.methodName
	        error = Utility.Methods.error_log(method_name, db_error)
	        return error
	        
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
	        result = system.db.runNamedQuery(path, params)
	        sum_of_cycletime = result.getValueAt(0,0)
	        time_difference = system.date.secondsBetween(Utility.Date.parseDate(start_date_time), Utility.Date.parseDate(end_date_time))
	        if time_difference >= 0 and sum_of_cycletime!= None :
	            return round((float(time_difference)-float(sum_of_cycletime))/60.0, 2)
	        else:
	            return 0
	    except:
	        method_name = Utility.Constants.methodName
	        error = Utility.Methods.error_log(method_name, db_error)
	        return error

#######################################################################################################################################
	def scheduled_planned_downtime_lx(self, line):
		'''
		'''
		shift = self.shift
		path = 'KPI/DowntimeSchedule/Get_PlannedDowntime_Shift'
		db = system.db.runNamedQuery(path, {'shift':shift, 'shiftStr':shift, 'line':line})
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
#				st_time = system.db.runNamedQuery('KPI/DowntimeSchedule/Get_PlannedDowntime_Master', params)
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
	        method_name = Utility.Constants.methodName
	        error = Utility.Methods.error_log(method_name, script_error)
	        return error
	
	def Performance_Lx_COS(self, table_name, standard_cycle_time=22):
	    """
	    Formula = avg(Standard Cycle Time)/avg(Average of Cycle_Time)
	    """
	    try:
			start_date_time = self.start_date
			end_date_time = self.end_date
			path = "KPI/Get/Performance_Lx_COS"
			params = {
			    'startDate': start_date_time,
			    'endDate': end_date_time,
			    'tableName': str(table_name)
			}
			try:
			    result = system.db.runNamedQuery(path, params)
			    avg_cycletime = result[0][0] or 0
			    if avg_cycletime ==0:
			    	return 0,0,0,0
			    total_cycle_time = result[0][1] or 0
			    count = result[0][2] or 0
			except:
			    method_name = Utility.Constants.methodName
			    
			    g_logger.info(str(sys.exc_info()))
			    Utility.Methods.error_log('testing',str(sys.exc_info()))
			    error = Utility.Methods.error_log(method_name, db_error)
			    return error
			if result:
				
				return round(standard_cycle_time/avg_cycletime , 2), total_cycle_time, count, avg_cycletime 
			else:
				return 0,0,0,0 
	
	    except:
	    	
	        method_name = Utility.Constants.methodName
	        error = Utility.Methods.error_log(method_name, script_error)
	        return error
	
	def quality_lx_cos(self, table_name):
	    """
	    Formula = placeholder
	    """
	    return 1
	    
	############## type and varient change count capture - Author: Sidharth 18/11/2025 Rev0 ###################
	
	def changeover_count (self,line):
		action_date = self.start_date
		shift = self.shift
		path = "KPI/DowntimeSchedule/Get_ChangeoverCount"
		params={'actionDate' : action_date,
				'shift' : shift,
				'line' : line}
		try:
			result  = system.db.runNamedQuery(path,params)
			variantChangeCount = int(result[0]['variantChangeCount'])
			typeChangeCount = int(result[0]['typeChangeCount'])
			return variantChangeCount,typeChangeCount
			
		except:
			return 0,0
			print 'NA','NA'
	
	def oee_lx_cos(self, table_name):
	    """
	    Formula = A * P * Q
	    """
	    availability = self.Availability_Lx_COS(table_name)
	    performance = self.Performance_Lx_COS(table_name)
	    quality = self.quality_lx_cos(table_name)
		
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
	            result = system.db.runNamedQuery(path, params)
	            uptime = result.getValueAt(0, 'UptimeSeconds')
	            time_difference = system.date.minutesBetween(Utility.Date.parseDate(start_date_time), Utility.Date.parseDate(end_date_time))
	            time_difference *= 60
	            if time_difference >= 0:
	                if uptime:
	                    print "out: ", round(float(uptime) /float( time_difference), 2)
	                    return round(float(uptime) /float( time_difference), 2)
	                return 0.0
	            else:
	                return 0.0
	        except:
	            method_name = Utility.Constants.methodName
	            error = Utility.Methods.error_log(method_name, script_error)
	            return error
	    except:
	        method_name = Utility.Constants.methodName
	        error = Utility.Methods.error_log(method_name, script_error)
	        return error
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
	        
	        result = system.db.runNamedQuery(path, params)
	        cycletime = result[0][0]
	        if cycletime:
	        	return cycletime
	        else:
	        	return 0
	    except:
	    	method_name = Utility.Constants.methodName
	    	error = Utility.Methods.error_log(method_name, script_error)
	    	return 0 
	        
	
	def performance_bwx(self, table_name, standard_cycle_time=22):
	    """
	    Formula = Average of Cycle_Time / Standard Cycle Time
	    """
	    try:
	        start_date_time = self.start_date
	        end_date_time = self.end_date
	        path = "KPI/Get/Performance_BWx"
	        params ={
	            'startDate': start_date_time,
	            'endDate': end_date_time,
	            'tableName': str(table_name)
	        }
	        time_difference = system.date.minutesBetween(Utility.Date.parseDate(start_date_time), Utility.Date.parseDate(end_date_time))
	        time_difference *= 60
	        try:
	            result = system.db.runNamedQuery(path, params)
	            row_count = float(result[0][0])
	            print "row_count:",row_count
	        except:
	            method_name = Utility.Constants.methodName
	            error = Utility.Methods.error_log(method_name, db_error)
	            return 0,0

	        print "std_c:",standard_cycle_time
	        if standard_cycle_time != 0.0:
	        	print "perf: ",round((row_count /(time_difference /standard_cycle_time)),2), row_count
	        	return round((row_count /(time_difference /standard_cycle_time)),2), row_count
	        	
	        else:
	        	print "error"
	        	return 0,row_count
	        	
	
	    except:
	        method_name = Utility.Constants.methodName
	        error = Utility.Methods.error_log(method_name, script_error)
	        print "error1"
	        return 0,0
	        
	
	def availability_bwx(self, table_name, planed_downtime = 0.1):
	    """
	    Formula = Uptime% + Planned downtime%
	    """
	    try:
	        start_date_time = self.start_date
	        end_date_time = self.end_date
	        planned_downtime = 0
	        sum_of_cycletime = self.Uptime_BWx(table_name)
	        time_difference = system.date.secondsBetween(Utility.Date.parseDate(start_date_time), Utility.Date.parseDate(end_date_time))
	        print"sum: ", sum_of_cycletime
	        print"time: ", time_difference
	        if time_difference >= 0:
	           
	            return round(sum_of_cycletime, 2)
	        else:
	            return 0
	    except:
	        method_name = Utility.Constants.methodName
	        error = Utility.Methods.error_log(method_name, script_error)
	        return error
	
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
	        result = system.db.runNamedQuery(path, params)
	        val = result.getValueAt(0, 0) if result else 0
	        if val == None:
	        	val = 0 
	        bw_sum += val
	        return val
	
	    except:
	        method_name = Utility.Constants.methodName
	        error = Utility.Methods.error_log(method_name, script_error)
	        return error
	        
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
			result1 = system.db.runNamedQuery(path,params)
			std_cycle_time = result1.getValueAt(0,"std_cycle_time") if result1 else 0
			target_production = result1.getValueAt(0,"target_production") if result1 else 0
			print std_cycle_time
			print target_production
			return std_cycle_time, target_production
		except:
			method_name = Utility.Constants.methodName
			error = Utility.Methods.error_log(method_name, script_error)
			return error
			
	############Created by Sid, 03-10-2025 #########################
	def plp_bwx_platetype(self,line):
		start_date_time = self.start_date
		path = "ABD2/Plate_Prep/Get_PlateType"
		params = {
		    'shiftStart': start_date_time,
		    'lineID': line
		}
		try:
			result1 = system.db.runNamedQuery(path,params)
			plate_type = result1.getValueAt(0,0)
			bunch_qty = result1.getValueAt(0,1)
			print plate_type
			return plate_type, bunch_qty
		except:
#			method_name = Utility.Constants.methodName
#			error = Utility.Methods.error_log(method_name, db_error)
			return 'null',0
	
	def quality_bwx(self, table_name):
	    """
	    Formula = placeholder
	    """
	    return 1
	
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
		battery_part_no = system.db.runNamedQuery('KPI/Get/Get_BatteryPartNumber', {'datetime':self.start_date, 'line':line, 'shift':shift}).getColumnAsList(0)
		ovl_std = 0
		std_cycletime = 0
		mold_id = None 
		item_code = None 
		battery_count = len(battery_part_no)
		for b_type in battery_part_no:
			std_cycletime_data =system.db.runNamedQuery('KPI/Get/Get_StdCycleTime',{'line_id':line,'item_code':b_type})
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
		return ovl_std, avg, battery_count, std_cycletime,mold_id, item_code

	def assy_mold_id (self, line):
		try:
			battery_path = "KPI/Get/GET_BATTERY_ID"
			params = {
			    'line_number': line,'shiftStart':self.start_date
				}
			
			result = system.db.runNamedQuery(battery_path, params)
			
			battery_id = result
			path = "KPI/Get/GET_MOLD"
			params1 = {
			'battery_id': battery_id
			}
			mold = system.db.runNamedQuery(path, params1)
			mold_id = mold
			return mold_id, battery_id
		except:
		    import sys
		    script_error = sys.exc_info()
		    method_name = Utility.Constants.methodName
		    error = Utility.Methods.error_log(method_name, script_error)
		    return error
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
		    result = system.db.runNamedQuery(path, params)
		    plate_count = int(result[0][0])
		    
		    plate_inv =plate_count-(production_count*mold_pl_count)
		    return plate_inv
		except:
		    method_name = Utility.Constants.methodName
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
			result = system.db.runNamedQuery(path, params) 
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
		    'startDate': start_date_time,
		    'shift': shift, 
		    'line': line
		}
		result = system.db.runNamedQuery(path, params)
		if result:
			result = result.getValueAt(0,0)
		else:
			result = 0
		return result
	###############################################################################
	def assy_production_lost(self,table_name):
	    query = 'KPI/BreakdownTracker/Get_ProductionLost'
	    ds = system.db.runNamedQuery(query,{'tableName':table_name,'shiftStart':self.start_date})
	    if ds:
	    	return ds[0][0],ds[0][1]
	    else:
	    	return 0 ,0
	    
	###############################################################################
	def rejectionCount(self, line_id):
		shift_start = self.start_date 
		shift_end = self.end_date
		path = "KPI/Rejection/Get_RejectionCount"
		params = {'lineid' :line_id, 
				'shiftStart': shift_start,
				'shiftEnd': shift_end}
		result = system.db.runNamedQuery(path, params)
		new_dict = {}
		pyData = result #system.dataset.toPyDataSet(result)
		for i in pyData:
			new_dict[i[1]] = i[0]
		return new_dict
	
	###############################################################################
	
	## Modified by Sid,03-10-2025. Modified the logic to take the sub_section Average of (line 2 to 4)
	def plp_kpi(self, standard_cycle_time = 22):
	    """
	    Function: plp_kpi
	
	    Calculates and writes KPIs (OEE, Performance, Quality, Availability, Uptime, and Production)
	    for Plate Preparation (PLP) lines and the overall PLP section.
	
	    Returns:
	        None
	    """
	    plp_base_line_id = 'ABD2_BW{line}'  # PLP line identifier
	    plp_base_tag_path = '[default]Edge Nodes/AREML/ABD2/P02/SEC01/SUBSEC02/L0{line_no}'  # Tag path per line
	
	    ovl_tags = [
	        '[default]Edge Nodes/AREML/ABD2/P02/SEC01/kpi_sec_oee',
	        '[default]Edge Nodes/AREML/ABD2/P02/SEC01/kpi_sec_performance',
	        '[default]Edge Nodes/AREML/ABD2/P02/SEC01/kpi_sec_quality',
	        '[default]Edge Nodes/AREML/ABD2/P02/SEC01/kpi_sec_availability',
	        '[default]Edge Nodes/AREML/ABD2/P02/SEC01/kpi_sec_uptime'
	    ]
	
	    put_obj = ABD2.KPI.Put.Production(self.end_date)
	
	    subsec_production = 0
	    no_line = 4
	    ovl_plp_availability = 0.0
	    ovl_plp_quality = 0
	    ovl_plp_uptime = 0.0
	    ovl_plp_cycletime = 0.0
	
	    for line in range(1, no_line + 1):
	        plp_tag_path = plp_base_tag_path.format(line_no=line - 1)
	        plp_line_id = plp_base_line_id.format(line=line)
	
	        # Uptime
	        plp_uptime_path = plp_tag_path + '/kpi_line_uptime'
	        plp_uptime = self.Uptime_BWx(plp_line_id)
	        ovl_plp_uptime = float(ovl_plp_uptime) +float( plp_uptime)
	

	
	        # Availability
	        plp_avail_path = plp_tag_path + '/kpi_line_availability'
	        plp_availability = self.availability_bwx(plp_line_id)
	        ovl_plp_availability += plp_availability
	
	        # Quality
	        plp_quality_path = plp_tag_path + '/kpi_line_quality'
	        plp_quality = self.quality_bwx(plp_line_id)
	        ovl_plp_quality += plp_quality
	
	
	        # Production
	        plp_prod_path = plp_tag_path + '/kpi_line_production'
	        plp_production = self.plp_production(line)
	        subsec_production += plp_production
	        
	        # after paste plate weight
	        after_paste_pw = self.afr_paste_plate_wt(plp_line_id)
	        put_obj.put_after_paste_plate_wt(plp_line_id, after_paste_pw)
	        
	        # asg cycle time
	        plp_cycle_time = self.asg_cycle_time(plp_line_id)
	        
	        # plate type 
	        plate_data = self.plp_bwx_platetype(line)
	        plate_type = plate_data[0]
	        bunch_qty = plate_data[1]
	        print "platetype: ",plate_type
	        print "bunch_qty: ", bunch_qty
	        
	        #standard_cycle_time and Target production
	        plp_trg_production_path = plp_tag_path + '/kpi_line_trgproduction'
	        data = self.plp_bwx_std_cycletime(line,plate_type)
	        std_cycle_time = data[0]
	        target_production = data[1]
	        
	        # Performance
	        print "std_cycle: ", std_cycle_time
	        if bunch_qty != None and std_cycle_time!= None:
	        	standard_cycle_time = bunch_qty * float(std_cycle_time or 0)
	        else:
	        	standard_cycle_time = 0.0
	        plp_performance, p_cycletime = self.performance_bwx(plp_line_id, standard_cycle_time)
	        ovl_plp_cycletime += p_cycletime
	        plp_performance_path = plp_tag_path + '/kpi_line_performance'
	        
	        # OEE
	        plp_oee_path = plp_tag_path + '/kpi_line_oee'
	        plp_oee = plp_availability * plp_performance * plp_quality
	        
	        # insert into kpi value table 
	        put_obj.putUptime_BWx(plp_line_id, plp_uptime)
	        put_obj.putPerformance_BWx(plp_line_id, plp_performance) 
	        put_obj.putAvailability_BWx(plp_line_id, plp_availability)
	        put_obj.putQuality_BWx(plp_line_id, plp_quality)
	        put_obj.putOEE_BWx(plp_line_id, plp_oee)
	        put_obj.putProduction_Plp(plp_line_id, plp_production)
	        put_obj.put_plp_cycle_time(plp_line_id, plp_cycle_time)
	        # Write line-level KPIs
	        system.tag.writeBlocking(
	            [plp_uptime_path, plp_performance_path, plp_avail_path,
	             plp_quality_path, plp_oee_path, plp_prod_path,plp_trg_production_path],
	            [plp_uptime, plp_performance, plp_availability,
	             plp_quality, plp_oee, plp_production,target_production]
	        )
	        print "trg: ",target_production
	        print "write_complete"
	

	    
	###############################################################################
	def assy_kpi(self, no_line=8):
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
		asy_base_tag_path = '[default]Edge Nodes/AREML/ABD2/P02/SEC02/L0{line_no}'  # linelevel
		
		path = '[default]Edge Nodes/AREML/ABD2/P02'  # plant level
		ovl_tags = [
		    '[default]Edge Nodes/AREML/ABD2/P02/SEC02/kpi_sec_oee',
		    '[default]Edge Nodes/AREML/ABD2/P02/SEC02/kpi_sec_performance',
#		    '[default]Edge Nodes/AREML/ABD2/P02/SEC02/kpi_sec_quality',
		    '[default]Edge Nodes/AREML/ABD2/P02/SEC02/kpi_sec_availability',
		    '[default]Edge Nodes/AREML/ABD2/P02/SEC02/kpi_sec_uptime',
		    '[default]Edge Nodes/AREML/ABD2/P02/SEC02/kpi_sec_production',
		    '[default]Edge Nodes/AREML/ABD2/P02/SEC02/kpi_sec_trgproduction'
		]
		
		# assembly accumulators
		la_uptime = 0
		la_availability = 0
		la_quality = 0
		la_performance = 0
		la_production = 0
		la_trgproduction = 0
		
		asy_cycletime = 0
		asy_std_cycletime = 0
		asy_total_cycle_count = 0
		total_std_battery_count = 0
		assy_target_production = 0
		
		put_obj = ABD2.KPI.Put.Production(self.end_date)
		tag_paths =[]
		tag_values = []
		sec_prod = 0
		sec_trgproduction = 0
		logger = system.util.getLogger('get_assy_kpi')
		
		time_difference = system.date.secondsBetween(Utility.Date.parseDate(self.start_date), Utility.Date.parseDate(self.end_date))
		for line in range(1, no_line + 1):
			
			ovl_std_cycletime, avg_std_cycle_time, std_battery_count, std_cycletime,current_mold, current_battery_id = self.assy_std_cycletime(line)
			asy_std_cycletime += ovl_std_cycletime
			total_std_battery_count += std_battery_count
			
			
			asy_tag_path = asy_base_tag_path.format(line_no=line - 1)
			asy_line_id = asy_base_line_id.format(line=line)
			asy_bms_line_id = asy_base_bms_line_id.format(line=line)
			
			
			
			# uptime
			uptime = self.uptime_lx_cos(asy_line_id)
#			put_obj.putuptime_lx_cos(asy_line_id, uptime)
			la_uptime += uptime
			
			
			# downtime
			
			downtime = self.downtime_lx_cos(asy_line_id)
			
			
			# scheduled planned downtime 
			
			scheduled_planned_downtime = self.scheduled_planned_downtime_lx(line)
			
#			planned_downtime = 0
			
			# performance	
			
			performance, a_cycletime, a_total_count, avg_cycletime = self.Performance_Lx_COS(asy_line_id, avg_std_cycle_time)
#			put_obj.putPerformance_Lx_COS(asy_line_id, performance)
			asy_cycletime += a_cycletime
			asy_total_cycle_count += a_total_count
			la_performance += performance
			
			
			# availability
			
			availability = self.Availability_Lx_COS(asy_line_id)
			la_availability += availability
			
#			put_obj.putAvailability_Lx_COS(asy_line_id, availability)
			
			# quality
			
			quality = self.quality_lx_cos(asy_line_id)
			la_quality += quality
			
#			put_obj.putQuality_Lx_COS(asy_line_id, quality)
			
			# machine Status
			
			machine_data = system.db.runNamedQuery('KPI/Get/Machine_Status_Assy',{'tableName':asy_line_id,'shiftStart':self.start_date})
			present_status = str(system.tag.read(asy_tag_path + '/kpi_line_status').value)
			if machine_data:
				machine_status = machine_data[0][2]
				if machine_status == 'Down' and present_status!='Down':
					downtime_initiated = machine_data[0][1]
					system.tag.writeAsync(asy_tag_path + '/downtime_start_time',downtime_initiated)
#					system.util.invokeAsynchronous(Utility.Mtalkz.send_status, [line,downtime_initiated])
	#				Utility.Mtalkz.send_status(line,downtime_initiated)
			else:
				machine_status = system.tag.read(asy_tag_path + '/kpi_line_status').value
			logger.info(str(machine_status))
			
			# Target Production
#			time_difference = system.date.secondsBetween(Utility.Date.parseDate(self.start_date), Utility.Date.parseDate(self.end_date))
			if avg_std_cycle_time > 0:
				mul_factor = time_difference*(total_shift_time - (scheduled_planned_downtime*60))/total_shift_time
				assy_target_production = round(mul_factor / avg_std_cycle_time)
			else:
			    assy_target_production = 0
#			put_obj.putTrgProduction_Assy(asy_line_id, assy_target_production)
			la_trgproduction += assy_target_production
			sec_trgproduction += assy_target_production
			
			# oee
			oee = availability * performance * quality
#			put_obj.putOEE_Lx_COS(asy_line_id, oee)
			
			# production
			asy_prod = self.assy_production(line)
#			put_obj.putProduction_Assy(asy_line_id, asy_prod)
			la_production += asy_prod
			sec_prod += asy_prod
			
			# current Mold type
			#		    current_mold,current_battery_id = self.assy_mold_id(line)
#			put_obj.put_MoldID_Assy(asy_line_id, current_mold)
#			put_obj.put_BatteryID_Assy(asy_line_id, current_battery_id)
			
			# Average Cycle Time
#			put_obj.put_cos_cycletime_assy(asy_line_id, avg_cycletime)
			
			# Plate Inventory Before Cos
			
			###### Temperorly disabled by Sid 05/11/2025 ###################
#			plate_inv_bfr_cos_val = self.plate_inv_bfr_cos(asy_bms_line_id, asy_prod, 1)
#			put_obj.put_plateinv_bfr_cos(asy_line_id, plate_inv_bfr_cos_val)
			
			
			
			# assembly_production_lost 
			prod_lost_temp,recorded_downtime_sec = self.assy_production_lost(asy_line_id)
			prod_lost = prod_lost_temp if prod_lost_temp else 0
			recorded_downtime = recorded_downtime_sec/60.0 if recorded_downtime_sec else 0.0 
#			put_obj.putProductionLost_Assy(asy_line_id, prod_lost)
			
			#assembly_recorded_microstopage
			micro_stopage = 0 if (downtime - recorded_downtime)< 0 else (downtime- recorded_downtime)
			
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
			    [asy_uptime_path, asy_performance_path, asy_avail_path, asy_quality_path,
			     asy_prod_path, asy_trgproduction_path, asy_moldid_path,
			     asy_cycletime_path, asy_line_status,asy_downtime_path,
			     asy_std_cycletime_path, asy_production_lost_path,asy_recorded_dt_path,
			     asy_microstopage_path, asy_microprod_tag_path, asy_group_rejection_count_tagpath, 
			     asy_duf_rejection_count_tagpath, asy_plates_rejection_count_tagpath, asy_planned_downtime_lx_tagpath,asy_plates_nve_rejection_count_tagpath],
			    [uptime, performance, availability, oee, asy_prod,
			     assy_target_production, current_mold, avg_cycletime, machine_status, downtime,std_cycletime, prod_lost, recorded_downtime,
			     micro_stopage, micro_prod_lost, group_rejection, duf_rejection, plate_rejection, scheduled_planned_downtime,plate_nve_rejection]
			)
			
		
		# section assembly summary
		asy_line_id = 'P02_SEC02'
		if total_std_battery_count and asy_total_cycle_count != 0:
			sec_avg_std_cycle_time = round(asy_std_cycletime / total_std_battery_count, 2)
			sec_avg_cycle_time = round(asy_cycletime / asy_total_cycle_count, 4)
			a_performance = round(sec_avg_std_cycle_time / sec_avg_cycle_time, 4)
		else:
			sec_avg_std_cycle_time = 0
			sec_avg_cycle_time = 0
			a_performance = 0
#		put_obj.putPerformance_Lx_COS(asy_line_id, a_performance)
		
		a_availability = round(la_availability / no_line, 2)
#		put_obj.putAvailability_Lx_COS(asy_line_id, a_availability)
		
		a_quality = round(la_quality / no_line, 2)
#		put_obj.putQuality_Lx_COS(asy_line_id, a_quality)
		
		a_uptime = round(la_uptime / no_line, 2)
#		put_obj.putuptime_lx_cos(asy_line_id, a_uptime)
		
		a_production = sec_prod
#		put_obj.putProduction_Assy(asy_line_id, a_production)
		
#		put_obj.putTrgProduction_Assy(asy_line_id, sec_trgproduction)
		
		asy_oee = a_performance * a_quality * a_availability
#		put_obj.putOEE_Assy(asy_line_id,asy_oee)
		
#		values = [asy_oee, a_performance, a_quality, a_availability, a_uptime, a_production, sec_trgproduction]
		values = [asy_oee, a_performance, a_availability, a_uptime, a_production, sec_trgproduction]
		system.tag.writeBlocking(ovl_tags, values)



####################################################################################################################

	###############################################################################
	def assy_kpi_shift(self, no_line=8):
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
		asy_base_tag_path = '[default]Edge Nodes_Shift/AREML_Shift/ABD2/P02/SEC02/L0{line_no}'  # linelevel
		
		path = '[default]Edge Nodes_Shift/AREML_Shift/ABD2/P02'  # plant level
		ovl_tags = [
		    '[default]Edge Nodes_Shift/AREML_Shift/ABD2/P02/SEC02/kpi_sec_oee',
		    '[default]Edge Nodes_Shift/AREML_Shift/ABD2/P02/SEC02/kpi_sec_performance',
		    '[default]Edge Nodes_Shift/AREML_Shift/ABD2/P02/SEC02/kpi_sec_quality',
		    '[default]Edge Nodes_Shift/AREML_Shift/ABD2/P02/SEC02/kpi_sec_availability',
		    '[default]Edge Nodes_Shift/AREML_Shift/ABD2/P02/SEC02/kpi_sec_uptime',
		    '[default]Edge Nodes_Shift/AREML_Shift/ABD2/P02/SEC02/kpi_sec_production',
		    '[default]Edge Nodes_Shift/AREML_Shift/ABD2/P02/SEC02/kpi_sec_trgproduction'
		]
		
		# assembly accumulators
		la_uptime = 0
		la_availability = 0
		la_quality = 0
		la_performance = 0
		la_production = 0
		la_trgproduction = 0
		
		asy_cycletime = 0
		asy_std_cycletime = 0
		asy_total_cycle_count = 0
		total_std_battery_count = 0
		assy_target_production = 0
		
		put_obj = ABD2.KPI.Put.Production(self.end_date)
		
		sec_prod = 0
		sec_trgproduction = 0
		logger = system.util.getLogger('get_assy_kpi_shift')
		shift_performance_path = 'KPI/Put/Put_Peformance'
		for line in range(1, no_line + 1):
			ovl_std_cycletime, avg_std_cycle_time, std_battery_count, std_cycletime,current_mold, current_battery_id = self.assy_std_cycletime(line)
			asy_std_cycletime += ovl_std_cycletime
			total_std_battery_count += std_battery_count
			
			asy_tag_path = asy_base_tag_path.format(line_no=line - 1)
			asy_line_id = asy_base_line_id.format(line=line)
			asy_bms_line_id = asy_base_bms_line_id.format(line=line)
			
			# uptime
			uptime = self.uptime_lx_cos(asy_line_id)
			put_obj.putuptime_lx_cos(asy_line_id, uptime)
			la_uptime += uptime
			
			# downtime
			downtime = self.downtime_lx_cos(asy_line_id)
			
			# planned downtime 
			scheduled_planned_downtime = self.scheduled_planned_downtime_lx(line)
			
			# performance	
			performance, a_cycletime, a_total_count, avg_cycletime = self.Performance_Lx_COS(asy_line_id, avg_std_cycle_time)
			put_obj.putPerformance_Lx_COS(asy_line_id, performance)
			asy_cycletime += a_cycletime
			asy_total_cycle_count += a_total_count
			la_performance += performance
			
			# availability
			availability = self.Availability_Lx_COS(asy_line_id)
			la_availability += availability
			put_obj.putAvailability_Lx_COS(asy_line_id, availability)
			
			# quality
			quality = self.quality_lx_cos(asy_line_id)
			la_quality += quality
#			put_obj.putQuality_Lx_COS(asy_line_id, quality)
			
			# machine Status 
			
			machine_data = system.db.runNamedQuery('KPI/Get/Machine_Status_Assy',{'tableName':asy_line_id,'shiftStart':self.start_date})
			if machine_data:
				machine_status = machine_data[0][2]
			else:
				machine_status = system.tag.read(asy_tag_path + '/kpi_line_status').value
			print self.start_date, self.end_date
			# Target Production
			time_difference = system.date.secondsBetween(Utility.Date.parseDate(self.start_date), Utility.Date.parseDate(self.end_date))
			if avg_std_cycle_time > 0:
#				div_factor = (time_difference/total_shift_time)*planned_downtime
				mul_factor = time_difference*(total_shift_time - (scheduled_planned_downtime*60))/total_shift_time
#				assy_target_production = round((time_difference / avg_std_cycle_time) * 0.9, 0)
				assy_target_production = round(mul_factor / avg_std_cycle_time)
				
			else:
			    assy_target_production = 0
			put_obj.putTrgProduction_Assy(asy_line_id, assy_target_production)
			la_trgproduction += assy_target_production
			
			sec_trgproduction += assy_target_production
			
			# oee
			oee = availability * performance * quality
			put_obj.putOEE_Lx_COS(asy_line_id, oee)
			
			# production
			asy_prod = self.assy_production(line)
			put_obj.putProduction_Assy(asy_line_id, asy_prod)
			la_production += asy_prod
			sec_prod += asy_prod
			
			# variant change or type change - author sidharth 18/11/2025 rev 0
			
			changeover_data = self.changeover_count(line)
			variant_change_count = changeover_data[0]
			type_change_count = changeover_data[1]
			###################################### end
			
			
			shift_p_params = {'lineId':asy_line_id, 
				'shift':self.shift, 
				'target':assy_target_production, 
				'actual':asy_prod, 
				'startTime':self.start_date, 
				'endTime':self.end_date
					}
			system.db.runNamedQuery(shift_performance_path, shift_p_params)
			
			
			# current Mold type
			#		    current_mold,current_battery_id = self.assy_mold_id(line)
#			put_obj.put_MoldID_Assy(asy_line_id, current_mold)
#			put_obj.put_BatteryID_Assy(asy_line_id, current_battery_id)
			
			# Average Cycle Time
#			put_obj.put_cos_cycletime_assy(asy_line_id, avg_cycletime)
			
			# Plate Inventory Before Cos
			plate_inv_bfr_cos_val = self.plate_inv_bfr_cos(asy_bms_line_id, asy_prod, 1)
#			put_obj.put_plateinv_bfr_cos(asy_line_id, plate_inv_bfr_cos_val)
			
			# assembly_production_lost 
			prod_lost_temp,recorded_downtime_sec = self.assy_production_lost(asy_line_id)
			prod_lost = prod_lost_temp if prod_lost_temp else 0
			recorded_downtime = recorded_downtime_sec/60.0 if recorded_downtime_sec else 0.0 
#			put_obj.putProductionLost_Assy(asy_line_id, prod_lost)
			
			#assembly_recorded_microstopage
			micro_stopage = 0 if (downtime - recorded_downtime)< 0 else (downtime- recorded_downtime)
			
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
			asy_plates_nve_rejection_count_tagpath = asy_tag_path + '/kpi_line_nve_plates_rejection_count'
			asy_variantChangeCount_path  = asy_tag_path+'/variant_change_count'
			asy_typeChangeCount_path = asy_tag_path +'/type_change_count'

			
			system.tag.writeBlocking(
			    [asy_uptime_path, asy_performance_path, asy_avail_path, asy_quality_path,
			     asy_oee_path, asy_prod_path, asy_trgproduction_path, asy_moldid_path,
			     asy_cycletime_path, asy_plateinv_bfr_cos_path,asy_line_status,asy_downtime_path,
			     asy_std_cycletime_path, asy_production_lost_path,asy_recorded_dt_path,
			     asy_microstopage_path, asy_microprod_tag_path, asy_group_rejection_count_tagpath, 
			     asy_duf_rejection_count_tagpath, asy_plates_rejection_count_tagpath, asy_plates_nve_rejection_count_tagpath,
			     asy_typeChangeCount_path,asy_variantChangeCount_path],
			    [uptime, performance, availability, quality, oee, asy_prod,
			     assy_target_production, current_mold, avg_cycletime, plate_inv_bfr_cos_val, machine_status, downtime,std_cycletime, prod_lost, recorded_downtime,
			     micro_stopage, micro_prod_lost, group_rejection, duf_rejection, plate_rejection, plate_nve_rejection, type_change_count, variant_change_count]
			)
			print 'var change: ', variant_change_count
		
		# section assembly summary
		asy_line_id = 'P02_SEC02'
		if total_std_battery_count and asy_total_cycle_count != 0:
			sec_avg_std_cycle_time = round(asy_std_cycletime / total_std_battery_count, 2)
			sec_avg_cycle_time = round(asy_cycletime / asy_total_cycle_count, 4)
			a_performance = round(sec_avg_std_cycle_time / sec_avg_cycle_time, 4)
		else:
			sec_avg_std_cycle_time = 0
			sec_avg_cycle_time = 0
			a_performance = 0
		put_obj.putPerformance_Lx_COS(asy_line_id, a_performance)
		
		a_availability = round(la_availability / no_line, 2)
		put_obj.putAvailability_Lx_COS(asy_line_id, a_availability)
		
		a_quality = round(la_quality / no_line, 2)
		put_obj.putQuality_Lx_COS(asy_line_id, a_quality)
		
		a_uptime = round(la_uptime / no_line, 2)
		put_obj.putuptime_lx_cos(asy_line_id, a_uptime)
		
		a_production = sec_prod
		put_obj.putProduction_Assy(asy_line_id, a_production)
		
		put_obj.putTrgProduction_Assy(asy_line_id, sec_trgproduction)
		
		asy_oee = a_performance * a_quality * a_availability
		
		logger.info('sec_trg_prod: %s'%str(sec_trgproduction))
		print sec_trgproduction
		values = [asy_oee, a_performance, a_quality, a_availability, a_uptime, a_production, sec_trgproduction]
		system.tag.writeBlocking(ovl_tags, values)
		
		
#####################################################################################################################
	from java.util.concurrent import Executors, TimeUnit
	from functools import partial
	import system
	
	def assy_kpi_parallel(self, no_line=8):
	    """
	    Parallel version of assy_kpi using ThreadPoolExecutor inside invokeAsynchronous
	    """
	    total_shift_time = 28800
	    path = '[default]Edge Nodes/AREML/ABD2/P02'
	    ovl_tags = [
	        '[default]Edge Nodes/AREML/ABD2/P02/SEC02/kpi_sec_oee',
	        '[default]Edge Nodes/AREML/ABD2/P02/SEC02/kpi_sec_performance',
	        '[default]Edge Nodes/AREML/ABD2/P02/SEC02/kpi_sec_availability',
	        '[default]Edge Nodes/AREML/ABD2/P02/SEC02/kpi_sec_uptime',
	        '[default]Edge Nodes/AREML/ABD2/P02/SEC02/kpi_sec_production',
	        '[default]Edge Nodes/AREML/ABD2/P02/SEC02/kpi_sec_trgproduction'
	    ]
	
	    logger = system.util.getLogger('get_assy_kpi_parallel')
	    time_difference = system.date.secondsBetween(
	        Utility.Date.parseDate(self.start_date),
	        Utility.Date.parseDate(self.end_date)
	    )
	
	    # Shared accumulators (will be collected from results)
	    results = []
	
	    # This function will run per line
	    def calculate_line_kpi(line):
	        try:
	            asy_base_line_id = 'ABD2_L{line}_COS'.format(line=line)
	            asy_base_bms_line_id = 'ABD2_L{line}_BMS'.format(line=line)
	            asy_tag_path = '[default]Edge Nodes/AREML/ABD2/P02/SEC02/L0{line_no}'.format(line_no=line - 1)
	
	            # === All your existing per-line logic starts here ===
	            ovl_std_cycletime, avg_std_cycle_time, std_battery_count, std_cycletime, current_mold, current_battery_id = self.assy_std_cycletime(line)
	
	            uptime = self.uptime_lx_cos(asy_line_id)
	            downtime = self.downtime_lx_cos(asy_line_id)
	            scheduled_planned_downtime = self.scheduled_planned_downtime_lx(line)
	
	            performance, a_cycletime, a_total_count, avg_cycletime = self.Performance_Lx_COS(asy_line_id, avg_std_cycle_time)
	            availability = self.Availability_Lx_COS(asy_line_id)
	            quality = self.quality_lx_cos(asy_line_id)
	
	            # Machine status
	            machine_data = system.db.runNamedQuery('KPI/Get/Machine_Status_Assy', {'tableName': asy_line_id, 'shiftStart': self.start_date})
	            present_status = str(system.tag.read(asy_tag_path + '/kpi_line_status').value)
	            if machine_data and machine_data[0][2] == 'Down' and present_status != 'Down':
	                downtime_initiated = machine_data[0][1]
	                system.tag.writeAsync(asy_tag_path + '/downtime_start_time', downtime_initiated)
	                machine_status = 'Down'
	            else:
	                machine_status = system.tag.read(asy_tag_path + '/kpi_line_status').value or 'Unknown'
	
	            # Target Production
	            if avg_std_cycle_time > 0:
	                mul_factor = time_difference * (total_shift_time - (scheduled_planned_downtime * 60)) / total_shift_time
	                assy_target_production = round(mul_factor / avg_std_cycle_time)
	            else:
	                assy_target_production = 0
	
	            oee = availability * performance * quality if availability and performance and quality else 0
	            asy_prod = self.assy_production(line)
	
	            prod_lost_temp, recorded_downtime_sec = self.assy_production_lost(asy_line_id)
	            prod_lost = prod_lost_temp or 0
	            recorded_downtime = (recorded_downtime_sec / 60.0) if recorded_downtime_sec else 0.0
	            micro_stopage = max(downtime - recorded_downtime, 0)
	            micro_prod_lost = (micro_stopage * 60.0) / avg_std_cycle_time if avg_std_cycle_time > 0 and micro_stopage > 0 else 0
	
	            rejection_count = self.rejectionCount(asy_line_id) or {}
	            group_rejection = rejection_count.get('Group', 0)
	            duf_rejection = rejection_count.get('DUF', 0)
	            plate_rejection = rejection_count.get('+ve Plate', 0)
	            plate_nve_rejection = rejection_count.get('-ve Plate', 0)
	
	            # === Write all line-level tags (still fast, done per thread) ===
	            tag_paths = [
	                asy_tag_path + '/kpi_line_uptime',
	                asy_tag_path + '/kpi_line_performance',
	                asy_tag_path + '/kpi_line_availability',
	                asy_tag_path + '/kpi_line_quality',
	                asy_tag_path + '/kpi_line_oee',
	                asy_tag_path + '/kpi_line_production',
	                asy_tag_path + '/kpi_line_trgproduction',
	                asy_tag_path + '/kpi_line_currentmold',
	                asy_tag_path + '/kpi_line_cos_cycle_time',
	                asy_tag_path + '/kpi_line_status',
	                asy_tag_path + '/kpi_line_downtime',
	                asy_tag_path + '/kpi_line_std_cycletime',
	                asy_tag_path + '/kpi_line_production_lost',
	                asy_tag_path + '/kpi_recorded_downtime',
	                asy_tag_path + '/kpi_recorded_microstoppage',
	                asy_tag_path + '/kpi_line_micro_prod_lost',
	                asy_tag_path + '/kpi_line_group_rejection_count',
	                asy_tag_path + '/kpi_line_duf_rejection_count',
	                asy_tag_path + '/kpi_line_pve_plates_rejection_count',
	                asy_tag_path + '/kpi_scheduled_downtime',
	                asy_tag_path + '/kpi_line_nve_plates_rejection_count'
	            ]
	
	            tag_values = [
	                uptime, performance, availability, quality, oee, asy_prod,
	                assy_target_production, current_mold, avg_cycletime, machine_status,
	                downtime, std_cycletime, prod_lost, recorded_downtime,
	                micro_stopage, micro_prod_lost, group_rejection, duf_rejection,
	                plate_rejection, scheduled_planned_downtime, plate_nve_rejection
	            ]
	
#	            system.tag.writeBlocking(tag_paths, tag_values)
	
	            # Return aggregated values
	            return {
	                'uptime': uptime,
	                'availability': availability,
	                'quality': quality,
	                'performance': performance,
	                'production': asy_prod,
	                'trgproduction': assy_target_production,
	                'std_cycletime': ovl_std_cycletime,
	                'total_std_battery_count': std_battery_count,
	                'cycletime': a_cycletime,
	                'total_cycle_count': a_total_count
	            }
	        except Exception as e:
	            logger.warn("Error calculating KPI for line %d: %s" % (line, str(e)))
	            return {k: 0 for k in ['uptime','availability','quality','performance','production','trgproduction','std_cycletime','total_std_battery_count','cycletime','total_cycle_count']}
	
	    # === MAIN PARALLEL EXECUTION ===
	    def run_parallel():
	        executor = Executors.newFixedThreadPool(min(no_line, 8))  # Limit thread count
	        try:
	            futures = [executor.submit(calculate_line_kpi, line) for line in range(1, no_line + 1)]
	            for future in futures:
	                results.append(future.get(60, TimeUnit.SECONDS))  # 60s timeout per line
	        finally:
	            executor.shutdown()
	
	        # === Aggregate results after all lines complete ===
	        total_std_battery_count = sum(r['total_std_battery_count'] for r in results)
	        asy_total_cycle_count = sum(r['total_cycle_count'] for r in results)
	        asy_std_cycletime = sum(r['std_cycletime'] for r in results)
	        asy_cycletime = sum(r['cycletime'] for r in results)
	
	        sec_prod = sum(r['production'] for r in results)
	        sec_trgproduction = sum(r['trgproduction'] for r in results)
	
	        avg_availability = sum(r['availability'] for r in results) / no_line
	        avg_quality = sum(r['quality'] for r in results) / no_line
	        avg_uptime = sum(r['uptime'] for r in results) / no_line
	
	        if total_std_battery_count > 0 and asy_total_cycle_count > 0:
	            sec_avg_std_cycle_time = round(asy_std_cycletime / total_std_battery_count, 2)
	            sec_avg_cycle_time = round(asy_cycletime / asy_total_cycle_count, 4)
	            a_performance = round(sec_avg_std_cycle_time / sec_avg_cycle_time, 4)
	        else:
	            a_performance = 0
	
	        asy_oee = a_performance * avg_quality * avg_availability
	
	        # Write section-level KPIs
	        values = [asy_oee, a_performance, avg_availability, avg_uptime, sec_prod, sec_trgproduction]
#	        system.tag.writeBlocking(ovl_tags, values)
	
	        logger.info("Parallel assembly KPI calculation completed for %d lines" % no_line)
	
	    # === Fire and forget (or await if in gateway scope) ===
	    system.util.invokeAsynchronous(run_parallel)
#####################################################################################################################
# Author: S Anil Kumar
# Timestamp: 13/08/2025
# Modified By: 
# Description: Script to get the energy consumption for plateprep 
#####################################################################################################################
def ems_plp():
    try:
		section_production = system.db.runNamedQuery('KPI/Get/PLP_Production_Section_ems')[0][0]
		path = 'KPI/Get/Ems_Plp'
		result = system.db.runNamedQuery(path)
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

            result = system.db.runNamedQuery(path, params)
            energy = result.getValueAt(0, 0)
#            section_production = float(system.tag.read(tag_path).value)
            section_production  = system.db.runNamedQuery('KPI/Get/Assy_Production_Section_ems')[0][0]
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
    	section_production = system.db.runNamedQuery('KPI/Get/Assy_Production_Section_ems')[0][0]
        path = 'KPI/Get/Ems_Assembly'
        result = system.db.runNamedQuery(path)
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
	now = system.date.now()
	line = int(line.split(' ')[1])
	line_id ='ABD2_L{line}_COS'.format(line = line)
	result  = system.db.runNamedQuery('KPI/Andons/BestCycleTime/Get_Previous_PN',{'lineId':line,'previousPN':pre_pn})
	
	if len(result)>0:
		pnId = result.getValueAt(0, 'id')
		last_part_number = result.getValueAt(0, 'partnumber')
		pre_start_time = result.getValueAt(0,'starttime')
		if current_part_number != last_part_number:
			cycleTime = system.db.runNamedQuery('KPI/Andons/BestCycleTime/Get_Avg_CycleTime',{
			'startTime':pre_start_time, 
			'endTime':now,
			'tableName':line_id})[0][0]
			system.db.runNamedQuery("KPI/Andons/BestCycleTime/Update_PN", {'endTime':now, 'cycleTime':cycleTime, 'pnId':pnId})
			system.db.runNamedQuery("KPI/Andons/BestCycleTime/Insert_PN", {'partnumber':current_part_number, 'lineId':line})
	else:
		
		system.db.runNamedQuery("KPI/Andons/BestCycleTime/Insert_PN", {'partnumber':current_part_number, 'lineId':line})

#####################################################################################################################
# Author: S Anil Kumar
# Timestamp: 13/08/2025
# Modified By:
# Description: Script that inserts the standard cycle time for the mold/ itemcode 

#####################################################################################################################
def refresh_cycletime_shift():
	pn_ds = system.db.runNamedQuery('KPI/Andons/BestCycleTime/Get_PN_List')
	row_count = pn_ds.getRowCount()
	now = system.date.now()
	if row_count>0:
		for row in range(row_count):
			pn = pn_ds.getValueAt(row, 'partnumber')
			pn_id =pn_ds.getValueAt(row, 'id')
			line = pn_ds.getValueAt(row, 'lineid')
			line_id ='ABD2_L{line}_COS'.format(line = line)
			start_time  =pn_ds.getValueAt(row, 'starttime')
			cycleTime = system.db.runNamedQuery('KPI/Andons/BestCycleTime/Get_Avg_CycleTime',{
			'startTime':start_time, 
			'endTime':now,
			'tableName':line_id})[0][0]
			system.db.runNamedQuery("KPI/Andons/BestCycleTime/Update_PN", {'endTime':now, 'cycleTime':cycleTime, 'pnId':pn_id})
			system.db.runNamedQuery("KPI/Andons/BestCycleTime/Insert_PN", {'partnumber':pn, 'lineId':line})


#####################################################################################################################
# Author: S Anil Kumar
# Timestamp: 13/08/2025
# Modified By: 
# Description: Script that inserts the standard cycle time for the mold/ itemcode 
#####################################################################################################################
def refresh_downtime_tracking():
	for line in range(9):
		tableName = 'ABD2_L{line}_COS'.format(line =line)
		open_downtime = system.db.runNamedQuery('KPI/BreakdownTracker/Get_OpenDowntime', {'lineName':tableName})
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
				newShift = system.db.runNamedQuery('Utility/getCurrentShift')
				shift_end = newShift[0]['StartDateTime']
				current_shift = newShift[0]['ShiftName']
				item_code = open_downtime[0]['ItemCode']
				std_cycle_time = open_downtime[0]['StdCycleTime']
				update_query = system.db.runNamedQuery("KPI/BreakdownTracker/Update_Data", {
				 
				 "EndTime"  :shift_end,
				 "DowntimeID" : downtime_id}
				 ) 
				logger.info(str({
				 "EndTime"  :shift_end,
				 "DowntimeID" : downtime_id}))
				SourceId = None
				insert_query = 	system.db.runNamedQuery("KPI/BreakdownTracker/Insert_Data", {
				 "Sectionkey" :section_key,
				 "SubsecKey"  :subsection_key,
				 "LineKey"  :line_key,
				 "EquipmentKey"  :equipment_key,
				 "StartTime"  :shift_end,
				 "Shift"  : current_shift,
				 "ItemCode":item_code, 
				 "StdCycleTime":std_cycle_time,
				 "SourceId"     : SourceId}
				 )
				logger.info(str({
				 "Sectionkey" :section_key,
				 "SubsecKey"  :subsection_key,
				 "LineKey"  :line_key,
				 "EquipmentKey"  :equipment_key,
				 "StartTime"  :shift_end,
				 "Shift"  : current_shift,
				 "ItemCode":item_code, 
				 "StdCycleTime":std_cycle_time}))

#####################################################################################################################
# Author: S Anil Kumar
# Timestamp: 01/08/2025
# Modified By: 
# Description: Script Fetches the downtime and inserts the downtime into the downtimetracking screen
#####################################################################################################################

def getDowntime(tableName, std_cycle_time, item_code, status):
	import sys
	logger = system.util.getLogger('Machine Status')
	logger.info(str(status+','+tableName+','+str(std_cycle_time)+','+item_code))
	# check for which line and equipment currently considering the COS equipment 
	try:
		if 'COS' in tableName.split('_'):
			# get the equipment key of COS equipment 
			logger.info('1')
			key_list = system.db.runNamedQuery('KPI/BreakdownTracker/Get_Equipment_Dt',{'equipment':'Cast On Strap'})
			equipment_key =key_list[0]['equipmentKey']
			section_key = key_list[0]['sectionKey']
			subsection_key = key_list[0]['subsectionKey']
	
		else:
			return
		# get the latest cos time for the corresponding line
		ds =system.db.runNamedQuery('KPI/BreakdownTracker/Get_LatestCosTime', {'tableName':tableName})
		logger.info('2')
		last_time  = ds[0][0]
		last_shift = ds[0][1]
		time_dif = system.date.minutesBetween( last_time, system.date.now())
		line_key =system.db.runPrepQuery('select linekey from line where lineId= ?', [tableName],'localhost')
		#check for open downtime 
		logger.info('3')
		logger.info(str(status=='Down'))
		if status == 'Down' : #and open_rowCount == 0
			logger.info('4')
			SourceId = None
			insert_query =system.db.runNamedQuery(project = 'AREML', path ="KPI/BreakdownTracker/Insert_Data",parameters= {
				 "Sectionkey" :section_key,
				 "SubsecKey"  :subsection_key,
				 "LineKey"  :line_key,
				 "EquipmentKey"  :equipment_key,
				 "StartTime"  :last_time,
				 "Shift"  : last_shift,
				 "ItemCode":item_code, 
				 "StdCycleTime":std_cycle_time,
				 "SourceId"     : SourceId}
				 ,getKey = True)
		
			logger.info(str({
				 "Sectionkey" :section_key,
				 "SubsecKey"  :subsection_key,
				 "LineKey"  :line_key,
				 "EquipmentKey"  :equipment_key,
				 "StartTime"  :last_time,
				 "Shift"  : last_shift,
				 "ItemCode":item_code, 
				 "StdCycleTime":std_cycle_time,
				 "SourceId"     : SourceId,
				 'key':insert_query}))
		else:
			open_downtime = system.db.runNamedQuery('KPI/BreakdownTracker/Get_OpenDowntime', {'lineName':tableName})
			open_rowCount = open_downtime.getRowCount()
			logger.info(str(status == 'Running'))
			logger.info(str(open_rowCount)+','+'row count')
			if open_rowCount>0 and status == 'Running':
				section_key = open_downtime[0]['sectionkey']
				subsection_key = open_downtime[0]['subsectionkey']
				line_key = open_downtime[0]['linekey']
				downtime_id = open_downtime[0]['downtimeid']
				last_shift = open_downtime[0]['shift']
				equipment_key = open_downtime[0]['equipmentKey']
				current_shift = Utility.Date.currnetShift().get('ShiftName')
				logger.info('7')
				downtime_id = open_downtime[0]['downtimeid']
				update_query = system.db.runNamedQuery("KPI/BreakdownTracker/Update_Data", {
					 
					 "EndTime"  :last_time,
					 "UpdatedTime":system.date.now(),
					 "DowntimeID" : downtime_id}
					 ) 
				logger.info(str({
					 
					 "EndTime"  :last_time,
					 "UpdatedTime":system.date.now(),
					 "DowntimeID" : downtime_id}))
			else:
				logger.info('else block')
	except:
		logger.info('error')
		logger.info(str(sys.exc_info()))
			
			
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
####################################################################################################################################