#####################################################################################################################
# Author: Avin kumar
# Timestamp: 03/09/2026
# Modified By: 
# Timestamp :
# Description: Script Fetches the Lead Material data from XML files which shared through share folder SAP_MIGO  and 
#              Write into the section wise tag (sec_lead_data) in dataset format
#####################################################################################################################

import system
import os
import xml.etree.ElementTree as ET
from java.text import SimpleDateFormat
from java.util import Date
from java.io import File


xml_folder = r"\\Arsrva001\FOF\SAP_MIGO"
excel_folder = r"F:\SAP_MIGO"

HEADERS = [
    "Date","MaterialNo", "Movement", "GRQty", "GRUnit",
    "POQty", "OrderQty", "OrderUnit", "SectionCode"
]

# Section -> Ignition tag path. Add new sections here only; nothing else
# in the script needs to change.
#SECTION_TAGS = {
#    "SEC01": "[default]Edge Nodes/AREML/ABD2/P02/SEC01/kpi_sec_lead_data",
#    "SEC02": "[default]Edge Nodes/AREML/ABD2/P02/SEC02/kpi_sec_lead_data",
#}

PLANT_TAG = "[default]Edge Nodes_Shift/AREML_Shift/ABD2/P02"

SECTION_TAGS = {
    "SEC01": "[default]Edge Nodes_Shift/AREML_Shift/ABD2/P02/SEC01/kpi_sec_lead_data",
    "SEC02": "[default]Edge Nodes_Shift/AREML_Shift/ABD2/P02/SEC02/kpi_sec_lead_data",
}

plant_key = Utility.Constants.ABD2_Plant_Key
# ============================================================
# SMALL HELPERS
# ============================================================

def get_field(record, tag_name, default=""):
    """Return the stripped text of a child element, or default if missing/empty."""
    node = record.find(tag_name)
    if node is None or node.text is None:
        return default
    value = node.text.strip()
    return value if value != "" else default

def get_float_field(record, tag_name, default=0.0):
    """Return a child element's text parsed as float (commas stripped), or default."""
    raw = get_field(record, tag_name, "")
    if raw == "":
        return default
    try:
        return float(raw.replace(",", ""))
    except ValueError:
        return default

def build_material_patterns(master_data):
    """
    Build (prefix, section_code) pairs from master data, sorted so the
    MOST SPECIFIC (longest) prefix is checked first. This matters whenever
    two material patterns overlap, e.g. "100*" and "1005*".
    """
    patterns = []
    for row in master_data:
        material_pattern = str(row["MaterialCode"]).strip()
        section_code = str(row["SectionCode"]).strip()
        if material_pattern == "" or section_code == "":
            continue
        prefix = material_pattern[:-1] if material_pattern.endswith("*") else material_pattern
        patterns.append((prefix, section_code))

    patterns.sort(key=lambda p: len(p[0]), reverse=True)
    return patterns

def make_section_lookup(material_patterns):
    def get_section_for_material(material):
        material = str(material).strip()
        for prefix, section_code in material_patterns:
            if material.startswith(prefix):
                return section_code
        return None
    return get_section_for_material

def writeToExcel(dataset, file_path):
    logger = system.util.getLogger("Dataset to excel")

    try:
        from org.apache.poi.xssf.usermodel import XSSFWorkbook
        from java.io import FileOutputStream

        workbook = XSSFWorkbook()
        sheet = workbook.createSheet("Sheet1")
        header_row = sheet.createRow(0)

        for col in range(dataset.getColumnCount()):
            cell = header_row.createCell(col)
            cell.setCellValue(str(dataset.getColumnName(col)))
        for row_index in range(dataset.getRowCount()):
            excel_row = sheet.createRow(row_index + 1)

            for col_index in range(dataset.getColumnCount()):
                value = dataset.getValueAt(row_index, col_index)
                cell = excel_row.createCell(col_index)

                if value is None:
                    cell.setCellValue("")
                elif isinstance(value, (int, long, float)):
                    cell.setCellValue(float(value))
                else:
                    cell.setCellValue(str(value))
        for col in range(dataset.getColumnCount()):
            sheet.autoSizeColumn(col)
        output = FileOutputStream(file_path)
        try:
            workbook.write(output)
        finally:
            output.close()
            workbook.close()

        logger.info("Excel file created: " + file_path)
        return True

    except Exception as e:
        logger.error("Failed to write data into Excel: " + str(e))
        return False

