UPDATE  CD2_Defects 
SET Enabled = 0
WHERE  DefectId = :DefectId and Enabled = 1