SELECT CASE 
           WHEN EXISTS (
               SELECT 1
               FROM mold_matrix_abd2
               WHERE mold_from =  :from 
                 AND mold_to =  :to 
           )
           THEN CAST(1 AS BIT)
           ELSE CAST(0 AS BIT)
       END AS IsExists;