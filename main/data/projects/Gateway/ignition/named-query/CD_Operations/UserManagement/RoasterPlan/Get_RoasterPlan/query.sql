SELECT
    [Emp.code]        AS emp_code,
    [Emp.Name]        AS emp_name,
    [Resp.]           AS responsibility,
    [Weekly Off Day]  AS weekOff,
    [Mobile No's]     AS phoneNumber,
    [1]  AS d1,  [2]  AS d2,  [3]  AS d3,  [4]  AS d4,  [5]  AS d5,
    [6]  AS d6,  [7]  AS d7,  [8]  AS d8,  [9]  AS d9,  [10] AS d10,
    [11] AS d11, [12] AS d12, [13] AS d13, [14] AS d14, [15] AS d15,
    [16] AS d16, [17] AS d17, [18] AS d18, [19] AS d19, [20] AS d20,
    [21] AS d21, [22] AS d22, [23] AS d23, [24] AS d24, [25] AS d25,
    [26] AS d26, [27] AS d27, [28] AS d28, [29] AS d29, [30] AS d30,
    entry_timestamp
FROM dbo.ShiftSchedule
WHERE PlantKey = :plant_id
  AND (
      :effectiveDate IS NULL
      OR (
          MONTH(entry_timestamp) = MONTH(:effectiveDate)
          AND YEAR(entry_timestamp) = YEAR(:effectiveDate)
      )
  )
ORDER BY schedule_id ASC;
