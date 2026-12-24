from javax.xml.parsers import DocumentBuilderFactory
from java.io import File, FileOutputStream
import os
import datetime
from xml.dom import minidom
from org.apache.poi.xssf.usermodel import XSSFWorkbook
from org.apache.poi.ss.usermodel import CellStyle

#g_section_materials={
#                "SEC01": [
#            '10-101-001-00001',
#            '10-101-001-00004',
#            '10-104-001-00007',
#            '10-104-003-00002',
#            '10-104-003-00004'
#        ]  ,   "SEC02": ['10-101-001-00007', '10-104-001-00016']
#    }

g_section_materials={
                "SEC01": [
            '10-101-001-00001',
            '10-101-001-00004',
            '10-101-004-00001',
            '10-104-001-00004',
            '10-104-001-00007',
            '10-104-001-00017',
            '10-104-003-00002',
            '10-104-003-00004'
        ]  ,   "SEC02": ['10-104-001-00016']
    }

def get_lead_consumption_old(material_number = '10-101-001-00001',folder_path = "D:\AREML\sftp"):
	kpi_plant_path = '[default]Edge Nodes/AREML/ABD2/P02/kpi_plant_lead_consumption'
	kpi_plant_path_shift = '[default]Edge Nodes_Shift/AREML_Shift/ABD2/P02/kpi_plant_lead_consumption'
	prod_cons = 0.0 
	prod_reversed = 0.0 
	for filename in os.listdir(folder_path):
		
		if filename.endswith('.xml') :
			file_path = os.path.join(folder_path, filename)
			ctime = os.path.getctime(file_path)
			ct_date = datetime.datetime.fromtimestamp(ctime).date()
			today = datetime.datetime.today().date()
			if ct_date == today:
				
				builder_factory = DocumentBuilderFactory.newInstance()
				builder = builder_factory.newDocumentBuilder()
				
				# Parse the XML file
				file = File(file_path)
				document = builder.parse(file)
				
				# Access the root element
				root = document.getDocumentElement()
				xml_data = root.getElementsByTagName("E1MBXYI")
				for i in range(xml_data.getLength()):
				  xml = xml_data.item(i)
				  material = xml.getElementsByTagName('MATNR').item(0).textContent
				  branch = xml.getElementsByTagName('WERKS').item(0).textContent
				  value = xml.getElementsByTagName('DMBTR').item(0).textContent
				  quantity = xml.getElementsByTagName('ERFMG').item(0).textContent
				  prod = xml.getElementsByTagName('BWART').item(0).textContent
				  prod_no = xml.getElementsByTagName('AUFNR').item(0).textContent
				  uom = xml.getElementsByTagName('ERFME').item(0).textContent
				  if str(material) == '10-101-001-00001':
#				  	print filename
				  	if int(prod) == 261:
#				  		print 'val', float(quantity)
				  		prod_cons+=float(quantity)
#				  		print prod_cons
				  	elif int(prod) == 262:
#				  		print 'rever',float(quantity)
				  		prod_reverse+=float(quantity)
				  	else:
				  		pass
#				print material
#				print branch, prod
#				print 'val',value
#				print 'quant',quantity
#				print uom
#				print '_____________________'
	lead_consumed = prod_cons - prod_reversed
	lead_consumed = round(lead_consumed, 2)
#	print 'consumed', prod_cons
#	print 'reversed', prod_reversed
#	print 'over', prod_cons-prod_reversed
	prod_obj = ABD2.KPI.Put.Production(system.date.now())
	prod_obj.Put_PlantLeadConsumption(lead_consumed)
	system.tag.writeBlocking([kpi_plant_path,kpi_plant_path_shift],[lead_consumed, lead_consumed])
	return lead_consumed, str(uom)



