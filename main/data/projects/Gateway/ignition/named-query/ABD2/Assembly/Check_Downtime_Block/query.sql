SELECT TOP 1 1 AS IsBlocked
FROM [areml].[dbo].[DowntimeSchedule]
WHERE Line = :Line
	AND CAST(entrytimestamp AS DATE) = CAST(GETDATE() AS DATE)
	AND enable = 1
	AND (
	    (:Shift = 'A' AND ISNULL(A,0) = 480) OR
	    (:Shift = 'B' AND ISNULL(B,0) = 480) OR
	    (:Shift = 'C' AND ISNULL(C,0) = 480)
	  )
	AND SectionKey = :SectionKey
	AND (
	SubSectionKey = :SubSectionKey
	OR (:SubSectionKey IS NULL AND SubSectionKey IS NULL)
	)