SELECT
    sw.StripWeightID AS SampleNo,
    sw.StripType,
    sw.SpecWeightKg,
    sw.ActualWeightKg,
    ps.Weight_LSL,
    ps.Weight_USL,
    CONCAT(CAST(sw.ActualWeightKg - sw.SpecWeightKg AS DECIMAL(10,0)), ' g') AS Dev,
    CONCAT(CAST(ABS(sw.ActualWeightKg - sw.SpecWeightKg) AS DECIMAL(10,0)), ' g') AS Deviation,
    CASE
        WHEN sw.ActualWeightKg > ps.Weight_USL THEN 'Above'
        WHEN sw.ActualWeightKg < ps.Weight_LSL THEN 'Below'
        ELSE 'Within'
    END AS Status,
    sw.CreatedAt,
    sh.ShiftName
FROM dbo.StripWeight sw
LEFT JOIN dbo.StripCasting_ProductSpecification ps
    ON sw.StripType = ps.StripType
CROSS APPLY (
    SELECT DATEADD(MINUTE, -370, GETDATE()) AS ShiftedNow
) t
CROSS APPLY (
    SELECT
        CASE DATEPART(HOUR, t.ShiftedNow) / 8
            WHEN 0 THEN 'A' WHEN 1 THEN 'B' ELSE 'C'
        END AS ShiftName,
        DATEADD(MINUTE, 370,
            DATEADD(HOUR, (DATEPART(HOUR, t.ShiftedNow) / 8) * 8,
                CAST(CAST(t.ShiftedNow AS DATE) AS DATETIME))
        ) AS ShiftStart
) sh
WHERE
    (:stripType IS NULL OR :stripType = '' OR sw.StripType = :stripType)
    AND sw.CreatedAt >= sh.ShiftStart
    AND sw.CreatedAt <= GETDATE()
ORDER BY sw.StripWeightID ASC;