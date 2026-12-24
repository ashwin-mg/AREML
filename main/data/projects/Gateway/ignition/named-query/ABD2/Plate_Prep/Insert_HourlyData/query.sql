DECLARE @PreviousActual BIGINT;
DECLARE @PreviousTarget BIGINT;
 
DECLARE @CurrentHour VARCHAR(5);
DECLARE @ActionDate DATE;
 
-- Current action date
SET @ActionDate = CAST(:actionDate AS DATE);
 
-- Current hour in HH:00 format
SET @CurrentHour = RIGHT('0' + CAST(DATEPART(HOUR, GETDATE()) AS VARCHAR(2)), 2) + ':00';
 

SELECT TOP 1
    @PreviousActual = actualProduction,
    @PreviousTarget = targetProduction
FROM Hourly_Target_Production
WHERE Line = :line
  AND section = :section
  AND subSection = :subSection
  AND shift = :shift
  AND actionDate = @ActionDate
  AND hour < @CurrentHour
ORDER BY hour DESC, Id DESC;
 
 
/*
    Check whether the current hour record already exists.
*/
IF EXISTS
(
    SELECT 1
    FROM Hourly_Target_Production
    WHERE Line = :line
      AND section = :section
      AND subSection = :subSection
      AND shift = :shift
      AND actionDate = @ActionDate
      AND hour = @CurrentHour
)
BEGIN
 
    /*
        Current hour already exists.
        Update the existing record with the latest delta.
    */
    UPDATE Hourly_Target_Production
    SET
        targetProduction =
            CASE
                WHEN @PreviousTarget IS NULL
                    THEN :targetProduction
                ELSE :targetProduction - @PreviousTarget
            END,
 
        actualProduction =
            CASE
                WHEN @PreviousActual IS NULL
                    THEN :actualProduction
                ELSE :actualProduction - @PreviousActual
            END,
 
        entryTimestamp = GETDATE()
 
    WHERE Line = :line
      AND section = :section
      AND subSection = :subSection
      AND shift = :shift
      AND actionDate = @ActionDate
      AND hour = @CurrentHour;
 
END
ELSE
BEGIN
 
    /*
        Current hour does not exist.
        Insert a new hourly record.
    */
    INSERT INTO Hourly_Target_Production
    (
        section,
        subSection,
        targetProduction,
        actualProduction,
        shift,
        actionDate,
        hour,
        Line
    )
    VALUES
    (
        :section,
        :subSection,
 
        CASE
            WHEN @PreviousTarget IS NULL
                THEN :targetProduction
            ELSE :targetProduction - @PreviousTarget
        END,
 
        CASE
            WHEN @PreviousActual IS NULL
                THEN :actualProduction
            ELSE :actualProduction - @PreviousActual
        END,
 
        :shift,
        @ActionDate,
        @CurrentHour,
        :line
    );
 
END