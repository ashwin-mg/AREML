-- Step 1: Check if the record exists (Line + Type + Date + Section + SubSection)
IF EXISTS (
    SELECT 1 
    FROM DowntimeSchedule 
    WHERE Line = :line 
      AND type = :type 
      AND CAST(actiondate AS DATE) = CAST(:actionDate AS DATE)
      AND SectionKey = :sectionKey 
      AND (SubSectionKey = :subSectionKey OR (:subSectionKey IS NULL AND SubSectionKey IS NULL))
      AND enable = 1
)
BEGIN
    UPDATE DowntimeSchedule
    SET enable = 0,
        updatedby = :userName,
        updatetimestamp = GETDATE()
    WHERE Line = :line 
      AND type = :type 
      AND CAST(actiondate AS DATE) = CAST(:actionDate AS DATE)
      AND SectionKey = :sectionKey 
      AND (SubSectionKey = :subSectionKey OR (:subSectionKey IS NULL AND SubSectionKey IS NULL))
      AND enable = 1;

    -- Insert new updated record
    INSERT INTO DowntimeSchedule (SectionKey, SubSectionKey, line, EquipmentKey, type, A, B, C, ActionDate, insertedBy)
    VALUES (:sectionKey, :subSectionKey, :line, :equipmentKey, :type, :A, :B, :C, :actionDate, :userName);
END
ELSE
BEGIN
    -- Step 3: Insert the new record
    INSERT INTO DowntimeSchedule (SectionKey, SubSectionKey, line, EquipmentKey, type, A, B, C, ActionDate, insertedBy)
    VALUES (:sectionKey, :subSectionKey, :line, :equipmentKey, :type, :A, :B, :C, :actionDate, :userName);
END