SELECT
    ID,
    [LineNo],
    ProcessName,
    DowntimeStart,
    DowntimeEnd ,
    DowntimeInDuration ,
    ItemCode, 
    [Date]  
FROM Downtime
WHERE ID > :maxid
  AND (
        :equipment IS NULL
        OR :equipment = ''
        OR ProcessName = :equipment
      )
  AND (
	    :lineno IS NULL
	    OR :lineno = ''
	    OR TRY_CAST(
	        LTRIM(RTRIM(REPLACE(LOWER([LineNo]), 'line', '')))
	        AS INT
	    ) =
	    TRY_CAST(
	        LTRIM(RTRIM(REPLACE(LOWER(:lineno), 'line', '')))
	        AS INT ))
  AND [DowntimeEnd] is NOT NULL
ORDER BY ID desc;