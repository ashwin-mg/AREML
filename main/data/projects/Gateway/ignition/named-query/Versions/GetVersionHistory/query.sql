SELECT
    Id,
    VersionNo,
    ReleaseDate,
    ReleaseType,
    ReleasedBy,
    IsCurrent
FROM Version_Master
ORDER BY ReleaseDate DESC;