def get_lead_consumption_onlyPlant(material_numbers=[
    '10-101-001-00001', '10-101-001-00004', '10-104-001-00007',
    '10-104-003-00002', '10-104-003-00004', '10-104-001-00016','10-101-001-00007'], folder_path="F:\SAP_MIGO"):
	
	kpi_plant_path = '[default]Edge Nodes/AREML/ABD2/P02/kpi_plant_lead_consumption'
	today = datetime.datetime.today().date()#datetime.date(2025, 7, 9)#
	material_data = {mat: {"consumed": 0.0, "reversed": 0.0} for mat in material_numbers}
	
	for filename in os.listdir(folder_path):
	    if filename.endswith('.xml'):
	        file_path = os.path.join(folder_path, filename)
	        ctime = os.path.getctime(file_path)
	        ct_date = datetime.datetime.fromtimestamp(ctime).date()
	        if ct_date==today:
	            builder_factory = DocumentBuilderFactory.newInstance()
	            builder = builder_factory.newDocumentBuilder()
	            file = File(file_path)
	            document = builder.parse(file)
	            root = document.getDocumentElement()
	            xml_data = root.getElementsByTagName("E1MBXYI")
	
	            for i in range(xml_data.getLength()):
	                xml = xml_data.item(i)
	                material = xml.getElementsByTagName('MATNR').item(0).textContent.strip()
	                value = xml.getElementsByTagName('DMBTR').item(0).textContent
	                quantity = xml.getElementsByTagName('ERFMG').item(0).textContent
	                prod = xml.getElementsByTagName('BWART').item(0).textContent
	                uom = xml.getElementsByTagName('ERFME').item(0).textContent
	
	                if material in material_numbers:
	                    if int(prod) == 261:
	                        material_data[material]["consumed"] += float(quantity)
#	                        print "Consumed | Material:", material, "| Quantity:", quantity
	                    elif int(prod) == 262:
	                        material_data[material]["reversed"] += float(quantity)
#	                        print "Reversed | Material:", material, "| Quantity:", quantity
	
	# Final lead consumption per material
	final_result = {}
	total_consumed = 0.0
	for mat, vals in material_data.items():
	    net = vals["consumed"] - vals["reversed"]
	    net = round(net, 2)
	    final_result[mat] = net
	    total_consumed += net
	
	total_consumed = round(total_consumed, 2)
	
	# Optional: write to tags
	prod_obj = ABD2.KPI.Put.Production(system.date.now())
	prod_obj.Put_PlantLeadConsumption(total_consumed)
	system.tag.writeBlocking(kpi_plant_path, total_consumed)
	
	return final_result, total_consumed  # Optionally return uom if needed

