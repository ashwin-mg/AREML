/*==============================================================================
  Generic Multi-Plant Database Schema (Refactored from CD2_* tables)
  Target Engine : Microsoft SQL Server (2019 / 2022+)
  Database      : CD_Generic (separate database)
  Description   :
    - Creates separate database [CD_Generic].
    - Creates master table dbo.Plant (PK: PlantKey, matching areml.dbo.Plant).
    - Removes CD2_ / CD_ prefixes from all 29 operational & master tables.
    - Adds/standardizes PlantKey (INT NOT NULL) with FK -> dbo.Plant(PlantKey)
      across all child tables so data from CD1, CD2, CD3, ... can coexist.
    - Adds PRIMARY KEY CLUSTERED to tables that previously lacked a PK.
    - Adds NONCLUSTERED indexes on all FK columns, natural keys, and
      high-volume operational timestamp/filter columns.
==============================================================================*/

IF DB_ID(N'CD_Generic') IS NULL
BEGIN
    CREATE DATABASE [CD_Generic];
END;
GO

USE [CD_Generic];
GO

SET ANSI_NULLS ON;
SET QUOTED_IDENTIFIER ON;
GO

/*------------------------------------------------------------------------------
  1. MASTER PLANT TABLE (dbo.Plant)
------------------------------------------------------------------------------*/
CREATE TABLE dbo.Plant (
    PlantKey         INT IDENTITY(1,1) NOT NULL,
    PlantID          NVARCHAR(50)      NOT NULL,
    EnterpriseKey    INT               NULL,
    PlantName        NVARCHAR(100)     NOT NULL,
    PlantDesc        NVARCHAR(255)     NULL,
    DateOfInsert     DATETIME          NULL CONSTRAINT DF_Plant_DateOfInsert DEFAULT (GETDATE()),
    InsertedBy       NVARCHAR(100)     NULL,
    LastModifiedDate DATETIME          NULL,
    ModifiedBy       NVARCHAR(100)     NULL,
    ProjectName      NVARCHAR(100)     NULL,
    TagName          NVARCHAR(500)     NULL,
    CONSTRAINT PK_Plant_PlantKey PRIMARY KEY CLUSTERED (PlantKey),
    CONSTRAINT UQ_Plant_PlantID UNIQUE (PlantID)
);
GO

CREATE NONCLUSTERED INDEX IX_Plant_PlantName
    ON dbo.Plant (PlantName) INCLUDE (PlantID);
GO

/*------------------------------------------------------------------------------
  2. PLANT HIERARCHY (LINE & MACHINES)
------------------------------------------------------------------------------*/
CREATE TABLE dbo.Line (
    LineKey     INT IDENTITY(1,1) NOT NULL,
    PlantKey    INT               NOT NULL,
    LineID      VARCHAR(20)       NOT NULL CONSTRAINT DF_Line_LineID DEFAULT (''),
    LineName    VARCHAR(20)       NOT NULL,
    CreatedDate DATETIME          NOT NULL CONSTRAINT DF_Line_CreatedDate DEFAULT (GETDATE()),
    CreatedBy   VARCHAR(50)       NULL,
    UpdatedDate DATETIME          NOT NULL CONSTRAINT DF_Line_UpdatedDate DEFAULT (GETDATE()),
    UpdatedBy   VARCHAR(50)       NULL,
    CONSTRAINT PK_Line PRIMARY KEY CLUSTERED (LineKey),
    CONSTRAINT FK_Line_Plant FOREIGN KEY (PlantKey) REFERENCES dbo.Plant (PlantKey),
    CONSTRAINT UQ_Line_Plant_LineID UNIQUE (PlantKey, LineID),
    CONSTRAINT UQ_Line_Plant_LineName UNIQUE (PlantKey, LineName)
);
GO

CREATE NONCLUSTERED INDEX IX_Line_PlantKey
    ON dbo.Line (PlantKey) INCLUDE (LineName);
GO

CREATE TABLE dbo.Machines (
    MachineKey   INT IDENTITY(1,1) NOT NULL,
    PlantKey     INT               NOT NULL,
    LineKey      INT               NOT NULL,
    MachineName  NVARCHAR(20)      NOT NULL,
    MachineTon   NVARCHAR(50)      NULL,
    MachineID    NVARCHAR(10)      NULL,
    PreviousName NVARCHAR(20)      NULL,
    CreatedDate  DATETIME          NOT NULL CONSTRAINT DF_Machines_CreatedDate DEFAULT (GETDATE()),
    CreatedBy    NVARCHAR(50)      NULL,
    UpdatedDate  DATETIME          NULL,
    UpdatedBy    NVARCHAR(50)      NULL,
    CONSTRAINT PK_Machines PRIMARY KEY CLUSTERED (MachineKey),
    CONSTRAINT FK_Machines_Plant FOREIGN KEY (PlantKey) REFERENCES dbo.Plant (PlantKey),
    CONSTRAINT FK_Machines_Line  FOREIGN KEY (LineKey)  REFERENCES dbo.Line (LineKey),
    CONSTRAINT UQ_Machines_Plant_Line_Name UNIQUE (PlantKey, LineKey, MachineName)
);
GO

CREATE NONCLUSTERED INDEX IX_Machines_PlantKey_LineKey
    ON dbo.Machines (PlantKey, LineKey) INCLUDE (MachineName, MachineID);
GO

CREATE NONCLUSTERED INDEX IX_Machines_LineKey
    ON dbo.Machines (LineKey);
GO

/*------------------------------------------------------------------------------
  3. CLASSIFICATION, FAULT & DEFECT MASTERS
------------------------------------------------------------------------------*/
CREATE TABLE dbo.Category (
    CategoryKey      INT IDENTITY(1,1) NOT NULL,
    PlantKey         INT               NOT NULL,
    CategoryID       NVARCHAR(50)      NOT NULL,
    CategoryName     NVARCHAR(100)     NOT NULL,
    DateOfInsert     DATETIME          NULL CONSTRAINT DF_Category_DateOfInsert DEFAULT (GETDATE()),
    InsertedBy       NVARCHAR(100)     NULL,
    LastModifiedDate DATETIME          NULL,
    ModifiedBy       NVARCHAR(100)     NULL,
    CONSTRAINT PK_Category PRIMARY KEY CLUSTERED (CategoryKey),
    CONSTRAINT FK_Category_Plant FOREIGN KEY (PlantKey) REFERENCES dbo.Plant (PlantKey),
    CONSTRAINT UQ_Category_Plant_CategoryID UNIQUE (PlantKey, CategoryID)
);
GO

