SELECT
    SUM(CASE WHEN f.LossType = 'Electrical Breakdown (EMBD)' THEN dt.DowntimeSeconds/60.0 ELSE 0 END) AS [Electrical Breakdown (EMBD)],
    SUM(CASE WHEN f.LossType = 'JH' THEN dt.DowntimeSeconds/60.0 ELSE 0 END) AS [JH],
    SUM(CASE WHEN f.LossType = 'Lack of Input' THEN dt.DowntimeSeconds/60.0 ELSE 0 END) AS [Lack of Input],
    SUM(CASE WHEN f.LossType = 'Loss ' THEN dt.DowntimeSeconds/60.0 ELSE 0 END) AS [Loss ],
    SUM(CASE WHEN f.LossType = 'Material handling' THEN dt.DowntimeSeconds/60.0 ELSE 0 END) AS [Material handling],
    SUM(CASE WHEN f.LossType = 'Equipment(M&A)' THEN dt.DowntimeSeconds/60.0 ELSE 0 END) AS [Equipment(M_A)],
    SUM(CASE WHEN f.LossType = 'Tooling(M&A)' THEN dt.DowntimeSeconds/60.0 ELSE 0 END) AS [Tooling(M_A)],
    SUM(CASE WHEN f.LossType = 'Mechanical Breakdown (MMBD)' THEN dt.DowntimeSeconds/60.0 ELSE 0 END) AS [Mechanical Breakdown (MMBD)],
    SUM(CASE WHEN f.LossType = 'No schedule' THEN dt.DowntimeSeconds/60.0 ELSE 0 END) AS [No schedule],
    SUM(CASE WHEN f.LossType = 'Others' THEN dt.DowntimeSeconds/60.0 ELSE 0 END) AS [Others],
    SUM(CASE WHEN f.LossType = 'PM' THEN dt.DowntimeSeconds/60.0 ELSE 0 END) AS [PM],
    SUM(CASE WHEN f.LossType = 'Power Cut' THEN dt.DowntimeSeconds/60.0 ELSE 0 END) AS [Power Cut],
    SUM(CASE WHEN f.LossType = 'Process Adjustment' THEN dt.DowntimeSeconds/60.0 ELSE 0 END) AS [Process Adjustment],
    SUM(CASE WHEN f.LossType = 'Shift Handover' THEN dt.DowntimeSeconds/60.0 ELSE 0 END) AS [Shift Handover],
    SUM(CASE WHEN f.LossType = 'Trials' THEN dt.DowntimeSeconds/60.0 ELSE 0 END) AS [Trials],
    SUM(CASE WHEN f.LossType = 'Utilities' THEN dt.DowntimeSeconds/60.0 ELSE 0 END) AS [Utilities],
    SUM(CASE WHEN f.LossType = 'Weekly service' THEN dt.DowntimeSeconds/60.0 ELSE 0 END) AS [Weekly service],
    SUM(CASE WHEN f.LossType IS NULL AND dt.DowntimeSeconds >= 120  THEN dt.DowntimeSeconds/60.0 ELSE 0 END) AS [Unknown],
    SUM(CASE WHEN f.LossType = 'Varient Change' THEN dt.DowntimeSeconds/60.0 ELSE 0 END) AS [Varient Change Time],
    SUM(CASE WHEN f.LossType = 'Mould Change' THEN dt.DowntimeSeconds/60.0 ELSE 0 END) AS [Mould Change Time],
    SUM(CASE WHEN f.LossType = 'DAQ' THEN dt.DowntimeSeconds/60.0 ELSE 0 END) AS [DAQ],
    SUM(CASE WHEN f.LossType = 'Heat sealing bottle neck' THEN dt.DowntimeSeconds/60.0 ELSE 0 END) AS [Heat sealing bottle neck],
    SUM(CASE WHEN f.LossType = 'Input Quality' THEN dt.DowntimeSeconds/60.0 ELSE 0 END) AS [Input Quality],
    SUM(CASE WHEN f.LossType = 'ICW bottle neck' THEN dt.DowntimeSeconds/60.0 ELSE 0 END) AS [ICW bottle neck],
    SUM(CASE WHEN f.LossType = 'QCC project verification' THEN dt.DowntimeSeconds/60.0 ELSE 0 END) AS [QCC project verification],
    SUM(CASE WHEN f.LossType = 'Quality Inspection' THEN dt.DowntimeSeconds/60.0 ELSE 0 END) AS [Quality Inspection],
    SUM(CASE WHEN f.LossType = 'Separator Roll end' THEN dt.DowntimeSeconds/60.0 ELSE 0 END) AS [Separator Roll end],
    SUM(CASE WHEN f.LossType = 'Communication Meet' THEN dt.DowntimeSeconds/60.0 ELSE 0 END) AS [Communication Meet],
    SUM(CASE WHEN dt.LossType IS NULL AND dt.DowntimeSeconds < 120 THEN dt.DowntimeSeconds/60.0 ELSE 0 END) AS [Micro stoppages],
    COUNT(CASE WHEN f.LossType = 'Varient Change' THEN 1 END) AS [Varient Change],
    COUNT(CASE WHEN f.LossType = 'Mould Change' THEN 1 END) AS [Mould Change]

FROM DowntimeTracker dt
LEFT JOIN FaultCodes f
    ON dt.FaultCode = f.FaultKey

WHERE dt.StartTime >=  :startTime 
  AND dt.EndTime <=  :endTime 
  AND (:shift = '' OR :shift IS NULL OR dt.Shift = :shift)
  AND dt.LineKey =  :lineKey 
  --AND dt.DowntimeSeconds >= 120
  AND (
        dt.Parent IS NOT NULL
        OR NOT EXISTS (
            SELECT 1
            FROM DowntimeTracker d2
            WHERE d2.Parent = dt.DowntimeID
        )
      );