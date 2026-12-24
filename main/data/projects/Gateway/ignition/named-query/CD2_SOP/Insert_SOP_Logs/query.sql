INSERT INTO CD2_ChangeOver_SOP_Logs
(
plant,
line,
machine,
next_mold,
next_item_code,
changed_By,
EntryTimestamp
)
VALUES
(
    :plant,
    :line,
    :machine ,
    :nextMold ,
    :nextItemCode ,
    :changed_By ,
    GETDATE()
);
