SELECT [KPIValue] 
	FROM [AREML].[dbo].[KPI_Value]
WHERE KPIInstanceKey = :KPIInstanceKey AND Time_stamp BETWEEN :startTime AND :endTime