CREATE NONCLUSTERED INDEX IX_Category_PlantKey
    ON dbo.Category (PlantKey) INCLUDE (CategoryID, CategoryName);
GO

CREATE TABLE dbo.Class (
    ClassKey         INT IDENTITY(1,1) NOT NULL,
    PlantKey         INT               NOT NULL,
    ClassID          NVARCHAR(50)      NOT NULL,
    ClassName        NVARCHAR(100)     NOT NULL,
    DateOfInsert     DATETIME          NULL CONSTRAINT DF_Class_DateOfInsert DEFAULT (GETDATE()),
    InsertedBy       NVARCHAR(100)     NULL,
    LastModifiedDate DATETIME          NULL,
    ModifiedBy       NVARCHAR(100)     NULL,
    CONSTRAINT PK_Class PRIMARY KEY CLUSTERED (ClassKey),
    CONSTRAINT FK_Class_Plant FOREIGN KEY (PlantKey) REFERENCES dbo.Plant (PlantKey),
    CONSTRAINT UQ_Class_Plant_ClassID UNIQUE (PlantKey, ClassID)
);
GO

CREATE NONCLUSTERED INDEX IX_Class_PlantKey
    ON dbo.Class (PlantKey) INCLUDE (ClassID, ClassName);
GO

CREATE TABLE dbo.SubClass (
    SubClassKey      INT IDENTITY(1,1) NOT NULL,
    PlantKey         INT               NOT NULL,
    SubClassID       NVARCHAR(50)      NOT NULL,
    SubClassName     NVARCHAR(100)     NOT NULL,
    DateOfInsert     DATETIME          NULL CONSTRAINT DF_SubClass_DateOfInsert DEFAULT (GETDATE()),
    InsertedBy       NVARCHAR(100)     NULL,
    LastModifiedDate DATETIME          NULL,
    ModifiedBy       NVARCHAR(100)     NULL,
    CONSTRAINT PK_SubClass PRIMARY KEY CLUSTERED (SubClassKey),
    CONSTRAINT FK_SubClass_Plant FOREIGN KEY (PlantKey) REFERENCES dbo.Plant (PlantKey),
    CONSTRAINT UQ_SubClass_Plant_SubClassID UNIQUE (PlantKey, SubClassID)
);
GO

CREATE NONCLUSTERED INDEX IX_SubClass_PlantKey
    ON dbo.SubClass (PlantKey) INCLUDE (SubClassID, SubClassName);
GO

CREATE TABLE dbo.FaultCodes (
    FaultKey         INT IDENTITY(1,1) NOT NULL,
    PlantKey         INT               NOT NULL,
    ClassKey         INT               NULL,
    SubClassKey      INT               NULL,
    FaultCode        NVARCHAR(255)     NULL,
    DowntimeType     NVARCHAR(50)      NULL,
    RootCause        NVARCHAR(MAX)     NULL,
    LossType         NVARCHAR(MAX)     NULL,
    Active           BIT               NOT NULL CONSTRAINT DF_FaultCodes_Active DEFAULT (1),
    CreatedBy        NVARCHAR(150)     NULL,
    UpdatedBy        NVARCHAR(150)     NULL,
    EntryTimestamp   DATETIME          NULL CONSTRAINT DF_FaultCodes_EntryTimestamp DEFAULT (GETDATE()),
    UpdatedTimestamp DATETIME          NULL,
    CONSTRAINT PK_FaultCodes PRIMARY KEY CLUSTERED (FaultKey),
    CONSTRAINT FK_FaultCodes_Plant    FOREIGN KEY (PlantKey)    REFERENCES dbo.Plant (PlantKey),
    CONSTRAINT FK_FaultCodes_Class    FOREIGN KEY (ClassKey)    REFERENCES dbo.Class (ClassKey),
    CONSTRAINT FK_FaultCodes_SubClass FOREIGN KEY (SubClassKey) REFERENCES dbo.SubClass (SubClassKey)
);
GO

CREATE NONCLUSTERED INDEX IX_FaultCodes_PlantKey_Active
    ON dbo.FaultCodes (PlantKey, Active) INCLUDE (FaultCode, DowntimeType, ClassKey, SubClassKey);
GO

CREATE NONCLUSTERED INDEX IX_FaultCodes_ClassKey
    ON dbo.FaultCodes (ClassKey);
GO

CREATE NONCLUSTERED INDEX IX_FaultCodes_SubClassKey
    ON dbo.FaultCodes (SubClassKey);
GO

CREATE TABLE dbo.Defects (
    DefectId         INT IDENTITY(1,1) NOT NULL,
    PlantKey         INT               NOT NULL,
    DefectCode       NVARCHAR(50)      NULL,
    Process          NVARCHAR(100)     NULL,
    CreatedBy        NVARCHAR(100)     NULL,
    UpdatedBy        NVARCHAR(100)     NULL,
    EntryTimestamp   DATETIME          NULL CONSTRAINT DF_Defects_EntryTimestamp DEFAULT (GETDATE()),
    UpdatedTimestamp DATETIME          NULL,
    RejectionType    NVARCHAR(100)     NULL,
    Enabled          BIT               NULL CONSTRAINT DF_Defects_Enabled DEFAULT (1),
    CONSTRAINT PK_Defects PRIMARY KEY CLUSTERED (DefectId),
    CONSTRAINT FK_Defects_Plant FOREIGN KEY (PlantKey) REFERENCES dbo.Plant (PlantKey)
);
GO

CREATE NONCLUSTERED INDEX IX_Defects_PlantKey_Enabled
    ON dbo.Defects (PlantKey, Enabled) INCLUDE (DefectCode, Process, RejectionType);
GO

