SELECT
    [Line],
    SUM([Sum_Act_CT]) AS Sum_Act_CT,
    SUM([Cycle_Count]) AS Cycle_Count,
    SUM([Runtime]) AS Runtime,
    SUM([Production]) AS Production,
    SUM([Target_Runtime ]) AS Target_Runtime ,
    SUM([Total_Availabletime]) AS Total_Availabletime ,
    ROUND(
		    SUM(
		        CASE
		            WHEN St_CT > 0
		            THEN CAST(Target_Runtime AS FLOAT) / St_CT
		            ELSE 0
		        END
		    ),
		0) AS Target,
    COUNT(*) AS ShiftCount,
   -- CAST(SUM([Cycle_Count]) - SUM([High_Count]) - SUM([Normal_Count]) AS FLOAT) / NULLIF(SUM([Cycle_Count]),0) AS Green_CT_Perc,
   -- CAST(SUM([Normal_Count]) AS FLOAT) / NULLIF(SUM([Cycle_Count]), 0) AS Yellow_CT_Perc, 
   -- CAST(SUM([High_Count]) AS FLOAT) / NULLIF(SUM([Cycle_Count]), 0) AS Red_CT_Perc,        
    CASE WHEN SUM([Production]) > 0
         THEN SUM(CAST([St_CT] AS FLOAT) * [Production])
              / SUM([Production])
         ELSE 0 END AS St_CT_Weighted,
    CASE WHEN SUM([Cycle_Count]) > 0
         THEN SUM(CAST([Avg_Act_CT] AS FLOAT) * [Cycle_Count])
              / SUM([Cycle_Count])
         ELSE 0 END AS Avg_Act_CT_Weighted
FROM [Production_Data_Shift]
WHERE [Date]  >= CAST(:startDate AS DATE)
  AND [Date] < CAST(:endDate AS DATE)
		AND (
		    :shift IS NULL
		    OR :shift = ''
		    OR [Shift] = :shift
		  )
GROUP BY [Line]