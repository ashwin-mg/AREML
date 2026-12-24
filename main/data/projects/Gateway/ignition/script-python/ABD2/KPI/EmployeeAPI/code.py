def getMissingTime():
	url = 'https://argc.thingswise.in/api/metrics/operator_missing_duration'
	now = system.date.now()
	shiftDetails = Utility.Date.shift(now)
	start = shiftDetails.get('StartDateTime')
	start = Utility.Date.datetimeStringFormat(start)
	end = Utility.Date.datetimeStringFormat(now)
	params = {
	'start':start,
	'end':end
	}
	headers = {
	'accept':'application/json'
	}
	res = system.net.httpClient().get(url, headers = headers, params = params)
	return res.getJson()
 