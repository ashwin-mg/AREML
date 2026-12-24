#####################################################################################################################
# Author: Avin Kumar
# Timestamp: 
# Modified By: 
# Description: 
#####################################################################################################################
import sys

#def getDowntime(tableName,std_cycle_time,machinename,recipe,status,tagpath):
#	logger = system.util.getLogger('CD2_Machine_Downtime')
#	Recipe = recipe
#	
#	try:
#		LineFolderpath = tagpath.rsplit('/', 2)[0] 
#		logger.info(str(status))
#		lineName = system.tag.readBlocking([LineFolderpath + "/kpi_line_name"])[0].value
#		currenttime = system.date.now()
#		
##		shift = Utility.Date.shift(currenttime).get('ShiftName')
#		shift = Utility.Date.shift_CD2(currenttime).get('ShiftName')
#
##		shift = system.tag.readBlocking(["[default]Edge Nodes/AREML/CD2/shift_details/shift"])[0].value
##		shiftStart = system.tag.readBlocking(["[default]Edge Nodes/AREML/CD2/shift_details/start_date_time"])[0].value
##		shiftStart = system.date.format(shiftStart, "yyyy-MM-dd HH:mm:ss")
#
#		shiftEnd = Utility.Date.datetimeStringFormat(currenttime)
#		ds = system.db.execQuery('CD2/KPI/Downtime/Get_DowntimeRecord_New', 
#					{'tableName':tableName,'shiftEnd':shiftEnd})			
#		
#		if ds.getRowCount() > 0:
#			curr_time = ds.getValueAt(0, 0)
#		else:
#			logger.info("No downtime data found for this machine and shift.")
#			return
#			
#		line_key = system.db.execScalar('CD2/KPI/DowntimeTracker/Get_Linekey',{'LineName':lineName})
#		machinekey  = system.db.execScalar('CD2/KPI/DowntimeTracker/Get_Machinekey',{'Machinename':machinename,"Linekey":line_key})
#		
#		if status.lower() == 'down' :
#			insert_params = {
#				 "lineKey":line_key,
#				 "machineKey":machinekey,
#				 "machine":machinename,
#				 "startTime":curr_time,
#				 "recipe":Recipe,
#				 "shift":shift,
#				 "entryTimeStamp":system.date.now(),
#				 "stdCycleTime":std_cycle_time }
#				 
#			insert_query =system.db.execUpdate('CD2/KPI/Downtime/Insert_Downtime',insert_params)
#			logger.info("downtime data inserted for :%s" %(machinename))			
#		else:
#			open_downtime = system.db.execQuery('CD2/KPI/Downtime/Get_OpenDowntime', 
#					{'MachineName':machinename})
#			if open_downtime.getRowCount() > 0:
#				downtimeid = open_downtime[0]['downtimeid']
#				starttime = open_downtime[0]['starttime']
##				logger.info(str(status == 'running'))
##				logger.info("downtime data updated")
##				if system.date.minutesBetween(starttime, curr_time) >= 5: 	
#				update_query = system.db.execUpdate("CD2/KPI/Downtime/Update_Downtime", {
#					 "endTime"  :curr_time,
#					 "updatedTime":system.date.now(),
#					 "downtimeid":downtimeid}) 
#				logger.info("downtime data Updated for :%s" %(machinename))			
#	except:
#		logger.info('error')
#		logger.info(str(sys.exc_info()))
#####################################################################################################################
# Author:
# Timestamp: 
# Modified By:Mohan Deepak
# Description: Removed all the logs except error logs
#####################################################################################################################
def getDowntime(tableName, std_cycle_time, machinename, recipe, status, tagpath):
	logger = system.util.getLogger('CD2_Machine_Downtime')
	Recipe = recipe
	
	try:
		LineFolderpath = tagpath.rsplit('/', 2)[0]
		lineName = system.tag.readBlocking([LineFolderpath + "/kpi_line_name"])[0].value
		currenttime = system.date.now()
		
		shift = Utility.Date.shift_CD2(currenttime).get('ShiftName')
		shiftEnd = Utility.Date.datetimeStringFormat(currenttime)
		ds = system.db.execQuery('CD2/KPI/Downtime/Get_DowntimeRecord_New', 
					{'tableName': tableName, 'shiftEnd': shiftEnd})
		
		if ds.getRowCount() > 0:
			curr_time = ds.getValueAt(0, 0)
		else:
			return
			
		line_key = system.db.execScalar('CD2/KPI/DowntimeTracker/Get_Linekey', {'LineName': lineName})
		machinekey = system.db.execScalar('CD2/KPI/DowntimeTracker/Get_Machinekey', {'Machinename': machinename, "Linekey": line_key})
		
		if status.lower() == 'down':
			insert_params = {
				"lineKey": line_key,
				"machineKey": machinekey,
				"machine": machinename,
				"startTime": curr_time,
				"recipe": Recipe,
				"shift": shift,
				"entryTimeStamp": system.date.now(),
				"stdCycleTime": std_cycle_time,
				"createdBy":''}
				
			system.db.execUpdate('CD2/KPI/Downtime/Insert_Downtime', insert_params)
		else:
			open_downtime = system.db.execQuery('CD2/KPI/Downtime/Get_OpenDowntime', 
					{'MachineName': machinename})
			if open_downtime.getRowCount() > 0:
				downtimeid = open_downtime[0]['downtimeid']
				starttime = open_downtime[0]['starttime']
				system.db.execUpdate("CD2/KPI/Downtime/Update_Downtime", {
					"endTime": curr_time,
					"updatedTime": system.date.now(),
					"downtimeid": downtimeid})
	except:
		logger.error('Error in getDowntime: %s' % str(sys.exc_info()))
		
