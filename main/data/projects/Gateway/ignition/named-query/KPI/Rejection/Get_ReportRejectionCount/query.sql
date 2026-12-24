SELECT
	-- Total GROUP rejections
	COALESCE(
	SUM(
	    CASE 
	        WHEN UPPER(rt.RejectType) = 'GROUP' 
	        THEN rt.RejectionCount 
	        ELSE 0 
	    END
	    ),
	    0
	) AS GroupRejectionCount,
	
	-- DUF rejections only from station SCT2
	COALESCE(
	SUM(
	    CASE 
	        WHEN UPPER(rt.RejectType) = 'DUF'
	         AND UPPER(rt.station) = 'SCT2'
	        THEN rt.RejectionCount 
	        ELSE 0 
	    END
	    ),
	    0
	) AS Duf_SCT2_RejectionCount,
	
	-- DUF rejections from OTHER stations
	COALESCE(
	SUM(
	    CASE 
	        WHEN UPPER(rt.RejectType) = 'DUF'
	         AND UPPER(rt.station) <> 'SCT2'
	        THEN rt.RejectionCount 
	        ELSE 0 
	    END
	    ),
	    0
	) AS Duf_OtherStation_RejectionCount,	
	
	-- Positive plate rejections
	COALESCE(
	SUM(
	    CASE 
	        WHEN UPPER(rt.faultCode) = '+VE PLATE'
	        THEN rt.RejectionCount 
	        ELSE 0 
	    END
	    ),
	    0
	) AS PositivePlateRejectionCount,

	-- Negative plate rejections
	COALESCE(
	SUM(
	    CASE 
	        WHEN UPPER(rt.faultCode) = '-VE PLATE'
	        THEN rt.RejectionCount 
	        ELSE 0 
	    END
	    ),
	    0
	) AS NegativePlateRejectionCount

FROM [AREML].[dbo].[RejectionTracker] rt
INNER JOIN [AREML].[dbo].[Line] L
    ON rt.LineKey = L.LineKey
--- Added condtion for shift as comma seprareted value - used for daily report -Avin on 27-03-26
WHERE 
    rt.[Date] = CAST(:shiftDate AS DATE)
    AND L.LineKey = :lineKey
    AND rt.Shift IN (
        SELECT TRIM(value)
        FROM STRING_SPLIT(:shift, ',')
    );
