logger = system.util.getLogger('FileUpload_Script')

#################################################################

from java.io import ByteArrayInputStream
from org.apache.poi.ss.usermodel import WorkbookFactory, CellType
import re

from java.io import FileInputStream
import system

ALLOWED_BASE_SHEETS = [
    "ABD",
    "MVRLA",
    "SBD",
    "TBD"
]

def normalizeSheetName(sheetName):
    return re.sub(r"\s*Parts.*$", "", sheetName).strip()

def getCellValue(cell):
    if cell is None:
        return None
    t = cell.getCellType()
    if t == CellType.STRING:
        return cell.getStringCellValue().strip()
    if t == CellType.NUMERIC:
        return cell.getNumericCellValue()
    if t == CellType.BOOLEAN:
        return cell.getBooleanCellValue()
    return None


def parseMoldMachineExcel(fileBytes, username, logger=None):
    
    results = []
    stream = ByteArrayInputStream(fileBytes)
    workbook = WorkbookFactory.create(stream)
    username = username

    for s in range(workbook.getNumberOfSheets()):
        sheet = workbook.getSheetAt(s)
        rawSheetName = sheet.getSheetName()
        subClass = normalizeSheetName(rawSheetName)

        if subClass not in ALLOWED_BASE_SHEETS:
            continue
        if logger:
            logger.info("Processing sheet: %s → %s" % (rawSheetName, subClass))

        for r in range(sheet.getFirstRowNum(), sheet.getLastRowNum() + 1):
            row = sheet.getRow(r)
            if not row:
                continue

            moldName = getCellValue(row.getCell(1))
            category = (getCellValue(row.getCell(2)) or "").upper()
            cavity   = getCellValue(row.getCell(3))

            # Header / junk protection
            if moldName in (None, "", "Name of the Mold"):
                continue
            if category == "Category" or cavity == "No. of Cavity":
                continue

            col = 4
            while col < row.getLastCellNum():
				machine = getCellValue(row.getCell(col))
				cycle   = getCellValue(row.getCell(col + 1))
				
				if not machine or str(machine).startswith("M/c"):
				    col += 2
				    continue
				    
				system.db.execUpdate("CD2/KPI/RecipeConfiguration/Insert_Recipe_MasterTable_Update",{ 
					 "machine":machine, 
					 "class": "IMM", 
					 "sub_class":subClass, 
					 "category":category, 
					 "cycletime": cycle, 
					 "cavity": cavity, 
					 "username":username, #Changed to username from createdBy (so it can used both in the case of new and revised record) #Akash
					 'plant_id':"2",
					 'MoldName':moldName}				 
					 )
				col += 2        	
        logger.info("Recipe Master Data inserted for sheet: %s → %s" % (rawSheetName, subClass))
    return 0

