def handleTimerEvent():
	url = "https://argcfof.amararaja.com/data/perspective/api/v1/sessions"
	
	logger = system.util.getLogger("PerspectiveSessionMonitor")
	 
	try:
	 
	    client = system.net.httpClient()
	 
	    response = client.get(
	        url,
	        params={
	            "limit": -1,
	            "offset": 0
	        }
	    )
	 
	    
	    if response.good:
	 
	        data = response.json
	    
	 
	        # Number of active sessions returned by API
	        sessions = data.get("items", [])
	        sessionCount = len(sessions)
	 
	        # Write count to Ignition tag
	        system.tag.writeBlocking(
	            ["[Software_Health_Monitoring]Perspective/Sessions"],
	            [sessionCount]
	        )
	 
#	        logger.info(
#	            "Active Perspective Sessions: %d" % sessionCount
#	        )
	 
	    else:
	 
	        logger.error(
	            "Perspective API failed. Status: %s" %
	            response.statusCode
	        )
	 
	except Exception as e:
	 
	    logger.error(
	        "Error while getting Perspective sessions: %s" % str(e)
	    )