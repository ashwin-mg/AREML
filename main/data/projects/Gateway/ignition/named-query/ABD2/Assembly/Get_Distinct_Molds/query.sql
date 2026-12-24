SELECT DISTINCT
    Mold_From  AS value,
    Mold_From AS label
FROM  Mold_Matrix_Abd2 
WHERE enabled = 1
ORDER BY Mold_From;
