
import threading

# General settings
LOGGER = system.util.getLogger('ABD2.KPI.Curing')
OVEN_PREFIX = 'OV'
HISTORY_HOURS = 120
SEED_FROM_HISTORY = True
_lock = threading.RLock()

# KPI tag names and expected values
_KPI = {
    'running': ('kpi_oven_status', 'Running'),
    'idle': ('kpi_oven_status', 'Idle'),
    'down': ('kpi_oven_status', 'Down'),
    'maint': ('kpi_oven_status', 'Maintenance'),
    'sli': ('kpi_is_sli', None),
    'efb': ('kpi_is_efb', None),
    'steam': ('kpi_is_steam', None),
    'wet': ('kpi_wet_cycle', None),
    'load': ('kpi_process_stage', 'LOADING'),
    'cure': ('kpi_process_stage', 'CURING'),
    'inter': ('kpi_process_stage', 'INTERDRY'),
    'dry': ('kpi_process_stage', 'DRY')
}

_ALSO_TRUE = {'steam': ['kpi_loading_cycle_steam', 'kpi_steam_cycle']}

# Oven cycle tags
_CYCLE_TAGS = ['kpi_loading_cycle', 'kpi_loading_cycle_efb', 'kpi_loading_cycle_steam', 'kpi_curing_cycle', 'kpi_steam_cycle', 'kpi_interdry_cycle', 'kpi_dry_cycle']

_FINAL_STAGE = {'SLI': 'DRY', 'EFB': 'DRY', 'STEAM': 'STEAM'}

# Recipe-wise cycle tags
CYCLE_TAG = {
    'SLI': {'loading': 'kpi_loading_cycle', 'curing': 'kpi_curing_cycle', 'interdry': 'kpi_interdry_cycle', 'dry': 'kpi_dry_cycle'},
    'EFB': {'loading': 'kpi_loading_cycle_efb', 'curing': 'kpi_curing_cycle', 'dry': 'kpi_interdry_cycle'},
    'STEAM': {'loading': 'kpi_loading_cycle_steam', 'steam': 'kpi_steam_cycle'}
}

STEP_LABEL = {'loading': 'Loading', 'curing': 'Curing', 'interdry': 'Intermediate', 'dry': 'Dry', 'steam': 'Steam Cycle'}
_SEQ = {'SLI': ['loading', 'curing', 'interdry', 'dry'], 'EFB': ['loading', 'curing', 'dry'], 'STEAM': ['loading', 'steam']}
_RECIPE_ORDER = ['SLI', 'EFB', 'STEAM']
_RECIPE_FLAG = {'SLI': 'kpi_is_sli', 'EFB': 'kpi_is_efb', 'STEAM': 'kpi_is_steam'}

RECIPE_TAGS = ['recipe_type', 'kpi_recipie']
_ALL_CYCLE_TAGS = sorted(set(t for steps in CYCLE_TAG.values() for t in steps.values()))
ALERT_OVER = 'Cycle time exceeded'

# Recipe standard-hours cache
_RECIPE_MASTER_QUERY = "SELECT Profile, StepName, StepSequence, TimeHours FROM dbo.CuringRecipeMaster ORDER BY Profile, StepSequence"
_STEP_ALIAS = {'intermediate': 'interdry', 'steam cycle': 'steam'}
_cache = {'hours': {}, 'loadedMs': 0}
_CACHE_TTL_MS = 60000

# Batch history stored in gateway memory
_STORE = {}


# Cleans input values and tag paths
def _clean(value):
    return unicode(value or '').strip().strip('"').strip("'").rstrip('/')


# Checks whether a tag value is ON
def _isTrue(value):
    return unicode(value).strip().lower() in ('true', '1', '1.0', 'yes', 'on') if value is not None else False


# Converts a tag path into its section path
def resolveSection(path):
    p = _clean(path)
    return p.rsplit('/', 1)[0] if p.split('/')[-1].lower().startswith('kpi_') else p


