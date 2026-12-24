SELECT SUM(RejectionCount) as count,[PlateType] as platetype FROM RejectionTracker
WHERE LineKey = :linekey 
	--AND LOWER(Station) = LOWER('Catcher') 
	--AND LOWER([PlateType]) = LOWER('POS')
	AND Shift = :shift
	AND CAST([Date] AS DATE) = CAST(:startdate AS DATE) 
GROUP BY 
	[PlateType]