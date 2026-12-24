import sys
db_error = " sql query error"
script_error = " script error"

class Production:
	def __init__(self, date):
		"""
		Class members
		"""
		self.start_date = Utility.Date.datetimeStringFormat(Utility.Date.shift(date).get('StartDateTime'))
		self.end_date = Utility.Date.datetimeStringFormat(date)
		self.getPRODObject = ABD2.KPI.Get.Production(date)
	###########################################################	
	def put_Kpi_Value(self, inst_key, value):
		"""
		Insert data for KPI Value
		"""
		start_date_time = self.start_date
		end_date_time = self.end_date
		path = "KPI/Put/KPI_Value"
		params = {'kpiInstancekey': inst_key,
					'kpiValue': value,
					'kpiValTimeRngStartTime': start_date_time,
					'kpiValTimeRngEndTime': end_date_time						
				}
		try:
			result = system.db.execUpdate(path, params)
			return result
		except Exception as e:
			system.util.getLogger("KPI_Value_Insert").error(str(e))
			methodName = Utility.Constants.methodName
			error = Utility.Methods.error_log(methodName, db_error)
			return error
	###########################################################
	def getinstance_key(self, kpi_name, line_id):
		"""
		coments
		"""
		try:
			path = "KPI/Get/KPIDefinitionKey"
			params = {"KPI": kpi_name}
			definition_key = system.db.execScalar(path, params)
		except:
			method_name = Utility.Constants.method_name
			error = Utility.Methods.errorLog(method_name, db_error)

			return error
			
		try:
			path = "KPI/Get/KPIInstanceKey"
			params = {"kpiDefinitionKey": definition_key, "entityKey": line_id}
			instance_key = system.db.execScalar(path, params)
			print 'inst',instance_key
			return instance_key
		except:
			method_name = Utility.Constants.method_name
			error = Utility.Methods.errorLog(method_name, db_error)
			print 'error', error
			return error
	###########################################################
	def putuptime_lx_cos(self, line_id, uptime = None):
		"""
		coments
		"""
		kpi_name = "Uptime"
		instance_key = self.getinstance_key(kpi_name, line_id)
		if uptime == None:
			uptime = self.getPRODObject.uptime_lx_cos(table_name = line_id)
		self.put_Kpi_Value(instance_key, uptime)
		return uptime
		
		###########################################################
	def put_cos_cycletime_assy(self, line_id, cycletime = None):
		"""
		coments
		"""
		kpi_name = "COS Cycle Time"
		instance_key = self.getinstance_key(kpi_name, line_id)
		print instance_key
		
		self.put_Kpi_Value(instance_key, cycletime)

		###########################################################
	def put_std_cycletime_assy(self, line_id, cycletime = None):
		"""
		coments
		"""
		kpi_name = "Standard Cycle Time"
		instance_key = self.getinstance_key(kpi_name, line_id)
		print instance_key
		
		self.put_Kpi_Value(instance_key, cycletime)
	###########################################################
	def putAvailability_Lx_COS(self, line_id, availability = None):
		"""
		coments
		"""
		kpi_name = "Availability"
		instance_key = self.getinstance_key(kpi_name, line_id)
		if availability == None:
			availability = self.getPRODObject.Availability_Lx_COS(table_name = line_id)
		self.put_Kpi_Value(instance_key, availability)
		return availability
	###########################################################
	def putPerformance_Lx_COS(self, line_id, performance = None):
		"""
		coments
		"""
		kpi_name = "Performance"
		instance_key = self.getinstance_key(kpi_name, line_id)
		if performance == None:
			performance = self.getPRODObject.Performance_Lx_COS(table_name = line_id)
		self.put_Kpi_Value(instance_key, performance)
		return performance
	###########################################################	
	
	def putQuality_Lx_COS(self, line_id, quality = None):
		"""
		coments
		"""
		kpi_name = "Quality"
		instance_key = self.getinstance_key(kpi_name, line_id)
		if quality == None:
			quality = self.getPRODObject.quality_lx_cos(table_name = line_id)[0]
		self.put_Kpi_Value(instance_key, quality)
		return quality
	###########################################################	
	
	def putOEE_Lx_COS(self, line_id, oee = None):
		"""
		coments
		"""
		kpi_name = "OEE"
		instance_key = self.getinstance_key(kpi_name, line_id)
		if oee == None:
			oee = self.getPRODObject.oee_lx_cos(table_name = line_id)
		self.put_Kpi_Value(instance_key, oee)
		return oee
	###########################################################	
	
	def putUptime_BWx(self, line_id, uptime = None):
		"""
		coments
		"""
		kpi_name = "Uptime"
		instance_key = self.getinstance_key(kpi_name, line_id)
		if uptime == None:
			uptime = self.getPRODObject.Uptime_BWx(table_name = line_id)
		return self.put_Kpi_Value(instance_key, uptime)
	###########################################################
	def putAvailability_BWx(self, line_id, availability = None):
		"""
		coments
		"""
		kpi_name = "Availability"
		instance_key = self.getinstance_key(kpi_name, line_id)
		if availability == None:
			availability = self.getPRODObject.availability_bwx(table_name = line_id)
		return self.put_Kpi_Value(instance_key, availability)
	###########################################################
	def putPerformance_BWx(self, line_id, performance = None):
		"""
		coments
		"""
		kpi_name = "Performance"
		instance_key = self.getinstance_key(kpi_name, line_id)
		if performance == None:
			performance = self.getPRODObject.performance_bwx(table_name = line_id)
		return self.put_Kpi_Value(instance_key, performance)
		
	###########################################################
	def putQuality_BWx(self, line_id, quality = None):
		"""
		coments
		"""
		kpi_name = "Quality"
		instance_key = self.getinstance_key(kpi_name, line_id)
		if quality == None:
			quality = self.getPRODObject.quality_bwx(table_name = line_id)
		return self.put_Kpi_Value(instance_key, quality)
	###########################################################	
	
	def putOEE_BWx(self, line_id, oee = None):
		"""
		coments
		"""
		kpi_name = "OEE"
		instance_key = self.getinstance_key(kpi_name, line_id)
		if oee == None:
			oee = self.getPRODObject.oee_bwx(table_name = line_id)
		return self.put_Kpi_Value(instance_key, oee)
	###########################################################
	def putProduction_Plp(self, line_id, production = None):
		"""
		coments
		"""
		kpi_name = "Production"
		instance_key = self.getinstance_key(kpi_name, line_id)
		if production == None:
			production = self.getPRODObject.PLP_Production(table_name = line_id)
		return self.put_Kpi_Value(instance_key, production)
	###########################################################
	def putProduction_Assy(self, line_id, production_ds = None):
		"""
		coments
		"""
		kpi_name = "Production"
		instance_key = self.getinstance_key(kpi_name, line_id)
		if production_ds == None:
			production_ds= self.getPRODObject.Assy_Production(table_name = line_id)
