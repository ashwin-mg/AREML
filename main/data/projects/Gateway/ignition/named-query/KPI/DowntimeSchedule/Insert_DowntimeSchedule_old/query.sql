

-- Step 1: Check if the record exists
IF EXISTS (SELECT 1 FROM downtimeschedule WHERE Line = :line and type = :type and actiondate = :actionDate and SectionKey = :sectionKey and (SubSectionKey = :subSectionKey OR (:subSectionKey IS NULL AND SubSectionKey IS NULL)))
BEGIN
    -- Step 2: If exists, update the enable column to false
    UPDATE downtimeschedule
    SET enable = 0 , updatedby =:userName, updatetimestamp = getdate()-- or 'false' depending on the column type
    WHERE Line = :line and type = :type and actiondate = :actionDate and SectionKey = :sectionKey and (SubSectionKey = :subSectionKey OR (:subSectionKey IS NULL AND SubSectionKey IS NULL))
    
        INSERT INTO downtimeschedule (SectionKey, SubSectionKey, line, type, A,B,C,ActionDate, insertedBy)
    VALUES (:sectionKey, :subSectionKey, :line, :type, :A,:B, :C, :actionDate, :userName) -- enable true for new record
END
ELSE
BEGIN
    -- Step 3: Insert the new record
    INSERT INTO downtimeschedule (SectionKey, SubSectionKey, line, type, A,B,C,ActionDate, insertedBy)
    VALUES (:sectionKey, :subSectionKey, :line, :type, :A,:B, :C, :actionDate, :userName) -- enable true for new record
END