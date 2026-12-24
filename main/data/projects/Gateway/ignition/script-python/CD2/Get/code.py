## Developed by Sid, 03/08/2025, updated on 23/09/2025 ###
## Updated By Sid, 26/11/2025

import sys
import datetime

#from datetime import datetime

db_error = "sql query error"
script_error = "script error"
g_logger = system.util.getLogger('get_script')

#def tag_paths(plant_id, section):
#	line_items = ['OEE', 'Performance','Availability', 'Quality','Production','Uptime']
#	base_path = '[AREML]{plant_id}/KPIPlant{item}' if not section \
#	            else '[AREML]{plant_id}/{section}/KPISec{item}'
#	return [
#	    base_path.format(plant_id=plant_id, section=section, item=item)
#	    for item in line_items
#	    ]

class Production:
	def __init__(self, date, shift = False, daily = False):
		"""
		Class constructor
		"""
		from java.text import SimpleDateFormat
		fmt = SimpleDateFormat("yyyy-MM-dd HH:mm:ss")
		
		shift_details = Utility.Date.shift_CD2(date)
		self.start_date = Utility.Date.datetimeStringFormat(Utility.Date.shift_CD2(date).get('StartDateTime'))
		self.shift_name = shift_details.get('ShiftName')
		if not daily:
			if not shift:
				self.end_date = Utility.Date.datetimeStringFormat(date)
				self.shifts = self.shift_name ### new logic for rejection
			else:
				self.end_date = Utility.Date.datetimeStringFormat(shift_details.get('EndDateTime'))
				self.shifts = self.shift_name
			print self.start_date, self.end_date
		else: 
			daily_end_date = system.date.addHours(system.date.addDays(system.date.parse(date), 1),-2) ### The dateTime shouldn't be more than 8Am ##
			daily_details = Utility.Date.shift_CD2(daily_end_date)
			self.end_date = Utility.Date.datetimeStringFormat(daily_details.get('EndDateTime'))
			self.shifts = 'A,B,C' # new logic for rejection
		print 'Start: ', self.start_date
		print 'End: ', self.end_date
			
#		fmt = "%Y-%m-%d %H:%M:%S"
#		start_dt = datetime.strptime(self.start_date, fmt)
#		end_dt   = datetime.strptime(self.end_date, fmt)
		start_dt =fmt.parse(self.start_date)
		end_dt = fmt.parse(self.end_date)
		date_diff = end_dt.getTime() - start_dt.getTime()
		
		self.date_diff_sec = date_diff/1000
		print 'diff: ', self.date_diff_sec
		
		
#########################################################################################################
	def common_KPIs_CD2(self,table_name='M3_Data',table_number=3,division_factor=1.0,cavity=2,cycle_time =58.0):
		"""
		Formula = Sum of Cycle_Time / (Current Datetime - Shift Start Datetime)
		"""
		standard_cycle_time = cycle_time
#		cavity = 2
		start_date_time = self.start_date
		end_date_time = self.end_date
		path = "CD2/KPI/Get/CD2_L1_KPIs"
		params = {
		'startdatetime': start_date_time,
		'enddatetime':end_date_time,
		'standard_cycletime': standard_cycle_time,
		'cavity' : cavity,
		'quality': 1.0,
		'planned_downtime' : 0.0,
		'table_name' : table_name,
		'table_number':table_number,
		'divisionFactor':float(division_factor)
		}
		
#		result = system.db.execQuery(path, params)
#		print result[0]['avg_cycletime']
#		print result[0]['availability']

		try:
			
			result = system.db.execQuery(path, params)
			avg_cycletime = round(result[0]['avg_cycletime'],2)
			
			performance = round(result[0]['performance'],2)
			if performance is None:
				raise ValuError (" Null Value returned")
			uptime_percent = round(result[0]['uptime_per'],2)
			uptime = round(result[0]['uptime'],2)
			elapsed_time = round(result[0]['time_difference'],2)
			production = int(result[0]['production'])
			cycle_count = int(result[0]['cycle_count'])
			quality = round(result[0]['quality'],2)
			OEE = round(result[0]['OEE'],2)
			availability = round(result[0]['availability'],2)
			trg_production = int(round(elapsed_time/cycle_time,0)*cavity)
			max_cycle_time = result[0]['Max_CycleTime']
			min_cycle_time = result[0]['Min_CycleTime']
			standard_deviation = result[0]['Standard_Deviation']
			
			output = {'avg_cycletime':avg_cycletime,'performance':performance,
				'uptime_percent':uptime_percent,'uptime':uptime,
				'elapsed_time':elapsed_time,'production':production,
				'quality':quality, 'OEE':OEE, 'availability':availability,
				'trg_production' : trg_production,'cycle_count': cycle_count,
				'Max_Cycle_Time':max_cycle_time,'Min_Cycle_Time': min_cycle_time
				,'standard_deviation':standard_deviation}
			
			
			return output
		except TypeError as t:
			method_name = Utility.Constants.methodName
#			error = Utility.Methods.error_log(method_name, db_error)
			result = system.db.execQuery(path, params)
			cycle_count = int(result[0]['cycle_count'])
			output = {'avg_cycletime':0,'performance':0,
				'uptime_percent':0,'uptime':0,
				'elapsed_time':0,'production':0,
				'quality':1.0, 'OEE':0, 'availability':0,'trg_production' : 0,'cycle_count':cycle_count}
			return output
		except ValueError as e:
			method_name = Utility.Constants.methodName
#			error = Utility.Methods.error_log(method_name, db_error)
			result = system.db.execQuery(path, params)
			cycle_count = int(result[0]['cycle_count'])
			output = {'avg_cycletime':0,'performance':0,
				'uptime_percent':0,'uptime':0,
				'elapsed_time':0,'production':0,
				'quality':1.0, 'OEE':0, 'availability':0,'trg_production' : 0,'cycle_count':cycle_count}
			return output
		except :
			method_name = Utility.Constants.methodName
#			error = Utility.Methods.error_log(method_name, db_error)
			output = {'avg_cycletime':0,'performance':0,
				'uptime_percent':0,'uptime':0,
				'elapsed_time':0,'production':0,
				'quality':1.0, 'OEE':0, 'availability':0,'trg_production' : 0,'cycle_count':0}
			return output
#####################################################################################	
	######## Script to fetch Performance and production when there is multiple recipe in a shift ####
	####Author Sidharth , Date: 25/11/2025 ###########

	def get_performance_production(self,table_name,line_name,machine_id):
		start_date_time = self.start_date
		end_date_time = self.end_date
		production = 0
		prod_CTavg = 0.0
		prod_std = 0.0
		cycle_count = 0
		trg_production = 0
		total_runtime = 0.0
