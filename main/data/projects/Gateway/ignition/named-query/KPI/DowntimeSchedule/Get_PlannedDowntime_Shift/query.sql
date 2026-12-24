SELECT 
    CASE 
        WHEN CHARINDEX('(', type) > 0 
        THEN LTRIM(RTRIM(LEFT(type, CHARINDEX('(', type) - 1)))
        ELSE LTRIM(RTRIM(type))
    END AS 'type', 
    [{shift}] AS dt
FROM downtimeschedule
WHERE actiondate = CASE
    WHEN :shiftStr = 'A' THEN DATEADD(day, -1, CAST(:startDate AS DATE))
    ELSE CAST(:startDate AS DATE)
END
AND line = :line
AND SectionKey = :SectionKey
AND (
	SubSectionKey = :SubSectionKey
	OR (:SubSectionKey IS NULL AND SubSectionKey IS NULL)
	)
AND enable = 1
