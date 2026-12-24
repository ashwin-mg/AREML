from javax.xml.parsers import DocumentBuilderFactory
from java.io import File
import os
import datetime
import sys
from java.io import FileInputStream
from org.apache.poi.ss.usermodel import WorkbookFactory
import system
from java.util import Calendar
from java.text import SimpleDateFormat
#####################################################################################################################
# Author: S Anil Kumar
# Timestamp: 19/08/2025
# Modified By: 
# Description: Script that inserts each days people strong data which is the worklog at every 10:05 am 
#####################################################################################################################

#file path 
#g_folder_path = "F:\\peoplestrong\\Attenance_ARGC"
g_folder_path = r"\\Arsrva001\FOF\HR" #"Z:\HR"

# define logger
g_logger = system.util.getLogger('PeopleStrong_Script_File')
def datasetFromExcel(filePath = g_folder_path, sheetNum=0):
	try:
		# generate filename 
	    cal = Calendar.getInstance()
	    cal.add(Calendar.DATE, -1)
	    dateFmt = SimpleDateFormat('dd-MM-yyyy')
	    prev_date_str = dateFmt.format(cal.getTime())
	
	    # Construct file path dynamically
	    fileName = "%s.xlsx" % prev_date_str
	    filePath = filePath + "\\" + fileName
	
	    fileStream = FileInputStream(filePath)
	    wb = WorkbookFactory.create(fileStream)
	    sheet = wb.getSheetAt(sheetNum)
	
	    # Set your actual header names according to your SQL TVP definition
	    headers = ['EmployeeCode', 'EmployeeName', 'Grade', 'Department', 'WorkingLocation', 'ShiftCode', 'PreviousDayShiftStatus']
	    data = []
	    firstRow = sheet.getFirstRowNum()
	    lastRow = sheet.getLastRowNum()
	    headerRow = sheet.getRow(firstRow)
	    firstCol = headerRow.getFirstCellNum()
	    lastCol = headerRow.getLastCellNum()
	    query_path = 'KPI/PeopleStrongData/Insert_WorkLog'
	    for i in range(firstRow + 1, lastRow + 1):
	        row = sheet.getRow(i)
	        rowOut = []
	        for j in range(firstCol, lastCol):
	            cell = row.getCell(j) if row else None
	            rowOut.append(cell.toString() if cell else None)
	        params = {
	        'emp_code': rowOut[0],
	        'emp_name': rowOut[1],
	        'grade': rowOut[2],
	        'dept': rowOut[3],
	        'loc' : rowOut[4],
	        'shift_code': rowOut[5],
	        'prv_shift' : rowOut[6],
	        'fileName':filePath.split('\\')[-1]
	        }
	        system.db.execUpdate(query_path, parameters = params)
	        data.append(rowOut)
	
	    fileStream.close()
	    dataset = system.dataset.toDataSet(headers, data)
	except:
		error_info = sys.exc_info()
		g_logger.info('func:datasetFromExcel')
		g_logger.info(str(error_info))
 
#####################################################################################################################
# Author: S Anil Kumar
# Timestamp: 20/08/2025
# Modified By: 
# Description: Script that calculates the productivity of the previous day at the section level and writing it to the tag
#####################################################################################################################
def productivity(department = 'assembly'):
	try:
		sec_assembly_path = '[default]Edge Nodes/AREML/ABD2/P02/SEC02/kpi_sec_productivity'
		sec_prod_path = "KPI/PeopleStrongData/Sec_ProdcutionAssy"
		work_log_path = "KPI/PeopleStrongData/WorkLog_Data"
		sec_production = system.db.execQuery(sec_prod_path)
		work_log = system.db.execQuery(work_log_path, {'department':department})
		productivity = sec_production/work_log 
		put_obj = ABD2.KPI.Put.Production(system.date.now())
		put_obj.Put_Productivity(productivity, 'SEC02')
		system.tag.writeBlocking([sec_assembly_path], [productivity])
	except:
		error_info = sys.exc_info()
		g_logger.info('func:Productivity')
		g_logger.info(str(error_info))