def cd2_upload_month_shedule(fileData, actionDate, userName):
    from java.io import ByteArrayInputStream
    from org.apache.poi.ss.usermodel import WorkbookFactory, DateUtil, CellType
    import system

    # Helper function to safely get cell value as string
    def getCellValueAsString(cell):
        if cell is None:
            return None
        cellType = cell.getCellType()
        if cellType == CellType.STRING:
            return cell.getStringCellValue()
        elif cellType == CellType.NUMERIC:
            if DateUtil.isCellDateFormatted(cell):
                return str(cell.getDateCellValue())
            else:
                numeric_value = cell.getNumericCellValue()
                return str(int(numeric_value)) if numeric_value.is_integer() else str(numeric_value)
        elif cellType == CellType.BOOLEAN:
            return str(cell.getBooleanCellValue())
        elif cellType == CellType.BLANK:
            return None
        else:
            return str(cell)

    # Load workbook and first sheet
    byteStream = ByteArrayInputStream(fileData)
    wb = WorkbookFactory.create(byteStream)
    sheet = wb.getSheetAt(0)  # first sheet

    firstRow = sheet.getFirstRowNum()
    lastRow = sheet.getLastRowNum()

    # SQL Insert query
    query = """
        INSERT INTO CD2_ShiftSchedule
        (
            [1],[2],[3],[4],[5],[6],[7],[8],[9],[10],
            [11],[12],[13],[14],[15],[16],[17],[18],[19],[20],
            [21],[22],[23],[24],[25],[26],[27],[28],[29],[30],
            created_by, [Emp.code], [Emp.Name], entry_timestamp, [Mobile No's], [Resp.], [Weekly Off Day]
        )
        VALUES (
            ?,?,?,?,?,?,?,?,?,?,       -- [1]–[10]
            ?,?,?,?,?,?,?,?,?,?,       -- [11]–[20]
            ?,?,?,?,?,?,?,?,?,?,       -- [21]–[30]
            ?, ?, ?, GETDATE(), ?, ?, ?  -- created_by, Emp.code, Emp.Name, entry_timestamp, Mobile No's, Resp., Weekly Off Day
        );
    """

    # Loop through rows
    for rowIndex in range(firstRow + 1, lastRow + 1):
        row = sheet.getRow(rowIndex)
        if row is None:
            continue

        # 1. Collect 30 shift values from Excel columns 5–34
        shift_values = []
        for colIndex in range(5, 35):
            cell = row.getCell(colIndex)
            shift_values.append(getCellValueAsString(cell))

        # Skip row if all shift values are None
        if all(v is None for v in shift_values):
            continue

        # 2. Map remaining columns to database order
        db_values = (
            shift_values +                                  # [1]–[30]
            [userName] +                                    # created_by
            [getCellValueAsString(row.getCell(0))] +       # Emp.code
            [getCellValueAsString(row.getCell(1))] +       # Emp.Name
            # entry_timestamp handled by GETDATE()
            [getCellValueAsString(row.getCell(4))] +       # Mobile No's
            [getCellValueAsString(row.getCell(2))] +       # Resp.
            [getCellValueAsString(row.getCell(3))]         # Weekly Off Day
        )

        # Debug print (optional, can remove in production)
        print(db_values)

        # Execute SQL insert
        system.db.runPrepUpdate(query, db_values, "localhost")
########################################################################################
# Author: mohan deepak
# Timestamp: 29/01/2026
# Modified By: 
# Description: CD2DailyRoasterUpload
########################################################################################
def cd2_upload_daily_roster_old(fileData, actionDate, userName):

    from java.io import ByteArrayInputStream
    from org.apache.poi.ss.usermodel import WorkbookFactory, DateUtil, CellType
    import system

    def getCellValueAsString(cell):
        if cell is None:
            return ""

        cellType = cell.getCellType()

        if cellType == CellType.STRING:
            return cell.getStringCellValue().strip()

        elif cellType == CellType.NUMERIC:
            if DateUtil.isCellDateFormatted(cell):
                return str(cell.getDateCellValue())
            else:
                numeric_value = cell.getNumericCellValue()
                if numeric_value.is_integer():
                    return str(int(numeric_value))
                return str(numeric_value)

        elif cellType == CellType.BOOLEAN:
            return str(cell.getBooleanCellValue())

        return ""

    byteStream = ByteArrayInputStream(fileData)
    wb = WorkbookFactory.create(byteStream)
    sheet = wb.getSheetAt(0)

    firstRow = sheet.getFirstRowNum()
    lastRow = sheet.getLastRowNum()

    formattedDate = actionDate

    # Disable previous records
    disable_query = """
        UPDATE [areml].[dbo].[CD2_DailyRoasterManagment]
        SET enable = 0,
            updatetimestamp = GETDATE()
        WHERE ActionDate = ?
    """

    system.db.runPrepUpdate(disable_query, [formattedDate], "localhost")

    insert_query = """
        INSERT INTO [areml].[dbo].[CD2_DailyRoasterManagment]
        (
            [Machine Number],
            [Old Machine No],
            [Line],
            [Shift],
            [Operator Code],
            [Operator Name],
            [Sup],
            [Shift Incharge],
            [Remarks],
            [entrytimestamp],
            [updatetimestamp],
            [enable],
            [ActionDate]
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, GETDATE(), GETDATE(), ?, ?)
    """

    rows_processed = 0

    for rowIndex in range(firstRow + 1, lastRow + 1):

        row = sheet.getRow(rowIndex)

        if row is None:
            continue

        opCode = getCellValueAsString(row.getCell(0))
        opName = getCellValueAsString(row.getCell(1))
        line = getCellValueAsString(row.getCell(2))
        machineNum = getCellValueAsString(row.getCell(3))
        sup = getCellValueAsString(row.getCell(4))
        incharge = getCellValueAsString(row.getCell(5))
        remarks = getCellValueAsString(row.getCell(6))
        shift = getCellValueAsString(row.getCell(7))

        OldMachineNo = ""

        if not machineNum and not opCode:
            continue

        db_values = [
            machineNum,
            OldMachineNo,
            line,
            shift,
            opCode,
            opName,
            sup,
            incharge,
            remarks,
            1,
            formattedDate
        ]

        system.db.runPrepUpdate(insert_query, db_values, "localhost")

        rows_processed += 1

    return rows_processed




