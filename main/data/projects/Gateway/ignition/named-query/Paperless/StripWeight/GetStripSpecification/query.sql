SELECT
    StripType,
    ThicknessNominal,
    ThicknessTolerance,
    StripWeightNominal,
    StripWeightTolerance,
    WeightUnit
FROM dbo.StripProductSpecificationMaster
WHERE IsActive = 1
ORDER BY StripType;