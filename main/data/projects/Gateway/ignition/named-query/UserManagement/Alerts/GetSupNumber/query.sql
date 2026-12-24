SELECT distinct(phonenumber), emp_name
FROM shiftMonthSchedule
WHERE [{day}] = :shift
  AND [{day}] != 'WW'
  AND (
        line = 'All'
     OR :line = 'All'
     OR ',' + line + ',' LIKE '%,' + :line + ',%'
     OR line LIKE '%Maint%'
    )
   AND enabled = 1

  AND cast(entry_timestamp as date)= (
      SELECT MAX(cast(entry_timestamp as date))
      FROM shiftMonthSchedule
  ); 
 
