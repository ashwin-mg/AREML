INSERT INTO DowntimeTracker
(
   
    EndTime,
    EntryTimestamp,
    EquipmentKey,   
    LineKey,
    SectionKey,
    Shift,
    StartTime,
    SubSectionKey  
)
VALUES
( 
     
    NULL,          -- EndTime
    GETDATE(),          -- EntryTimestamp   
     :EquipmentKey ,                 -- EquipmentKey     
     :LineKey ,                  -- LineKey         
     :SectionKey ,                  -- SectionKey
     :Shift ,                -- Shift  
     :StartTime , -- StartTime 
     :SubSectionKey                -- SubSectionKey 
);