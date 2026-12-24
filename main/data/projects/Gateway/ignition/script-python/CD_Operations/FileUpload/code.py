logger = system.util.getLogger('CD_Operations_FileUpload')

from java.io import ByteArrayInputStream
from org.apache.poi.ss.usermodel import WorkbookFactory, CellType
import re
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

def parseMoldMachineExcel(fileBytes, username, logger=None, plant_id=None):
	if plant_id is None:
		raise ValueError("plant_id is required")

	stream = ByteArrayInputStream(fileBytes)
	workbook = WorkbookFactory.create(stream)

	for s in range(workbook.getNumberOfSheets()):
		sheet = workbook.getSheetAt(s)
		rawSheetName = sheet.getSheetName()
		subClass = normalizeSheetName(rawSheetName)

		if subClass not in ALLOWED_BASE_SHEETS:
			continue
		if logger:
			logger.info("Processing sheet: %s -> %s" % (rawSheetName, subClass))

		for r in range(sheet.getFirstRowNum(), sheet.getLastRowNum() + 1):
			row = sheet.getRow(r)
			if not row:
				continue

			moldName = getCellValue(row.getCell(1))
			category = (getCellValue(row.getCell(2)) or "").upper()
			cavity = getCellValue(row.getCell(3))

			if moldName in (None, "", "Name of the Mold"):
				continue
			if category == "Category" or cavity == "No. of Cavity":
				continue

			col = 4
			while col < row.getLastCellNum():
				machine = getCellValue(row.getCell(col))
				cycle = getCellValue(row.getCell(col + 1))

				if not machine or str(machine).startswith("M/c"):
					col += 2
					continue

				system.db.execUpdate("CD_Operations/KPI/RecipeConfiguration/Insert_Recipe_MasterTable_Update", {
					"machine": machine,
					"class": "IMM",
					"sub_class": subClass,
					"category": category,
					"cycletime": cycle,
					"cavity": cavity,
					"username": username,
					"plant_id": int(plant_id),
					"MoldName": moldName
				})
				col += 2
		if logger:
			logger.info("Recipe Master Data inserted for sheet: %s -> %s" % (rawSheetName, subClass))
	return 0

def moldConfiguration(fileBytes, userName, plantId):
	if plantId is None:
		raise ValueError("plantId is required")

	plantKey = int(plantId)

	# Disable all existing active ItemCodeData records for this plant first
	system.db.execUpdate(
		"CD_Operations/KPI/ItemcodeConfiguration/Disable_ItemCodeData",
		{
			"plant_id": plantKey,
			"username": userName
		}
	)

	wb = WorkbookFactory.create(ByteArrayInputStream(fileBytes))
	try:
		for s in range(wb.getNumberOfSheets()):
			sheet = wb.getSheetAt(s)
			subclass = sheet.getSheetName()

			for r in range(1, sheet.getLastRowNum() + 1):
				row = sheet.getRow(r)
				if row is None:
					continue

				category = (str(row.getCell(0)).strip() if row.getCell(0) else "")
				moldName = (str(row.getCell(1)).strip() if row.getCell(1) else "")
				itemCode = (str(row.getCell(2)).strip() if row.getCell(2) else "")
				description = (str(row.getCell(3)).strip() if row.getCell(3) else "")

				if not category and not moldName and not itemCode:
					continue

				system.db.execUpdate(
					"CD_Operations/KPI/ItemcodeConfiguration/Insert_ItemCodeData",
					{
						"plant_id": plantKey,
						"Subclass": subclass,
						"Category": category,
						"MoldName": moldName,
						"item_code": itemCode,
						"description": description,
						"username": userName
					}
				)
	finally:
		wb.close()

