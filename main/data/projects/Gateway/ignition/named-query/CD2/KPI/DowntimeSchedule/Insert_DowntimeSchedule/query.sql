-- Step 1: Check if the record exists
IF EXISTS (SELECT 1 FROM CD2_downtimeschedule WHERE Line = :line and MachineName = :machine and [Type] = :type and actiondate = :actionDate)
BEGIN
    -- Step 2: If exists, update the enable column to false
    UPDATE CD2_downtimeschedule
    SET enable = 0 , updatedby =:userName, updatetimestamp = getdate()-- or 'false' depending on the column type
    WHERE Line = :line and MachineName = :machine and [Type] = :type and actiondate = :actionDate
    
        INSERT INTO CD2_downtimeschedule (line,MachineName,[Type], A,B,C,ActionDate, insertedBy)
    VALUES (:line, :machine ,:type,:A,:B,:C, :actionDate, :userName) -- enable true for new record
END  
ELSE
BEGIN
    -- Step 3: Insert the new record
    INSERT INTO CD2_downtimeschedule (line,MachineName,[Type], A,B,C,ActionDate, insertedBy)
    VALUES (:line, :machine,:type, :A,:B, :C, :actionDate, :userName) -- enable true for new record
END

