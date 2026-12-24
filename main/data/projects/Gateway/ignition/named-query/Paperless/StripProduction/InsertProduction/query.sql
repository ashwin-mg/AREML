IF
    NULLIF(LTRIM(RTRIM(:stripType)), '') IS NOT NULL
    AND :coilsProduced IS NOT NULL
    AND :targetCoils IS NOT NULL
BEGIN
    INSERT INTO dbo.StripProduction
    (
        StripType,
        CoilsProduced,
        CreatedAt,
        TargetCoils,
        OperatingTime
    )
    VALUES
    (
        :stripType,
        :coilsProduced,
        GETDATE(),
        :targetCoils,
        CAST(:operatingTime AS TIME)
    );
END;