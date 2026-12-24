SELECT 
    SUM(rt.RejectionCount) AS CurrentShiftTotal,
    CASE 
        WHEN rt.RejectType = 'Plates' THEN rt.FaultCode 
        ELSE rt.RejectType 
    END AS RejectType
FROM [AREML].[dbo].[RejectionTracker] rt
INNER JOIN [AREML].[dbo].[Line] L 
    ON rt.LineKey = L.LineKey
WHERE 
    L.LineID = :lineid
    AND rt.[date] >= cast(:shiftStart as date)
    AND rt.[date] < cast(:shiftEnd  as date) 
    AND (
	    :shift = ''
	    OR :shift IS NULL
	    OR rt.Shift IN (
	        SELECT TRIM(value)
	        FROM STRING_SPLIT(:shift, ',')
	    	)
	)
GROUP BY 
    CASE 
        WHEN rt.RejectType = 'Plates' THEN rt.FaultCode 
        ELSE rt.RejectType 
    END;
