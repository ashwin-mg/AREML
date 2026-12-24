DECLARE @tableNames NVARCHAR(MAX) = :tableNames;
DECLARE @machineName NVARCHAR(128) = :machineName;
DECLARE @sql NVARCHAR(MAX);
DECLARE @columnExists INT;
DECLARE @hasMode INT;
DECLARE @hasCoolingTime INT;
DECLARE @timeStampCol NVARCHAR(128);
DECLARE @tableName NVARCHAR(128);

-- Split comma-separated table names
DECLARE @TableList TABLE (TableName NVARCHAR(128));

INSERT INTO @TableList (TableName)
SELECT LTRIM(RTRIM(value)) AS TableName
FROM STRING_SPLIT(@tableNames, ',')
WHERE LTRIM(RTRIM(value)) <> '';

-- Cursor to loop through each table
DECLARE table_cursor CURSOR FOR 
SELECT TableName FROM @TableList;

OPEN table_cursor;
FETCH NEXT FROM table_cursor INTO @tableName;

WHILE @@FETCH_STATUS = 0
BEGIN
    -- ======================================================
    -- STEP 1: Detect available key columns
    -- ======================================================
    SELECT @columnExists = COUNT(*) 
    FROM INFORMATION_SCHEMA.COLUMNS 
    WHERE TABLE_NAME = @tableName AND COLUMN_NAME = 'Mold_Name';

    SELECT @hasMode = COUNT(*) 
    FROM INFORMATION_SCHEMA.COLUMNS 
    WHERE TABLE_NAME = @tableName AND COLUMN_NAME = 'Mode';

    SELECT @hasCoolingTime = COUNT(*) 
    FROM INFORMATION_SCHEMA.COLUMNS 
    WHERE TABLE_NAME = @tableName AND COLUMN_NAME = 'Act_Cooling_Time';

    -- Detect Time_Stamp / TIME_STAMP / timestamp / Record_Timestamp
    SELECT TOP 1 @timeStampCol = COLUMN_NAME
    FROM INFORMATION_SCHEMA.COLUMNS
    WHERE TABLE_NAME = @tableName
      AND COLUMN_NAME IN ('Time_Stamp', 'TIME_STAMP', 'timestamp', 'Record_Timestamp');

    -- ======================================================
    -- STEP 2: Build query based on schema
    -- ======================================================

    -- Case 1: Has Mold_Name + Mode, no Act_Cooling_Time
    IF @columnExists = 1 AND @hasMode = 1 AND @hasCoolingTime = 0
    BEGIN
        SET @sql = 
        N'SELECT TOP 1 N''' + @machineName + N''' AS MachineName,
            Act_Cla_Ton, Act_Colling_Time, Act_Cyc_Time,
            Act_Cyl1_Temp, Act_Cyl2_Temp, Act_Cyl3_Temp, Act_Cyl4_Temp, Act_Cyl5_Temp, Act_Cyl6_Temp,
            Act_Hold_PSI_1, Act_Hold_PSI_2, Act_Hold_PSI_3, Act_Hold_PSI_4, Act_Hold_PSI_5,
            Act_Inj_PSI_1, Act_Inj_PSI_2, Act_Inj_PSI_3, Act_Inj_PSI_4, Act_Inj_PSI_5, Act_Inj_Time,
            Act_Noz_Temp, Act_Position, Act_Refill_Time,
            Mode, Mold_Name, Part_Count,
            Set_Cyl1_Temp, Set_Cyl2_Temp, Set_Cyl3_Temp, Set_Cyl4_Temp, Set_Cyl5_Temp, Set_Cyl6_Temp, Set_Noz_Temp' 
            + CASE WHEN @timeStampCol IS NOT NULL THEN N', ' + QUOTENAME(@timeStampCol) ELSE N'' END +
        N' FROM ' + QUOTENAME(@tableName) +
        CASE WHEN @timeStampCol IS NOT NULL THEN N' ORDER BY ' + QUOTENAME(@timeStampCol) + N' DESC' ELSE N'' END;
    END

    -- Case 2: Has Mold_Name + Act_Cooling_Time, no Mode
    ELSE IF @columnExists = 1 AND @hasCoolingTime = 1 AND @hasMode = 0
    BEGIN
        SET @sql =
        N'SELECT TOP 1 N''' + @machineName + N''' AS MachineName,
            Act_Cooling_Time, Act_CT_Avg, Act_Hold_PSI, Act_Inj_PSI, Act_Inj_Time, Act_Refil_Time,
            Act_Shot_Size, Act_Suckback, Clamp_Ton,
            Cyl_Temp_1, Cyl_Temp_1_SP, Cyl_Temp_2, Cyl_Temp_2_SP, Cyl_Temp_3, Cyl_Temp_3_SP,
            Cyl_Temp_4, Cyl_Temp_4_SP, Cyl_Temp_5, Cyl_Temp_5_SP, Cyl_Temp_6, Cyl_Temp_6_SP,
            Mold_Name, Noz_Temp, Noz_Temp_SP, Part_Count' 
            + CASE WHEN @timeStampCol IS NOT NULL THEN N', ' + QUOTENAME(@timeStampCol) ELSE N'' END +
        N' FROM ' + QUOTENAME(@tableName) +
        CASE WHEN @timeStampCol IS NOT NULL THEN N' ORDER BY ' + QUOTENAME(@timeStampCol) + N' DESC' ELSE N'' END;
    END

    -- Case 3: No Mold_Name, has Act_Cooling_Time
    ELSE IF @columnExists = 0 AND @hasCoolingTime = 1 AND @hasMode = 0
    BEGIN
        SET @sql =
        N'SELECT TOP 1 N''' + @machineName + N''' AS MachineName,
            Act_Cooling_Time, Act_CT_Avg, Act_Hold_PSI, Act_Inj_PSI, Act_Inj_Time, Act_Refil_Time,
            Act_Shot_Size, Act_Suckback, Clamp_Ton,
            Cyl_Temp_1, Cyl_Temp_1_SP, Cyl_Temp_2, Cyl_Temp_2_SP, Cyl_Temp_3, Cyl_Temp_3_SP,
            Cyl_Temp_4, Cyl_Temp_4_SP, Cyl_Temp_5, Cyl_Temp_5_SP, Cyl_Temp_6, Cyl_Temp_6_SP,
            Noz_Temp, Noz_Temp_SP, Part_Count'
            + CASE WHEN @timeStampCol IS NOT NULL THEN N', ' + QUOTENAME(@timeStampCol) ELSE N'' END +
        N' FROM ' + QUOTENAME(@tableName) +
        CASE WHEN @timeStampCol IS NOT NULL THEN N' ORDER BY ' + QUOTENAME(@timeStampCol) + N' DESC' ELSE N'' END;
    END

    -- Default fallback
    ELSE
    BEGIN
        SET @sql = 
        N'SELECT TOP 1 N''' + @machineName + N''' AS MachineName, * 
          FROM ' + QUOTENAME(@tableName) +
          CASE WHEN @timeStampCol IS NOT NULL THEN N' ORDER BY ' + QUOTENAME(@timeStampCol) + N' DESC' ELSE N'' END;
    END;

    -- Debug safety: only execute if SQL is not null
    IF @sql IS NOT NULL
        EXEC sp_executesql @sql;
    ELSE
        PRINT 'No matching condition found for table ' + @tableName;
    
    FETCH NEXT FROM table_cursor INTO @tableName;
END;

CLOSE table_cursor;
DEALLOCATE table_cursor;