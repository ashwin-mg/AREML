SELECT Compatibility_Level
FROM Mould_Matrix_Abd2
WHERE (Model_From = :fromMould AND Model_To = :toMould)
   OR (Model_From = :toMould AND Model_To = :fromMould);
