SELECT 
    ROW_NUMBER() OVER (ORDER BY sop.EntryTimestamp) AS SrNo,
    sop.ID AS SOP_ID,
    l.LineName,
 
    sop.from_variant AS FromVariant,
    sop.to_variant AS ToVariant,
 
    mm.ChangeOver_Type AS ChangeOverType,
 
    sop.EntryTimestamp AS SOP_StartTime,
    sop.endTime AS SOP_EndTime,
 
    ROUND(
        CAST(DATEDIFF(SECOND, sop.EntryTimestamp, sop.endTime) AS DECIMAL(10,2)) / 60,
        2
    ) AS SOP_DurationInMins,
 
    pl.Phase AS PhaseName,
    pl.Start_Time AS Phase_StartTime,
    pl.End_Time AS Phase_EndTime,
 
    ROUND(
        DATEDIFF(SECOND, pl.Start_Time, pl.End_Time) / 60.0,
        2
    ) AS Phase_DurationInMins,
 
    css.Step AS Step,
    sl.startDatetime AS Step_StartTime,
    sl.endDatetime AS Step_EndTime,
 
    ROUND(
        DATEDIFF(SECOND, sl.startDatetime, sl.endDatetime) / 60.0,
        2
    ) AS Step_DurationInMins
 
FROM ChangeOver_SOP_Logs sop
 
INNER JOIN Line l
    ON l.LineKey = sop.line
 
INNER JOIN Phase_Logs pl
    ON pl.SOP_ID = sop.ID
 
INNER JOIN step_logs sl
    ON sl.phase_log_id = pl.ID
 
INNER JOIN ChangeoverStandardSteps css
    ON sl.step_id = css.ID
 
LEFT JOIN Mold_Matrix_Abd2 mm
    ON mm.Mold_From = sop.from_variant
    AND mm.Mold_To = sop.to_variant
    AND mm.enabled = 1
 
WHERE sop.EntryTimestamp >= :startTime
AND sop.endTime <= :endTime
 
AND (
    :line = '0'
    OR sop.line IN (
        SELECT value
        FROM STRING_SPLIT(:line, ',')
    )
);