#		row_count = production_ds.getRowCount()
#		for row in range(row_count):
#			line = production_ds.getValueAt(row,'line')
#			count = production_ds.getValueAt(row, 'count')
		self.put_Kpi_Value(instance_key, production_ds)
		###########################################################
	def putOEE_Assy(self, line_id, production_ds = None):
		"""
		coments
		"""
		kpi_name = "OEE"
		instance_key = self.getinstance_key(kpi_name, line_id)
#		if production_ds == None:
#			production_ds= self.getPRODObject.Assy_Production(table_name = line_id)
#		row_count = production_ds.getRowCount()
#		for row in range(row_count):
#			line = production_ds.getValueAt(row,'line')
#			count = production_ds.getValueAt(row, 'count')
		self.put_Kpi_Value(instance_key, production_ds)
	###########################################################
	def putTrgProduction_Assy(self, line_id, production_ds = None):
		"""
		coments
		"""
		kpi_name = "trgproduction"
		instance_key = self.getinstance_key(kpi_name, line_id)
		print instance_key
#		if production_ds == None:
#			production_ds= self.getPRODObject.Assy_Production(table_name = line_id)
#		row_count = production_ds.getRowCount()
#		for row in range(row_count):
#			line = production_ds.getValueAt(row,'line')
#			count = production_ds.getValueAt(row, 'count')

	###########################################################
	def putProductionLost_Assy(self, line_id, value = None):
		"""
		coments
		"""
		kpi_name = "productionlost"
		instance_key = self.getinstance_key(kpi_name, line_id)
		print instance_key

		self.put_Kpi_Value(instance_key, value)
	###########################################################


	def put_MoldID_Assy(self, line_id, Mold_id = None):
		"""
		coments
		"""
		kpi_name = "Current Mold"
		instance_key = self.getinstance_key(kpi_name, line_id)
		print instance_key
		
		self.put_Kpi_Value(instance_key, Mold_id) 
		
	############################################################
	def put_BatteryID_Assy(self, line_id, battery_id = None):
		"""
		coments
		"""
		kpi_name = "Item Code"
		instance_key = self.getinstance_key(kpi_name, line_id)
		print instance_key
		
		self.put_Kpi_Value(instance_key, battery_id) 
		
	############################################################
	def put_plateinv_bfr_cos(self, line_id, value = None):
		"""
		coments
		"""
		kpi_name = "Plate Inventory Before COS"
		instance_key = self.getinstance_key(kpi_name, line_id)
		print instance_key
		
		self.put_Kpi_Value(instance_key, value)
		
	############################################################
	def put_after_paste_plate_wt(self, line_id, value = None):
		"""
		coments
		"""
		kpi_name = "After Paste Plate Weight"
		instance_key = self.getinstance_key(kpi_name, line_id)
		print instance_key
		
		self.put_Kpi_Value(instance_key, value)


	def put_plp_cycle_time(self, line_id, value = None):
		"""
		coments
		"""
		kpi_name = "Plp Cycle Time"
		instance_key = self.getinstance_key(kpi_name, line_id)
		print instance_key
		
		self.put_Kpi_Value(instance_key, value)
	############################################################
	def put_sec_production_bw(self):
		"""
		"""
		line_name = 'ABD2_Bw{no}'
		kpi_name = "Production"
		instance_key = self.getinstance_key(kpi_name, line_id)
		avg = 0
		for item_no in range(1, 5):
			line_id = line_name.format(no = item_no)
			oee = self.getPRODObject.plp_Production(table_name = line_id)
			avg +=oee
	
		self.put_Kpi_Value(instance_key,avg)

	###########################################################	

	def Put_Section_KPI(self,path, kpi,value):
		entity_key = '_'.join(path.split('/')[3:])
		print entity_key
		inst = self.getinstance_key(kpi, entity_key)
		self.put_Kpi_Value(inst,value)
		#return inst
	###########################################################
	def Put_PlantLeadConsumption(self, value, entity_key = 'P02', kpi = 'Lead Consumption'):
		inst = self.getinstance_key(kpi, entity_key)
		self.put_Kpi_Value(inst,value)
	###########################################################
	def Put_EnergyConsumption(self, value, entity_key = 'P02', kpi = 'Energy Consumption'):
		inst = self.getinstance_key(kpi, entity_key)
		self.put_Kpi_Value(inst,value)
	###########################################################
	def Put_Productivity(self, value, entity_key = 'P02', kpi = 'Productivity'):
		inst = self.getinstance_key(kpi, entity_key)
		self.put_Kpi_Value(inst,value)

	###########################################################