# Converts OV-01 into Oven 1
def _ovenLabel(name):
    digits = ''.join(c for c in unicode(name) if c.isdigit())
    return 'Oven %d' % int(digits) if digits else unicode(name)


# Formats hours
def _fmtH(h, signed=False):
    h = round(h, 1)
    value = '%d' % abs(h) if abs(h) == int(abs(h)) else '%.1f' % abs(h)
    sign = ('+' if h > 0 else '-' if h < 0 else '') if signed else ''
    return '%s%sh' % (sign, value)


# Formats milliseconds into time
def _t12(ms):
    d = system.date.fromMillis(ms)
    return system.date.format(d, 'h a' if system.date.getMinute(d) == 0 else 'h:mm a')


# =============================================================================
# OVEN LIST
# =============================================================================

# Finds ovens under the supplied section
class OvenList(object):

    def __init__(self, sectionPath):
        self.base = resolveSection(sectionPath)

    def names(self):
        if not self.base:
            return []
        try:
            return sorted(unicode(r['name']) for r in system.tag.browse(self.base).getResults() if r['hasChildren'] and unicode(r['name']).upper().startswith(OVEN_PREFIX))
        except:
            return []

    def path(self, name, tag=None):
        p = '%s/%s' % (self.base, name)
        return '%s/%s' % (p, tag) if tag else p

    def instances(self):
        return [{'id': n, 'ovenPath': self.path(n)} for n in self.names()]

    # Reads all requested tags from all available ovens
    def readTags(self, tagNames):
        names = self.names()
        if not names or not tagNames:
            return {}

        try:
            paths = [self.path(n, t) for n in names for t in tagNames]
            values = system.tag.readBlocking(paths)
            width = len(tagNames)
            return dict((n, dict(zip(tagNames, values[i * width:(i + 1) * width]))) for i, n in enumerate(names))
        except:
            return {}


# Returns oven list for dashboard repeater
def ovenList(basePath=None):
    return OvenList(basePath).instances()


# =============================================================================
# KPI COUNTS
# =============================================================================

# Checks whether an oven matches the requested KPI
def _matches(kind, ovenTags):
    if kind not in _KPI:
        return False

    tag, want = _KPI[kind]
    q = ovenTags.get(tag)

    if q is not None and q.quality.isGood() and q.value is not None:
        if (unicode(q.value).strip().lower() == unicode(want).lower()) if want is not None else _isTrue(q.value):
            return True

    for extra in _ALSO_TRUE.get(kind, []):
        q = ovenTags.get(extra)
        if q is not None and q.quality.isGood() and _isTrue(q.value):
            return True

    return False


# Counts ovens matching a KPI
def _countKpi(kind, ovens):
    if kind not in _KPI:
        return 0

    data = ovens.readTags(sorted(set([_KPI[kind][0]] + _ALSO_TRUE.get(kind, []))))
    return sum(1 for tags in data.values() if _matches(kind, tags))


# Finds the section path of the calling UDT
def _sectionOfUdt(parentPath, instanceName):
    parent, inst = _clean(parentPath), _clean(instanceName)
    candidates = [parent + inst if parent.endswith(']') else '%s/%s' % (parent, inst)] if inst else []
    candidates.append(parent)

    for path in candidates:
        if OvenList(path).names():
            return path

    return candidates[0] if candidates else ''


# Returns the requested KPI count
def getCount(parentPath, instanceName, kind):
    try:
        kind = _clean(kind).lower()
        section = _sectionOfUdt(parentPath, instanceName)

        if not section:
            return 0
        if kind == 'ovens':
            return len(OvenList(section).names())
        if kind == 'deviations':
            return Deviation(section).total()
        if kind not in _KPI:
            return 0

        return _countKpi(kind, OvenList(section))

    except Exception as e:
        LOGGER.warn('getCount: %s' % e)
        return 0


