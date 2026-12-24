SELECT TOP 1
    [Operator Name],
    [Sup]
FROM CD2_DailyRoasterManagment
WHERE [Machine Number] = :Machine 
order by ActionDate Desc