logger = system.util.getLogger('FileUpload_Script')


#####################################################################################################################
# Author: S Anil Kumar
# Timestamp: 13/08/2025
# Modified By: 
# Description: Script that inserts the standard cycle time for the mold/ itemcode 
#####################################################################################################################

#		count = system.db.execQuery('KPI/Configuraion/Check_Mold_Duplicates',{'line_Id':line, 'plant_Id':1, 'item_code':item_code})
#		count = count.getRowCount()
#		if count>=0:
#			row_count+=1
#			pass 
#		else:

def moldConfiguration(filePath, username, delimiter=",", hasHeaders=True):
    # Read the entire file content as a string
#    fileContent = system.file.readFileAsString(filePath)
	
    fileContent = filePath
    logger = system.util.getLogger('Testing_file_mold')
    # Split content into lines
    lines = fileContent.splitlines()
    
    # If the file is empty, return an empty dataset
    if not lines:
        return system.dataset.toDataSet([], [])
    
    # Extract headers if present
    if hasHeaders:
        headers = lines[0].split(delimiter)
        dataLines = lines[1:]
    else:
        # Generate default column names like Col0, Col1, ...
        sampleColsCount = len(lines[0].split(delimiter))
        headers = ["Col" + str(i) for i in range(sampleColsCount)]
        dataLines = lines
    
    data = []
    system.db.execUpdate('KPI/Configuraion/Truncate_Mold_CycleTime')
    row_count = 0
    for line in dataLines:
        # Split each line by delimiter and append to data list
		logger.info("Raw line: %s" %line)
		row  = line.strip().split(delimiter)
		logger.info("Row data: %s" % str(row))
		item_code = row[1]
		description = row[2]
		lineNumber = row[3] 
		cycle_time = row[4]
		cos_cycle_time = row[5]
		bottle_neck = row[6] 
		mold_id = row[7]
		PositivePlate = row[9]
		positive_plate_per_battery = row[11]
		NegativePlate = row[8]
		negative_plate_per_battery = row[10]
		Sector = row [12]
		logger.info('passed')
		params = {
		'item_code':item_code, 
		'mold_id':mold_id,
		'cycle_time':cycle_time, 
		'Cos_CycleTime':cos_cycle_time,
		'plant_id':1, 
		'line_id':lineNumber, 
		'bottle_neck':bottle_neck,
		'description':description, 
		'userName':username,
		'PositivePlate':PositivePlate,
		'NegativePlate':NegativePlate,
		'Positive_plate_per_battery':positive_plate_per_battery,
		'Negative_plate_per_battery':negative_plate_per_battery,
		'Sector':Sector
		}
  
		system.db.execUpdate('KPI/Configuraion/insert_std_cycletime_data', parameters = params)
    return row_count
from java.io import FileInputStream, ByteArrayInputStream
from org.apache.poi.ss.usermodel import WorkbookFactory
import base64
import system

def datasetFromExcel(fileData, actionDate,userName, sheetNum=0):
#    fileStream = FileInputStream(filePath)
#	fileBytes = base64.b64decode(fileData)
	byteStream = ByteArrayInputStream(fileData)
	wb = WorkbookFactory.create(byteStream)
	sheet = wb.getSheetAt(sheetNum)

	from org.apache.poi.ss.usermodel import CellType
	
	def get_cell_value(cell):
	    if cell is None:
	        return None
	    cell_type = cell.getCellType()
	    if cell_type == CellType.NUMERIC:
	        return cell.getNumericCellValue() or 0
	    elif cell_type == CellType.STRING:
	        return cell.getStringCellValue() or 0
	    elif cell_type == CellType.BOOLEAN:
	        return cell.getBooleanCellValue() or 0 
	    elif cell_type == CellType.BLANK:
	        return None
	    else:
	        # fallback to string
	        return str(cell)
	        


	# Set your actual header names according to your SQL TVP definition
	data = []
	firstRow = sheet.getFirstRowNum()
	lastRow = sheet.getLastRowNum()
	headerRow = sheet.getRow(firstRow)
	firstCol = headerRow.getFirstCellNum()
	lastCol = headerRow.getLastCellNum()
	for i in range(firstRow+1, lastRow + 1):
	    row = sheet.getRow(i)
	    if row is None:
	    	continue
	    line = row.getCell(0)
	    system.perspective.print(line)
	    dt_type = row.getCell(1)
	    b = row.getCell(2)
	    c = row.getCell(3)
	    a = row.getCell(4)
    # Skip rows with all blank key cells (you can adjust conditions as needed)
	    if (not line or str(get_cell_value(line)).strip() == '') and \
	       (not dt_type or str(get_cell_value(dt_type)).strip() == '') and \
	       (not b or str(get_cell_value(b)).strip() == '') and \
	       (not c or str(get_cell_value(c)).strip() == '') and \
	       (not a or str(get_cell_value(a)).strip() == ''):
	        continue  # Skip this row entirely
	    params = {
	    	'line':int(get_cell_value(line)) if line else 0, 
	    	'type':str(get_cell_value(dt_type)) if dt_type else '', 
	    	'A':float(get_cell_value(a)) if a else 0.0,
	    	'B':float(get_cell_value(b)) if a else 0.0,
	    	'C':float(get_cell_value(c)) if a else 0.0,
	    	'actionDate':actionDate, 
	    	'userName':userName
	    	}
	    system.db.execUpdate('KPI/DowntimeSchedule/Insert_DowntimeSchedule',parameters = params)
	
	byteStream.close()
#    dataset = system.dataset.toDataSet(headers, data)
#    return dataset, filePath

##################################################################################################################################
# Planned downtime Script 
# author: S Anil  Kumar
# Date: 29/09/2025
#################################################################################################################################

from java.io import ByteArrayInputStream
from org.apache.poi.ss.usermodel import WorkbookFactory, CellType
import system
import json


def get_mold_and_cycletime(itemcode, line, sectionKey, subSectionKey):
	if sectionKey == 2:
		query = 'select mold_id, cycle_time from itemcodetoline where line_id =? and item_code =?'
		ds = system.db.runPrepQuery(query, [line, itemcode], 'localhost')
	else:
		params = {"partNo": itemcode, "line": line}
		ds = system.db.execQuery('PlatePrep/Configuration/PlateTypes/Get_PPM_PlateType_For_PartNo_and_Line', params)
	if ds:
	#        print itemcode, {'mold': ds.getValueAt(0, 0), 'cycletime': ds.getValueAt(0, 1)}
	    return {'mold': ds.getValueAt(0, 0), 'cycletime': ds.getValueAt(0, 1)}
	#    print itemcode, {'mold': 0, 'cycletime': 0}
	return {'mold': 0, 'cycletime': 0}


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


