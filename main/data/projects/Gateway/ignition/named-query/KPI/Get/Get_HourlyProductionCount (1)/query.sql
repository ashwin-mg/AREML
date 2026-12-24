SELECT
    RIGHT(
        '0' + CAST((DATEPART(HOUR, [Bucket_Start]) + 1) % 24 AS VARCHAR(2)),
        2
    ) + ':00' AS t_stamp,

    Running_Type,

    SUM(Production_Count) AS actual_production,

    SUM(
        CASE
            WHEN [Bucket_Start] >= :shiftStart THEN 1
            ELSE 0
        END
    ) AS minutes,

    0 AS target_production,

    CASE
        WHEN SUM(Production_Count) >= 0 THEN '#00D492'
        ELSE '#FF4D4F'
    END AS production_color

FROM PLP_Catcher_Production_1Min

WHERE Line = :line
  AND Shift_Date = CAST(:shiftStart AS DATE)
  AND Shift = :shift
  AND (
        :runningType IS NULL
        OR :runningType = ''
        OR Running_Type = :runningType
      )

GROUP BY
    DATEPART(HOUR, [Bucket_Start]),
    Running_Type

ORDER BY
    (
        DATEPART(HOUR, [Bucket_Start])
        - DATEPART(HOUR, :shiftStart)
        + 24
    ) % 24,
    Running_Type;