#		fmt = "%Y-%m-%d %H:%M:%S"
#		start_dt = datetime.strptime(start_date_time, fmt)
#		end_dt   = datetime.strptime(end_date_time, fmt)
#		date_diff = end_dt - start_dt
#		date_diff_sec = date_diff.total_seconds()
#		obj = CD2.Get.Production(end_date_time)
		path = 'CD2/KPI/Get/Get_Perfx_Prod'
		params = {
		'startdatetime' :start_date_time,
		'enddatetime' : end_date_time,
		'table_name' : table_name}
		
		path1 = 'CD2/KPI/Get/Get_Recipe_Runtime'
		try:
			result = system.db.execQuery(path,params)
			recipe_runtime_data = system.db.execQuery(path1,params)
			for row in result:
	#			print row['MoldName']
				cycle_count += row['Production']
				prod_CTavg += row['AverageCycleTime']*row['Production']
				recipe_name = row['MoldName']
				if recipe_name.strip() == '' or recipe_name.strip() is None:
					sop_path = 'CD2/KPI/Get/Get_LatestMold_Frm_SOP'
					sop_params = { 'machineID':machine_id, 'lineName': line_name}
					try:
						sop_recipe_data = system.db.execQuery(sop_path, sop_params)
						sop_recipe = sop_recipe_data.getValueAt(0,0)
					except:
						sop_recipe = 'NA'
					recipe_name = sop_recipe
				else:
					pass
	#			print 'tt:',line_name, machine_id, recipe_name
				meta = self.get_meta_data(line_name, machine_id,recipe_name)
	#			print meta
				std_cycle_time = meta[3]
				cavity = meta[2]
	#			print 'cavity: ',cavity
	#			print "prod: " ,cavity*row['Production'] 
				production += (cavity*row['Production'])
	#			print 'std: ' ,std_cycle_time
				prod_std += std_cycle_time * row['Production']
				for recipe in recipe_runtime_data:
					if recipe[0]== recipe_name:
						runtime = recipe[1]
	#					print 'runttime: ', runtime
						total_runtime += runtime
						trg_production += int((runtime/std_cycle_time)*cavity)
					else: pass
			try: 
				avg_cycle_time = prod_CTavg/cycle_count
				avg_std_cycle_time = prod_std/cycle_count
	#			trg_production = int(self.date_diff_sec/avg_std_cycle_time)
				performance = prod_std/prod_CTavg
			except ZeroDivisionError:
				avg_cycle_time = 0.0
				avg_std_cycle_time = 0.0
				performance = 0.0
		except:
			avg_cycle_time = 0.0
			avg_std_cycle_time = 0.0
			performance = 0.0
			production = 0
			trg_production = 0
			cycle_count = 0
#		print 'total runtime: ', total_runtime
#		print performance
#		print avg_cycle_time
		return performance, production,trg_production, cycle_count, avg_cycle_time, avg_std_cycle_time
		
