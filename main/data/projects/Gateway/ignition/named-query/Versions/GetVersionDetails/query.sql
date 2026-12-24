SELECT
    Id,
    VersionNo,
    ReleaseDate,
    ReleaseType,
    ReleasedBy,
    ReleaseNotes,
    IsCurrent
FROM Version_Master
WHERE Id = :versionId;