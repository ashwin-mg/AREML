SELECT
    ShiftID,
    ShiftName,
    StartTime,
    EndTime
FROM
    dbo.ShiftTable
WHERE
    ShiftName = :ShiftName;