CREATE TABLE dbo.PlannedScheduleType (
    Id              INT IDENTITY(1,1) NOT NULL,
    PlantKey        INT               NOT NULL,
    [type]          NVARCHAR(255)     NOT NULL,
    entrytimestamp  DATETIME2(7)      NULL CONSTRAINT DF_PlannedScheduleType_entrytimestamp DEFAULT (GETDATE()),
    updatetimestamp DATETIME2(7)      NULL,
    insertedby      NVARCHAR(255)     NOT NULL,
    updatedby       NVARCHAR(255)     NULL,
    enabled         BIT               NOT NULL CONSTRAINT DF_PlannedScheduleType_enabled DEFAULT (1),
    CONSTRAINT PK_PlannedScheduleType PRIMARY KEY CLUSTERED (Id),
    CONSTRAINT FK_PlannedScheduleType_Plant FOREIGN KEY (PlantKey) REFERENCES dbo.Plant (PlantKey)
);
GO

CREATE NONCLUSTERED INDEX IX_PlannedScheduleType_PlantKey_Enabled
    ON dbo.PlannedScheduleType (PlantKey, enabled) INCLUDE ([type]);
GO

/*------------------------------------------------------------------------------
  4. ITEMS & RECIPES
------------------------------------------------------------------------------*/
CREATE TABLE dbo.ItemCodeData (
    ID              INT IDENTITY(1,1) NOT NULL,
    PlantKey        INT               NOT NULL,
    item_code       NVARCHAR(50)      NULL,
    description     NVARCHAR(255)     NULL,
    createdBy       NVARCHAR(100)     NULL,
    updatedBy       NVARCHAR(100)     NULL,
    EntryTimeStamp  DATETIME2(7)      NULL CONSTRAINT DF_ItemCodeData_EntryTimeStamp DEFAULT (GETDATE()),
    UpdateTimeStamp DATETIME          NULL,
    Enabled         BIT               NULL CONSTRAINT DF_ItemCodeData_Enabled DEFAULT (1),
    Category        NVARCHAR(50)      NULL,
    MoldName        NVARCHAR(50)      NULL,
    Subclass        NVARCHAR(20)      NULL,
    CONSTRAINT PK_ItemCodeData PRIMARY KEY CLUSTERED (ID),
    CONSTRAINT FK_ItemCodeData_Plant FOREIGN KEY (PlantKey) REFERENCES dbo.Plant (PlantKey)
);
GO

CREATE NONCLUSTERED INDEX IX_ItemCodeData_PlantKey_ItemCode
    ON dbo.ItemCodeData (PlantKey, item_code) INCLUDE (MoldName, Category, Subclass, Enabled);
GO

CREATE TABLE dbo.Recipe_Details (
    ID              INT IDENTITY(1,1) NOT NULL,
    PlantKey        INT               NOT NULL,
    LineKey         INT               NULL,
    MachineKey      INT               NULL,
    Recipe          NVARCHAR(50)      NULL,
    MoldName        NVARCHAR(40)      NULL,
    Class           NVARCHAR(20)      NULL,
    Sub_Class       NVARCHAR(20)      NULL,
    Category        VARCHAR(50)       NULL,
    CycleTime       FLOAT             NULL,
    Cavity          INT               NULL,
    CreatedBy       NVARCHAR(20)      NULL,
    CreatedDateTime DATETIME          NOT NULL CONSTRAINT DF_Recipe_Details_CreatedDateTime DEFAULT (GETDATE()),
    UpdatedBy       NVARCHAR(20)      NULL,
    UpdatedDateTime DATETIME          NULL,
    Description     NVARCHAR(50)      NULL,
    enabled         BIT               NULL CONSTRAINT DF_Recipe_Details_enabled DEFAULT (1),
    CONSTRAINT PK_Recipe_Details PRIMARY KEY CLUSTERED (ID),
    CONSTRAINT FK_Recipe_Details_Plant   FOREIGN KEY (PlantKey)   REFERENCES dbo.Plant (PlantKey),
    CONSTRAINT FK_Recipe_Details_Line    FOREIGN KEY (LineKey)    REFERENCES dbo.Line (LineKey),
    CONSTRAINT FK_Recipe_Details_Machine FOREIGN KEY (MachineKey) REFERENCES dbo.Machines (MachineKey)
);
GO

CREATE NONCLUSTERED INDEX IX_Recipe_Details_PlantKey_Recipe
    ON dbo.Recipe_Details (PlantKey, Recipe) INCLUDE (LineKey, MachineKey, MoldName, CycleTime, Cavity, enabled);
GO

CREATE NONCLUSTERED INDEX IX_Recipe_Details_LineKey_MachineKey
    ON dbo.Recipe_Details (LineKey, MachineKey);
GO

CREATE TABLE dbo.Recipe_Details_Master (
    ID              INT IDENTITY(1,1) NOT NULL,
    PlantKey        INT               NOT NULL,
    MachineName     NVARCHAR(MAX)     NULL,
    MoldName        NVARCHAR(40)      NULL,
    Class           NVARCHAR(20)      NULL,
    Sub_Class       NVARCHAR(20)      NULL,
    Category        VARCHAR(50)       NULL,
    CycleTime       FLOAT             NULL,
    Cavity          INT               NULL,
    CreatedBy       NVARCHAR(20)      NULL,
    CreatedDateTime DATETIME          NOT NULL CONSTRAINT DF_Recipe_Details_Master_CreatedDateTime DEFAULT (GETDATE()),
    UpdatedBy       NVARCHAR(20)      NULL,
    UpdatedDateTime DATETIME          NULL CONSTRAINT DF_Recipe_Details_Master_UpdatedDateTime DEFAULT (GETDATE()),
    Description     NVARCHAR(50)      NULL,
    Revision        INT               NOT NULL CONSTRAINT DF_Recipe_Details_Master_Revision DEFAULT (0),
    CONSTRAINT PK_Recipe_Details_Master PRIMARY KEY CLUSTERED (ID),
    CONSTRAINT FK_Recipe_Details_Master_Plant FOREIGN KEY (PlantKey) REFERENCES dbo.Plant (PlantKey)
);
GO

CREATE NONCLUSTERED INDEX IX_Recipe_Details_Master_PlantKey_MoldName
    ON dbo.Recipe_Details_Master (PlantKey, MoldName) INCLUDE (Revision, CycleTime, Cavity);
GO