def putKPI(path, kpi_name):
	tag1 = '[default]%s'%path
	tag_path = '[default]%s'%path
	details =  system.tag.browse(tag1,{'tagType':'UdtInstance'})
	currentDateTime = system.date.now()
	obj = ABD2.KPI.Put.Production(currentDateTime)
	sum_value = 0.000
	avg = 0.000
	count = len(details)*1.000
	if details:
		for tag in details:	
			
			print tag
			browse = system.tag.browse(tag.get('fullPath'),{'tagType':'AtomicTag','name':'*{kpi}'.format(kpi=kpi_name)})
			line_name = tag.get('name')
			if line_name != 'L00':
				if browse:
					child_path = str(browse[0].get('fullPath'))
					
					value = float(system.tag.read(child_path).value or 0.0)
					if value == None:
						value = 0 
					else:
						
						sum_value+=value
				elif count == 1:
					count=1
				else:
					count-=1
			else:
				count-=1
		if kpi_name == 'production' or kpi_name == 'trgproduction':
			result = sum_value
		
		elif count>0:
			result = sum_value/count
		else:
			result = sum_value
		
		obj.Put_Section_KPI(tag_path, kpi_name,result)
		
		return result
	return 0

############################################################################
## Developed by Avin , 05/01/2026, updated on 05/01/2026 ###
## Downtime for new machines (with out any tags) ###

