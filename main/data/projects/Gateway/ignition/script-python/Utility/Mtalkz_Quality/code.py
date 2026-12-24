def get_current_shift():
    now = system.date.now()

    hour = system.date.getHour24(now)
    minute = system.date.getMinute(now)

    current_minutes = hour * 60 + minute

    shift_A_start = 6 * 60 + 10
    shift_B_start = 14 * 60 + 10
    shift_C_start = 22 * 60 + 10

    if shift_A_start <= current_minutes < shift_B_start:
        return 'A'
    elif shift_B_start <= current_minutes < shift_C_start:
        return 'B'
    else:
        return 'C'
def is_alert_allowed(line, sectionKey, subSectionKey):
    shift = Utility.Mtalkz_Quality.get_current_shift()

    data = system.db.execQuery(
        "ABD2/Assembly/Check_Downtime_Block",
        {
            "Line": line,
            "Shift": shift,
            'SectionKey' : sectionKey,
            'SubSectionKey' : subSectionKey
        }
    )

    if data:
        print("🚫 Alert Blocked | Line:", line, "| Shift:", shift)
        return False

    return True
#####################################################################################################################
# Author: Mohan Deepak
# Timestamp: 01/04/2026
# Modified By: 
# Description: Function to send a WhatsApp message when DAQ and Traceability are down.
#####################################################################################################################
def send_status(dbname, time,table_name, roaster_list):
	import system
	import json
	roaster_list = ['9307779391', '8891097880','8281069893','6238437880'] 
	
	var = str(time)  + " in " + str(table_name)
	for recipient in roaster_list:
		
		payload  = 	{
	  "message": {
	    "channel": "WABA",
	    "content": {
	      "preview_url": False,
	      "type": "TEMPLATE",
	      "template": {
	        "templateId": "service_monitoring",
	        "parameterValues": {
	          "0": dbname,
	          "1": var
	        },
	        "headerTitle": "{{1}}"
	      },
	      "shorten_url": True
	    },
	    "recipient": {
	      "to": recipient,
	      "recipient_type": "individual",
	      "reference": {
	        "cust_ref": "Some Customer Ref",
	        "messageTag1": "Message Tag Val1",
	        "conversationId": "Some Optional Conversation ID"
	      }
	    },
	    "sender": {
	      "from": "918712418882"
	    },
	    "preferences": {
	      "webHookDNId": "1001"
	    }
	  },
	  "metaData": {
	    "version": "v1.0.9"
	  }
	}
	
		url = "https://rcmapi.instaalerts.zone/services/rcm/sendMessage"  
		api_key = "HVuIi17caGEBBHbdbXZ2UA=="
		phone_number = "918712418882"
		headers = {
		    "Content-Type": "application/json; charset=utf-8",
		    "Authentication": "Bearer " + api_key
		}
		# Convert payload to JSON string
		payload_json = json.dumps(payload)
		client = system.net.httpClient()
		client.post(url, headers = headers, data = payload)  
		

#####################################################################################################################
# Author: Avin kumar
# Timestamp: 01/04/2026
# Modified By: 
# Description: Function fetches data for daq and tracebility and call function mtalkz and Email.
#####################################################################################################################
def database_status(sectionKey, subSectionKey):

    asy_base_tag_path = '[default]Edge Nodes/AREML/ABD2/P02/SEC02/L0{line_no}'
    no_line = 8

    All = ('9894696014', '8919409369', '8292131762','9399966157','6238437880','8281069893','9620245653')
    roaster_tracebility = ('8330950340', '9492077452')
    DAQ_Roaster = ('8639428570', '9703577889', '9573493337')
    Tracebility_CD2 = ('9490400325', '9440650106', '9848858958')
    ABD2_DAQ_and_Tracebility = ('9703333096', '9885217231', '9885498842', '9885182824', '8374268377')

    # ---------------- DAQ CHECK ---------------- #
    for line in range(1, no_line + 1):

        line_tag_path = asy_base_tag_path.format(line_no=line - 1)

        params_path = line_tag_path + "/Parameters.TableName"
        table_name = system.tag.readBlocking([params_path])[0].value

        cdc_table_name = "[cdc].[dbo_" + table_name + "_CT]"

        daq_query_path = "UserManagement/Alerts/Check_table_data"
        daq_data = system.db.execQuery(daq_query_path, {"TableName": cdc_table_name})

        if not daq_data:
            continue

        status = daq_data[0]['status']
        time = daq_data[0]['LastDatetime']

        # ✅ Line-wise validation
        if status.upper() == "DOWN" and Utility.Mtalkz_Quality.is_alert_allowed(line, sectionKey, subSectionKey):

            print("🚨 DAQ DOWN:", table_name, time)

            Utility.Mtalkz_Quality.send_status(
                'DAQS',
                time,
                table_name,
                roaster_list=(All, DAQ_Roaster, ABD2_DAQ_and_Tracebility)
            )

            Utility.Email.sendDBDownAlert(
                'DAQS',
                table_name,
                time,
                'DAQ'
            )

    # ---------------- TRACEABILITY CHECK ---------------- #

    trc_query_path = "UserManagement/Alerts/Check_table_data_tracebility"
    trc_data = system.db.execQuery(trc_query_path)

    if not trc_data:
        return

    time = trc_data[0]['LastDatetime']
    trc_status = trc_data[0]['status']

    print('Traceability Status:', trc_status)

    # ✅ NO downtime validation here (Option 1)
    if trc_status.upper() == "DOWN":

        print("🚨 TRACEABILITY DOWN:", time)

        Utility.Mtalkz_Quality.send_status(
            'Traceability',
            time,
            'Assembly_New',
            roaster_list=(roaster_tracebility, All)
        )

        Utility.Email.sendDBDownAlert(
            'Traceability',
            'Assembly_New',
            time,
            'TRACEABILITY'
        )