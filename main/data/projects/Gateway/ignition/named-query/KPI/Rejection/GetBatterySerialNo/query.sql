SELECT DISTINCT 
    RIGHT(Battery_Serial_No , 12) AS label,
    RIGHT(Battery_Serial_No, 12) AS value
FROM Assembly_New 
WHERE Assembly_Line_Number LIKE '%' + CAST((:LineNumber - 4) AS VARCHAR) + '%'
    AND Shift = :Shift
    AND CAST(Created_Date AS DATE) = :Date
    AND Battery_Part_No = :BatteryPartNumber
ORDER BY label DESC;
