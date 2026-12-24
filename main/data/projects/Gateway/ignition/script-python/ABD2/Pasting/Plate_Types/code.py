#########################################################################################
# Created By : Nikhil
# Created Date : 07-09-2026
# Desc : To Import the plate types
#########################################################################################

def importPlateTypes(fileBytes, section, plantId, createdBy):
    """
    Imports plate type configuration from an Excel file.

    Process:
        1. Read and validate the Excel file.
        2. Disable all existing plate types.
        3. Insert the new plate type records.
        4. Commit everything as one transaction.

    If any step fails, the complete transaction is rolled back.
    """

    logger = system.util.getLogger("PlatePrep.PlateTypes")

    disableQuery = "PlatePrep/Configuration/PlateTypes/Disable_Existing_Plate_Types"
    insertQuery = "PlatePrep/Configuration/PlateTypes/Insert_Plate_Types"

    tx = None

    try:
        # ---------------------------------------------------------
        # Basic validation
        # ---------------------------------------------------------
        if fileBytes is None or len(fileBytes) == 0:
            raise ValueError("Excel file is empty or was not received.")

        if section is None or str(section).strip() == "":
            raise ValueError("Section is required.")

        if plantId is None:
            raise ValueError("Plant ID is required.")

        if createdBy is None or str(createdBy).strip() == "":
            raise ValueError("Created By is required.")

        # ---------------------------------------------------------
        # Read Excel file
        #
        # This uses Apache POI, which is available in Ignition.
        # The Excel file is expected to be .xlsx format.
        # ---------------------------------------------------------
        from java.io import ByteArrayInputStream
        from org.apache.poi.xssf.usermodel import XSSFWorkbook

        inputStream = ByteArrayInputStream(fileBytes)
        workbook = XSSFWorkbook(inputStream)

        try:
            # Read the first worksheet
            sheet = workbook.getSheetAt(0)

            if sheet is None:
                raise ValueError("No worksheet found in the Excel file.")

            # -----------------------------------------------------
            # Expected Excel headers
            # -----------------------------------------------------
            expectedHeaders = [
                "Part Number",
                "Part Description",
                "Plate Type",
                "POS/NEG",
                "UOM",
                "Mean",
                "Max",
                "Pasting M/C",
                "Line Number"
            ]

            # -----------------------------------------------------
            # Read the header row
            # Excel row 0 = header
            # -----------------------------------------------------
            headerRow = sheet.getRow(0)

            if headerRow is None:
                raise ValueError("Excel header row is missing.")

            actualHeaders = []

            for columnIndex in range(len(expectedHeaders)):
                cell = headerRow.getCell(columnIndex)

                if cell is None:
                    actualHeaders.append("")
                else:
                    actualHeaders.append(
                        str(cell.toString()).strip()
                    )

            # -----------------------------------------------------
            # Validate Excel headers
            # -----------------------------------------------------
            if actualHeaders != expectedHeaders:
                raise ValueError(
                    "Invalid Excel format.\n"
                    "Expected columns:\n%s\n"
                    "Found columns:\n%s"
                    % (
                        ", ".join(expectedHeaders),
                        ", ".join(actualHeaders)
                    )
                )

            # -----------------------------------------------------
            # Read all Excel rows first.
            #
            # We validate the complete file BEFORE disabling the
            # existing records.
            # -----------------------------------------------------
            records = []

            lastRowNumber = sheet.getLastRowNum()

            for rowIndex in range(1, lastRowNumber + 1):

                row = sheet.getRow(rowIndex)

                # Ignore completely blank rows
                if row is None:
                    continue

                def getCellValue(columnIndex):
                    cell = row.getCell(columnIndex)

                    if cell is None:
                        return ""

                    return str(cell.toString()).strip()

                partNumber = getCellValue(0)
                partDescription = getCellValue(1)
                plateType = getCellValue(2)
                pastingPosNeg = getCellValue(3)
                uom = getCellValue(4)
                meanValue = getCellValue(5)
                maxValue = getCellValue(6)
                pastingMachine = getCellValue(7)
                lineNumber = getCellValue(8)

                # -------------------------------------------------
                # Skip rows where the entire row is blank
                # -------------------------------------------------
                if not any([
                    partNumber,
                    partDescription,
                    plateType,
                    pastingPosNeg,
                    uom,
                    meanValue,
                    maxValue,
                    pastingMachine,
                    lineNumber
                ]):
                    continue

                # -------------------------------------------------
                # Validate mandatory fields
                # -------------------------------------------------
                if not partNumber:
                    raise ValueError(
                        "Part Number is missing at Excel row %d."
                        % (rowIndex + 1)
                    )

                if not partDescription:
                    raise ValueError(
                        "Part Description is missing at Excel row %d."
                        % (rowIndex + 1)
                    )

                if not plateType:
                    raise ValueError(
                        "Plate Type is missing at Excel row %d."
                        % (rowIndex + 1)
                    )

                if not pastingPosNeg:
                    raise ValueError(
                        "POS/NEG is missing at Excel row %d."
                        % (rowIndex + 1)
                    )

                if not uom:
                    raise ValueError(
                        "UOM is missing at Excel row %d."
                        % (rowIndex + 1)
                    )

                # -------------------------------------------------
                # Convert Mean to decimal
                # -------------------------------------------------
                try:
                    meanValue = float(meanValue)
                except:
                    raise ValueError(
                        "Invalid Mean value at Excel row %d: %s"
                        % (rowIndex + 1, meanValue)
                    )

                # -------------------------------------------------
                # Convert Max to decimal
                # -------------------------------------------------
                try:
                    maxValue = float(maxValue)
                except:
                    raise ValueError(
                        "Invalid Max value at Excel row %d: %s"
                        % (rowIndex + 1, maxValue)
                    )

                # -------------------------------------------------
                # Convert Line Number to integer
                # -------------------------------------------------
                try:
                    lineNumber = int(float(lineNumber))
                except:
                    raise ValueError(
                        "Invalid Line Number at Excel row %d: %s"
                        % (rowIndex + 1, lineNumber)
                    )

                # -------------------------------------------------
                # Store validated row
                # -------------------------------------------------
                records.append({
                    "part_number": partNumber,
                    "part_description": partDescription,
                    "plate_type": plateType,
                    "pasting_pos_neg": pastingPosNeg,
                    "uom": uom,
                    "mean_value": meanValue,
                    "max_value": maxValue,
                    "pasting_machine": pastingMachine,
                    "line_number": lineNumber
                })

        finally:
            workbook.close()
            inputStream.close()

        # ---------------------------------------------------------
        # Make sure Excel contains at least one valid record
        # ---------------------------------------------------------
        if len(records) == 0:
            raise ValueError(
                "No valid plate type records were found in the Excel file."
            )

        logger.info(
            "Validated %d plate type records from Excel."
            % len(records)
        )

        # ---------------------------------------------------------
        # Start transaction
        #
        # Disable + Insert will be committed together.
        # ---------------------------------------------------------
        #tx = system.db.beginNamedQueryTransaction()
        tx = system.db.beginNamedQueryTransaction(project=system.project.getProjectName())

        # ---------------------------------------------------------
        # Step 1: Disable existing records
        # ---------------------------------------------------------
        system.db.execUpdate(
            disableQuery,
            {'updated_by':createdBy},
            tx=tx
        )

        # ---------------------------------------------------------
        # Step 2: Insert new records
        # ---------------------------------------------------------
        insertedCount = 0

        for record in records:

            params = {
                "part_number": record["part_number"],
                "part_description": record["part_description"],
                "plate_type": record["plate_type"],
                "pasting_pos_neg": record["pasting_pos_neg"],
                "uom": record["uom"],
                "mean_value": record["mean_value"],
                "max_value": record["max_value"],
                "pasting_machine": record["pasting_machine"],
                "line_number": record["line_number"],
                "section": section,
                "plant_id": plantId,
                "created_by": createdBy
            }

            system.db.execUpdate(
                insertQuery,
                params,
                tx=tx
            )

            insertedCount += 1

        # ---------------------------------------------------------
        # Everything was successful.
        # Commit the transaction.
        # ---------------------------------------------------------
        system.db.commitTransaction(tx)

        logger.info(
            "Plate type import completed successfully. "
            "Inserted %d records." % insertedCount
        )

        return {
            "success": True,
            "message": "Plate types imported successfully.",
            "insertedCount": insertedCount
        }

    except Exception as e:

        # ---------------------------------------------------------
        # Something went wrong.
        # Roll back the entire operation so that existing records
        # are not left disabled if the import fails.
        # ---------------------------------------------------------
        if tx is not None:
            try:
                system.db.rollbackTransaction(tx)
            except:
                logger.error(
                    "Import failed: %s" % str(e)
                )

        logger.error(
           "Import failed: %s" % str(e)
        )

        return {
            "success": False,
            "message": str(e),
            "insertedCount": 0
        }

    finally:

        # ---------------------------------------------------------
        # Always close the transaction if it was created.
        # ---------------------------------------------------------
        if tx is not None:
            try:
                system.db.closeTransaction(tx)
            except:
                logger.error(
                    "Failed to close database transaction.",
                    exc_info=True
                )