SELECT DISTINCT
    Battery_Part_No AS part,
    Assembly_Line_Number
FROM Assembly_New
WHERE CAST(Created_Date AS DATE)
      BETWEEN CAST(:startDate AS DATE)
          AND CAST(:endDate AS DATE)
AND Assembly_Line_Number LIKE '%' + CAST((:Linename - 4) AS VARCHAR)
AND (
        :shift = ''
        OR :shift IS NULL
        OR Shift IN (
            SELECT TRIM(value)
            FROM STRING_SPLIT(:shift, ',')
        )
    )

 