date = system.date.now() 
shift = Utility.Date.shift(date).get('ShiftName')
start_date = Utility.Date.datetimeStringFormat(Utility.Date.shift(date).get('StartDateTime'))
end_date = Utility.Date.datetimeStringFormat(date)
tables = ['PB','BMS','ICW', 'HS']

def getDowntime(tableName, line, status):
	logger = system.util.getLogger("DowntimeTimer")
	logger.info("Processing {} | Status={}".format(tableName, status))
	try:
	    line_key = system.db.runPrepQuery('select linekey from line where lineId= ?', [tableName],'localhost')
	    line_key = line_key[0][0]
	    parts = tableName.split('_')
	    # For Assembly line hardcoded like line_no + 4
#	    line_no = parts[1][1]
#	    line_key = int(line_no) + 4
	    
	    equipment = system.db.execScalar(
	            'KPI/BreakdownTracker/Get_Equipment_Code',
	            {'equipmentcode': parts[2]}
	        )
	    key_list = system.db.execQuery(
	            'KPI/BreakdownTracker/Get_Equipment_Dt',
	            {'equipment': equipment}
	        )
	    equipment_key = key_list[0]['equipmentKey']
	    section_key = key_list[0]['sectionKey']
	    subsection_key = key_list[0]['subsectionKey']
	    ds = system.db.execQuery(
	            'KPI/BreakdownTracker/Get_LatestTime_other',
	            {'tableName': tableName}
	        )
	    last_time = ds[0][0]
	    last_shift = Utility.Date.currnetShift().get('ShiftName')
	    last_time = Utility.Date.datetimeStringFormat(last_time)
	    CreatedBy = 'System'
	#        Get Open downtimedata .  KPI/BreakdownTracker/Get_OpenDowntime
	#        open_data = system.db.execQuery('KPI/BreakdownTracker/Get_OpenDowntime', {'lineName':tableName})
	    tables = ["DowntimeTracker"] 
	    for tbl in tables:
		    query = """SELECT TOP 1 
		                    dt.downtimeid,
		                    dt.starttime,
		                    dt.shift,
		                    l.sectionKey,
		                    l.subsectionKey,
		                    dt.linekey,
		                    dt.equipmentKey,
		                    dt.ItemCode,
		                    dt.StdCycleTime,
		                    dt.endtime
		                FROM %s dt
		                JOIN line l ON dt.lineKey = l.linekey
		                WHERE l.LineID = ?
		                ORDER BY dt.EntryTimestamp DESC
		            """ % tbl
#		    query = """SELECT TOP 1 
#		                    dt.downtimeid,
#		                    dt.starttime,
#		                    dt.shift,
#		                    l.sectionKey,
#		                    l.subsectionKey,
#		                    dt.linekey,
#		                    dt.equipmentKey,
#		                    dt.ItemCode,
#		                    dt.StdCycleTime,
#		                    dt.endtime
#		                FROM %s dt
#		                JOIN line l ON dt.lineKey = l.linekey
#		                Join Equipments e ON dt.EquipmentKey = e.EquipmentKey
#		                WHERE l.LineKey = ? and e.EquipmentKey = ?
#		                ORDER BY dt.EntryTimestamp DESC
#		            """ % tbl
		
		    open_data = system.db.runPrepQuery(query,[tableName],'localhost') 