def get_master_schedule_min(type, line, shift):
    params = {
        'type': type,
        'line': line,
        'shift': shift
    }
    get_schedule = system.db.execScalar("KPI/DowntimeSchedule/Get_PlannedDowntime_Master", params)
    return get_schedule


def processExcelAndCalculateTimes_old(fileData=None, actionDate=None, userName=None, sheetNum=0):
#    fileData = system.file.readFileAsBytes("C:\\Users\\anl1\\Desktop\\Schedule_latest.xlsx")
    byteStream = ByteArrayInputStream(fileData)
    wb = WorkbookFactory.create(byteStream)
    sheet = wb.getSheetAt(sheetNum)

    firstRow = sheet.getFirstRowNum()
    lastRow = sheet.getLastRowNum()
    headerRow = sheet.getRow(firstRow)
    firstCol = headerRow.getFirstCellNum()
    lastCol = headerRow.getLastCellNum()

    # Prepare rows in dictionary grouped by Line
    lines_dict = {}
    for i in range(firstRow + 1, lastRow + 1):
        row = sheet.getRow(i)
        if row is None:
            continue
        line_cell = row.getCell(0)
        type_cell = row.getCell(1)
        system.perspective.print(str(type_cell))
        a_cell = row.getCell(4)
        b_cell = row.getCell(2)
        c_cell = row.getCell(3)

        line = int(get_cell_value(line_cell)) if get_cell_value(line_cell) else None
        dt_type = str(get_cell_value(type_cell)).strip().lower() if get_cell_value(type_cell) else ''
        a = get_cell_value(a_cell) or 0
        b = get_cell_value(b_cell) or 0
        c = get_cell_value(c_cell) or 0

        if line is None or dt_type == '':
            continue

        if line not in lines_dict:
            lines_dict[line] = []

        lines_dict[line].append({
            'type': dt_type,
            'A': float(a),
            'B': float(b),
            'C': float(c)
        })

    shifts = ['A', 'B', 'C']
    result = {}
    time_mismatch = []
    item_code_mismatch = []
    for line, entries in lines_dict.items():
        line_result = {}

        for shift in shifts:
            shift_result = {
                'jh': 0,
                'corking': 0,
                'handingover': 0,
                'pm': 0,
                'variantchange': 0,
                'typechange': 0, 
                'weeklymaintenance':0
            }
#            sum_mismatch = []
            total_minutes = 0
            prev_itemcode = None
            prev_mold = None

            for entry in entries:
                type_item = entry['type']
                col_val = entry[shift]
                qty = float(col_val or 0)

                if 'jh' in type_item:
                    shift_result['jh'] += qty
                elif 'cork' in type_item:
                    shift_result['corking'] += qty
                elif 'hand' in type_item:
                    shift_result['handingover'] += qty
                elif 'pm' in type_item:
                    shift_result['pm'] += qty #* (get_master_schedule_min('pm', line, shift) or 0)
                elif 'variantchange' in type_item: 
                    shift_result['variantchange'] += qty
                elif 'typechange' in type_item: 
                    shift_result['typechange'] +=qty
                elif 'weeklymaintenance' in type_item:
                    shift_result['weeklymaintenance'] += qty
#                elif type_item and (type_item[0].isdigit() or type_item.startswith('180')):
#                    itemcode = entry['type']
#                    mold_cyc = get_mold_and_cycletime(itemcode, line)
#                    mold = mold_cyc['mold']
#                    cycletime = mold_cyc['cycletime']
#                    if mold == 0 and cycletime == 0 :
#                    	if itemcode not in item_code_mismatch:
#                    		item_code_mismatch.append(itemcode)
#
#                    if qty > 0 and cycletime > 0:
#                        prod_minutes = (cycletime * qty) / 60.0
#                        total_minutes += prod_minutes
#
#                        if prev_itemcode:
#                            if itemcode != prev_itemcode:
#                                if mold == prev_mold:
#                                    vc_value = get_master_schedule_min('variantchange', line, shift)
#                                    shift_result['variantchange'] += vc_value
#                                    total_minutes += vc_value
#                                else:
#                                    tc_value = get_master_schedule_min('typechange', line, shift)
#                                    shift_result['typechange'] += tc_value
#                                    total_minutes += tc_value
#
#                        prev_itemcode = itemcode
#                        prev_mold = mold

            # Add fixed activities time
            total_minutes += shift_result['jh'] + shift_result['corking'] + shift_result['handingover'] + shift_result['pm']
            total_minutes += shift_result['variantchange'] + shift_result['typechange'] + shift_result['weeklymaintenance']
            line_result[shift] = shift_result
            # print total_minutes
            if round(total_minutes) != 480:
            	time_mismatch.append([line, shift, total_minutes])

        result[line] = line_result

    byteStream.close()
    return result, item_code_mismatch, time_mismatch