def print_dataset(section_name, dataset):
    print("")
    print("================================================")
    print(section_name + " DATASET")
    print("================================================")
    print("Date | MaterialNo | Movement | GRQty | GRUnit | POQty | OrderQty | OrderUnit | SectionCode")
    print("------------------------------------------------")

    row_count = dataset.getRowCount()
    for row_index in range(row_count):
        print("Row {0}: {1} | {2} | {3} | {4} | {5} | {6} | {7} | {8} | {9}".format(
            row_index + 1,
            dataset.getValueAt(row_index, 0),
            dataset.getValueAt(row_index, 1),
            dataset.getValueAt(row_index, 2),
            dataset.getValueAt(row_index, 3),
            dataset.getValueAt(row_index, 4),
            dataset.getValueAt(row_index, 5),
            dataset.getValueAt(row_index, 6),
            dataset.getValueAt(row_index, 7),
            dataset.getValueAt(row_index, 8),
        ))

    print("------------------------------------------------")
    print(section_name + " Total Rows: " + str(row_count))
    return row_count


# ============================================================
# MAIN Function:
# Process the lead material data from XML file and write the into tags based on the material wise data for each section
# ============================================================

def processLeadConsumption():

    print 'script started'
    print system.date.now()
    logger = system.util.getLogger('Lead cons logs')
    date_format = SimpleDateFormat("yyyyMMdd")
    logger.info(str(system.date.now()))
    file_date = date_format.format(Date())
#    file_date = date_format.format(system.date.addDays(system.date.now(), -1))
    prev_date = Utility.Date.dateStringFormat(system.date.addDays(system.date.now(), -1))

    # --------------------------------------------------------
    # Material master data -> prefix lookup
    # --------------------------------------------------------
    master_data = system.db.execQuery(
        "Utility/getMaterial_Masterdata",
        {"plantkey": plant_key}
    )
    material_patterns = build_material_patterns(master_data)
    get_section_for_material = make_section_lookup(material_patterns)

    material_movement = {}

    # --------------------------------------------------------
    # Locate today's XML files
    # --------------------------------------------------------
    if not os.path.exists(xml_folder):
        print("ERROR: XML folder does not exist: " + xml_folder)
        logger.info(str(xml_folder))
        return

    xml_files = [
        f for f in os.listdir(xml_folder)
        if f.lower().endswith(".xml") and file_date in f
    ]
    print("Today's XML files found: " + str(len(xml_files)))

    # --------------------------------------------------------
    # Parse each file
    # --------------------------------------------------------
    files_with_errors = 0

    for filename in xml_files:
    	logger.info(str(filename))
        filepath = os.path.join(xml_folder, filename)
        try:
            if os.path.getsize(filepath) == 0:
                continue

            tree = ET.parse(filepath)
            root = tree.getroot()
            records = root.findall(".//E1MBXYI")
            if not records:
                continue

            for record in records:
                
                material = get_field(record, "MATNR")
                if material == "":
                    continue
                plantid = get_field(record, "WERKS")
                if plantid != '1009':
                	continue    
                section = get_section_for_material(material)
                if section is None:
                    continue

                movement = get_field(record, "BWART")
                if movement == "":
                    continue

                # Missing/unparseable ERFMG contributes 0.0 rather than
                # dropping the whole record, so PO/order quantities on
                # the same record still get counted.
                gr_quantity = get_float_field(record, "ERFMG", 0.0)
                gr_unit = get_field(record, "ERFME","")
                po_quantity = get_float_field(record, "BPMNG",0.0)
                order_quantity = get_float_field(record, "BSTMG",0.0)
                order_unit = get_field(record, "BSTME","")

                key = (file_date, material, movement)
                entry = material_movement.setdefault(key, {
                    "date": prev_date,
                    "material_no": material,
                    "movement": movement,
                    "gr_quantity": 0.0,
                    "gr_unit": gr_unit,
                    "po_quantity": 0.0,
                    "order_quantity": 0.0,
                    "order_unit": order_unit,
                    "section": section,
                })
                entry["gr_quantity"] += gr_quantity
                entry["po_quantity"] += po_quantity
                entry["order_quantity"] += order_quantity

        except Exception as e:
            files_with_errors += 1
            print("ERROR processing file: " + filename + " | " + str(e))

    if files_with_errors:
        print("Files with errors: " + str(files_with_errors))

    # --------------------------------------------------------
    # Split into per-section rows
    # --------------------------------------------------------
    section_rows = {section: [] for section in SECTION_TAGS}

    for data in material_movement.values():
        section = data["section"]
        if section not in section_rows:
            continue  # section not configured for tag output; skip
        section_rows[section].append([
            data["date"],
            data["material_no"],
            data["movement"],
            round(data["gr_quantity"], 3),
            data["gr_unit"],
            round(data["po_quantity"], 3),
            round(data["order_quantity"], 3),
            data["order_unit"],
            data["section"],
        ])

    for rows in section_rows.values():
        rows.sort(key=lambda x: (x[0], x[1], x[2]))

    # --------------------------------------------------------
    # Build datasets and write tags
    # --------------------------------------------------------
    section_names = list(SECTION_TAGS.keys())
    tag_paths = [SECTION_TAGS[s] for s in section_names]
    datasets = [system.dataset.toDataSet(HEADERS, section_rows[s]) for s in section_names]

    results = system.tag.writeBlocking(tag_paths, datasets)
    # --------------------------------------------------------
    # Print datasets 
    # --------------------------------------------------------    