def cd2_upload_daily_roster(fileData, actionDate, userName):

    from java.io import ByteArrayInputStream
    from org.apache.poi.ss.usermodel import WorkbookFactory, DateUtil, CellType
    import system

    def getCellValueAsString(cell):
        if cell is None:
            return ""

        cellType = cell.getCellType()

        if cellType == CellType.STRING:
            return cell.getStringCellValue().strip()

        elif cellType == CellType.NUMERIC:
            if DateUtil.isCellDateFormatted(cell):
                return str(cell.getDateCellValue())
            else:
                numeric_value = cell.getNumericCellValue()
                if numeric_value.is_integer():
                    return str(int(numeric_value))
                return str(numeric_value)

        elif cellType == CellType.BOOLEAN:
            return str(cell.getBooleanCellValue())

        return ""

    byteStream = ByteArrayInputStream(fileData)
    wb = WorkbookFactory.create(byteStream)
    sheet = wb.getSheetAt(0)

    firstRow = sheet.getFirstRowNum()
    lastRow = sheet.getLastRowNum()

    formattedDate = actionDate

    # Disable existing matching records
    disable_query = """
        UPDATE [areml].[dbo].[CD2_DailyRoasterManagment]
        SET
            enable = 0,
            updatetimestamp = GETDATE()
        WHERE
            ActionDate = ?
            AND [Shift] = ?
            AND [Machine Number] = ?
    """

    # Insert new record
    insert_query = """
        INSERT INTO [areml].[dbo].[CD2_DailyRoasterManagment]
        (
            [Machine Number],
            [Old Machine No],
            [Line],
            [Shift],
            [Operator Code],
            [Operator Name],
            [Sup],
            [Shift Incharge],
            [Remarks],
            [entrytimestamp],
            [updatetimestamp],
            [enable],
            [ActionDate]
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, GETDATE(), GETDATE(), ?, ?)
    """

    rows_processed = 0

    for rowIndex in range(firstRow + 1, lastRow + 1):

        row = sheet.getRow(rowIndex)

        if row is None:
            continue

        opCode = getCellValueAsString(row.getCell(0))
        opName = getCellValueAsString(row.getCell(1))
        line = getCellValueAsString(row.getCell(2))
        machineNum = getCellValueAsString(row.getCell(3))
        sup = getCellValueAsString(row.getCell(4))
        incharge = getCellValueAsString(row.getCell(5))
        remarks = getCellValueAsString(row.getCell(6))
        shift = getCellValueAsString(row.getCell(7))

        OldMachineNo = ""

        if not machineNum and not opCode:
            continue

        # Step 1: Disable existing record for same
        # ActionDate + Shift + Machine Number

        system.db.runPrepUpdate(
            disable_query,
            [formattedDate, shift, machineNum],
            "localhost"
        )

        # Step 2: Insert new record

        db_values = [
            machineNum,
            OldMachineNo,
            line,
            shift,
            opCode,
            opName,
            sup,
            incharge,
            remarks,
            1,
            formattedDate
        ]

        system.db.runPrepUpdate(
            insert_query,
            db_values,
            "localhost"
        )

        rows_processed += 1

    return rows_processed














########################################################################################
# Author: Avin kumar
# Timestamp: 14/01/2026
# Modified By: 
# Description: Planned downtime ( Extract file data from excel, Insert data into database)
########################################################################################
from java.io import ByteArrayInputStream
from org.apache.poi.ss.usermodel import WorkbookFactory, CellType
import system
import json

def get_cell_value(cell):
    if cell is None:
        return None
    cell_type = cell.getCellType()
    if cell_type == CellType.NUMERIC:
        return cell.getNumericCellValue() or 0
    elif cell_type == CellType.STRING:
        return cell.getStringCellValue()
    elif cell_type == CellType.BOOLEAN:
        return cell.getBooleanCellValue()
    elif cell_type == CellType.BLANK:
        return None
    else:
        # fallback to string
        return str(cell)