#####################################################################################################################################
##########################################################################################################################################
def processExcelAndCalculateTimes(fileData=None, sectionKey=None, subSectionKey=None, actionDate=None, userName=None, sheetNum=0):
    byteStream = ByteArrayInputStream(fileData)
    wb = WorkbookFactory.create(byteStream)
    sheet = wb.getSheetAt(sheetNum)

    firstRow = sheet.getFirstRowNum()
    lastRow = sheet.getLastRowNum()
    headerRow = sheet.getRow(firstRow)

    # =========================================================================
    # 1. GRID CASTING (SectionKey = 1 & SubSectionKey = 1)
    # =========================================================================
    if int(sectionKey) == 1 and subSectionKey is not None and int(subSectionKey) == 1:
        # Check 'Equipment' column exists in header
        eqColIdx = None
        if headerRow is not None:
            for c in range(0, headerRow.getLastCellNum()):
                hCell = headerRow.getCell(c)
                if hCell is not None and str(get_cell_value(hCell)).strip().lower() == "equipment":
                    eqColIdx = c
                    break

        if eqColIdx is None:
            byteStream.close()
            raise Exception("Equipment column is missing in Grid Casting Excel template!")

        params = {"section": sectionKey, "subSection": subSectionKey}
        data = system.db.execQuery('KPI/DowntimeSchedule/Get_PlannedScheduleType', params)
        typeList = data.getColumnAsList(0)

        # Group by (line, equipment, matched_type) so GC-01 applies ONLY to the row it is entered on
        rows_map = {}
        line_shift_totals = {}
        item_code_mismatch = []

        for i in range(firstRow + 1, lastRow + 1):
            row = sheet.getRow(i)
            if row is None:
                continue

            line_cell = row.getCell(0)
            type_cell = row.getCell(1)
            b_cell = row.getCell(2)
            c_cell = row.getCell(3)
            a_cell = row.getCell(4)
            eq_cell = row.getCell(eqColIdx)

            line_val = get_cell_value(line_cell)
            line = int(float(line_val)) if line_val not in (None, '') else None
            dt_type = str(get_cell_value(type_cell)).strip() if get_cell_value(type_cell) else ''
            a = float(get_cell_value(a_cell) or 0)
            b = float(get_cell_value(b_cell) or 0)
            c = float(get_cell_value(c_cell) or 0)

            eq_val = get_cell_value(eq_cell)
            equipment = str(eq_val).strip() if (eq_val is not None and str(eq_val).strip() != '') else None

            if line is None or dt_type == '':
                continue

            type_lower = dt_type.lower()
            if type_lower and type_lower[0].isdigit():
                mold_cyc = get_mold_and_cycletime(dt_type, line, sectionKey, subSectionKey)
                if mold_cyc['mold'] == 0 and mold_cyc['cycletime'] == 0:
                    if dt_type not in item_code_mismatch:
                        item_code_mismatch.append(dt_type)

            # Track shift totals per (line, equipment) for 480-min validation
            tot_key = (line, equipment)
            if tot_key not in line_shift_totals:
                line_shift_totals[tot_key] = {'A': 0.0, 'B': 0.0, 'C': 0.0}
            line_shift_totals[tot_key]['A'] += a
            line_shift_totals[tot_key]['B'] += b
            line_shift_totals[tot_key]['C'] += c

            # Match against typeList
            for types in typeList:
                if types.lower() in type_lower:
                    row_key = (line, equipment, types)
                    if row_key not in rows_map:
                        rows_map[row_key] = {'A': 0.0, 'B': 0.0, 'C': 0.0}
                    rows_map[row_key]['A'] += a
                    rows_map[row_key]['B'] += b
                    rows_map[row_key]['C'] += c

        time_mismatch = []
        for (line, equipment), totals in line_shift_totals.items():
            for shift in ['A', 'B', 'C']:
                if round(totals[shift]) != 480:
                    label = "Line %s (%s)" % (line, equipment) if equipment else line
                    time_mismatch.append([label, shift, totals[shift]])

        byteStream.close()
        return rows_map, item_code_mismatch, time_mismatch, typeList

    # =========================================================================
    # 2. EXISTED CODE (ALL OTHER SECTIONS - 100% UNTOUCHED)
    # =========================================================================
    else:
        lines_dict = {}
        for i in range(firstRow + 1, lastRow + 1):
            row = sheet.getRow(i)
            if row is None:
                continue
            line_cell = row.getCell(0)
            type_cell = row.getCell(1)
            a_cell = row.getCell(4)
            b_cell = row.getCell(2)
            c_cell = row.getCell(3)

            line = int(get_cell_value(line_cell)) if get_cell_value(line_cell) else None
            dt_type = str(get_cell_value(type_cell)).strip().lower() if get_cell_value(type_cell) else ''
            a = get_cell_value(a_cell) or 0
            b = get_cell_value(b_cell) or 0
            c = get_cell_value(c_cell) or 0

            if line is None or dt_type == '':
                continue

            if line not in lines_dict:
                lines_dict[line] = []

            lines_dict[line].append({
                'type': dt_type,
                'A': float(a),
                'B': float(b),
                'C': float(c)
            })

        shifts = ['A', 'B', 'C']
        result = {}
        time_mismatch = []
        item_code_mismatch = []
        params = {"section": sectionKey, "subSection": subSectionKey}
        data = system.db.execQuery('KPI/DowntimeSchedule/Get_PlannedScheduleType', params)
        typeList = data.getColumnAsList(0)
        for line, entries in lines_dict.items():
            line_result = {}
            for shift in shifts:
                shift_result = dict.fromkeys(typeList, 0)
                total_minutes = 0
                for entry in entries:
                    type_item = entry['type'].lower()
                    col_val = entry[shift]
                    qty = float(col_val or 0)
                    for types in typeList:
                        if types.lower() in type_item:
                            shift_result[types] += qty
                    if type_item and type_item[0].isdigit():
                        itemcode = entry['type']
                        mold_cyc = get_mold_and_cycletime(itemcode, line, sectionKey, subSectionKey)
                        mold = mold_cyc['mold']
                        cycletime = mold_cyc['cycletime']
                        if mold == 0 and cycletime == 0:
                            if itemcode not in item_code_mismatch:
                                item_code_mismatch.append(itemcode)
                total_minutes += sum(shift_result.values())
                line_result[shift] = shift_result
                if round(total_minutes) != 480:
                    time_mismatch.append([line, shift, total_minutes])
            result[line] = line_result

        byteStream.close()
        return result, item_code_mismatch, time_mismatch, typeList