#    for section, dataset in zip(section_names, datasets):
#    	print_dataset(section, dataset)
#    print 'script ended'
#    print system.date.now()	
#
#    try:
#    	excel_date = SimpleDateFormat("yyyyMMdd_HHmmss").format(system.date.addDays(system.date.now(), -1))
#    	excel_path = os.path.join(excel_folder,"Lead_Consumption_" + excel_date + ".xlsx")
#    	all_rows = []
#    	for section, dataset in zip(section_names, datasets):
#    		for row_index in range(dataset.getRowCount()):
#    			row = [
#    				dataset.getValueAt(row_index, col)for col in range(dataset.getColumnCount())]
#    			all_rows.append(row)
#    	combined_dataset = system.dataset.toDataSet(HEADERS, all_rows)
#    	success = writeToExcel(combined_dataset, excel_path)
#    	if success:
#    		logger.info("Excel created successfully: " + excel_path)
#	        print "Excel created successfully: " + excel_path
#    	else:
#	        logger.error("Excel export failed")
#	
#    except Exception as e:
#	    logger.error("Excel export error: " + str(e))
#	    print "Excel export error: " + str(e)    
#    

def processUsageVariance():

    logger = system.util.getLogger("Usage Variance Logs")
    logger.info("Usage Variance processing started")
    usage_variance_tag = PLANT_TAG + "/kpi_plant_usage_variance_data"

    try:
        file_date = SimpleDateFormat("dd_MM_yyyy").format(Date())
        #file_date = SimpleDateFormat("dd_MM_yyyy").format(system.date.addDays(system.date.now(), -0)) # For prevs dats

        prev_date = Utility.Date.dateStringFormat(
            system.date.addDays(system.date.now(), -1)
        )

        headers = [
            "Plant", "ProdScheduler", "ActualFinishDate",
            "MaterialNo", "MaterialDesc", "Component",
            "ComponentDesc", "ReqQty", "IssuedQty"
        ]

        if not os.path.isdir(xml_folder):
            logger.error("XML folder not found: " + xml_folder)
            return

        xml_files = sorted([
            f for f in os.listdir(xml_folder)
            if f.startswith("USAGE_VARIANCE_DATA_")
            and f.lower().endswith(".xml")
            and file_date in f
        ])

        records_data = []
        files_with_errors = 0

        for filename in xml_files:
            try:
                filepath = os.path.join(xml_folder, filename)

                if os.path.getsize(filepath) == 0:
                    logger.warn("Empty file: " + filename)
                    continue

                root = ET.parse(filepath).getroot()

                for record in root.findall(".//row"):

                    def get_field(record,name):
                        element = record.find(name)
                        return element.text.strip() if element is not None and element.text else ""

                    plant = get_field(record,"Plant")
                    material = get_field(record,"MaterialNo")

                    if plant != "1009" or not material:
                        continue

                    try:
                        req_qty = float(get_field(record,"ReqQty") or 0)
                        issued_qty = float(get_field(record,"IssuedQty") or 0)
                    except (ValueError, TypeError):
                        logger.warn("Invalid quantity: " + filename)
                        continue

                    actual_finish_date = get_field(record,"ActualFinishDate") or prev_date

                    records_data.append([
                        plant,
                        get_field(record,"ProdScheduler"),
                        actual_finish_date,
                        material,
                        get_field(record,"MaterialDesc"),
                        get_field(record,"Component"),
                        get_field(record,"ComponentDesc"),
                        req_qty,
                        issued_qty
                    ])

            except Exception as e:
                files_with_errors += 1
                logger.error("Error processing " + filename + ": " + str(e))

        records_data.sort(key=lambda row: (row[2], row[3], row[5]))

        dataset = system.dataset.toDataSet(headers, records_data)
        
        # Write data to Excel
#        excel_folder = r"F:\SAP_MIGO"
#        if not os.path.isdir(excel_folder):
#        	os.makedirs(excel_folder)
#        excel_file = os.path.join(excel_folder,"Usage_Variance_" + file_date + ".xlsx")
#        writeToExcel(dataset, excel_file)

#        logger.info(
#            "Usage Variance completed. Files: " + str(len(xml_files))
#            + ", Records: " + str(len(records_data))
#            + ", Errors: " + str(files_with_errors)
#        )

        # Write the dataset to the tag:
        system.tag.writeBlocking(usage_variance_tag,[dataset])

    except Exception as e:
        logger.error("Usage Variance failed: " + str(e))