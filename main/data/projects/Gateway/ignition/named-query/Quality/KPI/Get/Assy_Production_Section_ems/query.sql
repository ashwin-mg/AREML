select 
	(select count(*) from ABD2_BW1 where (
    (CAST(datetime AS date) = DATEADD(day, -1, CAST(GETDATE() AS date)) AND time >= '22:00:00')
    OR
    (CAST(datetime AS date) = CAST(GETDATE() AS date) AND time < '22:00:00')
)) +
	(select count(*) from ABD2_BW2 where
	(
    (CAST(datetime AS date) = DATEADD(day, -1, CAST(GETDATE() AS date)) AND time >= '22:00:00')
    OR
    (CAST(datetime AS date) = CAST(GETDATE() AS date) AND time < '22:00:00')
)) +(select count(*) from ABD2_BW3 where (
    (CAST(datetime AS date) = DATEADD(day, -1, CAST(GETDATE() AS date)) AND time >= '22:00:00')
    OR
    (CAST(datetime AS date) = CAST(GETDATE() AS date) AND time < '22:00:00')
) ) +
	(select count(*) from ABD2_BW4 where 
	(
    (CAST(datetime AS date) = DATEADD(day, -1, CAST(GETDATE() AS date)) AND time >= '22:00:00')
    OR
    (CAST(datetime AS date) = CAST(GETDATE() AS date) AND time < '22:00:00')
)) as ProductionCount