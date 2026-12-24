-- Ensure only one version is flagged as current
UPDATE Version_Master SET IsCurrent = 0 WHERE :IsCurrent = 1;

INSERT INTO Version_Master (VersionNo, ReleaseDate, ReleaseType, ReleasedBy, ReleaseNotes, IsCurrent)
VALUES (:VersionNo, :ReleaseDate, :ReleaseType, :ReleasedBy, :ReleaseNotes, :IsCurrent);