def processExcelAndCalculateTimes(fileData=None, actionDate=None, userName=None, sheetNum=0):
	byteStream = ByteArrayInputStream(fileData)
	wb = WorkbookFactory.create(byteStream)
	try:
		sheet = wb.getSheetAt(sheetNum)

		firstRow = sheet.getFirstRowNum()
		lastRow = sheet.getLastRowNum()

		lines_dict = {}
		for i in range(firstRow + 1, lastRow + 1):
			row = sheet.getRow(i)
			if row is None:
				continue
			line_val = getCellValue(row.getCell(0))
			machine_val = getCellValue(row.getCell(1))
			type_val = getCellValue(row.getCell(2))
			a = getCellValue(row.getCell(3)) or 0
			b = getCellValue(row.getCell(4)) or 0
			c = getCellValue(row.getCell(5)) or 0

			line = str(line_val) if line_val else None
			machinename = str(machine_val) if machine_val else None
			dt_type = str(type_val).strip().lower().replace(" ", "").replace("_", "") if type_val else ''

			if line is None or dt_type == '':
				continue

			if line not in lines_dict:
				lines_dict[line] = []

			lines_dict[line].append({
				'machinename': machinename,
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
					shift_result = {}
					for entry in mEntries:
						type_item = entry['type']
						qty = float(entry.get(shift, 0) or 0)
						shift_result[type_item] = shift_result.get(type_item, 0.0) + qty
					total_minutes = sum(shift_result.values())
					shift_result['total'] = total_minutes
					machine_result[shift] = shift_result
					if round(total_minutes) != 480:
						time_mismatch.append([line, machineName, shift, total_minutes])
				result[line][machineName] = machine_result
		return result, time_mismatch
	finally:
		wb.close()

def insert_planned_schedule(data, action_date, user_name, plant_id=None):
	if plant_id is None:
		raise ValueError("plant_id is required")
	if not data:
		return

	plantKey = int(plant_id)
	if isinstance(data, tuple) and len(data) >= 1:
		dictData = data[0]
	else:
		dictData = data

	masterTypes = set()
	dsTypes = system.db.execQuery("CD_Operations/KPI/DowntimeSchedule/Get_PlannedScheduleType", {"plant_id": plantKey})
	for r in range(dsTypes.getRowCount()):
		masterTypes.add(str(dsTypes.getValueAt(r, "Type")).strip().lower().replace(" ", "").replace("_", ""))

	inputTypes = set()
	for line in dictData:
		for machine in dictData[line]:
			for sh in ['A', 'B', 'C']:
				for t in dictData[line][machine].get(sh, {}).keys():
					if t != "total":
						inputTypes.add(str(t).strip().lower().replace(" ", "").replace("_", ""))

	missingTypes = sorted(list(inputTypes - masterTypes))
	if missingTypes:
		logger.info("Missing Types: %s" % missingTypes)
		raise Exception("Missing Planned Schedule Types in Master: %s" % (", ".join(missingTypes)))

	actionDateStr = system.date.format(action_date, "yyyy-MM-dd") if hasattr(action_date, "getTime") else str(action_date)

	for line in dictData:
		for machineName in dictData[line]:
			machineData = dictData[line][machineName]
			for t in masterTypes:
				params = {
					"plant_id": plantKey,
					"line": line,
					"machine": machineName,
					"type": t,
					"A": machineData.get('A', {}).get(t, 0),
					"B": machineData.get('B', {}).get(t, 0),
					"C": machineData.get('C', {}).get(t, 0),
					"actionDate": actionDateStr,
					"userName": user_name
				}
				system.db.execUpdate(
					"CD_Operations/KPI/DowntimeSchedule/Insert_DowntimeSchedule",
					parameters=params
				)

def uploadDowntimeFaultCode(fileData, userName, plantId):
	from java.lang import Exception as JavaException
	if plantId is None:
		raise ValueError("plantId is required")
	plantKey = int(plantId)
	wb = WorkbookFactory.create(ByteArrayInputStream(fileData))
	try:
		sheet = wb.getSheetAt(0)
		headerRow = sheet.getRow(sheet.getFirstRowNum())
		headers = [
			headerRow.getCell(c).toString().strip()
			for c in range(headerRow.getFirstCellNum(), headerRow.getLastCellNum())
		]

		system.db.execUpdate(
			"CD_Operations/KPI/FaultCodeConfiguration/Disable_FaultCodes",
			{
				"plant_id": plantKey,
				"username": userName
			}
		)

		for r in range(1, sheet.getLastRowNum() + 1):
			row = sheet.getRow(r)
			if not row:
				continue

			rowData = {}
			for c in range(len(headers)):
				cell = row.getCell(c)
				val = getCellValue(cell)
				if val is None and cell is not None and cell.getCellType() not in (CellType.STRING, CellType.NUMERIC, CellType.BOOLEAN):
					val = cell.toString().strip() or None
				elif val == "":
					val = None
				rowData[headers[c]] = val

			if not rowData.get("FaultCode") or not rowData.get("DowntimeType") or not rowData.get("LossType"):
				logger.warn("Skipping empty/invalid row: %s" % rowData)
				continue

			try:
				system.db.execUpdate(
					"CD_Operations/KPI/FaultCodeConfiguration/Insert_Faultcode",
					{
						"plant_id": plantKey,
						"FaultCode": rowData.get("FaultCode"),
						"DowntimeType": rowData.get("DowntimeType"),
						"LossType": rowData.get("LossType"),
						"RootCause": rowData.get("RootCause"),
						"username": userName
					}
				)
			except (Exception, JavaException) as rowErr:
				logger.error("Row failed: %s | %s" % (rowData, rowErr))

		logger.info("Downtime Fault upload completed for plant_id=%s" % plantKey)
	finally:
		wb.close()

def uploadRejectionDefectCode(fileData, userName, plantId):
	from java.lang import Exception as JavaException
	if plantId is None:
		raise ValueError("plantId is required")
	plantKey = int(plantId)
	wb = WorkbookFactory.create(ByteArrayInputStream(fileData))
	try:
		sheet = wb.getSheetAt(0)
		headerRow = sheet.getRow(sheet.getFirstRowNum())
		headers = [
			headerRow.getCell(c).toString().strip()
			for c in range(headerRow.getFirstCellNum(), headerRow.getLastCellNum())
		]

		system.db.execUpdate(
			"CD_Operations/KPI/Rejection/Disable_RejectionDefectCodes",
			{
				"plant_id": plantKey,
				"username": userName
			}
		)

		for r in range(sheet.getFirstRowNum() + 1, sheet.getLastRowNum() + 1):
			row = sheet.getRow(r)
			if not row:
				continue

			rowData = {}
			for c in range(len(headers)):
				cell = row.getCell(c)
				val = getCellValue(cell)
				if val is None and cell is not None and cell.getCellType() not in (CellType.STRING, CellType.NUMERIC, CellType.BOOLEAN):
					val = cell.toString().strip() or None
				elif val == "":
					val = None
				rowData[headers[c]] = val

			if not rowData.get("DefectCode") or not rowData.get("RejectionType"):
				logger.warn("Skipping empty/invalid row: %s" % rowData)
				continue

			try:
				system.db.execUpdate(
					"CD_Operations/KPI/Rejection/Insert_RejectionDefectCodeConfiguration",
					{
						"plant_id": plantKey,
						"DefectCode": rowData.get("DefectCode"),
						"Process": rowData.get("Process"),
						"RejectionType": rowData.get("RejectionType"),
						"username": userName
					}
				)
			except (Exception, JavaException) as rowErr:
				logger.error("Row failed: %s | %s" % (rowData, rowErr))

		logger.info("Rejection Defect Code upload completed for plant_id=%s" % plantKey)
		system.perspective.sendMessage(messageType="refresh", payload={})
	finally:
		wb.close()


def _getCellValueAsString(cell):
	from org.apache.poi.ss.usermodel import DateUtil, CellType
	if cell is None:
		return None
	cellType = cell.getCellType()
	if cellType == CellType.STRING:
		val = cell.getStringCellValue().strip()
		return val if val != "" else None
	elif cellType == CellType.NUMERIC:
		if DateUtil.isCellDateFormatted(cell):
			return str(cell.getDateCellValue())
		numericValue = cell.getNumericCellValue()
		return str(int(numericValue)) if numericValue.is_integer() else str(numericValue)
	elif cellType == CellType.BOOLEAN:
		return str(cell.getBooleanCellValue())
	elif cellType == CellType.BLANK:
		return None
	else:
		val = str(cell).strip()
		return val if val != "" else None

def uploadMonthSchedule(fileData, actionDate, userName, plantId):
	"""Parse monthly shift schedule Excel and insert rows into CD dbo.ShiftSchedule."""
	from java.lang import Exception as JavaException
	if plantId is None:
		raise ValueError("plantId is required")
	if not fileData:
		raise ValueError("fileData is required")

	plantKey = int(plantId)
	byteStream = ByteArrayInputStream(fileData)
	wb = WorkbookFactory.create(byteStream)
	errors = []

	query = """
		INSERT INTO dbo.ShiftSchedule
		(
			PlantKey,
			[1],[2],[3],[4],[5],[6],[7],[8],[9],[10],
			[11],[12],[13],[14],[15],[16],[17],[18],[19],[20],
			[21],[22],[23],[24],[25],[26],[27],[28],[29],[30],
			created_by, [Emp.code], [Emp.Name], entry_timestamp, [Mobile No's], [Resp.], [Weekly Off Day]
		)
		VALUES (
			?,
			?,?,?,?,?,?,?,?,?,?,
			?,?,?,?,?,?,?,?,?,?,
			?,?,?,?,?,?,?,?,?,?,
			?, ?, ?, COALESCE(?, GETDATE()), ?, ?, ?
		);
	"""

	try:
		sheet = wb.getSheetAt(0)
		firstRow = sheet.getFirstRowNum()
		lastRow = sheet.getLastRowNum()

		for rowIndex in range(firstRow + 1, lastRow + 1):
			row = sheet.getRow(rowIndex)
			if row is None:
				continue

			shiftValues = []
			for colIndex in range(5, 35):
				shiftValues.append(_getCellValueAsString(row.getCell(colIndex)))

			empCode = _getCellValueAsString(row.getCell(0))
			empName = _getCellValueAsString(row.getCell(1))
			resp = _getCellValueAsString(row.getCell(2))
			weekOff = _getCellValueAsString(row.getCell(3))
			mobileNo = _getCellValueAsString(row.getCell(4))

			if not empCode and not empName and all(v is None for v in shiftValues):
				continue

			if not empCode or not empName:
				errors.append({
					"row": rowIndex + 1,
					"error": "Missing Emp.Code or Emp.Name"
				})
				continue

			dbValues = (
				[plantKey] +
				shiftValues +
				[userName, empCode, empName, actionDate, mobileNo, resp, weekOff]
			)

			try:
				system.db.runPrepUpdate(query, dbValues, "CD_PMS")
			except (Exception, JavaException) as rowErr:
				logger.error("ShiftSchedule row %s insert failed: %s" % (rowIndex + 1, rowErr))
				errors.append({
					"row": rowIndex + 1,
					"error": str(rowErr)
				})
	finally:
		wb.close()

	logger.info("Monthly shift schedule upload completed for plant_id=%s (errors=%s)" % (plantKey, len(errors)))
	return errors


def _resolveDailyRosterColumns(headerRow):
	defaultCols = {
		"opCode": 0,
		"opName": 1,
		"line": 2,
		"machineNum": 3,
		"sup": 4,
		"incharge": 5,
		"remarks": 6,
		"shift": 7
	}
	if headerRow is None:
		return defaultCols

	aliases = {
		"operator code": "opCode",
		"emp code": "opCode",
		"emp.code": "opCode",
		"emp_code": "opCode",
		"operator name": "opName",
		"emp name": "opName",
		"emp.name": "opName",
		"emp_name": "opName",
		"line": "line",
		"machine number": "machineNum",
		"machine no": "machineNum",
		"machine_no": "machineNum",
		"machinename": "machineNum",
		"sup": "sup",
		"supervisor": "sup",
		"shift incharge": "incharge",
		"shift_incharge": "incharge",
		"incharge": "incharge",
		"remarks": "remarks",
		"shift": "shift"
	}

	detected = {}
	for c in range(headerRow.getFirstCellNum(), headerRow.getLastCellNum()):
		headerVal = _getCellValueAsString(headerRow.getCell(c))
		if not headerVal:
			continue
		key = aliases.get(headerVal.strip().lower())
		if key and key not in detected:
			detected[key] = c

	if "opCode" in detected and "machineNum" in detected:
		merged = dict(defaultCols)
		merged.update(detected)
		return merged
	return defaultCols

def uploadDailyRoster(fileData, actionDate, userName, plantId):
	"""Parse daily roster Excel and insert rows into CD dbo.DailyRoasterManagment."""
	from java.lang import Exception as JavaException
	if plantId is None:
		raise ValueError("plantId is required")
	if not fileData:
		raise ValueError("fileData is required")
	if actionDate is None:
		raise ValueError("actionDate is required")

	plantKey = int(plantId)
	actionDateStr = system.date.format(actionDate, "yyyy-MM-dd") if hasattr(actionDate, "getTime") else str(actionDate)
	byteStream = ByteArrayInputStream(fileData)
	wb = WorkbookFactory.create(byteStream)
	errors = []

	disableQuery = """
		UPDATE dbo.DailyRoasterManagment
		SET
			enable = 0,
			updatetimestamp = GETDATE()
		WHERE
			PlantKey = ?
			AND ActionDate = CAST(? AS DATE)
			AND [Shift] = ?
			AND [Machine Number] = ?
			AND enable = 1;
	"""

	insertQuery = """
		INSERT INTO dbo.DailyRoasterManagment
		(
			PlantKey,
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
		VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, GETDATE(), GETDATE(), 1, CAST(? AS DATE));
	"""

	try:
		sheet = wb.getSheetAt(0)
		firstRow = sheet.getFirstRowNum()
		lastRow = sheet.getLastRowNum()
		colMap = _resolveDailyRosterColumns(sheet.getRow(firstRow))

		for rowIndex in range(firstRow + 1, lastRow + 1):
			row = sheet.getRow(rowIndex)
			if row is None:
				continue

			opCode = _getCellValueAsString(row.getCell(colMap["opCode"])) or ""
			opName = _getCellValueAsString(row.getCell(colMap["opName"])) or ""
			line = _getCellValueAsString(row.getCell(colMap["line"])) or ""
			machineNum = _getCellValueAsString(row.getCell(colMap["machineNum"])) or ""
			sup = _getCellValueAsString(row.getCell(colMap["sup"])) or ""
			incharge = _getCellValueAsString(row.getCell(colMap["incharge"])) or ""
			remarks = _getCellValueAsString(row.getCell(colMap["remarks"])) or ""
			shift = _getCellValueAsString(row.getCell(colMap["shift"])) or ""

			if not machineNum and not opCode:
				continue

			try:
				if machineNum and shift:
					system.db.runPrepUpdate(
						disableQuery,
						[plantKey, actionDateStr, shift, machineNum],
						"CD_PMS"
					)

				dbValues = [
					plantKey,
					machineNum,
					"",
					line,
					shift,
					opCode,
					opName,
					sup,
					incharge,
					remarks,
					actionDateStr
				]
				system.db.runPrepUpdate(insertQuery, dbValues, "CD_PMS")
			except (Exception, JavaException) as rowErr:
				logger.error("DailyRoasterManagment row %s insert failed: %s" % (rowIndex + 1, rowErr))
				errors.append({
					"row": rowIndex + 1,
					"error": str(rowErr)
				})
	finally:
		wb.close()

	logger.info("Daily roster upload completed for plant_id=%s user=%s (errors=%s)" % (plantKey, userName, len(errors)))
	return errors
