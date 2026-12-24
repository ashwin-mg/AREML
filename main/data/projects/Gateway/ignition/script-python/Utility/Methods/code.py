def error_log(method = '',message=''):
	flag=1
	if flag:
		logger = system.util.getLogger("Logger %s"%str(method))
		
		logger.info(message)
		return method+message
		



def arrayToDataset(data):
 
    if data is None:
        return None
 
    rows = list(data)
 
    if not rows:
        return None
 
    headers = list(rows[0].keys())
    datasetRows = []
 
    for row in rows:
 
        newRow = []
 
        for column in headers:
 
            value = row.get(column)
 
            # Convert ActionDate timestamp to Java Date
            if column == "ActionDate" and value is not None:
                if isinstance(value, (int, long)):
                    value = system.date.fromMillis(value)
 
            newRow.append(value)
 
        datasetRows.append(newRow)
 
    return system.dataset.toDataSet(
        headers,
        datasetRows
    )