/*------------------------------------------------------------------------------
  5. DOWNTIME, REJECTION & PART-NUMBER TRACKING
------------------------------------------------------------------------------*/
CREATE TABLE dbo.DowntimeTracker (
    DowntimeID        INT IDENTITY(1,1) NOT NULL,
    PlantKey          INT               NOT NULL,
    SectionKey        INT               NULL,
    ClassKey          INT               NULL,
    LineKey           INT               NULL,
    SubClassKey       INT               NULL,
    CategoryKey       INT               NULL,
    MachineKey        INT               NULL,
    Machine           NVARCHAR(50)      NULL,
    StartTime         DATETIME          NULL,
    EndTime           DATETIME          NULL,
    DowntimeSeconds   INT               NULL,
    Recipe            VARCHAR(50)       NULL,
    Shift             VARCHAR(1)        NULL,
    DowntimeType      VARCHAR(100)      NULL,
    FaultKey          INT               NULL,
    Comments          NVARCHAR(MAX)     NULL,
    CreatedBy         NVARCHAR(100)     NULL,
    UpdatedBy         NVARCHAR(100)     NULL,
    EntryTimestamp    DATETIME          NULL CONSTRAINT DF_DowntimeTracker_EntryTimestamp DEFAULT (GETDATE()),
    UpdatedTimestamp  DATETIME          NULL,
    Approved          BIT               NULL CONSTRAINT DF_DowntimeTracker_Approved DEFAULT (0),
    ApprovedBy        NVARCHAR(100)     NULL,
    ApprovedTimestamp DATETIME          NULL,
    ScheduledEndTime  DATETIME          NULL,
    StdCycleTime      FLOAT             NULL,
    ProductionLost    FLOAT             NULL,
    RootCause         NVARCHAR(255)     NULL,
    ImmediateAction   NVARCHAR(255)     NULL,
    LossType          NVARCHAR(MAX)     NULL,
    FaultCode         NVARCHAR(255)     NULL,
    ItemCode          NVARCHAR(255)     NULL,
    Parent            INT               NULL,
    isSplit           BIT               NOT NULL CONSTRAINT DF_DowntimeTracker_isSplit DEFAULT (0),
    CONSTRAINT PK_DowntimeTracker PRIMARY KEY CLUSTERED (DowntimeID),
    CONSTRAINT FK_DowntimeTracker_Plant    FOREIGN KEY (PlantKey)    REFERENCES dbo.Plant (PlantKey),
    CONSTRAINT FK_DowntimeTracker_Line     FOREIGN KEY (LineKey)     REFERENCES dbo.Line (LineKey),
    CONSTRAINT FK_DowntimeTracker_Machine  FOREIGN KEY (MachineKey)  REFERENCES dbo.Machines (MachineKey),
    CONSTRAINT FK_DowntimeTracker_Class    FOREIGN KEY (ClassKey)    REFERENCES dbo.Class (ClassKey),
    CONSTRAINT FK_DowntimeTracker_SubClass FOREIGN KEY (SubClassKey) REFERENCES dbo.SubClass (SubClassKey),
    CONSTRAINT FK_DowntimeTracker_Category FOREIGN KEY (CategoryKey) REFERENCES dbo.Category (CategoryKey),
    CONSTRAINT FK_DowntimeTracker_Fault    FOREIGN KEY (FaultKey)    REFERENCES dbo.FaultCodes (FaultKey)
);
GO

CREATE NONCLUSTERED INDEX IX_DowntimeTracker_PlantKey_StartTime
    ON dbo.DowntimeTracker (PlantKey, StartTime DESC) INCLUDE (LineKey, MachineKey, DowntimeSeconds, FaultKey, Shift, Approved);
GO

CREATE NONCLUSTERED INDEX IX_DowntimeTracker_LineKey_MachineKey
    ON dbo.DowntimeTracker (LineKey, MachineKey);
GO

CREATE NONCLUSTERED INDEX IX_DowntimeTracker_FaultKey
    ON dbo.DowntimeTracker (FaultKey);
GO

CREATE NONCLUSTERED INDEX IX_DowntimeTracker_Class_SubClass_Cat
    ON dbo.DowntimeTracker (ClassKey, SubClassKey, CategoryKey);
GO

CREATE TABLE dbo.DowntimeSchedule (
    id              INT IDENTITY(1,1) NOT NULL,
    PlantKey        INT               NOT NULL,
    Line            NVARCHAR(20)      NULL,
    MachineName     NVARCHAR(50)      NULL,
    [Type]          NVARCHAR(50)      NULL,
    A               FLOAT             NULL,
    B               FLOAT             NULL,
    C               FLOAT             NULL,
    insertedby      VARCHAR(50)       NULL,
    updatedby       VARCHAR(50)       NULL,
    entrytimestamp  DATETIME          NOT NULL CONSTRAINT DF_DowntimeSchedule_entrytimestamp DEFAULT (GETDATE()),
    updatetimestamp DATETIME          NULL,
    enable          BIT               NULL CONSTRAINT DF_DowntimeSchedule_enable DEFAULT (1),
    ActionDate      DATE              NULL,
    CONSTRAINT PK_DowntimeSchedule PRIMARY KEY CLUSTERED (id),
    CONSTRAINT FK_DowntimeSchedule_Plant FOREIGN KEY (PlantKey) REFERENCES dbo.Plant (PlantKey)
);
GO

CREATE NONCLUSTERED INDEX IX_DowntimeSchedule_PlantKey_ActionDate
    ON dbo.DowntimeSchedule (PlantKey, ActionDate) INCLUDE (Line, MachineName, [Type], enable);
GO

CREATE TABLE dbo.DowntimeSchedule_Master (
    Id              INT IDENTITY(1,1) NOT NULL,
    PlantKey        INT               NOT NULL,
    Line            INT               NULL,
    MachineName     NVARCHAR(50)      NULL,
    [Type]          VARCHAR(50)       NULL,
    StandardTime    FLOAT             NULL,
    Unit            NVARCHAR(50)      NULL,
    Shift           NVARCHAR(50)      NULL,
    InsertedBy      VARCHAR(50)       NULL,
    EntryTimestamp  DATETIME2(7)      NOT NULL CONSTRAINT DF_DowntimeSchedule_Master_EntryTimestamp DEFAULT (GETDATE()),
    UpdatedBy       VARCHAR(50)       NULL,
    UpdateTimestamp DATETIME          NULL,
    CONSTRAINT PK_DowntimeSchedule_Master PRIMARY KEY CLUSTERED (Id),
    CONSTRAINT FK_DowntimeSchedule_Master_Plant FOREIGN KEY (PlantKey) REFERENCES dbo.Plant (PlantKey)
);
GO