#def get_lead_consumption(g_section_materials=g_section_materials,
#                         folder_path = r"\\Arsrva001\fof\SAP_MIGO"):
#	# ✅ Plant-level tag
#	kpi_plant_path = '[default]Edge Nodes/AREML/ABD2/P02/kpi_plant_lead_consumption'
#	kpi_plant_path_shift = '[default]Edge Nodes_Shift/AREML_Shift/ABD2/P02/kpi_plant_lead_consumption' # added by SAK 11/02 
#	today = datetime.datetime.today().date()#datetime.date(2025, 7, 9)#
#	
#	# 🔹 Initialize the tracking dict:
#	# Format: { "SEC01": {material: {"consumed": x, "reversed": y}, ...}, ... }
#	section_data = {}
#	for sec, mats in g_section_materials.items():
#	    section_data[sec] = {mat: {"consumed": 0.0, "reversed": 0.0} for mat in mats}
#	
#	# --- FILE READING LOOP ---
#	for filename in os.listdir(folder_path):
#	    if filename.endswith('.xml'):
#	        file_path = os.path.join(folder_path, filename)
#	        ctime = os.path.getctime(file_path)
#	        ct_date = datetime.datetime.fromtimestamp(ctime).date()
#	
#	        if ct_date == today:
#	            builder_factory = DocumentBuilderFactory.newInstance()
#	            builder = builder_factory.newDocumentBuilder()
#	            file = File(file_path)
#	            document = builder.parse(file)
#	            root = document.getDocumentElement()
#	            xml_data = root.getElementsByTagName("E1MBXYI")
#	
#	            for i in range(xml_data.getLength()):
#	                xml = xml_data.item(i)
#	                material = xml.getElementsByTagName('MATNR').item(0).textContent.strip()
#	                quantity = xml.getElementsByTagName('ERFMG').item(0).textContent
#	                prod = xml.getElementsByTagName('BWART').item(0).textContent
#	                
#	                # 🔹 Find which section the material belongs to
#	                for sec, mats in g_section_materials.items():
#	                    if material in mats:
#	                        if int(prod) == 261:  # Consumption
#	                            section_data[sec][material]["consumed"] += float(quantity)
#	                            print "Consumed | Section:", sec, "| Material:", material, "| Qty:", quantity
#	                        elif int(prod) == 262:  # Reversal
#	                            section_data[sec][material]["reversed"] += float(quantity)
#	                            print "Reversed | Section:", sec, "| Material:", material, "| Qty:", quantity
#	                        break  # Stop searching sections once a match found
#	
#	# --- CALCULATE NET RESULTS ---
#	section_totals = {}  # Net total per section
#	total_consumed = 0.0
#	
#	for sec, mats in section_data.items():
#	    sec_total = 0.0
#	    for mat, vals in mats.items():
#	        net = round(vals["consumed"] - vals["reversed"], 2)
#	        sec_total += net
#	    section_totals[sec] = round(sec_total, 2)
#	    total_consumed += sec_total
#	
#	total_consumed = round(total_consumed, 2)
#	
#	# --- WRITE TO IGNITION TAGS ---
#	# 🔹 Write section totals to individual section tags
#	for sec, total in section_totals.items():
#	    sec_tag_path = '[default]Edge Nodes/AREML/ABD2/P02/{sec}/kpi_sec_lead_consumption'.format(sec=sec)
#	    sec_tag_path_shift = '[default]Edge Nodes_Shift/AREML_Shift/ABD2/P02/{sec}/kpi_sec_lead_consumption'.format(sec=sec)  # added by SAK 11/02 
#	    print ''
#	    system.tag.writeBlocking([sec_tag_path,sec_tag_path_shift], [total,total])
#	
#	# 🔹 Write plant total
#	system.tag.writeBlocking([kpi_plant_path,kpi_plant_path_shift], [total_consumed,total_consumed])  # added by SAK 11/02 
#	
#	# (Optional: if you have your Production object)
#	# prod_obj = ABD2.KPI.Put.Production(system.date.now())
#	# prod_obj.Put_PlantLeadConsumption(total_consumed)
#	
#	return section_totals, total_consumed

