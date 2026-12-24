#Date manipulations
currentDateTime = system.date.now()
fiveMinInterval = system.date.addMinutes(currentDateTime, -5)

#Date formats
dateFormat = 'yyyy-MM-dd'
dateTime = 'yyyy-MM-dd HH:mm:ss'

def currnetShift():
	"""
	definition: This function will return the current shift details based on the current time stamp
	returns: {'ShiftID':'I', 'ShiftName':'A', 'StartTime':'2024-06-24 00:00:00', 'EndTime':'2024-06-24 08:00:00'}	
	"""
	path = 'Utility/getCurrentShift'
	query = system.db.execQuery(path)
	shiftID, shiftName, startDateTime, endDateTime = query[0]
	
	return {'ShiftID':shiftID, 'ShiftName':shiftName, 'StartDateTime':startDateTime, 'EndDateTime':endDateTime}
################Function for new start and end time for DAQ server:Author - Mohan,2026-04-13 15:59:00.000############
def shift(dateTime):
	"""
	definition: This function will return the shift details for the date provided
	returns: {'ShiftID':'I', 'ShiftName':'A', 'StartTime':'2024-06-24 00:00:00', 'EndTime':'2024-06-24 08:00:00'}	
	"""
	path = 'Utility/getShift'
	params = {'datetime': parseDate(dateTime)}
	query = system.db.execQuery(path, params)
	shiftID, shiftName, startDateTime, endDateTime = query[0]
	
	return {'ShiftID':shiftID, 'ShiftName':shiftName, 'StartDateTime':startDateTime, 'EndDateTime':endDateTime}
###########################################################	
	
def dateStringFormat(date):
	"""
    definition: This function returns the input date formatted as 'yyyy-MM-dd'.
    Returns: str: A string representation of the date in 'yyyy-MM-dd' format.
	"""
	
	return system.date.format(date, dateFormat)
###########################################################
def datetimeStringFormat(date):
	"""
    definition: This function returns the input date formatted as 'yyyy-MM-dd HH:mm:ss'.
    Returns: str: A string representation of the date in 'yyyy-MM-dd HH:mm:ss' format.
	"""
	date = system.date.parse(date)
	return system.date.format(date, dateTime)
###########################################################	
def parseDate(strDate):
	"""
    definition: This function parse datetime.
    Returns: date datatype.
	"""
	return system.date.parse(strDate)
	
###########################################################
def getRoasterShift():
	"""
	"""
	shift = Utility.Date.currnetShift()
	name = shift['ShiftName']
	if name =='A':
		return'MS'
	elif name =='B':
		return 'AS'
	elif name =='C':
		return 'NS'
		
def shift_CD2(dateTime):
	"""
	definition: This function will return the shift details for the date provided
	returns: {'ShiftID':'I', 'ShiftName':'A', 'StartTime':'2024-06-24 00:00:00', 'EndTime':'2024-06-24 08:00:00'}	
	"""
	path = 'Utility/getShift_CD2'
	params = {'datetime': parseDate(dateTime)}
	query = system.db.execQuery(path, params)
	shiftID, shiftName, startDateTime, endDateTime = query[0]
	
	return {'ShiftID':shiftID, 'ShiftName':shiftName, 'StartDateTime':startDateTime, 'EndDateTime':endDateTime}
	
###########################################################	