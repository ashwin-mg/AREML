WITH PreviousItem AS (
    SELECT TOP 1
        d.ItemCode,
        d.StartTime
    FROM CD2_DowntimeTracker d
    WHERE d.LineKey = :linekey
      AND d.MachineKey = :machinekey
      AND UPPER(REPLACE(LTRIM(RTRIM(d.LossType)),' ', '')) = UPPER(REPLACE(LTRIM(RTRIM(:losstype)),' ', ''))
      AND d.StartTime <= :starttime
    ORDER BY d.StartTime DESC
),
ShiftChangeovers AS (
    SELECT
        d.ItemCode,
        d.StartTime
    FROM CD2_DowntimeTracker d
    WHERE d.LineKey = :linekey
      AND d.MachineKey = :machinekey
      AND UPPER(REPLACE(LTRIM(RTRIM(d.LossType)),' ', '')) = UPPER(REPLACE(LTRIM(RTRIM(:losstype)),' ', ''))
      AND d.StartTime >= :starttime
      AND d.StartTime <= :endtime
      AND (
          d.Parent  IS NOT NULL
          OR NOT EXISTS (
              SELECT 1 
              FROM CD2_DowntimeTracker c
              Where C.Parent = d.DowntimeID
           )
      )   
)
SELECT DISTINCT StartTime,Itemcode
FROM (
    SELECT * FROM PreviousItem
    UNION ALL
    SELECT * FROM ShiftChangeovers
) Itemcode
ORDER BY StartTime,Itemcode;