def insert_planned_schedule(data, type_list, action_date, user_name, sectionKey, subSectionKey):
    import sys
    logger = system.util.getLogger("DowntimeSchedule")
    try:
        if data:
            # =================================================================
            # 1. GRID CASTING (SectionKey = 1 & SubSectionKey = 1)
            # =================================================================
            if int(sectionKey) == 1 and subSectionKey is not None and int(subSectionKey) == 1:
                eq_cache = {}
                for (line, equipment_name, types), vals in data.items():
                    equipment_key = None
                    if equipment_name:
                        eq_upper = equipment_name.upper().strip()
                        if eq_upper not in eq_cache:
                            eq_ds = system.db.runPrepQuery(
                                "SELECT TOP 1 EquipmentKey FROM equipments WHERE UPPER(LTRIM(RTRIM(Equipment))) = ? AND SectionKey = ? AND SubSectionKey = ?",
                                [eq_upper, sectionKey, subSectionKey],
                                "localhost"
                            )
                            if eq_ds and len(eq_ds) > 0:
                                eq_cache[eq_upper] = int(eq_ds[0][0])
                            else:
                                raise Exception("Equipment '{}' not found in equipments table".format(equipment_name))
                        equipment_key = eq_cache[eq_upper]

                    params = {
                        "line": line,
                        "equipmentKey": equipment_key,
                        "type": types,
                        "A": vals['A'],
                        "B": vals['B'],
                        "C": vals['C'],
                        "actionDate": action_date,
                        "userName": user_name,
                        "sectionKey": sectionKey,
                        "subSectionKey": subSectionKey
                    }
                    logger.info("Insert parameters: {}".format(params))
                    system.db.execUpdate('KPI/DowntimeSchedule/Insert_DowntimeSchedule', params)

            # =================================================================
            # 2. EXISTED CODE (ALL OTHER SECTIONS - 100% UNTOUCHED)
            # =================================================================
            else:
                for line in data:
                    for types in type_list:
                        params = {
                            "line": line,
                            "equipmentKey": None,
                            "type": types,
                            "A": data[line]['A'][types],
                            "B": data[line]['B'][types],
                            "C": data[line]['C'][types],
                            "actionDate": action_date,
                            "userName": user_name,
                            "sectionKey": sectionKey,
                            "subSectionKey": subSectionKey
                        }
                        logger.info("Insert parameters: {}".format(params))
                        system.db.execUpdate('KPI/DowntimeSchedule/Insert_DowntimeSchedule', params)
    except Exception as e:
        error_log = sys.exc_info()
        logger.error("Insert failed: {}".format(error_log))
        system.perspective.openPopup(
            'upload_error',
            'Popup/Error_Popup',
            params={'Message': '<strong>Upload Error:</strong> ' + str(error_log[1])}
        )


#def processExcelAndCalculateTimes(fileData=None, sectionKey=None, subSectionKey=None, actionDate=None, userName=None, sheetNum=0):
##    fileData = system.file.readFileAsBytes("C:\\Users\\anl1\\Desktop\\20260108_DowntimeScheduleTemplate.xlsx")
#    byteStream = ByteArrayInputStream(fileData)
#    wb = WorkbookFactory.create(byteStream)
#    
#    #Added to exclude hided sheets in excel file - Nikhil
#    sheet = None
#    for i in range(wb.getNumberOfSheets()):
#    	if not wb.isSheetHidden(i) and not wb.isSheetVeryHidden(i):
#    		sheet = wb.getSheetAt(i)
#    		break
#    
#    
#    
#    #sheet = wb.getSheetAt(sheetNum)
# 
#    firstRow = sheet.getFirstRowNum()
#    lastRow = sheet.getLastRowNum()
#    headerRow = sheet.getRow(firstRow)
#    firstCol = headerRow.getFirstCellNum()
#    lastCol = headerRow.getLastCellNum()
# 
#    # Prepare rows in dictionary grouped by Line
#    lines_dict = {}
#    for i in range(firstRow + 1, lastRow + 1):
#        row = sheet.getRow(i)
#        if row is None:
#            continue
#        line_cell = row.getCell(0)
#        type_cell = row.getCell(1)
##        system.perspective.print(str(type_cell))
#        a_cell = row.getCell(4)
#        b_cell = row.getCell(2)
#        c_cell = row.getCell(3)
# 
#        line = int(get_cell_value(line_cell)) if get_cell_value(line_cell) else None
#        dt_type = str(get_cell_value(type_cell)).strip().lower() if get_cell_value(type_cell) else ''
#        a = get_cell_value(a_cell) or 0
#        b = get_cell_value(b_cell) or 0
#        c = get_cell_value(c_cell) or 0
# 
#        if line is None or dt_type == '':
#            continue
# 
#        if line not in lines_dict:
#            lines_dict[line] = []
# 
#        lines_dict[line].append({
#            'type': dt_type,
#            'A': float(a),
#            'B': float(b),
#            'C': float(c)
#        })
# 
#    shifts = ['A', 'B', 'C']
#    result = {}
#    time_mismatch = []
#    item_code_mismatch = []
#    params = {"section": sectionKey, "subSection": subSectionKey}
#    data = system.db.execQuery('KPI/DowntimeSchedule/Get_PlannedScheduleType', params)
#    typeList = data.getColumnAsList(0)
#    for line, entries in lines_dict.items():
#        line_result = {}
# 
#        for shift in shifts:
#			shift_result =dict.fromkeys(typeList,0)
#			total_minutes = 0
#			prev_itemcode = None
#			prev_mold = None
#			for entry in entries:
#			    type_item = entry['type'].lower()
#			    col_val = entry[shift]
#			    qty = float(col_val or 0)
#			    for types in typeList: 
#			    	print 'k',types,type_item
#			    	if types.lower() in type_item: 
#			    		print types
#			    		shift_result[types]+=qty
#			    if type_item and type_item[0].isdigit(): # or type_item.startswith('180'))
#			    	itemcode = entry['type']
#			    	mold_cyc = get_mold_and_cycletime(itemcode, line, sectionKey, subSectionKey)
#			    	mold = mold_cyc['mold']
#			    	cycletime = mold_cyc['cycletime']
#			    	if mold == 0 and cycletime == 0 :
#			    		if itemcode not in item_code_mismatch:
#			    			item_code_mismatch.append(itemcode)		
##			print shift_result
#			total_minutes+=sum(shift_result.values())
#			line_result[shift] = shift_result
#			# print total_minutes
#			if round(total_minutes) != 480:
#				time_mismatch.append([line, shift, total_minutes])
# 
#        result[line] = line_result
# 
#    byteStream.close()
#    return result,item_code_mismatch, time_mismatch,typeList # item_code_mismatch, time_mismatch
#
#    
#def insert_planned_schedule(data,type_list, action_date , user_name, sectionKey, subSectionKey):
#	try:
#	    logger.error("above data {}".format(data))
#	    if data:
##			type_list = ['typechange', 'variantchange', 'corking', 'handingover', 'pm', 'jh', 'weeklymaintenance']
#			for line in data:
#					for types in type_list:
#						params = {
#						 "line": line,
#						 "type":types,
#						 "A": data[line]['A'][types], 
#						 "B": data[line]['B'][types], 
#						 "C": data[line]['C'][types], 
#						 "actionDate": action_date, 
#						 "userName":user_name,
#						 "sectionKey":sectionKey,
#						 "subSectionKey":subSectionKey
#						}
#						print params
#						system.db.execUpdate('KPI/DowntimeSchedule/Insert_DowntimeSchedule',parameters = params)
#	except Exception as e:
#		logger.error(str(error_log))
#		error_log = sys.exc_info()
#######################################################################################################################################
##########################################################################################################################################
def insert_planned_schedule_old(data, action_date, user_name):
	try:
	    if data:
			type_list = ['typechange', 'variantchange', 'corking', 'handingover', 'pm', 'jh', 'weeklymaintenance']
			for line in data:
					for types in type_list:
						params = {
						 "line": line,
						 "type":types,
						 "A": data[line]['A'][types], 
						 "B": data[line]['B'][types], 
						 "C": data[line]['C'][types], 
						 "actionDate": action_date, 
						 "userName":user_name
						}
						system.db.execUpdate('KPI/DowntimeSchedule/Insert_DowntimeSchedule',parameters = params)
	except:
		error_log = sys.exc_info()
		logger.info(str(error_log))
		





