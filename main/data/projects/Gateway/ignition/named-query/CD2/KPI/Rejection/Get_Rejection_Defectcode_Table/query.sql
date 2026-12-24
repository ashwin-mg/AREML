SELECT
    ROW_NUMBER() OVER (ORDER BY (SELECT NULL)) AS Serial_No,
    *
FROM CD2_Defects
where Enabled = 1 AND RejectionType IS NOT NULL;