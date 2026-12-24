DECLARE @EndTime DATETIME = :endTime;
DECLARE @Shift VARCHAR(20) = :shift;
 
BEGIN TRY
    BEGIN TRANSACTION;
 
    -- Create temporary table without identity column
    SELECT TOP 0
        SectionKey,
        SubSectionKey,
        LineKey,
        EquipmentKey,
        Equipment,
        SubStation,
        DowntimeType,
        FaultCode,
        ItemCode
    INTO #UpdatedDowntime
    FROM DowntimeTracker;
 
    -- Close all currently open downtime records
    UPDATE DowntimeTracker
    SET
        EndTime = @EndTime,
        UpdatedBy = 'System'
    OUTPUT
        inserted.SectionKey,
        inserted.SubSectionKey,
        inserted.LineKey,
        inserted.EquipmentKey,
        inserted.Equipment,
        inserted.SubStation,
        inserted.DowntimeType,
        inserted.FaultCode,
        inserted.ItemCode
    INTO #UpdatedDowntime
    (

        SectionKey,
        SubSectionKey,
        LineKey,
        EquipmentKey,
        Equipment,
        SubStation,
        DowntimeType,
        FaultCode,
        ItemCode
    )
    WHERE
        EndTime IS NULL
        AND SectionKey = 1
        AND SubSectionKey = 1
        AND StartTime <= @EndTime;
 
    -- Insert new open downtime records
    INSERT INTO DowntimeTracker
    (
        
        SectionKey,
        SubSectionKey,
        LineKey,
        EquipmentKey,
        Equipment,
        SubStation,
        DowntimeType,
        FaultCode,
        ItemCode,
        Shift,
        StartTime,
        EndTime,
        EntryTimestamp,
        CreatedBy
    )
    SELECT
        
        SectionKey,
        SubSectionKey,
        LineKey,
        EquipmentKey,
        Equipment,
        SubStation,
        DowntimeType,
        FaultCode,
        ItemCode,
        @Shift,
        @EndTime,
        NULL,
        GETDATE(),
        'System'
    FROM #UpdatedDowntime;
 
    DROP TABLE #UpdatedDowntime;
 
    COMMIT TRANSACTION;
 
END TRY
BEGIN CATCH
 
    IF @@TRANCOUNT > 0
        ROLLBACK TRANSACTION;
 
    THROW;
 
END CATCH;