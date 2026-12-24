DECLARE @dt DATETIME = :datetime;
DECLARE @t  TIME     = CAST(@dt AS TIME);

SELECT
  ShiftID,
  ShiftName,

  CASE 
    WHEN StartTime > EndTime
         AND @t < EndTime
      THEN DATEADD(DAY, -1,
           CAST(CAST(@dt AS DATE) AS DATETIME)
         + CAST(StartTime AS DATETIME)
      )
    ELSE
      CAST(CAST(@dt AS DATE) AS DATETIME)
    + CAST(StartTime AS DATETIME)
  END AS StartDateTime,

  CASE
    WHEN EndTime <= StartTime AND @t > EndTime  -- overnight
      THEN DATEADD(DAY, 1,
           CAST(CAST(@dt AS DATE) AS DATETIME)
         + CAST(EndTime AS DATETIME)
      )
    ELSE
      CAST(CAST(@dt AS DATE) AS DATETIME)
    + CAST(EndTime AS DATETIME)
  END AS EndDateTime

FROM dbo.ShiftTable
WHERE
(
    (
        StartTime < EndTime
        AND @t >= StartTime
        AND @t < EndTime
    )
    OR
    (
        StartTime > EndTime  -- overnight
        AND (
            @t >= StartTime
            OR @t < EndTime
        )
    )
);
