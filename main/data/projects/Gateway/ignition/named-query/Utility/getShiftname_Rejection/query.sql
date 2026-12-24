SELECT 
    CASE 
        WHEN CAST(GETDATE() AS TIME) >= '06:15:00' 
             AND CAST(GETDATE() AS TIME) < '14:15:00' 
            THEN 'A'

        WHEN CAST(GETDATE() AS TIME) >= '14:15:00' 
             AND CAST(GETDATE() AS TIME) < '22:15:00' 
            THEN 'B'

        ELSE 'C'
    END AS ShiftName,

    CASE 
        -- For Shift C (midnight crossing)
        WHEN CAST(GETDATE() AS TIME) < '06:15:00' 
            THEN CAST(DATEADD(DAY, -1, GETDATE()) AS DATE)

        ELSE CAST(GETDATE() AS DATE)
    END AS ShiftDate