def processExcelAndCalculateTimes(fileData=None, actionDate=None, userName=None, sheetNum=0):
#	fileData = system.file.readFileAsBytes("C:\\Users\\kk16\\Downloads\\20260114_DowntimeScheduleTemplate.xlsx")
	byteStream = ByteArrayInputStream(fileData)
	wb = WorkbookFactory.create(byteStream)
	sheet = wb.getSheetAt(0)
	
	firstRow = sheet.getFirstRowNum()
	lastRow = sheet.getLastRowNum()
	headerRow = sheet.getRow(firstRow)
	firstCol = headerRow.getFirstCellNum()
	lastCol = headerRow.getLastCellNum()
	
	headers = []
	for c in range(firstCol, lastCol):
	    cell = headerRow.getCell(c)
	    headers.append(cell.toString().strip() if cell else "")
	
	print headers
	lines_dict = {}
	for i in range(firstRow + 1, lastRow + 1):
	    row = sheet.getRow(i)
	    if row is None:
	        continue
	    line_cell = row.getCell(0)
	    machinename_cell = row.getCell(1)
	    type_cell = row.getCell(2)
	    a_cell = row.getCell(3)
	    b_cell = row.getCell(4)
	    c_cell = row.getCell(5)
	
	    line = str(get_cell_value(line_cell)) if get_cell_value(line_cell) else None
	    machinename = get_cell_value(machinename_cell) if get_cell_value(machinename_cell) else None
	    dt_type = str(get_cell_value(type_cell)).strip().lower() if get_cell_value(type_cell) else ''
	    a = get_cell_value(a_cell) or 0
	    b = get_cell_value(b_cell) or 0
	    c = get_cell_value(c_cell) or 0
	    
	    if line is None or dt_type == '':
	        continue
	
	    if line not in lines_dict:
	        lines_dict[line] = []
	
	    lines_dict[line].append({
	    	'machinename' :machinename,
	        'type': dt_type,
	        'A': float(a),
	        'B': float(b),
	        'C': float(c)
	    })
	shifts = ['A', 'B', 'C']
	result = {}
	time_mismatch = []
	
	for line, entries in lines_dict.items():
	    machine_dict = {}
	    for entry in entries:
	        machine = entry.get("machinename") or "UNKNOWN"
	        machine_dict.setdefault(machine, [])
	        machine_dict[machine].append(entry)
	    result[line] = {}
	    for machineName, mEntries in machine_dict.items():
	        machine_result = {}
	        for shift in shifts:
	            shift_result = {'noplan': 0, 'pm': 0}
	            total_minutes = 0
	            for entry in mEntries:
	                type_item = entry['type']   # already lower
	                qty = float(entry.get(shift, 0) or 0)
	                if 'pm' in type_item:
	                    shift_result['pm'] += qty
	                elif 'noplan' in type_item:
	                    shift_result['noplan'] += qty
	            total_minutes = shift_result['pm'] + shift_result['noplan']
	            shift_result['total'] = total_minutes
	            machine_result[shift] = shift_result
	            if round(total_minutes) != 480:
	                time_mismatch.append([line, machineName, shift, total_minutes])
	        result[line][machineName] = machine_result
	print result
	return result, time_mismatch
	
def insert_planned_schedule(data, action_date, user_name):
    import sys
    try:
        if not data:
            return
        if isinstance(data, tuple) and len(data) >= 1:
            dictData = data[0]
        else:
            dictData = data
            
        masterTypes = set()
        dsTypes = system.db.execQuery("CD2/KPI/DowntimeSchedule/Get_PlannedScheduleType")
        for r in range(dsTypes.getRowCount()):
        	masterTypes.add(str(dsTypes.getValueAt(r, "Type")).strip().lower().replace(" ", "").replace("_", ""))
        inputTypes = set()
        for line in dictData:
        	for machine in dictData[line]:
        		for sh in ['A','B','C']:
        			for t in dictData[line][machine].get(sh, {}).keys():
        				if t != "total":
        					inputTypes.add(str(t).strip().lower().replace(" ", "").replace("_", ""))
        					
        missingTypes = sorted(list(inputTypes - masterTypes))

        if missingTypes:
        	logger.info("Missing Types: %s" % missingTypes)
        	raise Exception("Missing Planned Schedule Types in Master: %s" % (", ".join(missingTypes)))
        shifts = ['A', 'B', 'C']
        for line in dictData: 
            for machineName in dictData[line]:
                machineData = dictData[line][machineName]
                for t in masterTypes:
                    params = {
                        "line": line,
                        "machine": machineName,
                        "type": t,
                        "A": machineData.get('A', {}).get(t, 0),
                        "B": machineData.get('B', {}).get(t, 0),
                        "C": machineData.get('C', {}).get(t, 0),
                        "actionDate": action_date,
                        "userName": user_name
                    }
                    system.db.execUpdate(
                         "CD2/KPI/DowntimeSchedule/Insert_DowntimeSchedule",
                         parameters=params
                    )
    except:
        error_log = sys.exc_info()
        raise	
        
