SELECT
    COUNT(*) AS TotalRelease,

    SUM(
        CASE
            WHEN ReleaseType = 'Major Release'
            THEN 1
            ELSE 0
        END
    ) AS MajorRelease,

    SUM(
        CASE
            WHEN ReleaseType = 'Minor Release'
            THEN 1
            ELSE 0
        END
    ) AS MinorRelease,

    SUM(
        CASE
            WHEN ReleaseType = 'Patch Release'
            THEN 1
            ELSE 0
        END
    ) AS PatchRelease,

    MAX(
        CASE
            WHEN IsCurrent = 1
            THEN VersionNo
        END
    ) AS CurrentVersion

FROM Version_Master;