#def get_lead_consumption(g_section_materials=g_section_materials,folder_path=r"Z:\SAP_MIGO"):
#
#    import os
#    import datetime
#
#    logger = system.util.getLogger("LeadConsumption")
#
#    # ✅ Plant-level tag
#    kpi_plant_path = '[default]Edge Nodes/AREML/ABD2/P02/kpi_plant_lead_consumption'
#    kpi_plant_path_shift = '[default]Edge Nodes_Shift/AREML_Shift/ABD2/P02/kpi_plant_lead_consumption'
#
#    today = datetime.datetime.today().date()
#
##    # --- DEBUGGING ---
##    logger.info("===================================================")
##    logger.info("Lead Consumption Started")
##    logger.info("folder_path = %s" % repr(folder_path))
##    logger.info("isdir = %s" % os.path.isdir(folder_path))
##    logger.info("isfile = %s" % os.path.isfile(folder_path))
##	os.path.exists(folder_path)
#    if not os.path.exists(folder_path):
#        raise Exception("Path does not exist: %s" % folder_path)
#
#    if not os.path.isdir(folder_path):
#        raise Exception("Path is not a directory: %s" % folder_path)
#
#    try:
#        file_list = os.listdir(folder_path)
#        logger.info("Found %d files" % len(file_list))
#    except Exception as e:
#        logger.error("os.listdir failed: %s" % str(e))
#        raise
#
#    # 🔹 Initialize the tracking dict
#    section_data = {}
#    for sec, mats in g_section_materials.items():
#        section_data[sec] = {
#            mat: {"consumed": 0.0, "reversed": 0.0}
#            for mat in mats
#        }
#
#    # --- FILE READING LOOP ---
#    for filename in file_list:
#
#        file_path = os.path.join(folder_path, filename)
#		
#        logger.info("Processing: %s" % file_path)
#
#        try:
#            logger.info("IsFile=%s IsDir=%s" % (
#                os.path.isfile(file_path),
#                os.path.isdir(file_path)
#            ))
#        except:
#            pass
#
#        if not os.path.isfile(file_path):
#            logger.warn("Skipping non-file: %s" % file_path)
#            continue
#
#        if filename.lower().endswith('.xml'):
#
#            try:
#                ctime = os.path.getctime(file_path)
#                ct_date = datetime.datetime.fromtimestamp(ctime).date()
#
#                if ct_date == today:
#
#                    logger.info("Reading XML: %s" % file_path)
#
#                    builder_factory = DocumentBuilderFactory.newInstance()
#                    builder = builder_factory.newDocumentBuilder()
#
#                    file = File(file_path)
#                    document = builder.parse(file)
#
#                    root = document.getDocumentElement()
#                    xml_data = root.getElementsByTagName("E1MBXYI")
#
#                    for i in range(xml_data.getLength()):
#
#                        xml = xml_data.item(i)
#
#                        material = xml.getElementsByTagName('MATNR').item(0).textContent.strip()
#                        quantity = xml.getElementsByTagName('ERFMG').item(0).textContent
#                        prod = xml.getElementsByTagName('BWART').item(0).textContent
#
#                        for sec, mats in g_section_materials.items():
#
#                            if material in mats:
#
#                                if int(prod) == 261:
#                                    section_data[sec][material]["consumed"] += float(quantity)
#
#                                elif int(prod) == 262:
#                                    section_data[sec][material]["reversed"] += float(quantity)
#
#                                break
#
#            except Exception as e:
#                logger.error("Error processing file %s : %s" % (file_path, str(e)))
#                raise
#
#    # --- CALCULATE NET RESULTS ---
#    section_totals = {}
#    total_consumed = 0.0
#
#    for sec, mats in section_data.items():
#
#        sec_total = 0.0
#
#        for mat, vals in mats.items():
#            net = round(vals["consumed"] - vals["reversed"], 2)
#            sec_total += net
#
#        section_totals[sec] = round(sec_total, 2)
#        total_consumed += sec_total
#
#    total_consumed = round(total_consumed, 2)
#
#    # --- WRITE TO IGNITION TAGS ---
#    for sec, total in section_totals.items():
#
#        sec_tag_path = '[default]Edge Nodes/AREML/ABD2/P02/{sec}/kpi_sec_lead_consumption'.format(sec=sec)
#
#        sec_tag_path_shift = '[default]Edge Nodes_Shift/AREML_Shift/ABD2/P02/{sec}/kpi_sec_lead_consumption'.format(sec=sec)
#
#        system.tag.writeBlocking(
#            [sec_tag_path, sec_tag_path_shift],
#            [total, total]
#        )
#
#    system.tag.writeBlocking(
#        [kpi_plant_path, kpi_plant_path_shift],
#        [total_consumed, total_consumed]
#    )
#
#    logger.info("Lead Consumption Completed. Total=%s" % total_consumed)
#
#    return section_totals, total_consumed

from java.io import File, FileInputStream
from javax.xml.parsers import DocumentBuilderFactory
import datetime

