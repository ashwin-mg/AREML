def handleTimerEvent():
	url = "https://argcfof.amararaja.com/data/api/v1/systemPerformance/threads"
	 
	logger = system.util.getLogger("ThreadMonitor")
	 
	try:
	 
	    client = system.net.httpClient()
	 
	    response = client.get(url)
	 
	    if response.good:
	 
	        data = response.json
	 
	        running = data.get("running", 0)
	        waiting = data.get("waiting", 0)
	        timedWaiting = data.get("timedWaiting", 0)
	        blocked = data.get("blocked", 0)
	 
	        # Calculate total threads
	        totalThreads = (
	            running +
	            waiting +
	            timedWaiting +
	            blocked
	        )
	 
	        # Write total to tag
	        result = system.tag.writeBlocking(
	            ["[Software_Health_Monitoring]Perspective/Threads"],
	            [totalThreads]
	        )
	 
#	        logger.info(
#	            "Perspective Total Threads: %d" % totalThreads
#	        )
	 
	    else:
	 
	        logger.error(
	            "Thread API failed. Status: %s, Response: %s" %
	            (response.statusCode, response.text)
	        )
	 
	except Exception as e:
	 
	    logger.error(
	        "Error getting Perspective thread count: %s" % str(e)
	    )