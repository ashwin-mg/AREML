def send_status(line, time, roaster_list, MachineName):
    import system
    import json

    url = "https://rcmapi.instaalerts.zone/services/rcm/sendMessage"
    api_key = "HVuIi17caGEBBHbdbXZ2UA=="

    headers = {
        "Content-Type": "application/json; charset=utf-8",
        "Authentication": "Bearer " + api_key
    }

    client = system.net.httpClient()
    latencyTag = "[Software_Health_Monitoring]L5-Application_Monitoring/CD2_Mtalkz_Latency"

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
                            "0": str(line) + " Machine " + str(MachineName),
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
            payload_json = json.dumps(payload)

            startTime = system.date.now()

            response = client.post(
                url,
                headers=headers,
                data=payload_json
            )

            endTime = system.date.now()

            latency = system.date.millisBetween(startTime, endTime) / 1000.0

            system.tag.writeBlocking([latencyTag], [latency])

        except Exception as e:
            system.util.getLogger("Mtalkz").error(
                "Failed to send message to %s: %s" % (recipient, str(e))
            )


def send_status_up(line, time, roaster_list, MachineName):
    import system
    import json

    url = "https://rcmapi.instaalerts.zone/services/rcm/sendMessage"
    api_key = "HVuIi17caGEBBHbdbXZ2UA=="

    headers = {
        "Content-Type": "application/json; charset=utf-8",
        "Authentication": "Bearer " + api_key
    }

    client = system.net.httpClient()
    latencyTag = "[Software_Health_Monitoring]L5-Application_Monitoring/CD2_Mtalkz_Latency"

    for recipient in roaster_list:
        try:
            payload = {
                "message": {
                    "channel": "WABA",
                    "content": {
                        "preview_url": False,
                        "type": "TEMPLATE",
                        "template": {
                            "templateId": "uptime_test",
                            "parameterValues": {
                                "0": str(line) + " Machine " + str(MachineName),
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

            payload_json = json.dumps(payload)

            startTime = system.date.now()

            response = client.post(
                url,
                headers=headers,
                data=payload_json
            )

            endTime = system.date.now()

            latency = system.date.millisBetween(startTime, endTime) / 1000.0

            system.tag.writeBlocking([latencyTag], [latency])

        except Exception as e:
            system.util.getLogger("Mtalkz").error(
                "Failed to send message to %s: %s" % (recipient, str(e))
            )
def send_status_up_test(line, upTime, downTime, roaster_list, machineName):
    import system
    import json
    import sys
    from java.util import Date

    logger = system.util.getLogger("SendStatus")

    def toIgnitionDate(value, fieldName):
        if value is None:
            raise ValueError("%s is missing" % fieldName)

        # java.util.Date / java.sql.Timestamp
        if isinstance(value, Date):
            return value

        # Timestamp text may arrive in more than one shape, e.g.
        # "2026-09-16 6:21:49 am"  (tag-style, 12hr + am/pm)
        # "2026-09-16 10:46:31.000" (SQL-style, 24hr + fractional seconds)
        if isinstance(value, basestring):
            text = value.strip()
            formats = [
                "yyyy-MM-dd h:mm:ss a",
                "yyyy-MM-dd HH:mm:ss.SSS",
                "yyyy-MM-dd HH:mm:ss"
            ]
            for fmt in formats:
                try:
                    parsed = system.date.parse(text, fmt)
                except:
                    parsed = None
                if parsed is not None:
                    return parsed

            raise ValueError(
                "%s could not be parsed with any known format. Value=%r" %
                (fieldName, value)
            )

        raise TypeError(
            "%s must be a Date or timestamp string. Value=%r, Type=%s" %
            (fieldName, value, value.__class__.__name__)
        )

    try:
#        logger.info(
#            "send_status_up_test raw input | Machine=%s | upTime=%r (type=%s) | downTime=%r (type=%s)" %
#            (machineName, upTime, type(upTime), downTime, type(downTime))
#        )

        upTime = toIgnitionDate(upTime, "upTime")
        downTime = toIgnitionDate(downTime, "downTime")

        uptimeText = system.date.format(upTime, "dd-MM-yyyy HH:mm")
        downTimeText = system.date.format(downTime, "dd-MM-yyyy HH:mm")
        downtimeMinutes = system.date.minutesBetween(downTime, upTime)

        if downtimeMinutes < 0:
            raise ValueError(
                "downTime cannot be later than upTime. "
                "Down=%s, Up=%s" % (downTimeText, uptimeText)
            )

    except:
        logger.error(
            "Unable to prepare uptime message | Machine=%s | upTime=%r (type=%s) | downTime=%r (type=%s) | Error=%s" %
            (machineName, upTime, type(upTime), downTime, type(downTime), str(sys.exc_info()[1]))
        )
        return

    url = "https://rcmapi.instaalerts.zone/services/rcm/sendMessage"

    # Use your valid, securely stored API key here.
    api_key = "HVuIi17caGEBBHbdbXZ2UA=="

    headers = {
        "Content-Type": "application/json; charset=utf-8",
        "Authentication": "Bearer " + api_key
    }

    client = system.net.httpClient()
    latencyTag = "[Software_Health_Monitoring]L5-Application_Monitoring/CD2_Mtalkz_Latency"

    templateId = "uptime_test"
    parameterValues = {
        "0": str(line) + " Machine " + str(machineName),
        "1": uptimeText
    }

    # Use the long-downtime template only at 480 minutes / 8 hours or more.
    if downtimeMinutes >= 480:
        templateId = "uptime_long_downtime"
        parameterValues = {
            "0": str(line) + " Machine " + str(machineName),
            "1": uptimeText,
            "2": downTimeText,
            "3": str(downtimeMinutes)
        }

    for recipient in roaster_list:
        try:
            payload = {
                "message": {
                    "channel": "WABA",
                    "content": {
                        "preview_url": False,
                        "type": "TEMPLATE",
                        "template": {
                            "templateId": templateId,
                            "parameterValues": parameterValues,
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

            requestStart = system.date.now()

#            logger.info(
#                "About to call mTalkz API | Recipient=%s | Machine=%s | Time=%s" %
#                (recipient, machineName, system.date.format(requestStart, "HH:mm:ss.SSS"))
#            )

            response = client.post(
                url,
                headers=headers,
                data=json.dumps(payload)
            )

            requestEnd = system.date.now()

#            logger.info(
#                "mTalkz API call returned | Recipient=%s | Machine=%s | Time=%s" %
#                (recipient, machineName, system.date.format(requestEnd, "HH:mm:ss.SSS"))
#            )
            latency = system.date.millisBetween(requestStart, requestEnd)

            system.tag.writeBlocking([latencyTag], [latency])

            statusCode = response.getStatusCode()
            responseText = response.getText()

#            logger.info(
#                "mTalkz response | Recipient=%s | Template=%s | Status=%s | Response=%s" %
#                (recipient, templateId, statusCode, responseText)
#            )

            if statusCode < 200 or statusCode >= 300:
                logger.error(
                    "mTalkz rejected message | Recipient=%s | Response=%s" %
                    (recipient, responseText)
                )

        except:
            logger.error(
                "Failed to send message | Recipient=%s | Machine=%s | Error=%s" %
                (recipient, machineName, str(sys.exc_info()[1]))
            )