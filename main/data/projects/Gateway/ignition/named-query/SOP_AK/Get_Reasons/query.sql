SELECT Reasons AS label, Reasons AS value
From dbo.Reasons_per_phase
where Phase = :phase

UNION ALL

SELECT 'Other' AS label, 'Other' AS value