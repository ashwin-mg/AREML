SELECT Distinct(Mold_Name) 
FROM   {table} 
WHERE Time_Stamp 
Between  :start  AND  :end 
AND Mold_Name IS NOT NULL
