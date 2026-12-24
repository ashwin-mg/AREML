SELECT 
    ROW_NUMBER() OVER (ORDER BY sop.EntryTimestamp) AS SrNo,
    sop.ID AS SOP_ID,
    'Line '+CAST(l.LineName AS VARCHAR(10)) AS Line,
    sop.machine,
    sop.EntryTimestamp AS SOP_StartTime,
    sop.endTime AS SOP_EndTime,
    ROUND(CAST(DATEDIFF(SECOND, sop.EntryTimestamp, sop.endTime) AS DECIMAL(10,2)) / 60,2) AS SOP_DurationInMins,
    pl.Changeover_Type AS Changeover_Type,
    pl.Start_Time AS ChangeoverType_StartTime,
    pl.End_Time AS ChangeoverType_EndTime,
    ROUND(DATEDIFF(SECOND, pl.Start_Time, pl.End_Time) / 60.0,2) AS ChangeoverType_DurationInMins,
    css.Step AS Step,
    sl.startDatetime AS Step_StartTime,
    sl.endDatetime AS Step_EndTime,
    ROUND(DATEDIFF(SECOND, sl.startDatetime, sl.endDatetime) / 60.0,2) AS Step_DurationInMins
FROM CD2_ChangeOver_SOP_Logs sop
INNER JOIN CD2_ChangeoverType_Logs pl 
    ON pl.SOP_ID = sop.ID
INNER JOIN CD2_step_logs sl 
    ON sl.changeovertype_id = pl.ID
INNER JOIN CD2_Line l
	ON sop.line = l.LineKey
INNER JOIN CD2_ChangeoverStandardSteps css 
    ON sl.step_id = css.ID
AND sop.EntryTimestamp >= :startTime
AND sop.endTime <= :endTime

AND (
    :line = '0'
    OR sop.line IN (
        SELECT value
        FROM STRING_SPLIT(:line, ',')
    )
)

AND (
    :machine = '0'
    OR sop.machine IN (
        SELECT value
        FROM STRING_SPLIT(:machine, ',')
    )
);