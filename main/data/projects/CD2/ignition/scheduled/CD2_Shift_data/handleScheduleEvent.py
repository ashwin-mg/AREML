def handleScheduleEvent():
	date = system.date.addHours(system.date.now(), -4)
	prod = CD2.Get.Production(date,shift=True)
	shiftDetails = Utility.Date.shift_CD2(date)
#	prod.shift = shiftDetails.get('ShiftName')
#	prod.start_date = shiftDetails.get('StartDateTime')
#	prod.end_date = shiftDetails.get('EndDateTime')
	prod.write_to_tag_shift()