# =============================================================================
# PROCESS STAGE
# =============================================================================

# Identifies recipe and process stage from active cycle tags
def _nextState(prevType, prevStage, flags):
    t, s = prevType, prevStage

    if flags['kpi_loading_cycle']:
        return 'SLI', 'LOADING'
    if flags['kpi_loading_cycle_efb']:
        return 'EFB', 'LOADING'
    if flags['kpi_loading_cycle_steam']:
        return 'STEAM', 'LOADING'
    if flags['kpi_curing_cycle']:
        return t, 'CURING'
    if flags['kpi_steam_cycle']:
        return 'STEAM', 'STEAM'
    if flags['kpi_interdry_cycle']:
        return t, 'DRY' if t == 'EFB' else 'INTERDRY'
    if flags['kpi_dry_cycle']:
        return t, 'DRY'
    if s and s == _FINAL_STAGE.get(t):
        return t, 'COMPLETED'

    return t, s


# Updates recipe type and process stage
def updateOven(ovenPath):
    try:
        base = _clean(ovenPath)
        if not base:
            return

        paths = [base + '/' + n for n in _CYCLE_TAGS + ['recipe_type', 'recipe_stage']]

        with _lock:
            vals = system.tag.readBlocking(paths)
            n = len(_CYCLE_TAGS)

            if any(not v.quality.isGood() for v in vals[:n]):
                return

            flags = dict((name, _isTrue(v.value)) for name, v in zip(_CYCLE_TAGS, vals[:n]))
            prevType, prevStage = unicode(vals[n].value or ''), unicode(vals[n + 1].value or '')
            newType, newStage = _nextState(prevType, prevStage, flags)

            writePaths, writeVals = [], []

            if newStage == 'COMPLETED' and prevStage != 'COMPLETED':
                writePaths.append(base + '/recipe_completed_ms')
                writeVals.append(system.date.toMillis(system.date.now()))

            if newType != prevType:
                writePaths.append(base + '/recipe_type')
                writeVals.append(newType)

            if newStage != prevStage:
                writePaths.append(base + '/recipe_stage')
                writeVals.append(newStage)

            if writePaths:
                system.tag.writeBlocking(writePaths, writeVals)

            _captureCycles(base, newType or prevType)

    except Exception as e:
        LOGGER.warn('updateOven: %s' % e)


# =============================================================================
# STANDARD HOURS
# =============================================================================

# Converts recipe step names into standard names
def _normaliseStep(name):
    value = ' '.join(unicode(name or '').strip().lower().replace('-', ' ').replace('_', ' ').split())
    return _STEP_ALIAS.get(value, value)


# Loads standard hours from CuringRecipeMaster
def _loadStandardHours(force=False):
    nowMs = system.date.toMillis(system.date.now())

    if not force and _cache['hours'] and nowMs - _cache['loadedMs'] < _CACHE_TTL_MS:
        return _cache['hours']

    try:
        result = {}
        for row in system.db.runQuery(_RECIPE_MASTER_QUERY):
            recipe = unicode(row['Profile'] or '').strip().upper()
            step = _normaliseStep(row['StepName'])
            if recipe and step and row['TimeHours'] is not None:
                result.setdefault(recipe, {})[step] = float(row['TimeHours'])

        _cache['hours'], _cache['loadedMs'] = result, nowMs

    except Exception as e:
        LOGGER.warn('Standard hours query: %s' % e)

    return _cache['hours']


# Returns standard hours for a recipe step
def _standardHours(recipe, step):
    return _loadStandardHours().get(unicode(recipe or '').strip().upper(), {}).get(_normaliseStep(step))


# =============================================================================
# ACTIVE DEVIATIONS
# =============================================================================

