# -------------------------------------------------------
#  UNION ALL TABLES - Callable Function
# -------------------------------------------------------

def union_all_tables():
	from java.lang import String
	import system

	# -----------------------------------------
	# 1. Table list
	# -----------------------------------------
#	g_table_list = [
#		"M110T01_25_91", "M150T02_28_92", "M150T03_23_112", "M150T04_25_88",
#		"M150T05_25_89", "M150T06_25_90", "M150T07_25_111", "M150T08_28_121",
#		"M150T09_27_122", "M200T01_27_72", "M220T01_28_70", "M275T01_24_87",
#		"M275T02_28_117", "M275T04_28_115", "M275T05_24_93", "M275T06_28_106",
#		"M280T01_26_118", "M280T02_27_71", "M350T01_24_78", "M350T02_25_105",
#		"M350T05_24_94", "M350T06_28_107", "M350T07_28_109", "M350T08_24_75",
#		"M350T09_26_46", "M350T10_26_47", "M350T11_23_95", "M350T12_27_73",
#		"M350T13_25_84", "M350T14_27_61", "M450T03_24_81", "M450T04_23_98",
#		"M450T05_23_97", "M450T06_23_100", "M450T07_28_116", "M450T08_27_64",
#		"M450T09_25_99", "M450T10_27_80", "M450T11_25_96", "M450T12_27_79",
#		"M450T13_27_65", "M460T01_28_102", "M460T04_26_49", "M500T01_24_31",
#		"M500T02_24_63", "M500T01_27_74", "M550T01_25_83", "M650T02_23_38",
#		"M650T03_24_50", "M650T04_23_40", "M650T05_23_41", "M650T06_23_42",
#		"M650T07_24_44", "M650T08_25_51", "M650T09_26_52", "M650T10_25_53",
#		"M650T11_26_54", "M650T12_26_57", "M650T13_26_56", "M650T14_26_58",
#		"M850T03_23_43", "M850T04_25_45", "M850T05_26_55"
#	]
	g_table_list = [
	    "M110T01_25_91", "M150T02_28_92", "M150T03_23_112", "M150T04_25_88",
	    "M150T05_25_89", "M150T06_25_90", "M150T07_25_111", "M150T08_28_121",
	    "M150T09_27_122", "M200T01_27_72", "M220T01_28_70", "M275T01_24_87",
	    "M275T02_28_117", "M275T03_22_86", "M275T04_28_115", "M275T05_24_93",
	    "M275T06_28_106", "M280T01_26_118", "M280T02_27_71", "M350T01_24_78",
	    "M350T02_25_105", "M350T05_24_94", "M350T06_28_107", "M350T07_28_109",
	    "M350T08_24_75", "M350T09_26_46", "M350T10_26_47", "M350T11_23_95",
	    "M350T12_27_73", "M350T13_25_84", "M350T14_27_61", "M350T16_22_114",
	    "M450T03_24_81", "M450T04_23_98", "M450T05_23_97", "M450T06_23_100",
	    "M450T07_28_116", "M450T08_27_64", "M450T09_25_99", "M450T10_27_80",
	    "M450T11_25_96", "M450T12_27_79", "M450T13_27_65", "M450T15_22_113",
	    "M460T01_28_102", "M460T04_26_49", "M500T01_24_31", "M500T02_24_63",
	    "M550T01_25_83", "M550T01_27_74", "M650T02_23_38", "M650T03_24_50",
	    "M650T04_23_40", "M650T05_23_41", "M650T06_23_42", "M650T07_24_44",
	    "M650T08_25_51", "M650T09_26_52", "M650T10_25_53", "M650T11_26_54",
	    "M650T12_26_57", "M650T13_26_56", "M650T14_26_58", "M850T03_23_43",
	    "M850T04_25_45", "M850T05_26_55", "M1000T01_22_32"
	]

	# -----------------------------------------
	# 2. Helper function
	# -----------------------------------------
	def normalizeDataset(ds):
		columnNames = list(ds.getColumnNames())
		rowCount = ds.getRowCount()
		newData = []
		for r in range(rowCount):
			rowData = []
			for c in columnNames:
				val = ds.getValueAt(r, c)
				rowData.append("" if val is None else str(val))
			newData.append(rowData)
		return system.dataset.toDataSet(columnNames, newData)

	# -----------------------------------------
	# 3. Main logic
	# -----------------------------------------
	queryPath = "CD2/Temp/query_union"
	datasets = []
	allColumns = set()

	for table in g_table_list:
		machine = str(table.split('_')[0])
		try:
			print "Fetching:", table
			ds = system.db.execQuery(queryPath, {'tableName': table, 'machineName': machine})
			if ds is None or ds.getRowCount() == 0:
				print " No data for", table
				continue
			allColumns.update(list(ds.getColumnNames()))
			datasets.append(ds)
		except Exception, e:
			print "Error reading table", table, ":", e

	if not datasets:
		print "️ No datasets combined."
		return None

	# -----------------------------------------
	# 4. Align datasets with all columns
	# -----------------------------------------
	allColumns = list(allColumns)

	# Ensure 'MachineName' is always first
	if 'MachineName' in allColumns:
		allColumns.remove('MachineName')
	allColumns = ['MachineName'] + allColumns

	alignedDatasets = []

	for ds in datasets:
		existingCols = list(ds.getColumnNames())
		newData = []
		for r in range(ds.getRowCount()):
			rowData = []
			for col in allColumns:
				if col in existingCols:
					rowData.append(ds.getValueAt(r, col))
				else:
					rowData.append(None)
			newData.append(rowData)
		aligned = system.dataset.toDataSet(allColumns, newData)
		aligned = normalizeDataset(aligned)
		alignedDatasets.append(aligned)

	# -----------------------------------------
	# 5. Append all aligned datasets
	# -----------------------------------------
	transformed = alignedDatasets[0]
	for ds in alignedDatasets[1:]:
		transformed = system.dataset.appendDataset(transformed, ds)

	print "Final Combined Dataset Created"
	print "Rows:", transformed.getRowCount()
	print "Columns:", list(transformed.getColumnNames())

	return transformed