def get_lead_consumption(g_section_materials=g_section_materials,
                         folder_path= r"\\Arsrva001\FOF\SAP_MIGO"): #r"\\Arsrva001\FOF\SAP_MIGO" #r"Z:\SAP_MIGO"
    logger = system.util.getLogger("LeadConsumption")

    # Plant-level tags
    kpi_plant_path = '[default]Edge Nodes/AREML/ABD2/P02/kpi_plant_lead_consumption'
    kpi_plant_path_shift = '[default]Edge Nodes_Shift/AREML_Shift/ABD2/P02/kpi_plant_lead_consumption'

    today = datetime.datetime.today().date()

    # --------------------------------------------------
    # Validate Folder
    # --------------------------------------------------
    folder = File(folder_path)
    logger.info(str(folder))

    if not folder.exists():
        raise Exception("Path does not exist: %s" % folder_path)

    if not folder.isDirectory():
        raise Exception("Path is not a directory: %s" % folder_path)

    try:
        file_list = folder.listFiles()

        if file_list is None:
            raise Exception("Unable to list files in %s" % folder_path)

#        logger.info("Found %d files" % len(file_list))

    except Exception as e:
        logger.error("Failed to list directory contents: %s" % str(e))
        raise

    # --------------------------------------------------
    # Initialize tracking dictionary
    # --------------------------------------------------
    section_data = {}

    for sec, mats in g_section_materials.items():

        section_data[sec] = {}

        for mat in mats:
            section_data[sec][mat] = {
                "consumed": 0.0,
                "reversed": 0.0
            }

    # --------------------------------------------------
    # Process XML Files
    # --------------------------------------------------
    for file in file_list:

        try:

            if not file.isFile():
                logger.warn("Skipping non-file: %s" % file.getAbsolutePath())
                continue

            filename = file.getName()
            file_path = file.getAbsolutePath()

#            logger.info("Processing: %s" % file_path)

            if not filename.lower().endswith(".xml"):
                continue

            # Java returns milliseconds
            modified_time = file.lastModified()

            file_date = datetime.datetime.fromtimestamp(
                modified_time / 1000.0
            ).date()

            if file_date != today:
                continue

#            logger.info("Reading XML: %s" % file_path)

            if not file.exists(): 
            	continue 
            if file.length() == 0:
            	continue
            fis = FileInputStream(file)

            try:

                builder_factory = DocumentBuilderFactory.newInstance()
                builder = builder_factory.newDocumentBuilder()

                document = builder.parse(fis)

                root = document.getDocumentElement()

                xml_data = root.getElementsByTagName("E1MBXYI")

                for i in range(xml_data.getLength()):

                    xml = xml_data.item(i)

                    mat_node = xml.getElementsByTagName("MATNR").item(0)
                    qty_node = xml.getElementsByTagName("ERFMG").item(0)
                    bwart_node = xml.getElementsByTagName("BWART").item(0)

                    if mat_node is None or qty_node is None or bwart_node is None:
                        continue
                    print filename    

                    material = mat_node.getTextContent().strip()
                    quantity = float(qty_node.getTextContent())
                    movement = int(bwart_node.getTextContent())
                    print material
                    print quantity
                    print movement

                    for sec, mats in g_section_materials.items():

                        print 'sec',sec,'mats:',mats
                        if material not in mats:
                            continue

                        if movement == 261:
                            section_data[sec][material]["consumed"] += quantity

                        elif movement == 262:
                            section_data[sec][material]["reversed"] += quantity

                        break

            finally:
                fis.close()

        except Exception as e:
            logger.error(
                "Error processing file %s : %s" %
                (file.getAbsolutePath(), str(e))
            )

    # --------------------------------------------------
    # Calculate Totals
    # --------------------------------------------------
    section_totals = {}
    total_consumed = 0.0

    for sec, mats in section_data.items():

        sec_total = 0.0

        for mat, vals in mats.items():

            net = round(
                vals["consumed"] - vals["reversed"],
                2
            )

            sec_total += net

        sec_total = round(sec_total, 2)

        section_totals[sec] = sec_total
        total_consumed += sec_total

    total_consumed = round(total_consumed, 2)

    # --------------------------------------------------
    # Write Section Tags
    # --------------------------------------------------
    for sec, total in section_totals.items():

        sec_tag_path = (
            '[default]Edge Nodes/AREML/ABD2/P02/{sec}/kpi_sec_lead_consumption'
            .format(sec=sec)
        )

        sec_tag_path_shift = (
            '[default]Edge Nodes_Shift/AREML_Shift/ABD2/P02/{sec}/kpi_sec_lead_consumption'
            .format(sec=sec)
        )

        system.tag.writeBlocking(
            [sec_tag_path, sec_tag_path_shift],
            [total, total]
        )

    # --------------------------------------------------
    # Write Plant Total
    # --------------------------------------------------
    system.tag.writeBlocking(
        [kpi_plant_path, kpi_plant_path_shift],
        [total_consumed, total_consumed]
    )

