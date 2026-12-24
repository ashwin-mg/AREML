WITH LatestStatus AS
(
    SELECT
        [Line],
        [Process Name],
        [Status],
        ROW_NUMBER() OVER (
            PARTITION BY [Line], [Process Name]
            ORDER BY [Time_Stamp] DESC
        ) AS rn
    FROM [ASSY_TEST1].[dbo].[Live_Status]
    WHERE [Section] = 'PLP'
      AND [Date] = :Date
      AND [Shift] = :Shift + ' Shift'
      AND [Line] IN (:Line, 'Mixer-' + RIGHT(:Line, 2))
)
SELECT
    CASE
        WHEN COUNT(*) > 0
         AND COUNT(*) = SUM(
             CASE
                 WHEN LTRIM(RTRIM([Status])) = 'Running' THEN 1
                 ELSE 0
             END
         )
        THEN 'Running'
        ELSE 'Down'
    END AS [Status]
FROM LatestStatus
WHERE rn = 1;