#########################################################################################################
#####################################################################################	
	######## Script to fetch Performance and production when there is multiple recipe in a shift ####
	### And to take the recipe/Mold name from the SOP data when you don't have mold name in machine table #########
	####Author Sidharth , Date: 22/01/2026 ###########

	def get_performance_production_rev1_old(self,table_name,line_name,machine_id,cycle_time_in = 75,cavity_in = 8):
		start_date_time = self.start_date
		end_date_time = self.end_date
		production = 0
		prod_CTavg = 0.0
		prod_std = 0.0
		cycle_count = 0
		trg_production = 0
		total_runtime = 0.0
		path = 'CD2/KPI/Get/Get_Perfx_Prod' #### returns the mold name , production, Avg Cycle time from Machine Table#####
		params = {
		'startdatetime' :start_date_time,
		'enddatetime' : end_date_time,
		'table_name' : table_name}
		
		path1 = 'CD2/KPI/Get/Get_Recipe_Runtime'   ### returns recipe runtime from Machine Table
		
		try:
			result = system.db.execQuery(path,params)
			recipe_runtime_data = system.db.execQuery(path1,params)
			

			### New Logic Author : Sidharth V 2026-03-23 17:50 ######
			if result or recipe_runtime_data:
				
				if not result:
					### only calculate target if there is no records in Machine Table ###
					
					sop_path = 'CD2/KPI/Get/Get_mold_data frm_SOP'
					sop_params = {'starttime':start_date_time,
					'endtime': end_date_time,
					'machineID':machine_id,
					'lineName': line_name}
					try:
						sop_recipe_data = system.db.execQuery(sop_path, sop_params) ### get the Mold data from SOP table for each molds in the shift####

						if sop_recipe_data:
							for row in sop_recipe_data:  ### loop throgh each mold data and retun the data ###
								
								recipe_name = str(row['mold_name'])
								
								meta = self.get_meta_data(line_name, machine_id, recipe_name)
								
								std_cycle_time = float(meta[3])
								cavity = meta[2]
								runtime = row['runtime']*60.0

								cycle_count_m = 0
								avg_cycletime_m = 0.0	
									
								prod_CTavg += (avg_cycletime_m * cycle_count_m)
								production += (cavity*cycle_count_m)
								prod_std += (std_cycle_time* cycle_count_m)
								cycle_count += cycle_count_m
								total_runtime += runtime
								
								
								trg_production += round((runtime/std_cycle_time)*float(cavity),0)

								
						else:
							meta = self.get_meta_data(line_name, machine_id, 'NA')
							std_cycle_time = float(meta[3])
							cavity = meta[2]
							startdatetime = self.start_date
							enddatetime = self.end_date
							runtime = system.date.secondsBetween(system.date.parse(startdatetime), system.date.parse(enddatetime))

								
							prod_params = {'startdatetime' :startdatetime,
											'enddatetime' : enddatetime,
											'table_name' : table_name}
							result = system.db.execQuery(path,prod_params)
							
							if result.getRowCount() > 0 :
								cycle_count_m = result.getValueAt(0,'Production')
								avg_cycletime_m = result.getValueAt(0,'AverageCycleTime')
								
								prod_CTavg += (avg_cycletime_m * cycle_count_m)
								production += (cavity*cycle_count_m)
								prod_std += (std_cycle_time* cycle_count_m)
								cycle_count += cycle_count_m
								total_runtime += runtime
								
								trg_production += round((runtime/std_cycle_time)*float(cavity),0)
							else:
								pass
					except:
						trg_production = 0
				else: 
					pass
					
				#########################
				for row in result:

					recipe_name = str(row['MoldName'])

					if (recipe_name.strip() == '' or recipe_name.strip() == 'NA' or recipe_name == 'None' or recipe_name is None) and len(result)<= 1: ## check the mold name exist in machine table ###
						sop_path = 'CD2/KPI/Get/Get_mold_data frm_SOP'
						sop_params = {'starttime':start_date_time,
						'endtime': end_date_time,
						'machineID':machine_id,
						'lineName': line_name}
						
						try:
							
							sop_recipe_data = system.db.execQuery(sop_path, sop_params) ### get the Mold data from SOP table for each molds in the shift####

							
							if sop_recipe_data:
								for row in sop_recipe_data:  ### loop throgh each mold data and retun the data ###
									
									recipe_name = str(row['mold_name'])
									
									meta = self.get_meta_data(line_name, machine_id, recipe_name)
									
									std_cycle_time = float(meta[3])
									cavity = meta[2]
									runtime = row['runtime']*60.0
									startdatetime = row['starttime']
									enddatetime = row['endtime']
									
									prod_params = {'startdatetime' :startdatetime,
													'enddatetime' : enddatetime,
													'table_name' : table_name}
									
									result = system.db.execQuery(path,prod_params)
									
									if result.getRowCount() > 0 :
										cycle_count_m = result.getValueAt(0,'Production')
										avg_cycletime_m = result.getValueAt(0,'AverageCycleTime')
										
									else:
										
										cycle_count_m = 0
										avg_cycletime_m = 0.0	
										
									prod_CTavg += (avg_cycletime_m * cycle_count_m)
									production += (cavity*cycle_count_m)
									prod_std += (std_cycle_time* cycle_count_m)
									cycle_count += cycle_count_m
									total_runtime += runtime
									
									
									trg_production += round((runtime/std_cycle_time)*float(cavity),0)
									
							else:
								meta = self.get_meta_data(line_name, machine_id, 'NA')
								std_cycle_time = float(meta[3])
								cavity = meta[2]
								startdatetime = self.start_date
								enddatetime = self.end_date
								runtime = system.date.secondsBetween(system.date.parse(startdatetime), system.date.parse(enddatetime))
								if table_name == 'M260T01_NA_69':
									print recipe_name,'runtime: ',runtime
									
								prod_params = {'startdatetime' :startdatetime,
												'enddatetime' : enddatetime,
												'table_name' : table_name}
								result = system.db.execQuery(path,prod_params)
								
								if result.getRowCount > 0 :
									cycle_count_m = result.getValueAt(0,'Production')
									avg_cycletime_m = result.getValueAt(0,'AverageCycleTime')
									
									prod_CTavg += (avg_cycletime_m * cycle_count_m)
									production += (cavity*cycle_count_m)
									prod_std += (std_cycle_time* cycle_count_m)
									cycle_count += cycle_count_m
									total_runtime += runtime
									
									trg_production += round((runtime/std_cycle_time)*float(cavity),0)
								
								
						except IndexError:
							recipe_name = 'NA'
							
						
					else:
						recipe_name = row['MoldName']
						cycle_count += row['Production']
						prod_CTavg += row['AverageCycleTime']* row['Production']
						meta = self.get_meta_data(line_name,machine_id, recipe_name)
						std_cycle_time = meta[3]
						cavity = meta[2]
						production += (cavity * row['Production'])
						prod_std += std_cycle_time * row['Production']

						for recipe in recipe_runtime_data:
							if recipe[0] == recipe_name:
								runtime = recipe[1]
								total_runtime += runtime
								trg_production += int((runtime/std_cycle_time)*cavity)
								if table_name == 'M150T02_28_92':
									print 'trg rec: ' , trg_production
							else: pass
						
				try: 
					avg_cycle_time = prod_CTavg/cycle_count
					avg_std_cycle_time = prod_std/cycle_count
					performance = prod_std/prod_CTavg
				except ZeroDivisionError:
					avg_cycle_time = 0.0
					avg_std_cycle_time = 0.0
					performance = 0.0
					
			else:
				print 4
				st_date =system.date.parse(start_date_time)
				end_date = system.date.parse(end_date_time)
				trg_production = int(system.date.secondsBetween(st_date,end_date)/cycle_time_in)*cavity_in
				avg_std_cycle_time = cycle_time_in
				avg_cycle_time = 0.0
				performance = 0.0
				production = 0
				cycle_count = 0
		except IndexError:
			avg_cycle_time = 0.0
			avg_std_cycle_time = 0.0
			performance = 0.0
			production = 0
			trg_production = 0
			cycle_count = 0
		return performance, production,trg_production, cycle_count, avg_cycle_time, avg_std_cycle_time



	### Author SidV 04/04/26 14:00 Optimized the rev1 code remove duplicates and reduce loops ########################
	
	def get_performance_production_rev1(self,table_name,line_name,machine_id,cycle_time_in = 75,cavity_in = 8):
		start_date_time = self.start_date
		end_date_time = self.end_date
		
		production = 0
		prod_CTavg = 0.0
		prod_std = 0.0
		cycle_count = 0
		trg_production = 0
		total_runtime = 0.0
		path_perfx = 'CD2/KPI/Get/Get_Perfx_Prod' #### returns the mold name , production, Avg Cycle time from Machine Table#####
		path_recipe = 'CD2/KPI/Get/Get_Recipe_Runtime'   ### returns recipe runtime from Machine Table
		params = {
		'startdatetime' :start_date_time,
		'enddatetime' : end_date_time,
		'table_name' : table_name
		}
		
		### Function To process standard operaitng procedure (SOP) records ###
		def process_sop():
			s_prod = 0
			s_prod_CTavg = 0.0
			s_prod_std = 0.0
			s_cycle = 0.0
			s_trg = 0
			s_total_rt = 0.0
			sop_path = 'CD2/KPI/Get/Get_mold_data frm_SOP'
			sop_params = {
			'starttime':start_date_time,
			'endtime': end_date_time,
			'machineID':machine_id,
			'lineName': line_name
			}
			try:
				sop_data = system.db.execQuery(sop_path, sop_params)
				if sop_data and sop_data.getRowCount()>0:

					for row in sop_data:
						r_name = str(row['mold_name'])
						meta = self.get_meta_data(line_name, machine_id, r_name)
						r_std_ct = float(meta[3])
						r_cavity = meta[2]
						
						r_rt = row['runtime']*60.0
						r_start = row['starttime']
						r_end = row['endtime']
						
						p_params = {
							'startdatetime':r_start,
							'enddatetime': r_end,
							'table_name': table_name
							}
						r_perfx = system.db.execQuery(path_perfx,p_params) ### returns MoldName, Production, AverageCycleTime. MoldName null in this case ###
						if r_perfx and r_perfx.getRowCount()>0:
							c_count_m = r_perfx.getValueAt(0, 'Production') ### returns the cycle count ###
							avg_ct_m = r_perfx.getValueAt(0, 'AverageCycleTime')
						else:
							c_count_m = 0
							avg_ct_m = 0.0
							
						s_prod_CTavg += (avg_ct_m *c_count_m) ### retuns the Aggregated cycle time  to calculate weighted performance####
						s_prod += (r_cavity * c_count_m)  ### production = Cycle count * Cavity ###
						s_prod_std += (r_std_ct * c_count_m) ### returns the aggregated std cycle time to calculate weighted performance ###
						s_cycle += c_count_m  ### returns the total cycle count of all the recipe ###
						s_total_rt += r_rt  ### Total runtime of all the recipes ###
						
						if r_std_ct > 0:
							s_trg += round((r_rt / r_std_ct)* float(r_cavity),0)
				else:
					### falback baseline calculation if no SOP records exist ###

					meta = self.get_meta_data(line_name, machine_id,'NA')
					r_std_ct = float(meta[3])
					r_cavity = meta[2]
					r_rt = system.date.secondsBetween(system.date.parse(start_date_time), system.date.parse(end_date_time))
					
					r_perfx = system.db.execQuery(path_perfx,params)
					if r_perfx and r_perfx.getRowCount() > 0:
						c_count_m = r_perfx.getValueAt(0,'Production')
						avg_ct_m = r_perfx.getValueAt(0,'AverageCycleTime')
						
						s_prod_CTavg += (avg_ct_m * c_count_m)
						s_prod += (r_cavity *c_count_m)
						s_cycle += c_count_m
						s_total_rt += r_rt
						
					if r_std_ct >0 :
						s_trg += round((r_rt/r_std_ct) * float(r_cavity),0)
							
			except Exception as e:
				system.util.getLogger("PerfOpt").error("sop Calculation Error")
			return s_prod, s_prod_CTavg, s_prod_std, s_cycle, s_trg, s_total_rt
			
		try:
			### Fetch Core Runtime Information ###
			result = system.db.execQuery(path_perfx, params)
			print result
			recipe_runtime_data = system.db.execQuery(path_recipe,params) ### returns recipe runtime data from machine table ###
			print recipe_runtime_data
			### Escape if No data exists on the machine table ###
			if not result and not recipe_runtime_data :
				st_date = system.date.parse(start_date_time)
				end_date = system.date.parse(end_date_time)
				total_secs = system.date.secondsBetween(st_date, end_date)
				if cycle_time_in > 0:
					trg_production = round(total_secs/cycle_time_in)*cavity_in
				else:
					trg_production = 0
				
				return 0.0, 0, trg_production, 0, 0.0, cycle_time_in
				
			has_valid_recipes = False
			
			### process Performance Loop ###
			if result and result.getRowCount()>0:
				for row in result:
					recipe_name = str(row['MoldName']).strip()

					
					### Check if the recipe is blank and if blank fallback to SOP history ###
					if recipe_name == '' or recipe_name == 'NA' or recipe_name == 'None':
						if result.getRowCount()<= 1:
							has_valid_recipes = False
							break
						
					has_valid_recipes = True
					m_count = row['Production']
					m_avg_ct = row['AverageCycleTime']
					
					cycle_count += m_count
					prod_CTavg += m_avg_ct * m_count
					
					meta = self.get_meta_data(line_name, machine_id, recipe_name)
					r_std_ct = meta[3]
					r_cavity = meta[2]
					
					production += (r_cavity * m_count)
					prod_std += (r_std_ct * m_count)
					
					if recipe_runtime_data:
						for rec in recipe_runtime_data:
							if rec[0] == recipe_name:
								r_rt = rec[1]
								total_runtime += r_rt
								if r_std_ct > 0:
									trg_production += round((r_rt/r_std_ct) * r_cavity)
									
			### Route to SOP calculation if recipes are missing ###
			if not has_valid_recipes:
				production, prod_CTavg, prod_std, cycle_count, trg_production, total_runtime = process_sop()
				
			if cycle_count > 0:
				avg_cycle_time = float (prod_CTavg) / float(cycle_count)
				avg_std_cycle_time = prod_std / cycle_count
				if prod_CTavg > 0:
					performance = prod_std / prod_CTavg
				else:
					performance = 0.0
					
			else:
				avg_cycle_time = 0.0
				avg_std_cycle_time = 0.0
				performance = 0.0
			
		except:
			avg_cycle_time = 0.0
			avg_std_cycle_time = 0.0
			performance = 0.0
			production = 0
			trg_production = 0
			cycle_count = 0
		return performance, production, trg_production, cycle_count, avg_cycle_time, avg_std_cycle_time
	
	
	def common_KPIs_CD2_rev1(self,table_name='M3_Data', line_name='A', machine_id='M1'):
		"""
		
		"""
		start_date_time = self.start_date
		end_date_time = self.end_date
		elapsetime = self.date_diff_sec
		shift = self.shifts
		m_path = 'CD2/KPI/Get/Get_Machinename'
		m_params = {'linename' : line_name ,
					'machine_id': machine_id }
		machine_name = system.db.execScalar(m_path,m_params)			
		path = "CD2/KPI/Get/CD2_L1_KPIs_Rev1"
		params = {
			'startdatetime': start_date_time,
			'enddatetime':end_date_time,
			'table_name' : table_name
			}
		try:
			result = system.db.execQuery(path, params)
			uptime =  round(float(result[0]['uptime']), 2) if result[0]['uptime'] else 0.0 #round(result[0]['uptime'],2)
			uptime_percent = uptime/self.date_diff_sec
			cycle_count = int(result[0]['cycle_count'])
			max_cycle_time = result[0]['Max_CycleTime']
			min_cycle_time = result[0]['Min_CycleTime']
			standard_deviation = result[0]['Standard_Deviation']
			total_downtime = self.date_diff_sec - uptime
			
			perf_prod_data = self.get_performance_production_rev1(table_name, line_name, machine_id)
			performance = perf_prod_data[0]
			production = perf_prod_data[1]
			trg_production = round(perf_prod_data[2],0)
			
			avg_cycletime = perf_prod_data[4]
			avg_std_cycle_time = perf_prod_data[5]
			availability = uptime_percent
			r_date = system.date.midnight(system.date.parse(start_date_time))
			r_path = 'CD2/KPI/Get/Get_RejectCount'
			r_params = {'date':r_date ,
						'shift':self.shifts,
						'machineID': machine_id,
						'line_name' : line_name}
						
			try:
				rejects = system.db.execQuery(r_path,r_params).getValueAt(0,0)
				if production > 0 and rejects:
					quality = float((production-rejects))/float((production))	
				else:
					quality = 1.0
					rejects = 0

			except: 
				quality = 1.0	
				rejects = 0
			
			### Availability updted - Avin kumar - 08-06-2026 ###
			
			d_params = {"line": line_name,
					   "machineName": machine_name,
					   "shift": shift,
					   "actionDate": self.start_date}
			try:
				d_path = 'CD2/KPI/DowntimeSchedule/Get_DowntimeScheduled_new_2'
				result = system.db.execQuery(d_path,d_params)
				no_plan_minutes = ((result.getValueAt(0, "minutes") or 0) if result and result.getRowCount() > 0 else 0)
				runtime = elapsetime*(1 - no_plan_minutes * 60/28800)
				if int(runtime) == 0 or runtime is None:
					availability = 0
				else:
					availability = round((uptime/runtime),4)
			except:
				availability = 0
			
			oee = performance * availability * quality
			output = {'uptime':uptime,'uptime_percent':uptime_percent, 'total_downtime' : total_downtime,
				'cycle_count': cycle_count,
				'Max_Cycle_Time':max_cycle_time,'Min_Cycle_Time': min_cycle_time
				,'standard_deviation':standard_deviation,'production':production,'trg_production':trg_production, 'performance':performance,
				'oee':oee, 'availability':availability,'avg_cycletime':avg_cycletime, 'quality':quality,'rejects':rejects, 'avg_std_cycle_time':avg_std_cycle_time,
				'runtime':runtime,'rejects':rejects}
			return output
		except Exception as e:
			output = {'uptime':0,'uptime_percent':0,'total_downtime' : 0,
				'cycle_count':0,'Max_Cycle_Time':0,'Min_Cycle_Time': 0
				,'standard_deviation':0,'production':0,'trg_production':0, 'performance':0,'oee':0, 'availability':0,'avg_cycletime':0,'quality':1.0, 'avg_std_cycle_time':0,
				'runtime':0,'rejects':0}
			
			return output

