SELECT * FROM Live_Status
WHERE Line = :line
	AND Section = :section
	AND "Process Name" = :processName
ORDER BY Last_Updated_On DESC