#####################################################################################################################
# Author: Avin Kumar
# Timestamp: 
# Modified By: Mohan,21-05-2026,Removed all loggers except error logs.
# Description: Refresh open machine downtime records and start new ones at shift change
#####################################################################################################################

def refresh_downtime_tracking():
	import sys
	logger = system.util.getLogger('CD2_Refresh_downtime_tracking')
	try:
		for line in range(11):
			for machine in range (14):
				tagpath = "[default]Edge Nodes/AREML/CD2/P05/L0"+str(line)+"/M"+str(machine)
				table_name_tag = tagpath +"/table_name"
				machine_name_tag= tagpath +"/kpi_machine_name"
				tablename = system.tag.readBlocking([table_name_tag])[0].value
				machinename = system.tag.readBlocking([machine_name_tag])[0].value
				
				currenttime = system.date.now()
				shift = Utility.Date.shift_CD2(currenttime).get('ShiftName')
				shift_end = Utility.Date.datetimeStringFormat(Utility.Date.shift_CD2(currenttime).get('StartDateTime'))
				
#				current_shift = system.tag.readBlocking(["[default]Edge Nodes/AREML/CD2/shift_details/shift"])[0].value
#				shiftStart = system.tag.readBlocking(["[default]Edge Nodes/AREML/CD2/shift_details/start_date_time"])[0].value
#				shift_end = system.date.format(shiftStart, "yyyy-MM-dd HH:mm:ss")
				
				# Fetch open downtime records for this line				
				open_downtime = system.db.execQuery('CD2/KPI/Downtime/Get_OpenDowntime', 
					{'MachineName':machinename})
					
				if open_downtime.getRowCount() > 0:
					end_time = open_downtime[0]['endTime']
					if end_time == None or end_time =='Null' or not end_time:
						downtimeid = open_downtime[0]['downtimeid']
						starttime = open_downtime[0]['starttime']
#						shift = open_downtime[0]['shift']
						linekey = open_downtime[0]['linekey']
						Recipe = open_downtime[0]['Recipe']
						StdCycleTime = open_downtime[0]['StdCycleTime']
						machinekey = open_downtime[0]['MachineKey']
						createdBy = 'system'
						
						update_query = system.db.execUpdate("CD2/KPI/Downtime/Update_Downtime", {
							 "endTime"  :shift_end,
							 "updatedTime":system.date.now(),
							 "downtimeid":downtimeid}) 
							 
						insert_params = {
							 "lineKey":linekey,
							 "machineKey":machinekey,
							 "machine":machinename,
							 "startTime":shift_end,
							 "recipe":Recipe,
							 "shift" :shift,
							 "createdBy":createdBy,
							 "entryTimeStamp":system.date.now(),
							 "stdCycleTime":StdCycleTime }
						insert_query =system.db.execUpdate('CD2/KPI/Downtime/Insert_Downtime',insert_params)
					else:
						continue
	except:
		logger.error("Error during downtime refresh")
		logger.error(str(sys.exc_info()))


#####################################################################################################################


