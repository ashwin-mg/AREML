SELECT DISTINCT Process
FROM CD2_Defects
WHERE Process IS NOT NULL
  AND Process <> '';