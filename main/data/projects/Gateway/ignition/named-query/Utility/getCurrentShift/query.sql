DECLARE @t TIME = CAST(GETDATE() AS TIME);

SELECT
  ShiftID, ShiftName,
  CAST(CAST(GETDATE() AS DATE) AS DATETIME) + CAST(StartTime AS DATETIME) AS StartDateTime,
  CASE
    WHEN EndTime <= StartTime
      THEN DATEADD(DAY,1, CAST(CAST(GETDATE() AS DATE) AS DATETIME) + CAST(EndTime AS DATETIME))
    ELSE CAST(CAST(GETDATE() AS DATE) AS DATETIME) + CAST(EndTime AS DATETIME)
  END AS EndDateTime
FROM ShiftTable
WHERE
  DB is NULL AND (
  (StartTime <= EndTime AND @t >= StartTime AND @t < EndTime)
  OR
  (StartTime > EndTime AND (@t >= StartTime OR @t < EndTime)));