def upload_shift_schedule(fileData, actionDate, userName):
    from java.io import ByteArrayInputStream
    from org.apache.poi.ss.usermodel import WorkbookFactory, CellType
    import system

    logger = system.util.getLogger("ShiftScheduleUploader")

    DB = "AXLAP254"
    
    # Excel Structure → (Ignore Team & Team Nos)
    # 0  S.No
    # 1  Team     (Ignored)
    # 2  Team Nos (Ignored)
    # 3  Emp.Code
    # 4  Emp.Name
    # 5  Grade
    # 6  Resp.
    # 7  Weekly Off Day
    # 8  Mobile No's
    # 9-38  Days 1-30

    EXPECTED_COLS = 39  # We expect 39 columns in excel

    insert_sql = """
        INSERT INTO CD_ShiftSchedule (
            [S.No], [Emp.Code], [Emp.Name], [Grade], [Resp.], [Weekly Off Day], [Mobile No's],
            [1],[2],[3],[4],[5],[6],[7],[8],[9],[10],
            [11],[12],[13],[14],[15],[16],[17],[18],[19],[20],
            [21],[22],[23],[24],[25],[26],[27],[28],[29],[30],
            created_by, entry_timestamp
        )
        VALUES (
            ?,?,?,?,?,?,?,
            ?,?,?,?,?,?,?,?,?,?,
            ?,?,?,?,?,?,?,?,?,?,
            ?,?,?,?,?,?,?,?,?,?,
            ?, GETDATE()
        );
    """

    update_sql = """
        UPDATE CD_ShiftSchedule
        SET
            [S.No] = ?,
            [Emp.Name] = ?,
            [Grade] = ?,
            [Resp.] = ?,
            [Weekly Off Day] = ?,
            [Mobile No's] = ?,
            [1] = ?, [2] = ?, [3] = ?, [4] = ?, [5] = ?,
            [6] = ?, [7] = ?, [8] = ?, [9] = ?, [10] = ?,
            [11] = ?, [12] = ?, [13] = ?, [14] = ?, [15] = ?,
            [16] = ?, [17] = ?, [18] = ?, [19] = ?, [20] = ?,
            [21] = ?, [22] = ?, [23] = ?, [24] = ?, [25] = ?,
            [26] = ?, [27] = ?, [28] = ?, [29] = ?, [30] = ?,
            updated_by = ?, update_timestamp = GETDATE()
        WHERE [Emp.Code] = ?;
    """

    # -------------------------
    #  Load Excel Workbook
    # -------------------------
    try:
        wb = WorkbookFactory.create(ByteArrayInputStream(fileData))
    except Exception as e:
        raise Exception("Cannot read Excel file: " + str(e))

    sheet = wb.getSheetAt(0)
    firstRow = sheet.getFirstRowNum()
    lastRow = sheet.getLastRowNum()

    errors = []
    s_no_counter = 1

    for r in range(firstRow + 1, lastRow + 1):
        row = sheet.getRow(r)
        if row is None:
            continue

        try:
            raw = []
            for col in range(EXPECTED_COLS):
                cell = row.getCell(col)
                if cell is None or cell.getCellType() == CellType.BLANK:
                    raw.append(None)
                else:
                    t = cell.getCellType()
                    if t == CellType.STRING:
                        raw.append(cell.getStringCellValue().strip())
                    elif t == CellType.NUMERIC:
                        num = cell.getNumericCellValue()
                        raw.append(str(int(num)) if num.is_integer() else str(num))
                    else:
                        raw.append(None)

            # ------------ Map Fields -------------
            EmpCode   = raw[3]
            EmpName   = raw[4]
            Grade     = raw[5]
            Resp      = raw[6]
            WeeklyOff = raw[7]
            Mobile    = raw[8]
            days      = raw[9:39]   # 1..30

            # Skip empty rows
            if (not EmpCode) and all((d is None or str(d).strip()=="" ) for d in days):
                continue

            # Validate required fields
            if not EmpCode:
                errors.append({"row": r+1, "error": "Missing Emp.Code"})
                continue

            if not EmpName:
                errors.append({"row": r+1, "error": "Missing Emp.Name"})
                continue

            SNo = s_no_counter
            s_no_counter += 1

            # -------------------------------
            #  FIXED: runPrepQuery instead of runScalarQuery
            # -------------------------------
            chk = system.db.runPrepQuery(
                "SELECT COUNT(1) AS cnt FROM CD_ShiftSchedule WHERE [Emp.Code] = ?",
                [EmpCode],
                DB
            )

            existing = chk[0]["cnt"] if chk else 0

            # -------------------------------
            # UPDATE Existing Employee
            # -------------------------------
            if existing > 0:
                params = []
                params.extend([SNo, EmpName, Grade, Resp, WeeklyOff, Mobile])
                params.extend(days)
                params.append(userName)
                params.append(EmpCode)

                system.db.runPrepUpdate(update_sql, params, DB)

            # -------------------------------
            # INSERT New Employee
            # -------------------------------
            else:
                params = []
                params.extend([SNo, EmpCode, EmpName, Grade, Resp, WeeklyOff, Mobile])
                params.extend(days)
                params.append(userName)

                system.db.runPrepUpdate(insert_sql, params, DB)

        except Exception as e:
            errMsg = "Row {} failed: {}".format(r+1, str(e))
            logger.error(errMsg)
            errors.append({"row": r + 1, "error": errMsg})

    return errors