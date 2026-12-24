## Developed by Sid, 03/08/2025, updated on 23/09/2025 ###

import sys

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
	def __init__(self, date):
		"""
		Class constructor
		"""
		self.start_date = Utility.Date.datetimeStringFormat(Utility.Date.shift(date).get('StartDateTime'))
		self.end_date = Utility.Date.datetimeStringFormat(date)
		print self.start_date, self.end_date
		
#########################################################################################################
	def common_KPIs_CD2_old(self):
		"""
		Formula = Sum of Cycle_Time / (Current Datetime - Shift Start Datetime)
		"""
		standard_cycle_time = 58.0
		cavity = 2
		start_date_time = self.start_date
		end_date_time = self.end_date
		path = "CD2/KPI/Get/CD2_L1_KPIs"
		params = {
		'startdatetime': start_date_time,
		'standard_cycletime': standard_cycle_time,
		'cavity' : cavity,
		'quality': 1.0,
		'planned_downtime' : 0.0
		}
		result = system.db.execQuery(path, params)
		print result[0]['avg_cycletime']
		print result[0]['availability']
		try:
			result = system.db.execQuery(path, params)
			
			
			avg_cycletime = round(result[0]['avg_cycletime'],2)
			
			
			performance = round(result[0]['performance'],2)
			
			uptime_percent = round(result[0]['uptime_per'],2)
			uptime = round(result[0]['uptime'],2)
			elapsed_time = round(result[0]['time_difference'],2)
			production = int(result[0]['production'])
			quality = round(result[0]['quality'],2)
			OEE = round(result[0]['OEE'],2)
			availability = round(result[0]['availability'],2)
			output = {'avg_cycletime':avg_cycletime,'performance':performance,
				'uptime_percent':uptime_percent,'uptime':uptime,
				'elapsed_time':elapsed_time,'production':production,
				'quality':quality, 'OEE':OEE, 'availability':availability}
			print output
			return output
		except:
			method_name = Utility.Constants.methodName
			error = Utility.Methods.error_log(method_name, db_error)
			print 1
			return error
#####################################################################################			
	def common_KPIs_CD2(self,table_name='M3_Data',table_number=3):
		"""
		Formula = Sum of Cycle_Time / (Current Datetime - Shift Start Datetime)
		"""
		standard_cycle_time = 58.0
		cavity = 2
		start_date_time = self.start_date
		end_date_time = self.end_date
		path = "CD2/KPI/Get/CD2_L1_KPIs"
		params = {
		'startdatetime': start_date_time,
		'standard_cycletime': standard_cycle_time,
		'cavity' : cavity,
		'quality': 1.0,
		'planned_downtime' : 0.0,
		'table_name' : table_name,
		'table_number':table_number
		}
#		result = system.db.execQuery(path, params)
#		print result[0]['avg_cycletime']
#		print result[0]['availability']
		try:
			result = system.db.execQuery(path, params)
			print 3
			
			
			avg_cycletime = round(result[0]['avg_cycletime'],2)
			
			
			performance = round(result[0]['performance'],2)
			
			uptime_percent = round(result[0]['uptime_per'],2)
			uptime = round(result[0]['uptime'],2)
			elapsed_time = round(result[0]['time_difference'],2)
			production = int(result[0]['production'])
			quality = round(result[0]['quality'],2)
			OEE = round(result[0]['OEE'],2)
			availability = round(result[0]['availability'],2)
			
			output = {'avg_cycletime':avg_cycletime,'performance':performance,
				'uptime_percent':uptime_percent,'uptime':uptime,
				'elapsed_time':elapsed_time,'production':production,
				'quality':quality, 'OEE':OEE, 'availability':availability}
			print output
			print 2
			return output
		except:
			method_name = Utility.Constants.methodName
			error = Utility.Methods.error_log(method_name, db_error)
			print 1
			return error
#####################################################################################	

	def fetch_available_recipes(self,table_name='M3Data',recipe_column='M3_Recipe_Name',timestamp_column = '_timestamp'):
		
		
		path = "CD2/KPI/Get/CD2_List_Recipe"
		params = {
		'recipeColumn': recipe_column,
		'timeStampColumn': timestamp_column,
		'tableName': table_name
		
		}
#		result = system.db.execQuery(path, params)
#		print result[0]['recipes']
		
		try:
			result = system.db.execQuery(path, params)
			recipes = result[0]['recipes']
			print recipes
			return recipes
		except:
			method_name = Utility.Constants.methodName
			error = Utility.Methods.error_log(method_name, db_error)
			print 1
			return 
#####################################################################################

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
		#print results
		
		for tag in results.getResults():
			if str(tag['tagType']) == "UdtInstance":
				udt_instances=(tag['name'])
				line_path = tag['fullPath']
				machines = system.tag.browse(line_path)
				for machine in machines.getResults():
					if str(machine['tagType']) =="UdtInstance":
						machine_id += 1
						
#						table_name = 'M3_Data'
						machine_path = machine['fullPath']
						tag_path=[str(machine_path) +'/kpi_machine_performance',
						str(machine_path) +'/kpi_machine_production',
						str(machine_path) +'/kpi_machine_oee',
						str(machine_path) +'/kpi_machine_quality',
						str(machine_path) +'/kpi_machine_uptime',
						str(machine_path) +'/kpi_machine_availability'
#						str(machine_path) + '/meta_recipes_conf'
						]
						machine_in_use_path = str(machine_path) +'/in_use'
						machine_name_path = str(machine_path) +'/kpi_machine_name'
						machine_in_use = system.tag.read(machine_in_use_path).value
						if machine_in_use == True:
							
							try:
								parameter_path = str(machine_path) +'/Parameters.tableName'
								table_name=system.tag.readBlocking(parameter_path)[0].value
								table_number = int(''.join([c for c in table_name if c.isdigit()]))
								data = self.common_KPIs_CD2(table_name,table_number)
#								recipe_names = self.fetch_available_recipes(table_name)
								print data
								value = [data['performance'],data['production'],
								data['OEE'],data['quality'], data['uptime_percent'], data['availability'] 
								]
								print value
							except:
								value = [0,0,0,0,0,0]
						else:
							
							value = [0,0,0,0,0,0]
						system.tag.writeBlocking(tag_path,value)
					else:
						pass
			else:
				pass

   