########################################################################################
	def fetch_available_recipes(self,table_name='M3Data',timestamp_column = 'Time_Stamp'):
		
		
		path = "CD2/KPI/Get/CD2_List_Recipe"
		params = {
		'timeStampColumn': timestamp_column,
		'tableName': table_name
		}

		
		try:
			result = system.db.execQuery(path, params)
			recipes = result[0]['recipes']
			
			return recipes
		except:
#			method_name = Utility.Constants.methodName
#			error = Utility.Methods.error_log(method_name, db_error)
			recipes = 'NA'
			
			return recipes
################################################################################
	def get_meta_data_old(self,line_id, machine_id):
		
		path = "CD2/Meta/Get_Category"
		params = {
		'lineID':line_id,
		'machineID': machine_id
		}
#		result = system.db.execQuery(path, params)
#		print result[0]['recipes']
		
		try:
			result = system.db.execQuery(path, params)
			sub_class = result[0]['SubClass']
			category = result[0]['Category']
			cavity = result[0]['Cavity']
			cycle_time =result[0]['CycleTime']
			print sub_class
			print category
			return sub_class, category, cavity, cycle_time
		except:
#			method_name = Utility.Constants.methodName
#			error = Utility.Methods.error_log(method_name, db_error)
			print 1
			return 'NA','NA',0,0
	
