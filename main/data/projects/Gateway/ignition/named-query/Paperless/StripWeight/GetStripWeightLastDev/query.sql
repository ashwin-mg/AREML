SELECT TOP 1
    FORMAT(sw.CreatedAt, 'dd/MM/yy, h:mm:ss tt') AS [Time],
    sw.StripType AS CoilType,
    ps.Weight_USL AS USL,
    ps.Weight_LSL AS LSL,
    CONCAT(
        CAST(sw.ActualWeightKg - sw.SpecWeightKg AS DECIMAL(10,0)),
        ' g'
    ) AS Deviation,
    CASE
        WHEN sw.ActualWeightKg > ps.Weight_USL THEN 'Above'
        WHEN sw.ActualWeightKg < ps.Weight_LSL THEN 'Below'
        ELSE 'Within'
    END AS Status
FROM dbo.StripWeight sw
LEFT JOIN dbo.StripCasting_ProductSpecification ps
    ON sw.StripType = ps.StripType
ORDER BY
    sw.CreatedAt DESC,
    sw.StripWeightID DESC;