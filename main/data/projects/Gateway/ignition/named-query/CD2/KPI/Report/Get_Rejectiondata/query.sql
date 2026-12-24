SELECT
    l.LineName,
    m.MachineName,
    rt.RejectionType,
    SUM(rt.RejectionCount) AS TotalRejection
FROM CD2_RejectionTracker rt
LEFT JOIN CD2_Line l
    ON l.LineKey = rt.LineKey
LEFT JOIN CD2_Machines m
    ON m.MachineKey = rt.MachineKey
WHERE (:shift IS NULL OR :shift = '' OR rt.Shift = :shift)
      AND CAST(rt.Date as DATE) = CAST(:date AS DATE)
GROUP BY
    l.LineName,
    m.MachineName,
    rt.RejectionType
ORDER BY
    l.LineName,
    rt.RejectionType;