################################################################################
	def get_meta_data(self,line_id, machine_id,recipe):
		
		path = "CD2/Meta/Get_Category_Rev1"
		params = {
		'lineID':line_id,
		'machineID': machine_id,
		'recipe':recipe
		}

		
		try:
			result = system.db.execQuery(path, params)
			sub_class = result[0]['SubClass']
			category = result[0]['Category']
			cavity = result[0]['Cavity']
			cycle_time =result[0]['CycleTime']
			mold_name = result[0]['MoldName']

			return sub_class, category, cavity, cycle_time, mold_name
		except:
			
#			method_name = Utility.Constants.methodName
#			error = Utility.Methods.error_log(method_name, db_error)
#			print 1
			return 'NA','NA',1,50.0,'NA'
####################################################################	
	def get_machine_status(self,table_name):
		path = "CD2/KPI/Get/MachineStatus_CD2"
		params = {'table_name': table_name}
		try:
			result = system.db.execQuery(path, params)
			machine_status = result[0]['machine_status']
			downtime_start = result[0]['downtime_start']
			uptime_start = result[0]['uptime_start']
			if downtime_start is None:
				downtime_start=(system.date.now())
			return machine_status, Utility.Date.datetimeStringFormat(downtime_start), Utility.Date.datetimeStringFormat(uptime_start)
		except :
			method_name = Utility.Constants.methodName
#			error = Utility.Methods.error_log(method_name, db_error)
			print 1
			return 'NA'
####################################################################			
	def get_machine_status_old(self, table_name):

	    start_date_time = self.start_date
	
	    path = "CD2/KPI/Get/MachineStatus_CD2"
	
	    params = {
	        'shift_start': start_date_time,
	        'table_name': table_name
	    }
	
	    try:
	        result = system.db.execQuery(path, params)
	
	        if result and len(result) > 0:
	            machine_status = result[0]['machine_status']
	            return machine_status
	        else:
	            return 'NA'
	
	    except Exception as e:
	        # Optional basic print (remove if you want silent)
	        print("SQL query error in get_machine_status_old:", str(e))
	
	        return 'NA'
###################################################################################
	def write_to_tag(self):
		"""
		Formula = Sum of Cycle_Time / (End Datetime - Start Datetime)
		"""
		start_date_time = self.start_date
		end_date_time = self.end_date
		cd2_machine_base_table ='M{machine}_Data'
		line_path = ''
		machine_path=''
		parent_path='[default]Edge Nodes/AREML/CD2/P05'
		tag_path = []
		value = []
		results = system.tag.browse(parent_path)
		machine_id = 0
		quality = 1
		#print results
		
		for tag in results.getResults():
			l_values = [0,0]
			line_tag_path = ['','']
			l_trg_producton=0
			l_production=0
			if str(tag['tagType']) == "UdtInstance":
				udt_instances=(tag['name'])
				line_path = tag['fullPath']
				line_id = tag['name']
				line_tag_path= [
					str(line_path)+'/kpi_line_trgproduction',
					str(line_path)+'/kpi_line_production'
					]
				line_name_path = str(line_path) +'/kpi_line_name'
				machines = system.tag.browse(line_path)
				line_name = system.tag.read(line_name_path).value
				for machine in machines.getResults():
					if str(machine['tagType']) =="UdtInstance":
#						machine_id += 1
						
#						table_name = 'M3_Data'
						machine_path = machine['fullPath']
						machine_id = machine['name']
						recipe_write_path = str(machine_path) +'/meta_recipes'
						tag_path=[str(machine_path) +'/kpi_machine_performance',
						str(machine_path) +'/kpi_machine_production',
						str(machine_path) +'/kpi_machine_oee',
						str(machine_path) +'/kpi_machine_quality',
						str(machine_path) +'/kpi_machine_uptime',
						str(machine_path) +'/kpi_machine_availability',
						str(machine_path) +'/meta_sub_class',
						str(machine_path) +'/meta_category',
						str(machine_path) +'/kpi_std_cycle_time',
						str(machine_path) +'/kpi_machine_trgproduction',
#						str(machine_path) + '/meta_recipes',
						str(machine_path) + '/meta_mold_name',
						str(machine_path) + '/kpi_machine_status'	
						]
						parameter_path = str(machine_path) +'/Parameters.tableName'
						machine_in_use_path = str(machine_path) +'/in_use'
						machine_name_path = str(machine_path) +'/kpi_machine_name'
						recipe_path = str(machine_path) +'/meta_recipes'
						machine_in_use = system.tag.read(machine_in_use_path).value
						machine_confi_path = str(machine_path)+'/configured'
						machine_configured = system.tag.read(machine_confi_path).value
						if machine_configured:
							table_name=system.tag.readBlocking(parameter_path)[0].value
							recipe_name = self.fetch_available_recipes(table_name)