CREATE NONCLUSTERED INDEX IX_DowntimeSchedule_Master_PlantKey_Machine
    ON dbo.DowntimeSchedule_Master (PlantKey, Line, MachineName) INCLUDE ([Type], StandardTime, Shift);
GO

CREATE TABLE dbo.RejectionTracker (
    RejectionID    INT IDENTITY(1,1) NOT NULL,
    PlantKey       INT               NOT NULL,
    SectionKey     INT               NULL,
    Classkey       INT               NULL,
    SubClassKey    INT               NULL,
    CategoryKey    INT               NULL,
    LineKey        INT               NULL,
    MachineKey     INT               NULL,
    Recipe         VARCHAR(100)      NULL,
    DefectCode     NVARCHAR(MAX)     NULL,
    RejectionCount INT               NULL,
    Comments       NVARCHAR(MAX)     NULL,
    CreatedBy      NVARCHAR(100)     NULL,
    EntryTimestamp DATETIME2(7)      NOT NULL CONSTRAINT DF_RejectionTracker_EntryTimestamp DEFAULT (GETDATE()),
    Shift          CHAR(3)           NULL,
    [Date]         DATETIME          NULL,
    ItemCode       NVARCHAR(100)     NULL,
    RejectionType  NVARCHAR(200)     NULL,
    Process        NVARCHAR(200)     NULL,
    CONSTRAINT PK_RejectionTracker PRIMARY KEY CLUSTERED (RejectionID),
    CONSTRAINT FK_RejectionTracker_Plant    FOREIGN KEY (PlantKey)    REFERENCES dbo.Plant (PlantKey),
    CONSTRAINT FK_RejectionTracker_Line     FOREIGN KEY (LineKey)     REFERENCES dbo.Line (LineKey),
    CONSTRAINT FK_RejectionTracker_Machine  FOREIGN KEY (MachineKey)  REFERENCES dbo.Machines (MachineKey),
    CONSTRAINT FK_RejectionTracker_Class    FOREIGN KEY (Classkey)    REFERENCES dbo.Class (ClassKey),
    CONSTRAINT FK_RejectionTracker_SubClass FOREIGN KEY (SubClassKey) REFERENCES dbo.SubClass (SubClassKey),
    CONSTRAINT FK_RejectionTracker_Category FOREIGN KEY (CategoryKey) REFERENCES dbo.Category (CategoryKey)
);
GO

CREATE NONCLUSTERED INDEX IX_RejectionTracker_PlantKey_EntryTimestamp
    ON dbo.RejectionTracker (PlantKey, EntryTimestamp DESC) INCLUDE (LineKey, MachineKey, RejectionCount, Shift, [Date]);
GO

CREATE NONCLUSTERED INDEX IX_RejectionTracker_LineKey_MachineKey
    ON dbo.RejectionTracker (LineKey, MachineKey);
GO

CREATE NONCLUSTERED INDEX IX_RejectionTracker_Class_SubClass_Cat
    ON dbo.RejectionTracker (Classkey, SubClassKey, CategoryKey);
GO

CREATE TABLE dbo.PNTracking (
    ID         INT IDENTITY(1,1) NOT NULL,
    PlantKey   INT               NOT NULL,
    MoldName   NVARCHAR(100)     NOT NULL,
    PARTNUMBER VARCHAR(100)      NULL,
    STARTTIME  DATETIME          NOT NULL,
    ENDTIME    DATETIME          NULL,
    LineKey    INT               NOT NULL,
    MachineKey INT               NOT NULL,
    Operator   VARCHAR(100)      NULL,
    CYCLETIME  FLOAT             NULL,
    CONSTRAINT PK_PNTracking PRIMARY KEY CLUSTERED (ID),
    CONSTRAINT FK_PNTracking_Plant   FOREIGN KEY (PlantKey)   REFERENCES dbo.Plant (PlantKey),
    CONSTRAINT FK_PNTracking_Line    FOREIGN KEY (LineKey)    REFERENCES dbo.Line (LineKey),
    CONSTRAINT FK_PNTracking_Machine FOREIGN KEY (MachineKey) REFERENCES dbo.Machines (MachineKey)
);
GO

CREATE NONCLUSTERED INDEX IX_PNTracking_PlantKey_StartTime
    ON dbo.PNTracking (PlantKey, STARTTIME DESC) INCLUDE (LineKey, MachineKey, MoldName, PARTNUMBER, ENDTIME);
GO

CREATE NONCLUSTERED INDEX IX_PNTracking_LineKey_MachineKey
    ON dbo.PNTracking (LineKey, MachineKey);
GO

/*------------------------------------------------------------------------------
  6. CHANGEOVER & SOP MANAGEMENT
------------------------------------------------------------------------------*/
CREATE TABLE dbo.ChangeoverTypes (
    Id               INT IDENTITY(1,1) NOT NULL,
    PlantKey         INT               NOT NULL,
    ChangeoverType   NVARCHAR(200)     NULL,
    InsertedBy       NVARCHAR(200)     NULL,
    EntryTimestamp   DATETIME          NOT NULL CONSTRAINT DF_ChangeoverTypes_EntryTimestamp DEFAULT (GETDATE()),
    UpdatedBy        NVARCHAR(200)     NULL,
    UpdatedTimestamp DATETIME          NULL,
    CONSTRAINT PK_ChangeoverTypes PRIMARY KEY CLUSTERED (Id),
    CONSTRAINT FK_ChangeoverTypes_Plant FOREIGN KEY (PlantKey) REFERENCES dbo.Plant (PlantKey)
);
GO

CREATE NONCLUSTERED INDEX IX_ChangeoverTypes_PlantKey
    ON dbo.ChangeoverTypes (PlantKey) INCLUDE (ChangeoverType);
GO

