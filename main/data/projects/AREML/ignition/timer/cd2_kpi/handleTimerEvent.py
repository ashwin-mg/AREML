def handleTimerEvent():
	date_time = system.date.now()
	obj = CD2.Get.Production(date_time)
	obj.write_to_tag_rev1()