#							system.tag.writeBlocking(recipe_path, recipe_name)
################modified By sid on 14-01-2026 15:30 ##############
							machine_name = str(system.tag.read(machine_name_path).value)
							machine_name = machine_name.strip()
							
							if recipe_name is None or recipe_name == '':      ### new logic added to take the recipe from Change over SOP if No recipe in machine table
								sop_q_path = 'CD2/Meta/Get_Mold_Item_InSOP'
								sop_params = {'machineName': machine_name}
								try:
									r_result = system.db.execQuery(sop_q_path,sop_params)
									recipe_name = r_result.getValueAt(0,0) if r_result.getRowCount()>0 else None
								except:
									recipe_name = None
							else:
								pass
							system.tag.writeBlocking(recipe_path, recipe_name)
						
						if machine_in_use == True:
							print machine_id
							try:
								print "step2"
								factor_path = str(machine_path) +'/Parameters.divisionFactor'
								table_name=system.tag.readBlocking(parameter_path)[0].value
								division_factor=system.tag.readBlocking(factor_path)[0].value
								table_number = int(''.join([c for c in table_name if c.isdigit()])or 0)
								
								print 1
								recipe_name = self.fetch_available_recipes(table_name)
								print recipe_name
								try:
									print "step 3"
									meta_details = self.get_meta_data(line_name, machine_id,recipe_name)
									print meta_details
									s_class = meta_details[0]
									category = meta_details[1]
									cavity = meta_details[2]
									cycle_time = meta_details[3]
									mold_name = meta_details[4]
								except IndexError:
									print "step 4"
									mold_name = 'NA'
									cavity = 1
									cycle_time = 50
									table_number = 0
									s_class = system.tag.readBlocking(str(machine_path)+'/meta_sub_class')
									category = system.tag.readBlocking(str(machine_path)+'/meta_category')
									cycle_time = system.tag.readBlocking(str(machine_path) +'/kpi_std_cycle_time')
								except: 
									print "step 5"
									s_class = 'NA'
									category = 'NA'
									cavity = 1
									table_number = 0
									cycle_time = 50
									mold_name = 'NA'
#									method_name = Utility.Constants.methodName
#									error = Utility.Methods.error_log(method_name, db_error)
									
								print 2
								data = self.common_KPIs_CD2(table_name,table_number,division_factor,cavity,cycle_time)
								machine_status = self.get_machine_status(table_name)
								
								print data
								
								print "S_Class:", meta_details[0]
								value = [data['performance'],data['production'],
								data['OEE'],quality, data['uptime_percent'], data['availability'],s_class,category,
								cycle_time,data['trg_production'], 
								mold_name, machine_status,data['uptime']
								]
								print data['uptime']
#								data['avg_cycletime']
								l_trg_producton += data['trg_production']
								l_production += data['production']
								l_values = [l_trg_producton,l_production]
								
								print value
								print table_name
							except:
								print "step 6"
								print line_name,machine_id
								value = [0,0,0,1,0,0,'NA','NA',0,0,'NA','NA',0]
						else:
							
							value = [0,0,0,1,0,0,'NA','NA',0,0,'NA','NA',0]
						system.tag.writeBlocking(tag_path,value)
					else:
						
						pass
				system.tag.writeBlocking(line_tag_path, l_values)
			else:
				pass
				
	def write_to_tag_rev1(self):
		"""
		Formula = Sum of Cycle_Time / (End Datetime - Start Datetime)
		"""
		start_date_time = self.start_date
		end_date_time = self.end_date
		shift_name = self.shift_name
		cd2_machine_base_table ='M{machine}_Data'
		line_path = ''
		machine_path=''
		parent_path='[default]Edge Nodes/AREML/CD2/P05'
		shift_tag_path = '[default]Edge Nodes/AREML/CD2/shift_details'
		shift_tags = [str(shift_tag_path)+'/start_date_time',str(shift_tag_path)+'/end_date_time', str(shift_tag_path)+'/shift']
		shift_values = [start_date_time, end_date_time, shift_name]
		system.tag.writeAsync(shift_tags, shift_values)
		tag_path = []
		value = []
		results = system.tag.browse(parent_path)
		machine_id = 0
		quality = 1
		for tag in results.getResults():
			l_values = [0,0]
			line_tag_path = ['','']
			l_trg_producton=0
			l_production=0
			if str(tag['tagType']) == "UdtInstance":
				udt_instances=(tag['name'])
				line_path = tag['fullPath']
				line_id = tag['name']
				line_tag_path= [
					str(line_path)+'/kpi_line_trgproduction',
					str(line_path)+'/kpi_line_production'
					]
				line_name_path = str(line_path) +'/kpi_line_name'
				machines = system.tag.browse(line_path)
				line_name = system.tag.read(line_name_path).value
				for machine in machines.getResults():
					if str(machine['tagType']) =="UdtInstance":
#						machine_id += 1
						
#						table_name = 'M3_Data'
						machine_path = machine['fullPath']
						machine_id = machine['name']
						recipe_write_path = str(machine_path) +'/meta_recipes'
						tag_path=[str(machine_path) +'/kpi_machine_performance',
						str(machine_path) +'/kpi_machine_production',
						str(machine_path) +'/kpi_machine_oee',
						str(machine_path) +'/kpi_machine_quality',
						str(machine_path) +'/kpi_machine_uptime',
						str(machine_path) +'/kpi_machine_availability',
						str(machine_path) +'/meta_sub_class',
						str(machine_path) +'/meta_category',
						str(machine_path) +'/kpi_std_cycle_time',
						str(machine_path) +'/kpi_machine_trgproduction',
#						str(machine_path) + '/meta_recipes',
						str(machine_path) + '/meta_mold_name',
#						str(machine_path) + '/kpi_machine_status',
#						str(machine_path) + '/downtime_starttime',
#						str(machine_path) + '/uptime_starttime',
						str(machine_path) + '/Avg_cycle_time',
						str(machine_path) +'/kpi_machine_cycle_count',
						str(machine_path) +'/kpi_machine_cycle_time',#testing remove last 0,
						str(machine_path) + '/kpi_machine_runtime',
						str(machine_path) + '/kpi_avg_std_cycle_time'
						]
						parameter_path = str(machine_path) +'/Parameters.tableName'
						machine_in_use_path = str(machine_path) +'/in_use'
						machine_name_path = str(machine_path) +'/kpi_machine_name'
						recipe_path = str(machine_path) +'/meta_recipes'
						machine_in_use = system.tag.read(machine_in_use_path).value
						machine_confi_path = str(machine_path)+'/configured'
						machine_configured = system.tag.read(machine_confi_path).value
						if machine_configured:
							table_name=system.tag.readBlocking(parameter_path)[0].value
							recipe_name = str(self.fetch_available_recipes(table_name))
							
							
							###### New logic to get the recipe details from SOP #####
							if recipe_name.strip() == '' or recipe_name.strip() =='NA' or recipe_name == 'None' or recipe_name is None:
								sop_path = 'CD2/KPI/Get/Get_LatestMold_Frm_SOP'
								sop_params = { 'machineID':machine_id, 'lineName': line_name}
								try:
									sop_recipe_data = system.db.execQuery(sop_path, sop_params)
									sop_recipe = sop_recipe_data.getValueAt(0,0)
								except:
									sop_recipe = 'NA1'
								recipe_name = sop_recipe
							else:
								pass
								
							####################################################################
							
							machine_name = str(system.tag.read(machine_name_path).value)
							machine_name = machine_name.strip()
							system.tag.writeBlocking(recipe_path, recipe_name)
						
						if machine_in_use == True:

							try:

								factor_path = str(machine_path) +'/Parameters.divisionFactor'
								table_name=system.tag.readBlocking(parameter_path)[0].value
								division_factor=system.tag.readBlocking(factor_path)[0].value
								table_number = int(''.join([c for c in table_name if c.isdigit()])or 0)

								try:

									meta_details = self.get_meta_data(line_name, machine_id,recipe_name)
									s_class = meta_details[0]
									category = meta_details[1]
									cavity = meta_details[2]
									cycle_time = meta_details[3]
									mold_name = meta_details[4]
								except IndexError:
									mold_name = 'NA'
									cavity = 1
									cycle_time = 50
									table_number = 0
									s_class = system.tag.readBlocking(str(machine_path)+'/meta_sub_class')
									category = system.tag.readBlocking(str(machine_path)+'/meta_category')
									cycle_time = system.tag.readBlocking(str(machine_path) +'/kpi_std_cycle_time')
								except: 