#		    open_data = system.db.runPrepQuery(query,[line_key,equipment_key],'localhost')
		    open_rowCount = open_data.getRowCount()
		    last_dt = open_data[0] if open_rowCount > 0 else None
		
		    # ================= DOWN =================
		    if status.lower() == 'down':
		        if last_dt and last_dt['endtime'] is None:
		            continue
		
		        query = """INSERT INTO %s
		                    (SectionKey, SubSectionKey, LineKey, EquipmentKey, StartTime, Shift, CreatedBy)
		                   VALUES (?,?,?,?,?,?,?)""" % tbl
		
		        args = [
		            section_key,
		            subsection_key,
		            line_key,
		            equipment_key,
		            last_time,
		            last_shift,
		            CreatedBy
		        ]
		
		        system.db.runPrepUpdate(query, args, 'localhost')
		        logger.info("Inserted DOWN record in {}".format(tbl))
		
		    # ================= RUNNING =================
		    elif status.lower() == 'running':
		        if not last_dt or last_dt['endtime'] is not None:
		            continue
		
		        downtime_id = last_dt['downtimeid']
		        UpdatedTime = Utility.Date.datetimeStringFormat(system.date.now())
		
		        query = """UPDATE %s 
		                   SET EndTime = ?, UpdatedTimestamp = ? 
		                   WHERE DowntimeID = ?""" % tbl
		
		        args = [last_time, UpdatedTime, downtime_id]
		        system.db.runPrepUpdate(query, args, 'localhost')
		        logger.info("Updated RUNNING record in {}".format(tbl))
	except Exception as e:
	    logger.info("Handled error: {}".format(e))
#        query = """SELECT TOP 1 
#				    dt.downtimeid,
#				    dt.starttime,
#				    dt.shift,
#				    l.sectionKey,
#				    l.subsectionKey,
#				    dt.linekey,
#				    dt.equipmentKey,
#				    dt.ItemCode,
#				    dt.StdCycleTime,
#				    dt.endtime
#				FROM DowntimeTracker_temp dt
#				JOIN line l 
#				    ON dt.lineKey = l.linekey
#				WHERE l.LineID = ?
#				ORDER BY dt.EntryTimestamp DESC
#			"""
#        open_data = system.db.runPrepQuery(
#		    query,
#		    [tableName],
#		    'localhost')
#        open_rowCount = open_data.getRowCount()
#        if open_rowCount > 0:
#        	last_dt = open_data[0]
#        else:
#        	last_dt = None
#        if status.lower() == 'down':
#            if last_dt and last_dt['endtime'] is None:
#				return	
#            print line, section_key, subsection_key, last_time, last_shift
#            query = """
#                INSERT INTO DowntimeTracker_temp
#                (
#                    SectionKey,
#                    SubSectionKey,
#                    LineKey,
#                    EquipmentKey,
#                    StartTime,
#                    Shift,
#                    CreatedBy
#                )
#                VALUES
#                (
#                    ?,?,?,?,?,?,?
#                )
#            """
#            args = [
#                section_key,
#                subsection_key,
#                line_key,
#                equipment_key,
#                last_time,
#                last_shift,
#                CreatedBy
#            ]
#            system.db.runPrepUpdate(query, args,'localhost')
#            logger.info("Line down and data inserted")
#        else:
#			if status.lower() == 'running':
#				if not last_dt or last_dt['endtime'] is not None:
#					return					
#				section_key = open_data[0]['sectionkey']
#				subsection_key = open_data[0]['subsectionkey']
#				line_key = open_data[0]['linekey']
#				downtime_id = open_data[0]['downtimeid']
#				last_shift = open_data[0]['shift']
#				equipment_key = open_data[0]['equipmentKey']
#				UpdatedTime = Utility.Date.datetimeStringFormat(system.date.now())
#				query = """ Update DowntimeTracker_temp SET EndTime = ? , UpdatedTimestamp = ? WHERE DowntimeID = ? """
#				args = [last_time,UpdatedTime,downtime_id]
#				system.db.runPrepUpdate(query, args,'localhost')
#				logger.info("Downtime data updated")
#    except Exception as e:
#        logger.info("Handled error: {}".format(e))
        
