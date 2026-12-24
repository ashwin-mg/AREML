SELECT 
    Recipe,
    COUNT(*) AS TotalCount,
    SUM(Bunch_Qty) AS TotalBunchQty,
    AVG(Bunch_Qty) AS AvgBunchQty
FROM  {tableName} 
WHERE Datetime BETWEEN :startDateTime AND :endDateTime
GROUP BY Recipe
ORDER BY Recipe;