#									print "step 5"
									s_class = 'NA'
									category = 'NA'
									cavity = 1
									table_number = 0
									cycle_time = 50
									mold_name = 'NA'

								data = self.common_KPIs_CD2_rev1(table_name,line_name, machine_id)
								data1 = self.common_KPIs_CD2(table_name,table_number,division_factor,cavity,cycle_time)
								
								elapsed_time=data1['elapsed_time']
								shift = self.shift_name
								params = {
								    "line": line_name,
								    "machineName": machine_name,
								    "shift": shift,
								    "actionDate": self.start_date
								}
								
								result = system.db.execQuery(
								    "CD2/KPI/DowntimeSchedule/Get_DowntimeScheduled_new_2",
								    params
								)
								# keep everything in MINUTES
								no_plan_minutes = (
								    (result.getValueAt(0, "minutes") or 0)
								    if result and result.getRowCount() > 0 else 0
								)						
								Runtime = elapsed_time*(1 - no_plan_minutes*60/28800)
								# safe availability calculation
								if Runtime == 0 or Runtime is None:
									a_availibility = 0
								else:
									a_availibility = data['uptime'] / Runtime  # new availability
								performance = data['performance']
								production = data['production']
								trg_production = data['trg_production']

								availability = data['uptime_percent']
								q = data['quality']
								if q == 0 or q is None:
								    quality = 1
								else:
								    quality = q
								oee = data['oee']
								avg_cycle_time = data['avg_cycletime']
								cycle_count =data['cycle_count']
								avg_std_cycle_time = data['avg_std_cycle_time']

								value = [performance, production,
								oee,quality, data['uptime_percent'], a_availibility,s_class,category,
								cycle_time,trg_production, mold_name, avg_cycle_time,cycle_count,data['uptime'],Runtime, avg_std_cycle_time
								]

								l_trg_producton += trg_production
								l_production += production
								l_values = [l_trg_producton,l_production]
#								print 'Availability: ' ,availability

							except Exception as e:
								
#								import traceback
#								g_logger.error("Error at line In exception {}: {}".format(e.__traceback__.tb_lineno, traceback.format_exc()))

								value = [0,0,0,1,0,0,'NA','NA',0,0,'NA',0,0,0,0,0]
						else:
							

							value = [0,0,0,1,0,0,'NA','NA',0,0,'NA', 0,0,0,0,0]
						system.tag.writeBlocking(tag_path,value)
					else:
						
						pass
				system.tag.writeBlocking(line_tag_path, l_values)
			else:
				pass


########### Author Sid, 26/11/2025 #############

	def write_to_tag_shift(self):
		"""
		Formula = Sum of Cycle_Time / (End Datetime - Start Datetime)
		"""
		start_date_time = self.start_date
		end_date_time = self.end_date
		cd2_machine_base_table ='M{machine}_Data'
		line_path = ''
		machine_path=''
		parent_path='[default]Edge Nodes_Shift/AREML_Shift/CD2/P05'
		tag_path = []
		value = []
		results = system.tag.browse(parent_path)
		machine_id = 0
		quality = 1
		print 'dt:',start_date_time, end_date_time
		for tag in results.getResults():
			l_values = [0,0]
			line_tag_path = ['','']
			l_trg_producton=0
			l_production=0
			if str(tag['tagType']) == "UdtInstance":
				udt_instances=(tag['name'])
				line_path = tag['fullPath']
				line_id = tag['name']
				line_tag_path= [
					str(line_path)+'/kpi_line_trgproduction',
					str(line_path)+'/kpi_line_production'
					]
				line_name_path = str(line_path) +'/kpi_line_name'
				machines = system.tag.browse(line_path)
				line_name = system.tag.read(line_name_path).value
				for machine in machines.getResults():
					if str(machine['tagType']) =="UdtInstance":

						machine_path = machine['fullPath']
						machine_id = machine['name']
						recipe_write_path = str(machine_path) +'/meta_recipes'
						tag_path=[str(machine_path) +'/kpi_machine_performance',
						str(machine_path) +'/kpi_machine_production',
						str(machine_path) +'/kpi_machine_oee',
						str(machine_path) +'/kpi_machine_quality',
						str(machine_path) +'/kpi_machine_uptime',
						str(machine_path) +'/kpi_machine_availability',
						str(machine_path) +'/meta_sub_class',
						str(machine_path) +'/meta_category',
						str(machine_path) +'/kpi_std_cycle_time',
						str(machine_path) +'/kpi_machine_trgproduction',
#						str(machine_path) + '/meta_recipes',
						str(machine_path) + '/meta_mold_name',
						str(machine_path) + '/kpi_machine_status',
						str(machine_path) + '/Avg_cycle_time',
						str(machine_path) + '/kpi_machine_cycle_count',
						str(machine_path) +  '/kpi_machine_cycle_time',
						str(machine_path) + '/kpi_machine_runtime',
						str(machine_path) + '/kpi_avg_std_cycle_time'
						
						]
						parameter_path = str(machine_path) +'/Parameters.tableName'
						machine_in_use_path = str(machine_path) +'/in_use'
						machine_name_path = str(machine_path) +'/kpi_machine_name'
						recipe_path = str(machine_path) +'/meta_recipes'
						machine_in_use = system.tag.read(machine_in_use_path).value
						machine_confi_path = str(machine_path)+'/configured'
						machine_configured = system.tag.read(machine_confi_path).value
						
						if machine_configured :
							table_name=system.tag.readBlocking(parameter_path)[0].value
							recipe_name = self.fetch_available_recipes(table_name)
							machine_name = str(system.tag.read(machine_name_path).value)
							machine_name = machine_name.strip()
							
							###### New logic to get the recipe details from SOP #####
							if recipe_name.strip() == '' or recipe_name.strip() =='NA'or recipe_name == 'None' or recipe_name is None:
								sop_path = 'CD2/KPI/Get/Get_LatestMold_Frm_SOP'
								sop_params = { 'machineID':machine_id, 'lineName': line_name}
								try:
									sop_recipe_data = system.db.execQuery(sop_path, sop_params)
									sop_recipe = sop_recipe_data.getValueAt(0,0)
								except:
									sop_recipe = 'NA1'
								recipe_name = sop_recipe
							else:
								pass
								
							####################################################################
							
							
							system.tag.writeBlocking(recipe_path, recipe_name)
						
						if machine_in_use == True:

							try:

								factor_path = str(machine_path) +'/Parameters.divisionFactor'
								table_name=system.tag.readBlocking(parameter_path)[0].value
								division_factor=system.tag.readBlocking(factor_path)[0].value
								table_number = int(''.join([c for c in table_name if c.isdigit()])or 0)

								try:
	
									meta_details = self.get_meta_data(line_name, machine_id,recipe_name)

									s_class = meta_details[0]
									category = meta_details[1]
									cavity = meta_details[2]
									cycle_time = meta_details[3]
									mold_name = meta_details[4]
								except IndexError:

									mold_name = 'NA'
									cavity = 1
									cycle_time = 50
									table_number = 0
									s_class = system.tag.readBlocking(str(machine_path)+'/meta_sub_class')
									category = system.tag.readBlocking(str(machine_path)+'/meta_category')
									cycle_time = system.tag.readBlocking(str(machine_path) +'/kpi_std_cycle_time')
								except IndexError: 
									s_class = 'NA'
									category = 'NA'
									cavity = 1
									table_number = 0
									cycle_time = 50
									mold_name = 'NA'

									

								data = self.common_KPIs_CD2_rev1(table_name,line_name,machine_id)
								perf_prod_data = self.get_performance_production_rev1(table_name, line_name, machine_id,cycle_time,cavity)
								performance = perf_prod_data[0]
								production = perf_prod_data[1]
								trg_production = perf_prod_data[2]
								avg_std_cycle_time = perf_prod_data[5]
