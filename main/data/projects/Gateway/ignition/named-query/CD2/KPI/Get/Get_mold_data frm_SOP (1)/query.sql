 DECLARE @ShiftStart DATETIME =  :starttime ;
DECLARE @ShiftEnd   DATETIME =  :endtime ;
with all_data as(

SELECT
    MoldName        AS moldName,
    EntryTimeStamp AS EntryTimeStamp,
    EntryTimeStamp AS endtime,
    FormUID
FROM (
    SELECT TOP 1
        s.MoldName,
        s.EntryTimeStamp,
        s.FormUID
    FROM CD2_ChangeOverSOP s
    JOIN CD2_Line l ON l.LineKey = s.LineKey
    JOIN CD2_Machines m ON m.MachineKey = s.MachineKey
    WHERE m.MachineID =  :machineID 
      AND l.LineName = :lineName 
      AND s.EntryTimeStamp <  :starttime 
    ORDER BY s.EntryTimeStamp DESC
) t

UNION ALL

SELECT
    MAX(s.MoldName)        AS moldName,
    MIN(s.EntryTimeStamp) AS EntryTimeStamp,
    MAX(s.EntryTimeStamp) AS endtime,
    s.FormUID
FROM CD2_ChangeOverSOP s
JOIN CD2_Line l ON l.LineKey = s.LineKey
JOIN CD2_Machines m ON m.MachineKey = s.MachineKey
WHERE m.MachineID = :machineID 
  AND l.LineName = :lineName 
  AND s.EntryTimeStamp BETWEEN  :starttime 
                           AND  :endtime 
GROUP BY s.FormUID
),
ordered_changes AS (
    SELECT
        s.MoldName,
        s.FormUID,
        s.EntryTimeStamp AS mold_start,
        LEAD(s.EntryTimeStamp) OVER (
            ORDER BY s.EntryTimeStamp
        ) AS next_mold_start
    FROM all_data s),
    
final_data as(

	SELECT
    MoldName AS mold_name,
    FormUID,
    CASE
        WHEN mold_start < @ShiftStart THEN @ShiftStart
        ELSE mold_start
    END AS starttime,
    CASE
        WHEN next_mold_start IS NULL OR next_mold_start > @ShiftEnd
            THEN @ShiftEnd
        ELSE next_mold_start
    END AS endtime,
    DATEDIFF(
        MINUTE,
        CASE
            WHEN mold_start < @ShiftStart THEN @ShiftStart
            ELSE mold_start
        END,
        CASE
            WHEN next_mold_start IS NULL OR next_mold_start > @ShiftEnd
                THEN @ShiftEnd
            ELSE next_mold_start
        END
    ) AS runtime
FROM ordered_changes
WHERE
    -- overlaps with shift window
    (mold_start < @ShiftEnd)
    AND (next_mold_start IS NULL OR next_mold_start > @ShiftStart)

)

select mold_name, max(formUID) as formUID ,max(endtime) as endtime, min(starttime) as starttime, sum(runtime) as runtime
from final_data group by mold_name;