# Identifies the recipe from recipe tags
def _recipeOf(qualifiedValues):
    for v in qualifiedValues:
        if v is not None and v.quality.isGood() and v.value is not None:
            recipe = unicode(v.value).strip().upper()
            if recipe in CYCLE_TAG:
                return recipe
    return ''


# Compares active cycle time with standard hours
def _evaluate(recipe, cycleVals, nowMs):
    for step, tag in CYCLE_TAG.get(recipe, {}).items():
        v = cycleVals.get(tag)

        if v is None or not v.quality.isGood() or not _isTrue(v.value) or v.timestamp is None:
            continue

        startMs = system.date.toMillis(v.timestamp)
        elapsed = (nowMs - startMs) / 3600000.0
        limit = _standardHours(recipe, step)

        if limit is None:
            continue

        return {
            'recipe': recipe,
            'step': step,
            'label': STEP_LABEL[step],
            'startMs': startMs,
            'elapsedHrs': elapsed,
            'limitHrs': limit,
            'exceeded': elapsed > limit,
            'overHrs': max(0.0, elapsed - limit),
            'limitMs': startMs + int(limit * 3600000)
        }

    return None


# Finds ovens whose active cycle exceeds standard hours
class Deviation(object):

    def __init__(self, sectionPath):
        self.ovens = OvenList(sectionPath)

    def rows(self):
        data = self.ovens.readTags(_ALL_CYCLE_TAGS + RECIPE_TAGS)
        if not data:
            return []

        nowMs = system.date.toMillis(system.date.now())
        found = []

        for name, tags in data.items():
            recipe = _recipeOf([tags.get(t) for t in RECIPE_TAGS])
            if not recipe:
                continue

            res = _evaluate(recipe, tags, nowMs)

            if res and res['exceeded']:
                since = system.date.format(system.date.fromMillis(res['limitMs']), 'HH:mm')
                found.append((res['overHrs'], {
                    'title': '%s - Cycle time' % name,
                    'since': '%s - since %s' % (res['label'], since),
                    'value': '%.1f h over limit' % res['overHrs'],
                    'color': '#f87171'
                }))

        found.sort(key=lambda item: -item[0])
        return [params for over, params in found]

    def total(self):
        return len(self.rows())

    def asDict(self):
        rows = self.rows()
        n = len(rows)
        return {'rows': rows, 'ovens': n, 'total': n, 'cycle': n, 'summary': '%d on %d ovens' % (n, n)}


# Returns active deviations for dashboard
def getDeviations(basePath=None):
    try:
        return Deviation(basePath).asDict()
    except Exception as e:
        LOGGER.warn('getDeviations: %s' % e)
        return {'rows': [], 'ovens': 0, 'total': 0, 'cycle': 0, 'summary': '0 on 0 ovens'}


# =============================================================================
# OVEN CARD
# =============================================================================

# Gets the current recipe of one oven
def _ovenRecipe(ovenPath):
    try:
        base = _clean(ovenPath)
        if not base:
            return ''
        return _recipeOf(system.tag.readBlocking([base + '/' + t for t in RECIPE_TAGS]))
    except:
        return ''


# Returns current cycle status and elapsed time
def getCycleStatusTime(ovenPath, recipe=None):
    try:
        base = _clean(ovenPath)
        if not base:
            return {'exceeded': False}

        paths = [base + '/' + t for t in _ALL_CYCLE_TAGS + RECIPE_TAGS]
        vals = system.tag.readBlocking(paths)
        n = len(_ALL_CYCLE_TAGS)

        rec = _recipeOf(vals[n:]) or (_clean(recipe).upper() if recipe else '')
        res = _evaluate(rec, dict(zip(_ALL_CYCLE_TAGS, vals[:n])), system.date.toMillis(system.date.now()))

        return res or {'exceeded': False}

    except Exception as e:
        LOGGER.warn('getCycleStatusTime: %s' % e)
        return {'exceeded': False}


