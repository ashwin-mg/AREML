SELECT
    StripType,
    CoilsProduced,
    CreatedAt,
    OperatingTime,
    TargetCoils
FROM dbo.StripProduction
ORDER BY StripProductionID ASC;