def insert_planned_schedule_old(data, action_date, user_name):
    try:
        if not data:
            return
        type_list = ['pm', 'noplan']
        shifts = ['A', 'B', 'C']
        for line in data: 
            for machineName in data[line]:
                for t in type_list:
                    params = {
                        "line": line,
                        "machine": machineName,
                        "type": t,
                        "A": data[line][machineName]['A'][t],
                        "B": data[line][machineName]['B'][t],
                        "C": data[line][machineName]['C'][t],
                        "actionDate": action_date,
                        "userName": user_name
                    }
                    system.db.execUpdate(
                        'CD2/KPI/DowntimeSchedule/Insert_DowntimeSchedule',parameters=params )
    except:
        error_log = sys.exc_info()
        logger.info(str(error_log))
        
        
        
        
        
        
        
        
##################################################################################################################################
# File Upload for RejectionDefectCode for CD2
# author: Nikhil Farande
# Date: 25/02/2026
#################################################################################################################################
def upload_RejectionDefectCode(fileData,userName):
    from java.io import ByteArrayInputStream
    from org.apache.poi.ss.usermodel import WorkbookFactory, CellType
    import system
    
    logger = system.util.getLogger("RejectionDefectUpload")

    try:
        byteStream = ByteArrayInputStream(fileData)
        wb = WorkbookFactory.create(byteStream)
        sheet = wb.getSheetAt(0)
        headerRowIndex = sheet.getFirstRowNum()
        headerRow = sheet.getRow(headerRowIndex)

        headers = []
        for c in range(headerRow.getFirstCellNum(), headerRow.getLastCellNum()):
            cell = headerRow.getCell(c)
            headers.append(cell.toString().strip() if cell else "")

        dataList = []
        for r in range(headerRowIndex + 1, sheet.getLastRowNum() + 1):
            row = sheet.getRow(r)
            if row is None:
                continue

            rowData = {}

            for c in range(len(headers)):
                cell = row.getCell(c)

                if cell is None:
                    value = None
                else:
                    cellType = cell.getCellType()

                    if cellType == CellType.STRING:
                        value = cell.getStringCellValue().strip()
                    elif cellType == CellType.NUMERIC:
                        value = cell.getNumericCellValue()
                    elif cellType == CellType.BOOLEAN:
                        value = cell.getBooleanCellValue()
                    else:
                        value = cell.toString()

                rowData[headers[c]] = value

            dataList.append(rowData)
        #Disabled the existing data    
        system.db.execUpdate("CD2/KPI/Rejection/Disable_RejectionDefectCodes")
       
       # section key and SubSectionKey harcoded here
        SectionKey = 2
        for row in dataList:
            try:
                if not row.get("DefectCode") or not row.get("RejectionType") :
                	logger.warn("Skipping empty/invalid row: %s" % row)
                	continue
                
                # Insert Rejection FaultCode data 
                params = {
                	"DefectCode":row.get("DefectCode"),
			        "Process": row.get("Process"),
			        "CreatedBy": row.get("CreatedBy"),
			        "RejectionType": row.get("RejectionType")
			    }

                system.db.execQuery(
                    "CD2/KPI/Rejection/Insert_RejectionDefectCodes",
                    params
                )
            except Exception as rowError:
                logger.error("Row insert failed: %s | Error: %s" % (row, rowError))
        logger.info("Rejection Defect Code upload completed successfully.")
        system.perspective.sendMessage(messageType='refresh', payload={})

    except Exception as e:
        logger.error("File processing failed: %s" % e)

    finally:
        try:
            wb.close()
        except:
            pass
            
            
            
            
