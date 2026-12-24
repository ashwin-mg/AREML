######################################################################################
#modified by -  Mohan,18-05-2026 14 : 00
#Modified - Removed unnessary logs 
######################################################################################
#def send_status(line, time, roaster_list):
#	import system
#	import json
#	logger = system.util.getLogger("DowntimeNotifier")
#	for recipient in roaster_list:
#		
#		payload  = {
#				    "message": {
#				        "channel": "WABA",
#				        "content": {
#				            "preview_url": False,
#				            "type": "TEMPLATE",
#				            "template": {
#				                "templateId": "downtime_test",
#				                "parameterValues": {
#				                    "0": str(line),
#				                    "1": str(time)
#				                },
#				                "headerTitle": "{{1}}"
#				            },
#				            "shorten_url": True
#				        },
#				        "recipient": {
#				            "to": recipient,
#				            "recipient_type": "individual",
#				            "reference": {
#				                "cust_ref": "Some Customer Ref",
#				                "messageTag1": "Message Tag Val1",
#				                "conversationId": "Some Optional Conversation ID"
#				            }
#				        },
#				        "sender": {
#				            "from": "918712418882"
#				        },
#				        "preferences": {
#				            "webHookDNId": "1001"
#				        }
#				    },
#				    "metaData": {
#				        "version": "v1.0.9"
#				    }
#				}
#		url = "https://rcmapi.instaalerts.zone/services/rcm/sendMessage"  
#		api_key = "HVuIi17caGEBBHbdbXZ2UA=="
#		phone_number = "918712418882"
#		headers = {
#		    "Content-Type": "application/json; charset=utf-8",
#		    "Authentication": "Bearer " + api_key
#		}
#		payload_json = json.dumps(payload)
#		try:
#			client = system.net.httpClient()
#			client.post(url, headers = headers, data = payload)
#		except:
#			import sys
#			logger.error("send_status: Failed to send message to '{}' — {}".format(recipient, str(sys.exc_info())))
######################################################################################
#modified by -  Mohan,06-07-2026 17:30 
#Modified -  ADDED LATENCNY CHECK
######################################################################################
def send_status(line, time, roaster_list):
    import system
    import json
    import sys

    logger = system.util.getLogger("DowntimeNotifier")

    overallStart = system.date.now()

    url = "https://rcmapi.instaalerts.zone/services/rcm/sendMessage"
    api_key = "HVuIi17caGEBBHbdbXZ2UA=="

    headers = {
        "Content-Type": "application/json; charset=utf-8",
        "Authentication": "Bearer " + api_key
    }

    client = system.net.httpClient()

    totalCount = len(roaster_list)
    successCount = 0

    for recipient in roaster_list:

        payload = {
            "message": {
                "channel": "WABA",
                "content": {
                    "preview_url": False,
                    "type": "TEMPLATE",
                    "template": {
                        "templateId": "downtime_test",
                        "parameterValues": {
                            "0": str(line),
                            "1": str(time)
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

        try:
            response = client.post(
                url,
                headers=headers,
                data=payload
            )

            if response.getStatusCode() == 200:
                successCount += 1

        except:
            logger.error(
                "send_status: Failed to send message to '{}' - {}".format(
                    recipient,
                    str(sys.exc_info())
                )
            )

    # Total latency
    overallEnd = system.date.now()
    totalLatency = system.date.millisBetween(overallStart, overallEnd)
    totalLatencySec = totalLatency/1000.0

    # Delivery Percentage
    if totalCount > 0:
        deliveryPercentage = round((successCount * 100.0) / totalCount, 2)
    else:
        deliveryPercentage = 0.0

    try:
        system.tag.writeBlocking(
            [
                "[Software_Health_Monitoring]L5-Application_Monitoring/Mtalkz_Latency",
                "[Software_Health_Monitoring]L5-Application_Monitoring/Notification_Delivery"
            ],
            [
                totalLatencySec,
                deliveryPercentage
            ]
        )

        logger.info(
            "Total Latency: {} ms | Delivery: {}% ({}/{})".format(
                totalLatencySec,
                deliveryPercentage,
                successCount,
                totalCount
            )
        )

    except:
        logger.error(
            "Failed to write tags - {}".format(str(sys.exc_info()))
        )