SELECT
    cl.LineName,
    cd.Machine,
    cd.MachineKey,

    ROUND(SUM(CASE WHEN cd.LossType = 'Machine Breakdown' THEN cd.DowntimeSeconds ELSE 0 END) / 60.0, 2) AS [M/C B/D],
    ROUND(SUM(CASE WHEN cd.LossType = 'Auxillary Breakdown' THEN cd.DowntimeSeconds ELSE 0 END) / 60.0, 2) AS [Auxiliary B/D],
    ROUND(SUM(CASE WHEN cd.LossType = 'Mold Breakdown' THEN cd.DowntimeSeconds ELSE 0 END) / 60.0, 2) AS [Mold B/D],
    ROUND(SUM(CASE WHEN cd.LossType = 'Other Loss' THEN cd.DowntimeSeconds ELSE 0 END) / 60.0, 2) AS [Other Loss],
    ROUND(SUM(CASE WHEN cd.LossType = 'Start up Losses' THEN cd.DowntimeSeconds ELSE 0 END) / 60.0, 2) AS [Startup Loss],
    ROUND(SUM(CASE WHEN cd.LossType = 'Change Over' THEN cd.DowntimeSeconds ELSE 0 END) / 60.0, 2) AS [Change Over],
    ROUND(SUM(CASE WHEN cd.LossType = 'Break' THEN cd.DowntimeSeconds ELSE 0 END) / 60.0, 2) AS [Break],
    ROUND(SUM(CASE WHEN cd.LossType = 'M/C Cleaning' THEN cd.DowntimeSeconds ELSE 0 END) / 60.0, 2) AS [M/C Cleaning],
    ROUND(SUM(CASE WHEN cd.LossType = 'Waiting for Instruction' THEN cd.DowntimeSeconds ELSE 0 END) / 60.0, 2) AS [Waiting for Instruction],
    ROUND(SUM(CASE WHEN cd.LossType = 'Quality Breakdown' THEN cd.DowntimeSeconds ELSE 0 END) / 60.0, 2) AS [Quality B/D],
    ROUND(SUM(CASE WHEN cd.LossType = 'Lack of Material' THEN cd.DowntimeSeconds ELSE 0 END) / 60.0, 2) AS [Lack Of Material],
    ROUND(SUM(CASE WHEN cd.LossType = 'Lack of Packing Material' THEN cd.DowntimeSeconds ELSE 0 END) / 60.0, 2) AS [Lack of Packing],
    ROUND(SUM(CASE WHEN cd.LossType = 'No manpower' THEN cd.DowntimeSeconds ELSE 0 END) / 60.0, 2) AS [No Manpower],
    ROUND(SUM(CASE WHEN cd.LossType = 'Air/Power' THEN cd.DowntimeSeconds ELSE 0 END) / 60.0, 2) AS [Air/Power B/D],
    ROUND(SUM(CASE WHEN cd.LossType = 'Waiting for Quality to be checked' THEN cd.DowntimeSeconds ELSE 0 END) / 60.0, 2) AS [Waiting for Quality to be checked],
    ROUND(SUM(CASE WHEN cd.LossType = 'Not Scheduled' THEN cd.DowntimeSeconds ELSE 0 END) / 60.0, 2) AS [Not Scheduled],
    ROUND(SUM(CASE WHEN cd.LossType = 'Shutdown' THEN cd.DowntimeSeconds ELSE 0 END) / 60.0, 2) AS [Shutdown],
    ROUND(SUM(CASE WHEN cd.LossType = 'PM' THEN cd.DowntimeSeconds ELSE 0 END) / 60.0, 2) AS [PM],
    ROUND(SUM(CASE WHEN cd.LossType = 'NPD Trial' THEN cd.DowntimeSeconds ELSE 0 END) / 60.0, 2) AS [NPD Trial],
    ROUND(SUM(CASE WHEN cd.LossType = 'Power cut' THEN cd.DowntimeSeconds ELSE 0 END) / 60.0, 2) AS [Power Cut],
    ROUND(SUM(CASE WHEN cd.LossType = 'JH' THEN cd.DowntimeSeconds ELSE 0 END) / 60.0, 2) AS [JH],
    ROUND(SUM(CASE WHEN cd.LossType = 'Communication meeting/Meeting' THEN cd.DowntimeSeconds ELSE 0 END) / 60.0, 2) AS [Communication Meeting/Meeting],
    ROUND(SUM(CASE WHEN cd.LossType IS NULL OR cd.LossType = '' THEN cd.DowntimeSeconds ELSE 0 END) / 60.0, 2) AS [No Reason Updated],
    ROUND(SUM(cd.DowntimeSeconds) / 60.0, 2) AS [Total]
    
FROM CD2_DowntimeTracker cd
LEFT JOIN CD2_Line cl
    ON cl.LineKey = cd.LineKey
    
WHERE cd.StartTime >= :startdate
  AND cd.EndTime <= :enddate

GROUP BY
    cl.LineName,
    cd.Machine,
    cd.MachineKey
ORDER BY
     cl.LineName,cd.Machine;