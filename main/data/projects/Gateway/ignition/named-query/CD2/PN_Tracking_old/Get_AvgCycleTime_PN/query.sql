SELECT AVG(t.Act_Cyc_Time)
FROM {table_name} t
JOIN areml.dbo.CD2_Recipe_Details r
    ON r.Recipe = t.Mold_Name
WHERE t.Time_stamp BETWEEN :start AND :end
AND r.MoldName = :mold_name

 M350T16_22_114 