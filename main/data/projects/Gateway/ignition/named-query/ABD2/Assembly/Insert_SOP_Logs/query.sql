INSERT INTO dbo.ChangeOver_SOP_Logs
(
    plant,
    section,
    line,
    from_variant,
    to_variant,
    changed_By
)
VALUES
(
    :plant,
    :section,
    :line,
    :from_variant,
    :to_variant,
    :changed_By
);
