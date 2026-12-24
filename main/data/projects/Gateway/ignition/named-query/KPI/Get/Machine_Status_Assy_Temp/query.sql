SELECT 
    DATEDIFF(MINUTE, 
        (SELECT TOP 1 [datetime] FROM {tableName} where datetime >:shiftStart ORDER BY [datetime] DESC), 
        GETDATE()
    )  AS TimeDifferenceInSeconds,

    CASE 
        WHEN (DATEDIFF(MINUTE, 
            (SELECT TOP 1 [datetime] FROM {tableName} where datetime>:shiftStart ORDER BY [datetime] DESC), 
            GETDATE()))  < 5
        THEN 'Running'
        ELSE 'Down'
    END AS MachineStatus