#
## -------------------------------------------------------
##  UNION ALL TABLES - Callable Function (Dynamic Version)
## -------------------------------------------------------
# Modified By :Avin kumar
## -------------------------------------------------------

def union_all_tables_Trail(tableNames=None):
	from java.lang import String
	import system

	# 1. Table list
	g_table_list = [
	    "M110T01_25_91", "M150T02_28_92", "M150T03_23_112", "M150T04_25_88",
	    "M150T05_25_89", "M150T06_25_90", "M150T07_25_111", "M150T08_28_121",
	    "M150T09_27_122", "M200T01_27_72", "M220T01_28_70", "M275T01_24_87",
	    "M275T02_28_117", "M275T03_22_86", "M275T04_28_115", "M275T05_24_93",
	    "M275T06_28_106", "M280T01_26_118", "M280T02_27_71", "M350T01_24_78",
	    "M350T02_25_105", "M350T05_24_94", "M350T06_28_107", "M350T07_28_109",
	    "M350T08_24_75", "M350T09_26_46", "M350T10_26_47", "M350T11_23_95",
	    "M350T12_27_73", "M350T13_25_84", "M350T14_27_61", "M350T16_22_114",
	    "M450T03_24_81", "M450T04_23_98", "M450T05_23_97", "M450T06_23_100",
	    "M450T07_28_116", "M450T08_27_64", "M450T09_25_99", "M450T10_27_80",
	    "M450T11_25_96", "M450T12_27_79", "M450T13_27_65", "M450T15_22_113",
	    "M460T01_28_102", "M460T04_26_49", "M500T01_24_31", "M500T02_24_63",
	    "M550T01_25_83", "M550T01_27_74", "M650T02_23_38", "M650T03_24_50",
	    "M650T04_23_40", "M650T05_23_41", "M650T06_23_42", "M650T07_24_44",
	    "M650T08_25_51", "M650T09_26_52", "M650T10_25_53", "M650T11_26_54",
	    "M650T12_26_57", "M650T13_26_56", "M650T14_26_58", "M850T03_23_43",
	    "M850T04_25_45", "M850T05_26_55", "M1000T01_22_32"
	]

	# -----------------------------------------
	# 2. Helper function
	# -----------------------------------------
	def normalizeDataset(ds):
		columnNames = list(ds.getColumnNames())
		rowCount = ds.getRowCount()
		newData = []
		for r in range(rowCount):
			rowData = []
			for c in columnNames:
				val = ds.getValueAt(r, c)
				rowData.append("" if val is None else str(val))
			newData.append(rowData)
		return system.dataset.toDataSet(columnNames, newData)
		
	if tableNames is None:
		finalTableList = g_table_list
	else:
		# If single string passed, convert to list
		if isinstance(tableNames, basestring):
			finalTableList = [tableNames]
		else:
			finalTableList = tableNames

	queryPath = "CD2/Temp/query_union"
	datasets = []
	allColumns = set()

	for table in finalTableList:
		machine = str(table.split('_')[0])
		try:
			print "Fetching:", table
			ds = system.db.execQuery(queryPath, {'tableName': table, 'machineName': machine})
			if ds is None or ds.getRowCount() == 0:
				continue
			allColumns.update(list(ds.getColumnNames()))
			datasets.append(ds)
		except Exception, e:
			print "Error reading table", table, ":", e

	if not datasets:
		print "️ No datasets combined."
		return None

	# -----------------------------------------
	# 4. Align datasets with all columns
	# -----------------------------------------
	allColumns = list(allColumns)

	# Ensure 'MachineName' is always first
	if 'MachineName' in allColumns:
		allColumns.remove('MachineName')
	allColumns = ['MachineName'] + allColumns

	alignedDatasets = []

	for ds in datasets:
		existingCols = list(ds.getColumnNames())
		newData = []
		for r in range(ds.getRowCount()):
			rowData = []
			for col in allColumns:
				if col in existingCols:
					rowData.append(ds.getValueAt(r, col))
				else:
					rowData.append(None)
			newData.append(rowData)
		aligned = system.dataset.toDataSet(allColumns, newData)
		aligned = normalizeDataset(aligned)
		alignedDatasets.append(aligned)

	# -----------------------------------------
	# 5. Append all aligned datasets
	# -----------------------------------------
	transformed = alignedDatasets[0]
	for ds in alignedDatasets[1:]:
		transformed = system.dataset.appendDataset(transformed, ds)

	print "Final Combined Dataset Created"
	print "Rows:", transformed.getRowCount()
	print "Columns:", list(transformed.getColumnNames())

	return transformed