#    logger.info(
#        "Lead Consumption Completed. Total=%s" %
#        total_consumed
#    )

    return section_totals, total_consumed
    
def load_data_to_excel(file_name):
	workbook = XSSFWorkbook()
	sheet = workbook.createSheet("Material Numbers")
	
	# Header row
	header = sheet.createRow(0)
	header.createCell(0).setCellValue("File Name")
	header.createCell(1).setCellValue("Material Number")
	header.createCell(2).setCellValue("Plant")
	header.createCell(3).setCellValue("Cost")
	header.createCell(4).setCellValue("Quantity")
	header.createCell(5).setCellValue("Unit")
	header.createCell(6).setCellValue("Reasone for movement")
	header.createCell(7).setCellValue("Created Date")
	
	folder_path = 'F:\\SAP_MIGO'
	files = [f for f in os.listdir(folder_path) if f.endswith(".xml")]
	rowIndex =1
	for f in files:
		full_path = os.path.join(folder_path,f)
		doc = minidom.parse(full_path)
		matnr_tags = doc.getElementsByTagName("MATNR")
		if matnr_tags.length > 0:
			created_date_unx = os.path.getctime(full_path)
			created_date = datetime.datetime.fromtimestamp(created_date_unx).date()
			material_num = matnr_tags[0].firstChild.nodeValue.strip()
			plant = doc.getElementsByTagName("WERKS")[0].firstChild.nodeValue.strip()
			cost = doc.getElementsByTagName("DMBTR")[0].firstChild.nodeValue.strip()
			quantity = doc.getElementsByTagName("ERFMG")[0].firstChild.nodeValue.strip()
			unit =doc.getElementsByTagName("ERFME")[0].firstChild.nodeValue.strip()
			reasone_for_mov =doc.getElementsByTagName("GRUND")[0].firstChild.nodeValue.strip()
			# Write to Excel row
			row = sheet.createRow(rowIndex)
			row.createCell(0).setCellValue(f)  # File name
			row.createCell(1).setCellValue(material_num)
			row.createCell(2).setCellValue(plant)
			row.createCell(3).setCellValue(cost)
			row.createCell(4).setCellValue(quantity)
			row.createCell(5).setCellValue(unit)
			row.createCell(6).setCellValue(reasone_for_mov)
			row.createCell(7).setCellValue(created_date)
			rowIndex += 1
        else:
            print "MATNR not found in file:", f
	basic_path = r'F:\\'
	output_path = basic_path + file_name + '.xlsx'
	
#	output_path = r 'D:\AmaraRaja (1)\AmaraRaja\SAP_Data\'+ outputpath 'output_material_numbers_new.xlsx'
	out = FileOutputStream(output_path)
	workbook.write(out)
	out.close() 
		
	