def machine_status(table, no_line=8):
    logger = system.util.getLogger("DowntimeTimer")
    for line in range(1, no_line + 1):
        if line in [5, 6]:
            tablename = 'ABD2_L' + str(line) + '_' + str(table)
            machine_data = system.db.execQuery(
                'KPI/Get/Machine_Status_Assy',
                {
                    'tableName': tablename,
                    'shiftStart': start_date
                }
            )
            if machine_data is None or machine_data.getRowCount() == 0:
                continue
            machine_status = machine_data[0][2]
            print machine_status
            if machine_status.lower() == 'down':
                downtime_initiated = machine_data[0][1]
                downtime_initiated = Utility.Date.datetimeStringFormat(downtime_initiated)
#                Insert downtime data
                getDowntime(tablename, line, machine_status)
            elif machine_status.lower() == 'running':
                downtime_updated = machine_data[0][1]
                downtime_updated = Utility.Date.datetimeStringFormat(downtime_updated)
#                Update downtime data
                getDowntime(tablename, line, machine_status)      
def getShiftInfo(now):

    import system

    today = system.date.midnight(now)

    sA = system.date.addMinutes(today, 6*60 + 10)   # 06:10
    sB = system.date.addMinutes(today, 14*60 + 10)  # 14:10
    sC = system.date.addMinutes(today, 22*60 + 10)  # 22:10
    nextDay = system.date.addDays(sA,1)

    if system.date.isBetween(now, sA, sB):
        return 'A', sA

    elif system.date.isBetween(now, sB, sC):
        return 'B', sB

    else:
        # C shift (cross midnight)
        if now < sA:
            prevDay = system.date.addDays(today,-1)
            prevC = system.date.addMinutes(prevDay, 22*60 + 10)
            return 'C', prevC
        else:
            return 'C', sC