# Returns alert text when cycle time exceeds standard
def getAlertText(ovenPath, recipe=None, stage=None):
    result = getCycleStatusTime(ovenPath, recipe)
    if 'elapsedHrs' not in result:
        return ''

    deviation = round(result['elapsedHrs'] - result['limitHrs'], 1)
    return '%s %s' % (ALERT_OVER, _fmtH(deviation, True)) if deviation > 0 else ''


# =============================================================================
# BATCH HISTORY
# =============================================================================

# Reads ON/OFF history and returns cycle start/end times
def _runs(path, now):
    try:
        ds = system.tag.queryTagHistory(paths=[path], startDate=system.date.addHours(now, -HISTORY_HOURS), endDate=now, returnSize=-1, returnFormat='Tall', includeBoundingValues=True, noInterpolation=True)
        if ds is None or ds.getRowCount() == 0:
            return []

        cols = [unicode(c).lower() for c in ds.getColumnNames()]
        iv, it = cols.index('value'), cols.index('timestamp')
        runs, start = [], None

        for r in range(ds.getRowCount()):
            on = _isTrue(ds.getValueAt(r, iv))
            ms = system.date.toMillis(ds.getValueAt(r, it))

            if on and start is None:
                start = ms
            elif not on and start is not None:
                runs.append((start, ms))
                start = None

        if start is not None:
            runs.append((start, None))

        return runs

    except:
        return []


# Rebuilds previous process steps from tag history
def _seedFromHistory(base, recipe, seq):
    steps, prev = {}, 0
    if not SEED_FROM_HISTORY:
        return steps

    now = system.date.now()

    for step in seq:
        runs = [r for r in _runs(base + '/' + CYCLE_TAG[recipe][step], now) if r[0] >= prev]
        if runs:
            startMs, endMs = runs[-1]
            steps[step] = [startMs, endMs or 0]
            prev = startMs

    return steps


# Captures process start/end and clears later steps when a new batch starts
def _captureCycles(base, recipe):
    seq = _SEQ.get(recipe)
    if not seq or not base:
        return None

    with _lock:
        rec = _STORE.get(base)

        if rec is None or rec['recipe'] != recipe:
            rec = {'recipe': recipe, 'steps': _seedFromHistory(base, recipe, seq)}
            _STORE[base] = rec

        steps = rec['steps']

        try:
            live = system.tag.readBlocking([base + '/' + CYCLE_TAG[recipe][s] for s in seq])
        except:
            return rec

        nowMs = system.date.toMillis(system.date.now())

        for i, step in enumerate(seq):
            lv = live[i]
            if not lv.quality.isGood():
                continue

            stamp = system.date.toMillis(lv.timestamp) if lv.timestamp is not None else nowMs
            on = _isTrue(lv.value)
            startMs, endMs = steps.get(step, [0, 0])

            if on and (startMs == 0 or endMs > 0):
                for later in seq[i + 1:]:
                    steps.pop(later, None)
                steps[step] = [stamp, 0]

            elif not on and startMs > 0 and endMs == 0:
                steps[step] = [startMs, max(stamp, startMs)]

        return rec


# Captures current oven cycle history
def captureOven(ovenPath):
    base = _clean(ovenPath)
    recipe = _ovenRecipe(base)
    return _captureCycles(base, recipe) if recipe else None