def processExcelForRoasterPlan(fileData=None, actionDate=None, userName=None, sheetNum=0):
#	fileData = system.file.readFileAsBytes("C:\\Users\\anl1\\Desktop\\20251010_RoasterTemplate.xlsx")
	byteStream = ByteArrayInputStream(fileData)
	wb = WorkbookFactory.create(byteStream)
	sheet = wb.getSheetAt(sheetNum)
	
	firstRow = sheet.getFirstRowNum()
	lastRow = sheet.getLastRowNum()
	headerRow = sheet.getRow(firstRow)
	firstCol = headerRow.getFirstCellNum()
	lastCol = headerRow.getLastCellNum()
	
	# Prepare rows in dictionary grouped by Line
	emp_table = []
	for i in range(firstRow + 1, lastRow + 1):
		row = sheet.getRow(i)
		if row is None:
		    continue
		date_cell = row.getCell(0)
		shift_cell = row.getCell(1)
		line_cell = row.getCell(2)
		empNo_cell = row.getCell(3)
		empName_cell = row.getCell(4)
		empRole_cell = row.getCell(5)
		
		line = int(get_cell_value(line_cell)) if get_cell_value(line_cell) else None
		date = get_cell_value(date_cell) or 0 
		shift = get_cell_value(shift_cell) or 0 		
		empNo = get_cell_value(empNo_cell) or 0
		empName = get_cell_value(empName_cell) or 0
		empRole = get_cell_value(empRole_cell) or 0
		
		# check if the emp detail present in the master Details
		query_path = 'UserManagement/RoasterPlan/EmpDetailCheck'#'select * from empmaster_abd2 where empname = ? and empNO = ? ' 
		data_check = system.db.execQuery(query_path,{'empNo':empNo, 'empName':empName})
		if data_check:
			continue
		else:
			emp_table.append([empNo, empName])
		search = '%' + str(line) + '%'
		lineKey = system.db.runPrepQuery('select linekey from line where lineName like ? and sectionKey = 2', [search])
		params = {
			'shift':shift, 
			'lineKey':lineKey, 
			'empNo':empNo, 
			'empName':empName, 
			'empRole':empRole,
			'userName':userName,
			'effectiveFrom':actionDate}
		insert_query  = 'UserManagement/RoasterPlan/InsertRoasterPlan' #'insert into roasterplan (shift, linekey, empNo, empName, empRole,userName)values(:shift, :lineKey, :empNo, :empName, :empRole, :userName)'
		system.db.execUpdate(insert_query,params)
	return emp_table
		
##################################################################################################################################
# File Upload for Roaster for assembly only 
# author: Mohan deepak
# Date: 05/05/2026
#################################################################################################################################		
		
		
def upload_month_shedule(fileData, actionDate, userName):
	from java.io import ByteArrayInputStream
	from org.apache.poi.ss.usermodel import WorkbookFactory, DateUtil, CellType
	import system
	
	sheetNum = 0
	byteStream = ByteArrayInputStream(fileData)
	wb = WorkbookFactory.create(byteStream)
	sheet = wb.getSheetAt(sheetNum)
	
	firstRow = sheet.getFirstRowNum()
	lastRow = sheet.getLastRowNum()
	headerRow = sheet.getRow(firstRow)
	firstCol = headerRow.getFirstCellNum()
	lastCol = headerRow.getLastCellNum()
	
	# ✅ Step 1: Disable all rows ONCE
	system.db.runPrepUpdate(
	    "UPDATE shiftMonthSchedule SET enabled = 0",
	    [],
	    "localhost"
	)
	
	# ✅ Step 2: Only INSERT inside loop
	insert_query = '''
	INSERT INTO shiftMonthSchedule (
	    emp_code, emp_name, grade, line, weekOff, phoneNumber, month,
	    [1], [2], [3], [4], [5], [6], [7], [8], [9], [10],
	    [11], [12], [13], [14], [15], [16], [17], [18], [19], [20],
	    [21], [22], [23], [24], [25], [26], [27], [28], [29], [30], [31],
	    created_by, enabled
	) VALUES (
	    ?, ?, ?, ?, ?, ?, ?,
	    ?, ?, ?, ?, ?, ?, ?, ?, ?, ?,
	    ?, ?, ?, ?, ?, ?, ?, ?, ?, ?,
	    ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?,
	    ?, 1
	)
	'''
	
	month = system.date.getMonth(system.date.now())
	
	for rowIndex in range(firstRow + 1, lastRow + 1):
	    row = sheet.getRow(rowIndex)
	    if row is None:
	        continue
	    
	    value = []
	    
	    for colIndex in range(firstCol, lastCol):
	        cell = row.getCell(colIndex)
	        
	        if cell is None:
	            value.append(None)
	        else:
	            cellType = cell.getCellType()
	            
	            if cellType == CellType.STRING:
	                value.append(cell.getStringCellValue())
	            
	            elif cellType == CellType.NUMERIC:
	                if DateUtil.isCellDateFormatted(cell):
	                    value.append(str(cell.getDateCellValue()))
	                else:
	                    numeric_value = cell.getNumericCellValue()
	                    value.append(str(int(numeric_value)) if numeric_value.is_integer() else str(numeric_value))
	            
	            elif cellType == CellType.BOOLEAN:
	                value.append(str(cell.getBooleanCellValue()))
	            
	            elif cellType == CellType.BLANK:
	                value.append(None)
	            
	            else:
	                value.append(str(cell))
	    
	    # Ensure 38 params before created_by
	    if len(value) <= 38:
	        value.extend([''] * (38 - len(value)))
	    
	    value.append(userName)
	    
	    system.db.runPrepUpdate(insert_query, value, "localhost")