#								print machine_name,' trg_production: ', trg_production
								machine_status = self.get_machine_status(table_name)[0]
								availability = data['uptime_percent']
								avg_cycle_time = data['avg_cycletime']
								q = data['quality']
								if q <= 0 or q is None:
								    quality = 1
								else:
								    quality = q
								oee = performance * availability * quality
								cycle_count =data['cycle_count']
								data1 = self.common_KPIs_CD2(table_name,table_number,division_factor,cavity,cycle_time)
								elapsed_time=data1['elapsed_time']
								shift = self.shift_name
								
								params = {
								    "line": line_name,
								    "machineName": machine_name,
								    "shift": shift,
								    "actionDate": self.start_date
								}
								
								result = system.db.execQuery(
								    "CD2/KPI/DowntimeSchedule/Get_DowntimeScheduled_new_2",
								    params
								)
								# keep everything in MINUTES
								no_plan_minutes = (
								    (result.getValueAt(0, "minutes") or 0)
								    if result and result.getRowCount() > 0 else 0
								)						
								Runtime = elapsed_time*(1 - no_plan_minutes*60/28800)
								# safe availability calculation
								if Runtime == 0 or Runtime is None:
									a_availibility = 0
								else:
									a_availibility = data['uptime'] / Runtime  # new availability

								value = [performance, production,
								oee,quality, data['uptime_percent'], a_availibility,s_class,category,
								cycle_time,trg_production, mold_name,'NA',avg_cycle_time,cycle_count,elapsed_time,Runtime, avg_std_cycle_time
								]
								l_trg_producton += trg_production
								l_production += production
								l_values = [l_trg_producton,l_production]
								

							except IndexError:

								value = [0,0,0,1,0,0,'NA','NA',0,0,'NA','NA',0,0,0,0,0]
						else:
							
							value = [0,0,0,1,0,0,'NA','NA',0,0,'NA','NA',0,0,0,0,0]

						system.tag.writeBlocking(tag_path,value)
					else:
						
						pass
				system.tag.writeBlocking(line_tag_path, l_values)

			else:
				pass
########### Author Mohan, 04/02/2026 #############
	def write_machine_status_times(self):
	    parent_path = '[default]Edge Nodes/AREML/CD2/P05'
	
	    try:
	        lines = system.tag.browse(parent_path)
	    except Exception as e:
	        print("Browse failed:", str(e))
	        return
	
	    for line in lines.getResults():
	        if str(line['tagType']) == "UdtInstance":
	            line_path = line['fullPath']
	
	            try:
	                machines = system.tag.browse(line_path)
	            except Exception as e:
	                print("Browse failed at line {} | {}".format(line_path, e))
	                continue
	
	            for machine in machines.getResults():
	                if str(machine['tagType']) == "UdtInstance":
	                    machine_path = machine['fullPath']
	                    parameter_path = str(machine_path) + '/Parameters.tableName'
	
	                    try:
	                        table_name = system.tag.readBlocking(
	                            [parameter_path]
	                        )[0].value
	                    except Exception as e:
	                        print("Table read failed {} | {}".format(machine_path, e))
	                        continue
	
	                    try:
	                        status_data = self.get_machine_status(table_name)
	
	                        machine_status = status_data[0]
	                        downtime_start = status_data[1]
	                        uptime_start = status_data[2]
	
	                    except Exception as e:
	                        print("Status fetch failed {} | {}".format(machine_path, e))
	
	                        machine_status = 'NA'
	                        downtime_start = None
	                        uptime_start = None
	
	                    tag_paths = [
	                        str(machine_path) + '/downtime_starttime',
	                        str(machine_path) + '/uptime_starttime',
	                        str(machine_path) + '/kpi_machine_status'
	                    ]
	
	                    values = [
	                        downtime_start,
	                        uptime_start,
	                        machine_status
	                    ]
	
	                    try:
	                        system.tag.writeBlocking(tag_paths, values)
	                    except Exception as e:
	                        print("Tag write failed {} | {}".format(machine_path, e))
#							print(machine_status)
#							print(downtime_start)
#							print(uptime_start)
#							print(machine_path)
#							for i, result in enumerate(results):
#								if result.isGood():
#									logger.info(
#										"WRITE OK | {} = {}".format(
#											tag_paths[i], values[i]
#										)
#									)
#								else:
#									logger.error(
#										"WRITE FAILED | {} | {}".format(
#											tag_paths[i], result
#										)
#									)
#						except Exception as e:
#							logger.error(
#								"Tag write exception {} | {}".format(machine_path, e)
#							)
#
#		logger.info("Machine Status Update Finished")