-- Ensure only one version is flagged as current
UPDATE Version_Master SET IsCurrent = 0 WHERE :IsCurrent = 1 AND Id <> :Id;

UPDATE Version_Master
SET VersionNo = :VersionNo,
    ReleaseDate = :ReleaseDate,
    ReleaseType = :ReleaseType,
    ReleasedBy = :ReleasedBy,
    ReleaseNotes = :ReleaseNotes,
    IsCurrent = :IsCurrent
WHERE Id = :Id;