##################################################################################################################################
# File Upload for RejectionFaultCode for assembly only (section harcoded)
# author: Avin  Kumar
# Date: 04/01/2025
#################################################################################################################################

def upload_RejectionFaultCode(fileData,userName,section,subsection):
    from java.io import ByteArrayInputStream
    from org.apache.poi.ss.usermodel import WorkbookFactory, CellType
    import system
    
    
    logger = system.util.getLogger("RejectionFaultUpload")
    subsection = subsection if str(section) == str(1) else None
    logger.info("Subsection is {} when section is {} and subsection {}".format(subsection,section,subsection))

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
        system.db.execUpdate("KPI/Rejection/Disable_RejectionFaultCodes",{'section':section,'subsection':subsection})
        
       
       # section key and SubSectionKey harcoded here
        #SectionKey = 2
        for row in dataList:
            try:
                if not row.get("FaultCode") or not row.get("RejectionType") :
                	logger.warn("Skipping empty/invalid row: %s" % row)
                	continue
                
                # Insert Rejection FaultCode data 
                params = {
                	"SectionKey":section,
			        "FaultCode": row.get("FaultCode"),
			        "RejectionType": row.get("RejectionType"),
			        "Description": row.get("Description"),
			        "Station": row.get("Station"),
			        "SubSectionKey": subsection ,
			        "pos_neg":row.get("Pos_Neg",None),
			        "UserName": userName
			    }

                system.db.execUpdate(
                    "KPI/Rejection/Insert_RejectionFaultCodes",
                    params
                )
            except Exception as rowError:
                logger.error("Row insert failed: %s | Error: %s" % (row, rowError))
        logger.info("Rejection Fault Code upload completed successfully.")

    except Exception as e:
        logger.error("File processing failed: %s" % e)

    finally:
        try:
            wb.close()
        except:
            pass
            

##################################################################################################################################
# File Upload for Downtime FaultCode for assembly and Pasting only
# author: Avin  Kumar
# Date: 04/02/2025
# Modified: Akash
# Modified on: 11/09/2026
#################################################################################################################################


def upload_DowntimeFaultCode(fileData, userName, sectionKey, subSectionKey):
    from java.io import ByteArrayInputStream
    from org.apache.poi.ss.usermodel import WorkbookFactory, CellType
    import system

    logger = system.util.getLogger("DowntimeFaultUpload")

    try:
        wb = WorkbookFactory.create(ByteArrayInputStream(fileData))
        sheet = wb.getSheetAt(0)

        headerRow = sheet.getRow(sheet.getFirstRowNum())
        headers = [headerRow.getCell(c).toString().strip()
                   for c in range(headerRow.getFirstCellNum(), headerRow.getLastCellNum())]

        #Disabled the existing data
        params = {"SectionKey": sectionKey, "SubSectionKey": subSectionKey}
        system.db.execUpdate("KPI/FaultCodeConfiguration/Disable_FaultCodes", params)
        
        for r in range(1, sheet.getLastRowNum() + 1):
            row = sheet.getRow(r)
            if not row:
                continue

            rowData = {}
            for c in range(len(headers)):
                cell = row.getCell(c)
                if not cell:
                    value = None
                elif cell.getCellType() == CellType.STRING:
                    value = cell.getStringCellValue().strip()
                    if value == "":
                    	value = None
                elif cell.getCellType() == CellType.NUMERIC:
                    value = cell.getNumericCellValue()
                else:
                    value = cell.toString()

                rowData[headers[c]] = value
            
            #Getting lineName from the excel.
            LineName = rowData.get("Line Number")
            #Getting LineKey from Master.
            params = {"LineName": LineName, "SectionKey": sectionKey, "SubSectionKey": subSectionKey}
            #Passing LineKey = None for Section 2 (Because Faultcode are not specific to any particular line in Assembly)
            LineKey = system.db.execScalar("KPI/Get/Get_LineKey_Using_LineName_Sec_SubSec", params) if sectionKey != 2 else None
            
            if not rowData.get("FaultCode") or not rowData.get("DowntimeType") or not rowData.get("LossType"):
            	logger.warn("Skipping empty/invalid row: %s" % rowData)
            	continue
            	
            # Currenly Validity of Line only checking for pasting.
            elif (not rowData.get("Line Number") or not LineKey) and sectionKey == 1 and subSectionKey == 2:
            	logger.warn("Skipping empty/invalid row: %s" % rowData)
            	continue
            try:
                Equipment = rowData.get("Equipment")
                params = {"Equipment": Equipment}
                eq = system.db.execQuery("KPI/FaultCodeConfiguration/Get_EquipmentKey", params)

                if eq and len(eq) > 0:
                    equipmentKey = eq[0]["EquipmentKey"]
                else:
                	logger.warn("Equipment Key not found: %s" % rowData.get("Equipment"))
                	equipmentKey = None
                              
                system.db.execUpdate(
                    "KPI/FaultCodeConfiguration/Insert_FaultCode",
                    {
                        "Section": sectionKey,
                        "SubSection": subSectionKey,
                        "Equipment": equipmentKey,
                        "LineKey": LineKey,
                        "FaultCode": rowData.get("FaultCode"),
                        "DowntimeType": rowData.get("DowntimeType"),
                        "Description": rowData.get("Description"),
                        "SubStation": None,
                        "LossType": rowData.get("LossType"),
                        "UserName": userName
                    }
                )

            except Exception as rowErr:
                logger.error("Row failed: %s | %s" % (rowData, rowErr))

        logger.info("Downtime Fault upload completed")

    except Exception as e:
        logger.error("File processing error: %s" % e)
        
    finally:
        try:
            wb.close()
        except:
            pass
            
##################################################################################################################################
# File Upload for adding data for mold matrix 
# author: Nikhil Farande
# Date: 12-06-2026
#################################################################################################################################          
            
