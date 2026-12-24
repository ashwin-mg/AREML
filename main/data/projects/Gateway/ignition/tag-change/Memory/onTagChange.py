def onTagChange(initialChange, newValue, previousValue, event, executionCount):
	#def handleTagChange(tagPath, previousValue, currentValue, initialChange, missedEvents):
	    try:
	        cpu_val = float(currentValue.value)   # 0.0 to 1.0
        
	        # Trigger alert only when CPU usage > 90%
	        if cpu_val > 0.7:
	            subject = "Ignition Alert - High CPU Usage"
	            body = (
	                "Warning: Ignition Gateway CPU usage is above 90%.\n"
	                "Current CPU: {:.1f}%\n"
	                "Gateway: {}".format(cpu_val * 100, system.util.getGatewayName())
	            )
            
	            recipients = "Mohan.deepak@axcend.com,  avin@axcend.com"
            
	            system.net.sendEmail(
	                "default",      # SMTP profile name
	                recipients,     # Multiple emails
	                subject,
	                body
	            )
            
	            system.util.getLogger("CPU_Monitor").info(
	                "CPU Alert email sent. CPU = {:.2f}".format(cpu_val)
	            )
            
	    except Exception as e:
	        system.util.getLogger("CPU_Monitor").error("CPU TagChange Error: {}".format(e))