WITH Filtered AS (
    SELECT
        [Shift],
        [Line],
        [Sum_Act_CT],
        [Runtime],
        [St_CT],
        [Production],
        [Avg_Act_CT],
        [Cycle_Count],
        [ID],
        [InsertedAt],
        --[Normal_Count],
        --[High_Count],
        [Planned_Downtime],
        [Target_Runtime]
    FROM [areml].[dbo].[Production_Data_Shift]
    WHERE [Line] = :Line
      AND (:Shift = 'All' OR [Shift] = :Shift)
      AND (
            (:Period = 'Day'   AND CAST([Date] AS DATE) = CAST(:Date AS DATE))
         OR (:Period = ''   AND CAST([Date] AS DATE) = CAST(:Date AS DATE))
         OR (:Period = 'Week'  AND CAST([Date] AS DATE) >= CAST(:Date AS DATE) 
                                AND CAST([Date] AS DATE) <  DATEADD(DAY, 7, CAST(:Date AS DATE)))
         OR (:Period = 'Month' AND CAST([Date] AS DATE) >= CAST(:Date AS DATE) 
                                AND CAST([Date] AS DATE) <  DATEADD(MONTH, 1, CAST(:Date AS DATE)))
      )
)
SELECT
    CAST(:Date AS DATE)                                            AS Date,
    [Shift],
    [Line],
    SUM([Sum_Act_CT])                                                AS Sum_Act_CT,
    SUM([Runtime])                                                   AS Runtime,
    CASE WHEN SUM([Production]) = 0 THEN NULL 
         ELSE SUM([St_CT] * [Production]) / SUM([Production]) END   AS St_CT,
    SUM([Production])                                                AS Production,
    CASE WHEN SUM([Cycle_Count]) = 0 THEN NULL 
         ELSE SUM([Avg_Act_CT] * [Cycle_Count]) / SUM([Cycle_Count]) END AS Avg_Act_CT,
    MAX([ID])                                                        AS ID,
    MAX([InsertedAt])                                                AS InsertedAt,
--    SUM([Normal_Count])                                              AS Normal_Count,
--    SUM([High_Count])                                                AS High_Count,
    SUM([Cycle_Count])                                                AS Cycle_Count,
    SUM([Planned_Downtime])                                          AS Planned_Downtime,
    SUM([Target_Runtime])                                            AS Target_Runtime,
    ROUND(SUM(CASE
	            WHEN St_CT > 0
	            THEN CAST(Target_Runtime AS FLOAT) / St_CT
	            ELSE 0
	        END),0) AS Target
FROM Filtered
GROUP BY [Shift], [Line];