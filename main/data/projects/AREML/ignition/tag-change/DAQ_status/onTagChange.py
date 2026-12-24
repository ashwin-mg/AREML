def onTagChange(initialChange, newValue, previousValue, event, executionCount):
	
	logger = system.util.getLogger('Database Connection')
	from_email = 'anl1@amararaja.com'
	to_email = ['sidharth.v@axcend.com', 'anil.kumar@axcend.com','mohan.deepak@axcend.com', 'akash.sree@axcend.com']
	
	subject = 'Daq Status' 
	
	
	
	body = str(newValue.getValue())
	system.net.sendEmail(
	smtpProfile = "AREM_SMTP",    # SMTP host
	fromAddr = from_email,    # From
	to = to_email, # To list
	subject =subject, # Subject
	body = str(body)                       # Body
	)
	logger.info(str(system.date.now()))