CREATE TABLE dbo.SOPDefinition_Master (
    Id              INT IDENTITY(1,1) NOT NULL,
    PlantKey        INT               NOT NULL,
    FormId          INT               NOT NULL,
    StepNumber      INT               NOT NULL,
    StepDescription VARCHAR(255)      NOT NULL,
    StdTime         INT               NULL,
    Unit            CHAR(1)           NULL,
    CONSTRAINT PK_SOPDefinition_Master PRIMARY KEY CLUSTERED (Id),
    CONSTRAINT FK_SOPDefinition_Master_Plant          FOREIGN KEY (PlantKey) REFERENCES dbo.Plant (PlantKey),
    CONSTRAINT FK_SOPDefinition_Master_ChangeoverType FOREIGN KEY (FormId)   REFERENCES dbo.ChangeoverTypes (Id)
);
GO

CREATE NONCLUSTERED INDEX IX_SOPDefinition_Master_PlantKey_FormId
    ON dbo.SOPDefinition_Master (PlantKey, FormId, StepNumber);
GO

CREATE TABLE dbo.ChangeOverSOP (
    Id             INT IDENTITY(1,1) NOT NULL,
    PlantKey       INT               NOT NULL,
    StepKey        INT               NULL,
    LineKey        INT               NULL,
    MoldName       NVARCHAR(MAX)     NULL,
    SectionKey     INT               NULL,
    EntryTimestamp DATETIME          NOT NULL CONSTRAINT DF_ChangeOverSOP_EntryTimestamp DEFAULT (GETDATE()),
    StopTimestamp  DATETIME          NULL,
    InsertedBy     VARCHAR(50)       NULL,
    FormId         INT               NULL,
    StepNumber     INT               NULL,
    SessionId      NVARCHAR(50)      NULL,
    FormUId        NVARCHAR(50)      NULL,
    Duration       DECIMAL(10,2)     NULL,
    Itemcode       NVARCHAR(MAX)     NULL,
    MachineKey     INT               NULL,
    CONSTRAINT PK_ChangeOverSOP PRIMARY KEY CLUSTERED (Id),
    CONSTRAINT FK_ChangeOverSOP_Plant           FOREIGN KEY (PlantKey)   REFERENCES dbo.Plant (PlantKey),
    CONSTRAINT FK_ChangeOverSOP_ChangeoverTypes FOREIGN KEY (FormId)     REFERENCES dbo.ChangeoverTypes (Id),
    CONSTRAINT FK_ChangeOverSOP_Line            FOREIGN KEY (LineKey)    REFERENCES dbo.Line (LineKey),
    CONSTRAINT FK_ChangeOverSOP_Machine         FOREIGN KEY (MachineKey) REFERENCES dbo.Machines (MachineKey)
);
GO

CREATE NONCLUSTERED INDEX IX_ChangeOverSOP_PlantKey_EntryTimestamp
    ON dbo.ChangeOverSOP (PlantKey, EntryTimestamp DESC) INCLUDE (FormId, LineKey, MachineKey, SessionId, Duration);
GO

CREATE NONCLUSTERED INDEX IX_ChangeOverSOP_FormId
    ON dbo.ChangeOverSOP (FormId);
GO

CREATE NONCLUSTERED INDEX IX_ChangeOverSOP_LineKey_MachineKey
    ON dbo.ChangeOverSOP (LineKey, MachineKey);
GO

CREATE TABLE dbo.ChangeoverStandardTypes (
    ID                 INT IDENTITY(1,1) NOT NULL,
    PlantKey           INT               NOT NULL,
    Changeover_Type    VARCHAR(100)      NULL,
    Step_Order         INT               NULL,
    Standard_Time_Mins DECIMAL(10,2)     NULL CONSTRAINT DF_ChangeoverStandardTypes_StdTime DEFAULT (0),
    enabled            BIT               NULL,
    CONSTRAINT PK_ChangeoverStandardTypes PRIMARY KEY CLUSTERED (ID),
    CONSTRAINT FK_ChangeoverStandardTypes_Plant FOREIGN KEY (PlantKey) REFERENCES dbo.Plant (PlantKey)
);
GO

CREATE NONCLUSTERED INDEX IX_ChangeoverStandardTypes_PlantKey
    ON dbo.ChangeoverStandardTypes (PlantKey, enabled) INCLUDE (Changeover_Type, Step_Order, Standard_Time_Mins);
GO

CREATE TABLE dbo.ChangeoverStandardSteps (
    ID                 INT IDENTITY(1,1) NOT NULL,
    PlantKey           INT               NOT NULL,
    Changeover_Type    VARCHAR(50)       NOT NULL,
    Step               VARCHAR(1000)     NOT NULL,
    Operator           VARCHAR(50)       NOT NULL,
    Standard_Time_Mins DECIMAL(10,2)     NULL CONSTRAINT DF_ChangeoverStandardSteps_StdTime DEFAULT (0),
    enabled            BIT               NULL,
    CONSTRAINT PK_ChangeoverStandardSteps PRIMARY KEY CLUSTERED (ID),
    CONSTRAINT FK_ChangeoverStandardSteps_Plant FOREIGN KEY (PlantKey) REFERENCES dbo.Plant (PlantKey)
);
GO

CREATE NONCLUSTERED INDEX IX_ChangeoverStandardSteps_PlantKey_Type
    ON dbo.ChangeoverStandardSteps (PlantKey, Changeover_Type, enabled);
GO

CREATE TABLE dbo.ChangeOver_SOP_Logs (
    ID             INT IDENTITY(1,1) NOT NULL,
    PlantKey       INT               NOT NULL,
    line           INT               NULL,
    machine        NVARCHAR(200)     NULL,
    next_mold      NVARCHAR(200)     NULL,
    next_item_code NVARCHAR(200)     NULL,
    changed_By     NVARCHAR(100)     NULL,
    EntryTimestamp DATETIME          NULL CONSTRAINT DF_ChangeOver_SOP_Logs_EntryTimestamp DEFAULT (GETDATE()),
    endTime        DATETIME          NULL,
    CONSTRAINT PK_ChangeOver_SOP_Logs PRIMARY KEY CLUSTERED (ID),
    CONSTRAINT FK_ChangeOver_SOP_Logs_Plant FOREIGN KEY (PlantKey) REFERENCES dbo.Plant (PlantKey)
);
GO

