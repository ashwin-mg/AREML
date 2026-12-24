SELECT TOP (1) A.mold_id
FROM [areml].[dbo].[PNTRACKING] B
LEFT JOIN ItemCodeToLine A
    ON A.item_code = B.PARTNUMBER
WHERE B.LineID = :Line
  AND A.mold_id != :Mold
ORDER BY B.ID DESC;


