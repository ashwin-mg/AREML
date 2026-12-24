INSERT INTO DowntimeTracker  (
    Sectionkey,
    SubSectionKey,
    LineKey,
    EquipmentKey,  
    StartTime,
    EndTime,
    Shift,
    ItemCode,
    StdCycleTime,
    EntryTimestamp
)
VALUES (
    :Sectionkey,
    :SubsecKey,
    :LineKey,
    :EquipmentKey,
    :StartTime,
    :EndTime,
    :Shift,
    :ItemCode,
    :StdCycleTime,
    :StartTime
)