###Author:mohan,created :16.02.2026 ,new downtime logic################
def runLineWatchdog():

    import system
    logger = system.util.getLogger("ABD2_LineWatchdog")

    # -------------------------------------------------
    # CLEAN NAMED QUERY WRAPPER (ERROR ONLY)
    # -------------------------------------------------
    def runNQ(path, params):
        try:
            return system.db.execQuery(path, params)
        except Exception as e:
            logger.error("FAILED NQ -> %s | %s | ERROR=%s" % (path, params, str(e)))
            raise

    machines = ['PB','BMS','ICW','HS','COS']

    machineTableMap = {
        'PB': 'PB',
        'BMS': 'BMS',
        'ICW': 'ICW',
        'HS': 'HS',
        'COS': 'COS',
        'HEAT SEALING': 'HS',
        'HEATSEALING': 'HS',
        'Heat sealing': 'HS'
    }

    db = "Devlopment"

    # ---------- Load EquipmentKey master ----------
    equipmentKeyMap = {}

    eqDS = system.db.runPrepQuery("""
    SELECT EquipmentCode, EquipmentKey
    FROM AREML.dbo.Equipments
    WHERE EquipmentCode IS NOT NULL
    """, [], db)

    for r in eqDS:
        equipmentKeyMap[str(r["EquipmentCode"]).strip().upper()] = r["EquipmentKey"]

    section_key = 2
    subsection_key = 2
    CreatedBy = 'SYSTEM'

    now = system.date.now()
    shift, shiftStart = getShiftInfo(now)

    # ---------- Loop lines ----------
    for line in range(0,8):

        try:
            dbLine = line + 5

            tagPath = "[default]Edge Nodes/AREML/ABD2/P02/SEC02/L0%d/item_code" % line
            itemCode = system.tag.readBlocking([tagPath])[0].value

            if not itemCode:
                continue

            # ---------- Find Bottleneck ----------
            bnDS = runNQ(
                "KPI/Trends/ItemCode_Bottle_Neck",
                {"lineId": line +1, "itemCode": itemCode}
            )

            if bnDS.getRowCount() == 0:
                continue

            rawBottleneck = str(bnDS.getValueAt(0,"Bottle_neck")).strip()
            normalized = rawBottleneck.upper().replace(" ", "")
            bottleneck = machineTableMap.get(rawBottleneck, machineTableMap.get(normalized))
            bottleneckTable = machineTableMap.get(bottleneck, bottleneck)

            # ---------- Check open downtime ----------
            openDT = system.db.runPrepQuery("""
            SELECT TOP 1 DowntimeID, Equipment, StartTime
            FROM AREML.dbo.DowntimeTrackerTesting
            WHERE LineKey=? AND EndTime IS NULL
            ORDER BY StartTime DESC
            """,[dbLine],db)

            downMachine = None
            downTimeStamp = None

            # =================================================
            # 1) CHECK BOTTLENECK
            # =================================================
            if bottleneck in machines:

                statusDS = runNQ(
                    "ABD2/Assembly/bottleneckstatus",
                    {"lineNo": line +1,"machine": bottleneckTable,"shiftStart": shiftStart}
                )

                if statusDS.getRowCount() > 0:
                    if str(statusDS.getValueAt(0,"LineStatus")).lower() == "down":
                        downMachine = machineTableMap.get(bottleneck, bottleneck)
                        downTimeStamp = statusDS.getValueAt(0,"LastSignalTime")

            else:
                continue

            # =================================================
            # 2) CHECK OTHER MACHINES IF BN RUNNING
            # =================================================
            if downMachine is None:

                for machine in machines:

                    if machine == bottleneck:
                        continue

                    tableMachine = machineTableMap[machine]

                    st = runNQ(
                        "ABD2/Assembly/non-bottleneckstatus",
                        {"lineNo": line +1,"machine": tableMachine,"shiftStart": shiftStart}
                    )

                    if st.getRowCount() > 0 and str(st.getValueAt(0,"LineStatus")).lower() == "down":
                        downMachine = machineTableMap.get(machine, machine)
                        downTimeStamp = st.getValueAt(0,"LastSignalTime")
                        break

            # =================================================
            # INSERT DOWNTIME
            # =================================================
            if downMachine:

                if not openDT:

                    equipmentKey = equipmentKeyMap.get(downMachine, 0)

                    system.db.runPrepUpdate("""
                    INSERT INTO AREML.dbo.DowntimeTrackerTesting
                    (SectionKey,SubSectionKey,LineKey,EquipmentKey,Equipment,
                     StartTime,ItemCode,Shift,CreatedBy,EntryTimestamp)
                    VALUES (?,?,?,?,?,?,?,?,?,GETDATE())
                    """, [
                        section_key,
                        subsection_key,
                        dbLine,
                        equipmentKey,
                        downMachine,
                        downTimeStamp,
                        str(itemCode),
                        shift,
                        CreatedBy
                    ], db)

            # ===================================f==============
            # RECOVERY
            # =================================================
            else:

                if openDT:

                    recoverDS = runNQ(
                        "ABD2/Assembly/bottleneckstatus",
                        {"lineNo": line+1,"machine": bottleneckTable,"shiftStart": shiftStart}
                    )

                    if recoverDS.getRowCount() == 0:
                        continue

                    endTime = recoverDS.getValueAt(0,"LastSignalTime")
                    downtime_id = openDT[0]["DowntimeID"]
                    start = openDT[0]["StartTime"]

                    if start is None or endTime is None:
                        logger.error("INVALID RECOVERY DATA Line=%s Start=%s End=%s DowntimeID=%s"
                                     % (line,start,endTime,downtime_id))
                        continue

                    system.db.runPrepUpdate("""
                    UPDATE AREML.dbo.DowntimeTrackerTesting
                    SET EndTime=?,
                        UpdatedBy=?,
                        UpdatedTimestamp=GETDATE()
                    WHERE DowntimeID=?
                    """,[endTime,CreatedBy,downtime_id],db)

        except Exception as e:
            logger.error("Line %s HARD FAILURE -> %s" % (line,str(e)))