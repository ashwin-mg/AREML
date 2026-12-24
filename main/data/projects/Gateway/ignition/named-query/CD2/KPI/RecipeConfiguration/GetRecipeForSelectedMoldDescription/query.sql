SELECT TOP (1)
       Class,
       Sub_Class,
       Category,
       Cavity,
       CycleTime
FROM CD2_Recipe_Details_Master
WHERE MoldName = :MoldName and Machinename = :MachineName
ORDER BY Revision DESC, createddatetime DESC;