##################################################################################################################################
# File Upload for adding data for changeover type steps
# author: Nikhil Farande
# Date: 01-07-2026
#################################################################################################################################
                
from java.io import ByteArrayInputStream
from org.apache.poi.ss.usermodel import WorkbookFactory
from collections import OrderedDict

logger = system.util.getLogger("ChangeoverUpload")

def uploadChangeoverMatrix(fileData,userName):

    stream = ByteArrayInputStream(fileData)
    workbook = WorkbookFactory.create(stream)
    sheet = workbook.getSheetAt(0)

    tx = system.db.beginTransaction("test")

    try:

        # Delete existing data
        system.db.execUpdate("CD2_SOP/DeleteMoldPhases")
        system.db.execUpdate("CD2_SOP/DisableMoldsteps")

        uniqueTypes = OrderedDict()
        stepRecords = []

        currentType = ""

        # Read Excel
        for rowIndex in range(1, sheet.getLastRowNum() + 1):

            row = sheet.getRow(rowIndex)

            if row is None:
                continue

            # Changeover Type
            cell = row.getCell(1)
            if cell and cell.toString().strip():
                currentType = cell.toString().strip()

                if currentType not in uniqueTypes:
                    uniqueTypes[currentType] = len(uniqueTypes) + 1

            # Phase (Column 2)
            phase = ""
            cell = row.getCell(2)
            if cell:
                phase = cell.toString().strip()

            # Step (Column 3)
            step = ""
            cell = row.getCell(2)
            if cell:
                step = cell.toString().strip()

            # Operator (Column 4)
            operator = ""
            cell = row.getCell(3)
            if cell:
                operator = cell.toString().strip()

            # Std Time (Column 5)
            stdTime = 0
            cell = row.getCell(4)
            if cell and cell.toString().strip():
                stdTime = float(cell.toString())

            if step:

                stepRecords.append({
                    "ChangeOver_Type": currentType,
                    "Step": step,
                    "Operator": operator,
                    "Standard_Time_Mins": stdTime
                })

        # Insert Changeover Types
        for changeType, order in uniqueTypes.iteritems():

            system.db.execUpdate(
                "CD2_SOP/InsertMoldPhase",
                {
                    "ChangeOver_Type": changeType,
                    "Standard_Time_Mins": 0,
                    "Std_Cycle_Per_Phase": 0,
                    "Step_Order": order
                }
            )

        # Insert Steps
        for record in stepRecords:

            system.db.execQuery(
                "CD2_SOP/InsertMoldMatrixSteps",
                record
            )

        system.db.commitTransaction(tx)

        return {
            "success": True,
            "message": "Upload Successful"
        }

    except Exception as e:

        system.db.rollbackTransaction(tx)
        raise

    finally:

        system.db.closeTransaction(tx)
        workbook.close()
        stream.close()
def moldConfiguration(fileBytes, userName):

	from java.io import ByteArrayInputStream
	from org.apache.poi.xssf.usermodel import XSSFWorkbook

	# Disable all existing records first
	system.db.runPrepUpdate("""
		UPDATE dbo.CD2_ItemCodeData
		SET Enabled = 0
	""")

	wb = XSSFWorkbook(ByteArrayInputStream(fileBytes))

	try:

		for s in range(wb.getNumberOfSheets()):

			sheet = wb.getSheetAt(s)

			# Sheet name = Subclass
			subclass = sheet.getSheetName()

			for r in range(1, sheet.getLastRowNum() + 1):

				row = sheet.getRow(r)

				if row is None:
					continue

				category = ""
				moldName = ""
				itemCode = ""
				description = ""

				if row.getCell(0):
					category = str(row.getCell(0)).strip()

				if row.getCell(1):
					moldName = str(row.getCell(1)).strip()

				if row.getCell(2):
					itemCode = str(row.getCell(2)).strip()

				if row.getCell(3):
					description = str(row.getCell(3)).strip()

				# Skip blank rows
				if not category and not moldName and not itemCode:
					continue

				system.db.execUpdate(
					"KPI/Configuraion/insert_item_code_config",
					{
						"Subclass": subclass,
						"Category": category,
						"MoldName": moldName,
						"item_code": itemCode,
						"description": description
					}
				)

	finally:
		wb.close()