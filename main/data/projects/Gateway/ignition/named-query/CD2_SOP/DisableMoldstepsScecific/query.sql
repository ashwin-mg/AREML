UPDATE CD2_ChangeoverStandardSteps
SET enabled = 0
WHERE ID = :ID;

UPDATE CT
SET CT.enabled =
    CASE
        WHEN EXISTS (
            SELECT 1
            FROM CD2_ChangeoverStandardSteps CS
            WHERE CS.Changeover_Type = CT.Changeover_Type
              AND CS.enabled = 1
        )
        THEN 1
        ELSE 0
    END
FROM CD2_ChangeoverStandardTypes CT
WHERE CT.Changeover_Type = (
    SELECT Changeover_Type
    FROM CD2_ChangeoverStandardSteps
    WHERE ID = :ID
);