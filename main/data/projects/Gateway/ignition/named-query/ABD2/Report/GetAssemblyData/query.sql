SELECT
    Assembly_Line_Number,
    Battery_Part_No,
    Created_Date
FROM Assembly_New
WHERE Created_Date >= :startDate
  AND Created_Date <= :endDate
  AND Assembly_Line_Number IN
(
    'Line 01',
    'Line 02',
    'Line 03',
    'Line 04',
    'Line 05',
    'Line 06',
    'Line 07',
    'Line 08'
)
ORDER BY
    Assembly_Line_Number,
    Created_Date;