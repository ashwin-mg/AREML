import sys
#### Call this from Gateway timer script 
#equipment= 'catcher'
#lines = 4
#ABD2.Pasting.Get.getDowntime(equipment,lines)


#####################################################################################################################
# Author: Avin kumar
# Timestamp: 15/09/2026
# Modified By:  
#Timestamp : 
# Description: Script Fetches the downtime and inserts the downtime into the downtimetracking screen
#####################################################################################################################

def getDowntime(equipment,lines):
	'''
	Equipment is Process name
	'''
	print system.date.now()
	logger = system.util.getLogger('Downtimes Capturing')
	path = '[default]Edge Nodes/AREML/Shift[0,2]'
	shift_start_time = system.tag.readBlocking([path])[0].value

	try:
		
		key_list = system.db.execQuery('KPI/BreakdownTracker/Get_Equipment_Dt', {'equipment': equipment})
		equipment_key = key_list[0]['equipmentKey']
		section_key = key_list[0]['sectionKey']
		subsection_key = key_list[0]['subsectionKey']
		linedatapath = 'KPI/Get/Get_LineKey_Using_LineName_Sec_SubSec'
		for line in range(1, lines + 1):
			lineName = 'Line '+str(line)
			params ={"LineName" :lineName,
					 "SectionKey" :section_key,
					 "SubSectionKey" :subsection_key
					}
			line_key = system.db.execScalar(linedatapath, params)
			
			maxid_params = {'linekey': line_key,
							'equipmentkey': equipment_key}
			max_id = system.db.execQuery('PlatePrep/Downtime/Get_Max_SourceID',maxid_params)[0][0]
			print lineName,max_id
			opendowntime_params = {'maxid': max_id,
								   'equipment':equipment,
								   'lineno':lineName}
			data  = system.db.execQuery('PlatePrep/Downtime/Get_Open_Downtime', opendowntime_params)
			if not data:
				continue
			#  Insert query to downtime Tracker 
			for row in data:
				shift =  Utility.Date.shift(row['DowntimeStart'])['ShiftName']
				SourceId = row['ID']
				itemcode = row['ItemCode']
				starttime = row['DowntimeStart']
				endtime = row['DowntimeEnd']
				std_cycle_time = 100                        #default
				system.db.execUpdate(
					project='AREML',
					path='KPI/BreakdownTracker/Insert_Data',
					parameters={
						"Sectionkey"   : section_key,
						"SubsecKey"    : subsection_key,
						"LineKey"      : line_key,
						"EquipmentKey" : equipment_key,
						"StartTime"    : starttime,
						"EndTime"      : endtime,
						"Shift"        : shift,
						"ItemCode"     : itemcode,
						"StdCycleTime" : std_cycle_time,
						"SourceId"     : SourceId
					},
					getKey=True
				)
			print ('Downtime Inserted Successfully')
#			#### Print the data of insertion ####
#			headers = list(data.getColumnNames())
#			print 'Headers:'
#			print headers
#			for row in data:
#				shift =  Utility.Date.shift(row['DowntimeStart'])['ShiftName']
#				date = row['Date']
#				itemcode = row['ItemCode']
#				starttime = row['DowntimeStart']
#				endtime = row['DowntimeEnd']
#				std_cycle_time = 100 #default
#				print section_key,subsection_key,line_key,equipment_key,date,shift,starttime,endtime,itemcode,std_cycle_time
			
			line += 1	
		print system.date.now()
	except:
		print("getDowntime failed")
		

## -------------------------------------------------------------------------------------------------------------------------------- ##
# Author: Avin kumar
# Timestamp: 24/09/2026
# Modified By:  
#Timestamp : 
# Description: Script for getting deviations by production
#####################################################################################################################

def get_deviations(shiftDate, line, shift, tablename ,processName = 'Catcher'):
	#####################################################
	# Parameters:
	#       shiftDate = Shift starting date 
	#		line = line name
	#		shift = shift name 
	#		processName = 'Catcher'
	#		tablename = 'ABD2_BW*'
	#####################################################

    linekey =  system.db.execScalar('KPI/Get/Get_Linekey', 
    								parameters = {"entitykey":tablename}) 				
    results = []
    
    recipeParams = {
        "line": line,
        "startDate": shiftDate,
        "shift": shift,
        "processName": processName
    }

    recipes = system.db.execQuery(
        "PlatePrep/Get_Recipes",
        recipeParams
    )
    
    for row in recipes:
        recipeType = row["Running_Type"]

#        print recipeType,linekey
        masterParams = {
            "recipetype": recipeType,
            "linekey": linekey
        }

        masterResult = system.db.execQuery(
            "PlatePrep/Get_Std_PPM",
            masterParams
        )
#        print masterResult[0][0] ,masterResult[0][1] 
        #print masterResult[1][0] ,masterResult[1][1]

        # No master data found
        if masterResult is None or len(masterResult) == 0:
            results.append({
                "Recipe_Type": recipeType,
                "MaxStdCycleTime": None,
                "Deviation_GT_10": 0,
                "Deviation_5_TO_10": 0,
                "Total_Deviation_Count": 0
            })
            continue

        maxStdPPM = masterResult[0]["maxvalue"]
#        print maxStdPPM

        deviationParams = {
            "recipetype": recipeType,
            "line": line,
            "startDate": shiftDate,
            "shift": shift,
            "processName": processName,
            "maxStdPPM": maxStdPPM
        }

        deviationResult = system.db.execQuery(
            "PlatePrep/Get_DeviationCounts",
            deviationParams
        )
#        print recipeType,line,shiftDate,shift,processName,maxStdPPM

        if deviationResult is not None and len(deviationResult) > 0:
            deviation = deviationResult[0]
            results.append({
                "Recipe_Type": recipeType,
                "MaxStdCycleTime": maxStdPPM,
                "Deviation_GT_10": deviation["Deviation_GT_10"],
                "Deviation_5_TO_10": deviation["Deviation_5_TO_10"],
                "Total_Deviation_Count": deviation["Total_Deviation_Count"]
            })
    return results		