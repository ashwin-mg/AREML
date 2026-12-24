def getTodayMoldOptions():
    """
    Browses every kpi_grid_mold_name tag under the GC folder, reads today's
    history (00:00:00 -> now) for each, and falls back to the current value
    when there is no history.
    Returns a list like: [{"value": "CH3", "label": "CH3"}, ...]
    """
    logger = system.util.getLogger("GridMoldOptions")

    ROOT_PATH = "[default]Edge Nodes/AREML/ABD2/P02/SEC01/SUBSEC01/GC"
    TAG_NAME = "kpi_grid_mold_name"
    EXCLUDED = ("", "NOT UPDATED")          # compared in upper case

    def clean(v):
        """Return a trimmed string, or None if the value must be excluded."""
        if v is None:
            return None
        s = str(v).strip()
        if s.upper() in EXCLUDED or s.lower() == "null" or s.lower() == "none":
            return None
        return s

    now = system.date.now()
    startOfDay = system.date.midnight(now)

    # -------------------------------------------------
    # 1. Browse all mold tags under the GC folder
    # -------------------------------------------------
    moldTagPaths = []
    try:
        results = system.tag.browse(
            path=ROOT_PATH,
            filter={"name": TAG_NAME, "recursive": True}
        )
        for r in results.getResults():
            if str(r["name"]) == TAG_NAME:
                moldTagPaths.append(str(r["fullPath"]))
    except Exception as e:
        logger.error("Tag browse failed: %s" % str(e))
        return []

    if not moldTagPaths:
        logger.warn("No '%s' tags found under %s" % (TAG_NAME, ROOT_PATH))
        return []

    # -------------------------------------------------
    # 2. Read today's history per tag
    #    (tags with no valid history are collected for fallback)
    # -------------------------------------------------
    molds = set()
    needFallback = []

    for path in moldTagPaths:
        foundValid = False
        try:
            history = system.tag.queryTagHistory(
                paths=[path],
                startDate=startOfDay,
                endDate=now,
                returnSize=-1,
                aggregationMode="LastValue",
                returnFormat="Wide",
                ignoreBadQuality=True
            )
            for row in system.dataset.toPyDataSet(history):
                mold = clean(row[1])
                if mold is not None:
                    molds.add(mold)
                    foundValid = True
        except Exception as e:
            logger.warn("History query failed for %s: %s" % (path, str(e)))

        if not foundValid:
            needFallback.append(path)

    # -------------------------------------------------
    # 3. Fallback: current value for tags without history
    # -------------------------------------------------
    if needFallback:
        try:
            values = system.tag.readBlocking(needFallback)
            for qv in values:
                if qv.quality.isGood():
                    mold = clean(qv.value)
                    if mold is not None:
                        molds.add(mold)
        except Exception as e:
            logger.warn("Current value read failed: %s" % str(e))

    # -------------------------------------------------
    # 4. Format output (unique + sorted)
    # -------------------------------------------------
    return [{"value": m, "label": m} for m in sorted(molds)]