# Returns batch process dataset for one oven
def getBatchDataset(ovenPath, showPending=False):
    headers = ['Oven', 'Recipe', 'Process', 'Start', 'End', 'Actual', 'Standard', 'Deviation', 'Status']

    try:
        base = _clean(ovenPath)
        if not base:
            return system.dataset.toDataSet(headers, [])

        oven = _ovenLabel(base.split('/')[-1])
        recipe = _ovenRecipe(base)

        if recipe not in _SEQ:
            return system.dataset.toDataSet(headers, [])

        rec = _captureCycles(base, recipe)
        if rec is None:
            return system.dataset.toDataSet(headers, [])

        nowMs = system.date.toMillis(system.date.now())
        rows = []

        for step in _SEQ[recipe]:
            std = _standardHours(recipe, step)
            stdText = _fmtH(std) if std is not None else '--'
            startMs, endMs = rec['steps'].get(step, [0, 0])

            if startMs == 0:
                if showPending:
                    rows.append([oven, recipe, STEP_LABEL[step], '--', '--', '--', stdText, '--', 'Pending'])
                continue

            done = endMs > 0
            actual = max(0.0, ((endMs if done else nowMs) - startMs) / 3600000.0)

            rows.append([oven, recipe, STEP_LABEL[step], _t12(startMs), _t12(endMs) if done else '--', _fmtH(actual), stdText, _fmtH(actual - std, True) if std is not None else '--', 'Completed' if done else 'Running'])

        return system.dataset.toDataSet(headers, rows)

    except Exception as e:
        LOGGER.warn('getBatchDataset: %s' % e)
        return system.dataset.toDataSet(headers, [])


# =============================================================================
# RECIPE / OVEN / STAGE DATASET
# =============================================================================

# Returns recipe, oven, active stage, start time and elapsed hours
def getRecipeOvenDataset(basePath, recipe=None):
    headers = ['Recipe', 'Oven', 'Stage', 'Start', 'Hours']

    try:
        if not _clean(basePath):
            return system.dataset.toDataSet(headers, [])

        wanted = [_clean(recipe).upper()] if recipe else _RECIPE_ORDER
        ovens = OvenList(basePath)
        names = ovens.names()

        if not names:
            return system.dataset.toDataSet(headers, [])

        tagNames = sorted(set(_ALL_CYCLE_TAGS + _RECIPE_FLAG.values()))
        data = ovens.readTags(tagNames)
        nowMs = system.date.toMillis(system.date.now())
        rows = []

        for name in names:
            tags = data.get(name, {})

            for rec in _RECIPE_ORDER:
                if rec not in wanted or not _matches(rec.lower(), tags):
                    continue

                stage, startMs = '--', None

                for step in _SEQ[rec]:
                    q = tags.get(CYCLE_TAG[rec][step])
                    if q is not None and q.quality.isGood() and _isTrue(q.value):
                        stage = STEP_LABEL[step]
                        startMs = system.date.toMillis(q.timestamp) if q.timestamp is not None else None

                hours = round((nowMs - startMs) / 3600000.0, 1) if startMs else None
                rows.append([rec, _ovenLabel(name), stage, system.date.fromMillis(startMs) if startMs else None, hours])

        rows.sort(key=lambda r: (_RECIPE_ORDER.index(r[0]), r[1]))
        return system.dataset.toDataSet(headers, rows)

    except Exception as e:
        LOGGER.warn('getRecipeOvenDataset: %s' % e)
        return system.dataset.toDataSet(headers, [])

# =============================================================================
# CYCLE HISTORY SCREEN (oven + cycle dropdowns, history table)
# =============================================================================

_ALL = 'ALL'
_ALL_STEPS = ['loading', 'curing', 'interdry', 'dry', 'steam']


# Returns the cycle steps that apply to the oven's current recipe
def _stepsFor(ovenPath):
    recipe = _ovenRecipe(ovenPath)
    return recipe, list(_SEQ.get(recipe, _ALL_STEPS))


# Oven dropdown options: [{'value': <oven tag path>, 'label': 'OV-01'}]
def getOvenOptions(basePath=None):
    return [{'value': i['ovenPath'], 'label': i['id']} for i in OvenList(basePath).instances()]


# Cycle dropdown options for the selected oven: All cycles + steps of its recipe
def getCycleOptions(ovenPath=None):
    try:
        recipe, steps = _stepsFor(ovenPath)
        opts = [{'value': _ALL, 'label': 'All cycles'}]
        opts.extend({'value': s, 'label': STEP_LABEL[s]} for s in steps)
        return opts
    except Exception as e:
        LOGGER.warn('getCycleOptions: %s' % e)
        return [{'value': _ALL, 'label': 'All cycles'}]