def upload_MoldMatrix(fileData, userName):
    from java.io import ByteArrayInputStream
    from org.apache.poi.ss.usermodel import WorkbookFactory
    import system

    logger = system.util.getLogger("MoldMatrixUpload")
    wb = None

    try:
        # Read uploaded file
        byteStream = ByteArrayInputStream(fileData)
        wb = WorkbookFactory.create(byteStream)

        # Updated sheet
        sheet = wb.getSheet("R.1 10.02.26")

        if sheet is None:
            raise Exception("Sheet 'R.1 10.02.26' not found.")

        # Disable existing records
        system.db.execUpdate("SOP_AK/DisableMoldMatrix")

        # =====================================
        # Read Mold_To headers from Row 1
        # =====================================
        headerRow = sheet.getRow(0)

        moldToList = []

        # Skip first column ("Model")
        for col in range(1, headerRow.getLastCellNum()):
            cell = headerRow.getCell(col)

            if cell is None:
                moldToList.append(None)
            else:
                moldToList.append(cell.toString().strip())

        insertedCount = 0

        # =====================================
        # Process data rows
        # =====================================
        for rowNum in range(1, sheet.getLastRowNum() + 1):

            row = sheet.getRow(rowNum)

            if row is None:
                continue

            # First column contains Mold_From
            moldFromCell = row.getCell(0)

            if moldFromCell is None:
                continue

            moldFrom = moldFromCell.toString().strip()

            if not moldFrom:
                continue

            # Process matrix values
            for colIndex, moldTo in enumerate(moldToList):

                if not moldTo:
                    continue

                matrixCell = row.getCell(colIndex + 1)

                if matrixCell is None:
                    continue

                changeOverType = matrixCell.toString().strip()

                # Skip blanks and NA
                if not changeOverType:
                    continue

                if changeOverType.upper() == "NA":
                    continue

                # Allow only Low and High
                if changeOverType not in ("Low", "High"):
                    continue

                try:
                    params = {
                        "ChangeOver_Type": changeOverType,
                        "Mold_From": moldFrom,
                        "Mold_To": moldTo
                    }

                    system.db.execQuery(
                        "SOP_AK/InsertMoldMatrix",
                        params
                    )

                    insertedCount += 1

                except Exception as rowError:
                    logger.error(
                        "Insert failed. Mold_From=%s, Mold_To=%s, ChangeOver_Type=%s, Error=%s"
                        % (
                            moldFrom,
                            moldTo,
                            changeOverType,
                            str(rowError)
                        )
                    )

        logger.info(
            "Mold Matrix Upload completed successfully. Total records inserted: %s"
            % insertedCount
        )

        return {
            "success": True,
            "rowsInserted": insertedCount
        }

    except Exception as e:
        logger.error("File processing failed: %s" % str(e))

        return {
            "success": False,
            "message": str(e)
        }

    finally:
        if wb:
            try:
                wb.close()
            except:
                pass
 
 
 
 
 
##################################################################################################################################
# File Upload for adding data for mold steps
# author: Nikhil Farande
# Date: 12-06-2026
################################################################################################################################# 
def upload_MoldSteps(fileData, userName):

    from java.io import ByteArrayInputStream
    from org.apache.poi.ss.usermodel import WorkbookFactory
    import system

    logger = system.util.getLogger("MoldStepsUpload")
    wb = None

    try:

        byteStream = ByteArrayInputStream(fileData)
        wb = WorkbookFactory.create(byteStream)

        # Disable existing steps
        system.db.execUpdate("SOP_AK/DisableMoldsteps")

        # Delete existing phases
        system.db.execUpdate("SOP_AK/DeleteMoldPhases")

        insertedCount = 0

        phaseSummary = {
            "Low": {},
            "High": {}
        }

        phaseOrderMap = {
            "Low": [],
            "High": []
        }

        sheetTypeMap = {
            "A_Low Complexity": "Low",
            "B_High Complexity": "High"
        }

        for sheetName, changeOverType in sheetTypeMap.items():

            sheet = wb.getSheet(sheetName)

            if sheet is None:
                logger.warn("Sheet not found: %s" % sheetName)
                continue

            logger.info("Processing Sheet: %s" % sheetName)

            currentPhase = ""
            currentOperator = ""
            currentTimeMins = 0

            groupSubSNo = None
            groupPhase = ""
            groupOperator = ""
            groupTimeMins = 0
            stepList = []

            def insertGroup():

                if not groupSubSNo or len(stepList) == 0:
                    return False

                mergedStep = ", ".join(stepList)

                params = {
                    "ChangeOver_Type": changeOverType,
                    "Operator": groupOperator,
                    "Phase": groupPhase,
                    "Standard_Time_Mins": groupTimeMins,
                    "Step": mergedStep
                }

                logger.info(
                    "INSERT STEP -> Type=%s | Phase=%s | SubSNo=%s | Time=%s"
                    % (
                        changeOverType,
                        groupPhase,
                        groupSubSNo,
                        groupTimeMins
                    )
                )

                system.db.execQuery(
                    "SOP_AK/InsertMoldMatrixSteps",
                    params
                )

                # Update phase total
                if groupPhase:

                    if groupPhase not in phaseSummary[changeOverType]:
                        phaseSummary[changeOverType][groupPhase] = 0

                    if groupOperator.strip().lower() != "unloading operator":
                    	phaseSummary[changeOverType][groupPhase] += groupTimeMins

                return True

            for rowNum in range(2, sheet.getLastRowNum() + 1):

                row = sheet.getRow(rowNum)

                if row is None:
                    continue

                try:

                    # Phase (Activity)
                    phaseCell = row.getCell(1)

                    if phaseCell:
                        phaseValue = phaseCell.toString().strip()

                        if phaseValue:
                            currentPhase = phaseValue

                            if currentPhase not in phaseOrderMap[changeOverType]:
                                phaseOrderMap[changeOverType].append(currentPhase)

                    # Operator
                    operatorCell = row.getCell(4)

                    if operatorCell:
                        operatorValue = operatorCell.toString().strip()

                        if operatorValue:
                            currentOperator = operatorValue

                    # Time
                    timeCell = row.getCell(5)

                    if timeCell:
                        try:

                            value = timeCell.toString().strip()

                            if value:
                                seconds = float(value)
                                currentTimeMins = round(seconds / 60.0, 2)

                        except:
                            pass

                    # Sub S. No.
                    subSNo = None

                    subCell = row.getCell(2)

                    if subCell:
                        subValue = subCell.toString().strip()

                        if subValue:
                            subSNo = subValue

                    # New Group
                    if subSNo:

                        if groupSubSNo is not None and subSNo != groupSubSNo:

                            if insertGroup():
                                insertedCount += 1

                            stepList = []

                        if groupSubSNo is None or subSNo != groupSubSNo:

                            groupSubSNo = subSNo
                            groupPhase = currentPhase
                            groupOperator = currentOperator
                            groupTimeMins = currentTimeMins

                    # Step
                    stepCell = row.getCell(3)

                    if stepCell:

                        step = stepCell.toString().strip()

                        if step:
                            stepList.append(step)

                except Exception as rowError:

                    logger.error(
                        "Row Failed | Sheet=%s | Row=%s | Error=%s"
                        % (
                            sheetName,
                            rowNum + 1,
                            str(rowError)
                        )
                    )

            # Insert last group
            if insertGroup():
                insertedCount += 1

        # =====================================
        # Insert Phase Summary Records
        # =====================================

        logger.info("Starting Phase Summary Insert")

        for changeOverType in ["Low", "High"]:

            stepOrder = 1

            for phaseName in phaseOrderMap[changeOverType]:

                totalTime = round(
                    phaseSummary[changeOverType].get(
                        phaseName,
                        0
                    ),
                    2
                )

                logger.info(
                    "INSERT PHASE -> Type=%s | Order=%s | Phase=%s | Time=%s"
                    % (
                        changeOverType,
                        stepOrder,
                        phaseName,
                        totalTime
                    )
                )

                phaseParams = {
                    "ChangeOver_Type": changeOverType,
                    "Phase": phaseName,
                    "Standard_Time_Mins": totalTime,
                    "Std_Cycle_Per_Phase": 1,
                    "Step_Order": stepOrder
                }

                system.db.execUpdate(
                    "SOP_AK/InsertMoldPhase",
                    phaseParams
                )

                stepOrder += 1

        logger.info(
            "Upload Completed Successfully. Records Inserted=%s"
            % insertedCount
        )

        return {
            "success": True,
            "rowsInserted": insertedCount
        }

    except Exception as e:

        logger.error("Upload Failed: %s" % str(e))

        return {
            "success": False,
            "message": str(e)
        }

    finally:

        if wb:
            try:
                wb.close()
            except:
                pass
                
                
                
                
                
                



