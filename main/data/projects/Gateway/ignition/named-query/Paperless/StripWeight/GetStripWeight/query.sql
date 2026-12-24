SELECT
    StripWeightID AS SampleNo,
    StripType,
    SpecWeightKg,
    ActualWeightKg,
    CreatedAt
FROM dbo.StripWeight
WHERE
    :stripType IS NULL
    OR :stripType = ''
    OR StripType = :stripType
ORDER BY StripWeightID ASC;