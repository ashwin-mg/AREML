def handleTimerEvent():
	from CD2.Get import Production
	try:
	    obj = Production(system.date.now())
	    obj.write_machine_status_times()
	except Exception as e:
	    system.util.getLogger("CD2_TIMER").error(str(e))