CREATE NONCLUSTERED INDEX IX_ChangeOver_SOP_Logs_PlantKey_EntryTimestamp
    ON dbo.ChangeOver_SOP_Logs (PlantKey, EntryTimestamp DESC) INCLUDE (line, machine, next_mold);
GO

CREATE TABLE dbo.ChangeoverType_Logs (
    ID                 INT IDENTITY(1,1) NOT NULL,
    PlantKey           INT               NOT NULL,
    SOP_ID             INT               NULL,
    Changeover_Type    NVARCHAR(50)      NULL,
    Standard_Time_Mins INT               NULL,
    StepOrder          INT               NULL,
    Start_Time         DATETIME          NULL,
    End_Time           DATETIME          NULL,
    Duration           INT               NULL,
    Deviation          INT               NULL,
    EntryTimestamp     DATETIME          NOT NULL CONSTRAINT DF_ChangeoverType_Logs_EntryTimestamp DEFAULT (GETDATE()),
    Username           NVARCHAR(250)     NULL,
    CONSTRAINT PK_ChangeoverType_Logs PRIMARY KEY CLUSTERED (ID),
    CONSTRAINT FK_ChangeoverType_Logs_Plant  FOREIGN KEY (PlantKey) REFERENCES dbo.Plant (PlantKey),
    CONSTRAINT FK_ChangeoverType_Logs_SOPLog FOREIGN KEY (SOP_ID)   REFERENCES dbo.ChangeOver_SOP_Logs (ID)
);
GO

CREATE NONCLUSTERED INDEX IX_ChangeoverType_Logs_PlantKey_EntryTimestamp
    ON dbo.ChangeoverType_Logs (PlantKey, EntryTimestamp DESC) INCLUDE (SOP_ID, Changeover_Type, Duration);
GO

CREATE NONCLUSTERED INDEX IX_ChangeoverType_Logs_SOP_ID
    ON dbo.ChangeoverType_Logs (SOP_ID);
GO

CREATE TABLE dbo.step_logs (
    id                INT IDENTITY(1,1) NOT NULL,
    PlantKey          INT               NOT NULL,
    changeovertype_id INT               NOT NULL,
    sop_log_id        INT               NOT NULL,
    step_id           INT               NOT NULL,
    startDatetime     DATETIME          NULL,
    endDatetime       DATETIME          NULL,
    notes             NVARCHAR(MAX)     NULL,
    username          NVARCHAR(250)     NULL,
    entrytimestamp    DATETIME          NULL CONSTRAINT DF_step_logs_entrytimestamp DEFAULT (GETDATE()),
    duration          INT               NULL,
    CONSTRAINT PK_step_logs PRIMARY KEY CLUSTERED (id),
    CONSTRAINT FK_step_logs_Plant          FOREIGN KEY (PlantKey)          REFERENCES dbo.Plant (PlantKey),
    CONSTRAINT FK_step_logs_SOPLog         FOREIGN KEY (sop_log_id)        REFERENCES dbo.ChangeOver_SOP_Logs (ID),
    CONSTRAINT FK_step_logs_ChangeoverType FOREIGN KEY (changeovertype_id) REFERENCES dbo.ChangeoverType_Logs (ID),
    CONSTRAINT FK_step_logs_Step           FOREIGN KEY (step_id)           REFERENCES dbo.ChangeoverStandardSteps (ID)
);
GO

CREATE NONCLUSTERED INDEX IX_step_logs_PlantKey_EntryTimestamp
    ON dbo.step_logs (PlantKey, entrytimestamp DESC) INCLUDE (sop_log_id, changeovertype_id, step_id, duration);
GO

CREATE NONCLUSTERED INDEX IX_step_logs_SOPLog
    ON dbo.step_logs (sop_log_id);
GO

CREATE NONCLUSTERED INDEX IX_step_logs_ChangeoverType
    ON dbo.step_logs (changeovertype_id);
GO

CREATE NONCLUSTERED INDEX IX_step_logs_StepId
    ON dbo.step_logs (step_id);
GO

/*------------------------------------------------------------------------------
  7. KPI DEFINITIONS & INSTANCES
------------------------------------------------------------------------------*/
CREATE TABLE dbo.KPI_Definition (
    KPIDefinitionKey         INT IDENTITY(1,1) NOT NULL,
    PlantKey                 INT               NOT NULL,
    KPIDefinitionID          NVARCHAR(50)      NOT NULL,
    KPIDefinitionName        NVARCHAR(50)      NULL,
    KPIDefinitionDescription NVARCHAR(50)      NULL,
    KPIDefinitionEntityType  NVARCHAR(50)      NULL,
    KPIDefinitionFormula     NVARCHAR(500)     NULL,
    UOMKey                   INT               NULL,
    CONSTRAINT PK_KPI_Definition PRIMARY KEY CLUSTERED (KPIDefinitionKey),
    CONSTRAINT FK_KPI_Definition_Plant FOREIGN KEY (PlantKey) REFERENCES dbo.Plant (PlantKey),
    CONSTRAINT UQ_KPI_Definition_Plant_ID UNIQUE (PlantKey, KPIDefinitionID)
);
GO

CREATE NONCLUSTERED INDEX IX_KPI_Definition_PlantKey
    ON dbo.KPI_Definition (PlantKey) INCLUDE (KPIDefinitionID, KPIDefinitionName);
GO

CREATE TABLE dbo.KPI_Instance (
    KPIInstanceKey       INT IDENTITY(1,1) NOT NULL,
    PlantKey             INT               NOT NULL,
    KPIInstanceID        NVARCHAR(100)     NOT NULL,
    KPIDefinitionKey     INT               NOT NULL,
    KPIInstanceName      VARCHAR(100)      NULL,
    KPIInstanceTiming    VARCHAR(20)       NULL,
    KPIInstanceTarget    VARCHAR(20)       NULL,
    KPIInstanceEntityKey NVARCHAR(50)      NULL,
    InstanceType         NVARCHAR(50)      NULL,
    KPIFormulas          NVARCHAR(MAX)     NULL,
    CONSTRAINT PK_KPI_Instance PRIMARY KEY CLUSTERED (KPIInstanceKey),
    CONSTRAINT FK_KPI_Instance_Plant      FOREIGN KEY (PlantKey)         REFERENCES dbo.Plant (PlantKey),
    CONSTRAINT FK_KPI_Instance_Definition FOREIGN KEY (KPIDefinitionKey) REFERENCES dbo.KPI_Definition (KPIDefinitionKey),
    CONSTRAINT UQ_KPI_Instance_Plant_ID UNIQUE (PlantKey, KPIInstanceID)
);
GO

