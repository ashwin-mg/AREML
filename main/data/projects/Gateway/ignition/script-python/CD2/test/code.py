##################################################################################################################################
# File Upload for Downtime FaultCode for assembly only
# author: Akash
# Date: 25/02/2025
#################################################################################################################################


def upload_DowntimeFaultCode(fileData, userName):
    from java.io import ByteArrayInputStream
    from org.apache.poi.ss.usermodel import WorkbookFactory, CellType
    import system

    logger = system.util.getLogger("DowntimeFaultcodeUpload")
    logger.info("reached")

    try:
        wb = WorkbookFactory.create(ByteArrayInputStream(fileData))
        sheet = wb.getSheetAt(0)

        headerRow = sheet.getRow(sheet.getFirstRowNum())
        headers = [headerRow.getCell(c).toString().strip()
                   for c in range(headerRow.getFirstCellNum(), headerRow.getLastCellNum())]

        #Disabled the existing data    
        system.db.execUpdate("CD2/KPI/FaultCodeConfiguration/Disable_FaultCodes")
        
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

            if not rowData.get("FaultCode") or not rowData.get("DowntimeType") or not rowData.get("LossType"):
            	logger.warn("Skipping empty/invalid row: %s" % rowData)
            	continue
            try:

				system.db.execUpdate("CD2/KPI/FaultCodeConfiguration/Insert_Faultcode", {
					 "FaultCode"  :rowData.get("FaultCode"),
					 "DowntimeType"  :rowData.get("DowntimeType"),
					 "LossType":rowData.get("LossType"),
					 "RootCause": rowData.get("RootCause")}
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
            
            
            
  