#
## -------------------------------------------------------
##  UNION ALL TABLES - Callable Function (Dynamic Version)
## -------------------------------------------------------
#
#def union_all_tables_2(table_list):
#	from java.lang import String
#	import system
#
#	if not table_list or len(table_list) == 0:
#		print "⚠️ No table names provided."
#		return None
#
#	# -----------------------------------------
#	# 1. Helper function
#	# -----------------------------------------
#	def normalizeDataset(ds):
#		columnNames = list(ds.getColumnNames())
#		rowCount = ds.getRowCount()
#		newData = []
#		for r in range(rowCount):
#			rowData = []
#			for c in columnNames:
#				val = ds.getValueAt(r, c)
#				rowData.append("" if val is None else str(val))
#			newData.append(rowData)
#		return system.dataset.toDataSet(columnNames, newData)
#
#	# -----------------------------------------
#	# 2. Main logic
#	# -----------------------------------------
#	queryPath = "CD2/Temp/query_union"   # 🔸 Replace with your Named Query path
#	datasets = []
#	allColumns = set()
#
#	for table in table_list:
#		machine = str(table.split('_')[0])
#		try:
#			print "🔹 Fetching:", table
#			ds = system.db.execQuery(queryPath, {'tableName': table, 'machineName': machine})
#			if ds is None or ds.getRowCount() == 0:
#				print "⚠️ No data for", table
#				continue
#			allColumns.update(list(ds.getColumnNames()))
#			datasets.append(ds)
#		except Exception, e:
#			print "❌ Error reading table", table, ":", e
#
#	if not datasets:
#		print "🚫 No datasets combined."
#		return None
#
#	# -----------------------------------------
#	# 3. Align datasets with all columns
#	# -----------------------------------------
#	allColumns = list(allColumns)
#
#	# Ensure 'MachineName' is always first
#	if 'MachineName' in allColumns:
#		allColumns.remove('MachineName')
#	allColumns = ['MachineName'] + allColumns
#
#	alignedDatasets = []
#
#	for ds in datasets:
#		existingCols = list(ds.getColumnNames())
#		newData = []
#		for r in range(ds.getRowCount()):
#			rowData = []
#			for col in allColumns:
#				if col in existingCols:
#					rowData.append(ds.getValueAt(r, col))
#				else:
#					rowData.append(None)
#			newData.append(rowData)
#		aligned = system.dataset.toDataSet(allColumns, newData)
#		aligned = normalizeDataset(aligned)
#		alignedDatasets.append(aligned)
#
#	# -----------------------------------------
#	# 4. Append all aligned datasets
#	# -----------------------------------------
#	transformed = alignedDatasets[0]
#	for ds in alignedDatasets[1:]:
#		transformed = system.dataset.appendDataset(transformed, ds)
#
#	print "✅ Final Combined Dataset Created"
#	print "   Rows:", transformed.getRowCount()
#	print "   Columns:", list(transformed.getColumnNames())
#
#	return transformed

####### Author: Sidharth , Date 12-01-2026 13:59 ########################

def machine_data(machine_id_r, line_id_r):
	'used to return the top 100 records in the table sorted desc'
#	machine_r = '450T-08'
	path = '[default]Edge Nodes/AREML/CD2/P05'
	lines_d = system.tag.browse(path,{'tagType':'UdtInstance'})
	query = 'select top 100 * from ?'
	for line in lines_d:
		line_path = line['fullPath']
		line_id = line['name']
		if line_id_r == line_id:
			machine_d = system.tag.browse(line_path, {'tagType': 'UdtInstance'})
			for machine in machine_d:
				machine_path = machine['fullPath']
				
				table_path= str(machine_path)+'/Parameters.tableName'
				in_use_path = str(machine_path)+'/in_use'
				machine_name_path = str(machine_path)+'/kpi_machine_name'
		#		print table_path
				in_use = system.tag.read(in_use_path).value
				if in_use:
					machine_id = machine['name']
					machine_name = system.tag.read(machine_name_path).value
		#			print machine_name
					if machine_id_r == machine_id:
						table_name =  str(system.tag.read(table_path).value)
						
						query = 'select top 100 * from {} order by time_stamp  desc'.format(table_name)
						result = system.db.runQuery(query,  'CD2')
						return result