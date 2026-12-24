SELECT 
  schedule_id,
  emp_code AS emp_code,
  emp_name AS emp_name,
  grade AS grade,
  line AS line,
  weekOff AS weekOff,
  phoneNumber AS phoneNumber,
  month AS month,
  [1] AS d1, 
  [2] AS d2, 
  [3] AS d3, 
  [4] AS d4, 
  [5] AS d5, 
  [6] AS d6, 
  [7] AS d7, 
  [8] AS d8, 
  [9] AS d9, 
  [10] AS d10,
  [11] AS d11,
  [12] AS d12,
  [13] AS d13,
  [14] AS d14,
  [15] AS d15,
  [16] AS d16,
  [17] AS d17,
  [18] AS d18,
  [19] AS d19,
  [20] AS d20,
  [21] AS d21,
  [22] AS d22,
  [23] AS d23,
  [24] AS d24,
  [25] AS d25,
  [26] AS d26,
  [27] AS d27,
  [28] AS d28,
  [29] AS d29,
  [30] AS d30,
  [31] AS d31
FROM Monthly_Shift_Schedule
WHERE 
 cast(entry_timestamp as date) = (SELECT MAX(cast(entry_timestamp as date)) FROM Monthly_Shift_Schedule) 
 AND section = :section
 AND Enabled = 1
 AND (
 	:effectiveDate IS NULL
    OR month = MONTH(:effectiveDate)
 )
 AND (
    :subsection IS NULL
    OR :subsection = ''
    OR subsection = :subsection
  );
 