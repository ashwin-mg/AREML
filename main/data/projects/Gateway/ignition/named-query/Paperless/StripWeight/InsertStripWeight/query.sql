IF
    NULLIF(LTRIM(RTRIM(:stripType)), '') IS NOT NULL
    AND :specWeightKg IS NOT NULL
    AND :actualWeightKg IS NOT NULL
BEGIN
    INSERT INTO dbo.StripWeight
    (
        StripType,
        SpecWeightKg,
        ActualWeightKg,
        CreatedAt
    )
    VALUES
    (
        :stripType,
        :specWeightKg,
        :actualWeightKg,
        GETDATE()
    );
END;