##################################################################################################################################
# File Upload for Roaster 
# author: Nikhil
# Date: 30/09/2026
#################################################################################################################################		
		
		
def upload_month_shift_shedule(fileData, actionDate, userName, section,subsection,month):
	from java.io import ByteArrayInputStream
	from org.apache.poi.ss.usermodel import WorkbookFactory, DateUtil, CellType,DataFormatter
	import system
	
	if str(section) == str(2) or str(subsection) == '' or str(subsection) == str(0):
		subsection = None
	
	sheetNum = 0
	byteStream = ByteArrayInputStream(fileData)
	wb = WorkbookFactory.create(byteStream)
	sheet = wb.getSheetAt(sheetNum)
	
	firstRow = sheet.getFirstRowNum()
	lastRow = sheet.getLastRowNum()
	headerRow = sheet.getRow(firstRow)
	firstCol = headerRow.getFirstCellNum()
	lastCol = headerRow.getLastCellNum()


    # -------------------------------------------------
    # Find the Month column
    # -------------------------------------------------
	monthCol = -1
	
	for colIndex in range(firstCol, lastCol):
	    cell = headerRow.getCell(colIndex)
	
	    if cell is not None:
	        headerValue = str(cell.toString()).strip().lower()
	
	        if headerValue == "month":
	            monthCol = colIndex
	            break
	
	if monthCol == -1:
	    raise Exception("Month column not found in uploaded Excel file.")
	
	# -------------------------------------------------
	# Get Month value from first data row
	# -------------------------------------------------
	dataRowIndex = firstRow + 1
	dataRow = sheet.getRow(dataRowIndex)
	
	if dataRow is None:
	    raise Exception("No data found in uploaded Excel file.")
	
	monthCell = dataRow.getCell(monthCol)
	
	if monthCell is None:
	    raise Exception("Month value is empty in uploaded Excel file.")
	
	formatter = DataFormatter()
	fileMonth = formatter.formatCellValue(monthCell).strip()
	
	print "Month from Excel:", fileMonth
	
	# Use month from Excel file
	monthIndex = int(fileMonth)
	#logger.info("month is {}".format(monthIndex))



	
	#logger.info("section {} and month {}")
	# ✅ Step 1: Disable all rows ONCE
	system.db.runPrepUpdate(
	    "UPDATE Monthly_Shift_Schedule SET enabled = 0 WHERE section = {} and month = {}".format(section,monthIndex),
	    [],
	    "localhost"
	)
	
	# ✅ Step 2: Only INSERT inside loop
	insert_query = '''
	INSERT INTO Monthly_Shift_Schedule (
	    emp_code, emp_name, grade, line, weekOff, phoneNumber, month,
	    [1], [2], [3], [4], [5], [6], [7], [8], [9], [10],
	    [11], [12], [13], [14], [15], [16], [17], [18], [19], [20],
	    [21], [22], [23], [24], [25], [26], [27], [28], [29], [30], [31],
	    created_by, enabled,section,subsection
	) VALUES (
	    ?, ?, ?, ?, ?, ?, ?,
	    ?, ?, ?, ?, ?, ?, ?, ?, ?, ?,
	    ?, ?, ?, ?, ?, ?, ?, ?, ?, ?,
	    ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?,
	    ?, 1,?,?
	)
	'''
	
	month = system.date.getMonth(system.date.now())
	
	for rowIndex in range(firstRow + 1, lastRow + 1):
	    row = sheet.getRow(rowIndex)
	    if row is None:
	        continue
	    
	    value = []
	    
	    for colIndex in range(firstCol, lastCol):
	        cell = row.getCell(colIndex)
	        
	        if cell is None:
	            value.append(None)
	        else:
	            cellType = cell.getCellType()
	            
	            if cellType == CellType.STRING:
	                value.append(cell.getStringCellValue())
	            
	            elif cellType == CellType.NUMERIC:
	                if DateUtil.isCellDateFormatted(cell):
	                    value.append(str(cell.getDateCellValue()))
	                else:
	                    numeric_value = cell.getNumericCellValue()
	                    value.append(str(int(numeric_value)) if numeric_value.is_integer() else str(numeric_value))
	            
	            elif cellType == CellType.BOOLEAN:
	                value.append(str(cell.getBooleanCellValue()))
	            
	            elif cellType == CellType.BLANK:
	                value.append(None)
	            
	            else:
	                value.append(str(cell))
	    
	    # Ensure 38 params before created_by
	    if len(value) <= 38:
	        value.extend([''] * (38 - len(value)))
	    
	    value.append(userName)
	    value.append(section)
	    value.append(subsection)
	    
	    system.db.runPrepUpdate(insert_query, value, "localhost")             