CREATE NONCLUSTERED INDEX IX_KPI_Instance_PlantKey
    ON dbo.KPI_Instance (PlantKey) INCLUDE (KPIDefinitionKey, KPIInstanceName);
GO

CREATE NONCLUSTERED INDEX IX_KPI_Instance_DefinitionKey
    ON dbo.KPI_Instance (KPIDefinitionKey);
GO

/*------------------------------------------------------------------------------
  8. SHIFTS & ROSTER MANAGEMENT
------------------------------------------------------------------------------*/
CREATE TABLE dbo.ShiftTable (
    ID               INT IDENTITY(1,1) NOT NULL,
    PlantKey         INT               NOT NULL,
    ShiftID          VARCHAR(10)       NULL,
    ShiftName        VARCHAR(10)       NULL,
    StartTime        TIME(7)           NULL,
    EndTime          TIME(7)           NULL,
    DateOfInsert     DATETIME          NULL CONSTRAINT DF_ShiftTable_DateOfInsert DEFAULT (GETDATE()),
    InsertedBy       VARCHAR(100)      NULL,
    LastModifiedDate DATETIME          NULL,
    ModifiedBy       VARCHAR(100)      NULL,
    CONSTRAINT PK_ShiftTable PRIMARY KEY CLUSTERED (ID),
    CONSTRAINT FK_ShiftTable_Plant FOREIGN KEY (PlantKey) REFERENCES dbo.Plant (PlantKey)
);
GO

CREATE NONCLUSTERED INDEX IX_ShiftTable_PlantKey_ShiftID
    ON dbo.ShiftTable (PlantKey, ShiftID) INCLUDE (ShiftName, StartTime, EndTime);
GO

CREATE TABLE dbo.ShiftSchedule (
    schedule_id      INT IDENTITY(1,1) NOT NULL,
    PlantKey         INT               NOT NULL,
    [Emp.code]       VARCHAR(50)       NULL,
    [Emp.Name]       VARCHAR(200)      NULL,
    [Resp.]          VARCHAR(200)      NULL,
    [Weekly Off Day] VARCHAR(50)       NULL,
    [Mobile No's]    VARCHAR(50)       NULL,
    [1]  VARCHAR(20) NULL, [2]  VARCHAR(20) NULL, [3]  VARCHAR(20) NULL, [4]  VARCHAR(20) NULL, [5]  VARCHAR(20) NULL,
    [6]  VARCHAR(20) NULL, [7]  VARCHAR(20) NULL, [8]  VARCHAR(20) NULL, [9]  VARCHAR(20) NULL, [10] VARCHAR(20) NULL,
    [11] VARCHAR(20) NULL, [12] VARCHAR(20) NULL, [13] VARCHAR(20) NULL, [14] VARCHAR(20) NULL, [15] VARCHAR(20) NULL,
    [16] VARCHAR(20) NULL, [17] VARCHAR(20) NULL, [18] VARCHAR(20) NULL, [19] VARCHAR(20) NULL, [20] VARCHAR(20) NULL,
    [21] VARCHAR(20) NULL, [22] VARCHAR(20) NULL, [23] VARCHAR(20) NULL, [24] VARCHAR(20) NULL, [25] VARCHAR(20) NULL,
    [26] VARCHAR(20) NULL, [27] VARCHAR(20) NULL, [28] VARCHAR(20) NULL, [29] VARCHAR(20) NULL, [30] VARCHAR(20) NULL,
    created_by       VARCHAR(100)      NULL,
    entry_timestamp  DATETIME          NULL CONSTRAINT DF_ShiftSchedule_entry_timestamp DEFAULT (GETDATE()),
    CONSTRAINT PK_ShiftSchedule PRIMARY KEY CLUSTERED (schedule_id),
    CONSTRAINT FK_ShiftSchedule_Plant FOREIGN KEY (PlantKey) REFERENCES dbo.Plant (PlantKey)
);
GO

CREATE NONCLUSTERED INDEX IX_ShiftSchedule_PlantKey_EmpCode
    ON dbo.ShiftSchedule (PlantKey, [Emp.code]) INCLUDE ([Emp.Name]);
GO

CREATE TABLE dbo.DailyRoasterManagment (
    ID               INT IDENTITY(1,1) NOT NULL,
    PlantKey         INT               NOT NULL,
    [Machine Number] VARCHAR(50)       NULL,
    [Old Machine No] VARCHAR(50)       NULL,
    Line             VARCHAR(50)       NULL,
    [Operator Code]  VARCHAR(50)       NULL,
    [Operator Name]  VARCHAR(100)      NULL,
    Sup              VARCHAR(100)      NULL,
    [Shift Incharge] VARCHAR(100)      NULL,
    Remarks          VARCHAR(MAX)      NULL,
    entrytimestamp   DATETIME          NULL CONSTRAINT DF_DailyRoasterManagment_entrytimestamp DEFAULT (GETDATE()),
    updatetimestamp  DATETIME          NULL,
    enable           BIT               NULL CONSTRAINT DF_DailyRoasterManagment_enable DEFAULT (1),
    ActionDate       DATE              NULL,
    Shift            VARCHAR(1)        NULL,
    CONSTRAINT PK_DailyRoasterManagment PRIMARY KEY CLUSTERED (ID),
    CONSTRAINT FK_DailyRoasterManagment_Plant FOREIGN KEY (PlantKey) REFERENCES dbo.Plant (PlantKey)
);
GO

CREATE NONCLUSTERED INDEX IX_DailyRoasterManagment_PlantKey_ActionDate
    ON dbo.DailyRoasterManagment (PlantKey, ActionDate, Shift) INCLUDE (Line, [Machine Number], [Operator Code], enable);
GO