# Cycle tag for a step. Falls back across recipes when the oven has no recipe set
def _tagFor(recipe, step):
    if recipe in CYCLE_TAG and step in CYCLE_TAG[recipe]:
        return CYCLE_TAG[recipe][step]
    for r in _RECIPE_ORDER:
        if step in CYCLE_TAG[r]:
            return CYCLE_TAG[r][step]
    return None


# Collects every run of the selected cycle(s) from batch start up to now
def _historyRuns(ovenPath, cycle, hours=None):
    base = _clean(ovenPath)
    if not base:
        return '', []

    recipe, steps = _stepsFor(base)
    cycle = _clean(cycle).lower()
    if cycle and cycle != _ALL.lower():
        steps = [s for s in steps if s == cycle]

    now = system.date.now()
    nowMs = system.date.toMillis(now)
    runs = []

    for step in steps:
        tag = _tagFor(recipe, step)
        if not tag:
            continue
        for startMs, endMs in _runs(base + '/' + tag, now):
            runs.append((startMs, endMs or 0, step))

    runs.sort(key=lambda r: r[0])
    return recipe, runs


# Returns cycle history table (oldest first, running cycle last)
def getCycleHistory(ovenPath, cycle=None):
    headers = ['Oven', 'Recipe', 'Cycle', 'Start', 'End', 'Actual (h)', 'Standard (h)', 'Deviation', 'Status']

    try:
        base = _clean(ovenPath)
        if not base:
            return system.dataset.toDataSet(headers, [])

        oven = base.split('/')[-1]
        recipe, runs = _historyRuns(base, cycle)
        nowMs = system.date.toMillis(system.date.now())
        rows = []

        for startMs, endMs, step in runs:
            done = endMs > 0
            actual = max(0.0, ((endMs if done else nowMs) - startMs) / 3600000.0)
            std = _standardHours(recipe, step) if recipe else None
            fmt = lambda ms: system.date.format(system.date.fromMillis(ms), 'dd-MMM HH:mm')
            dev = '%+.1f' % (actual - std) if std is not None else '--'

            rows.append([oven, recipe or '--', STEP_LABEL[step], fmt(startMs), fmt(endMs) if done else '--',
                         '%.1f' % actual, '%.1f' % std if std is not None else '--', dev,
                         'Completed' if done else 'Running'])

        return system.dataset.toDataSet(headers, rows)

    except Exception as e:
        LOGGER.warn('getCycleHistory: %s' % e)
        return system.dataset.toDataSet(headers, [])


# Returns summary strip values: oven, recipe, started, now, total hours, current stage
def getCycleHistorySummary(ovenPath, cycle=None):
    out = {'oven': '--', 'recipe': '--', 'started': '--', 'now': system.date.format(system.date.now(), 'dd-MMM HH:mm'),
           'totalHours': '0.0 h', 'current': '--'}

    try:
        base = _clean(ovenPath)
        if not base:
            return out

        recipe, runs = _historyRuns(base, cycle)
        out['oven'] = base.split('/')[-1]
        out['recipe'] = recipe or '--'

        if runs:
            nowMs = system.date.toMillis(system.date.now())
            out['started'] = system.date.format(system.date.fromMillis(runs[0][0]), 'dd-MMM HH:mm')
            out['totalHours'] = '%.1f h' % ((nowMs - runs[0][0]) / 3600000.0)
            running = [r for r in runs if r[1] == 0]
            last = running[-1] if running else runs[-1]
            out['current'] = '%s (%s)' % (STEP_LABEL[last[2]], 'Running' if running else 'Completed')

    except Exception as e:
        LOGGER.warn('getCycleHistorySummary: %s' % e)

    return out