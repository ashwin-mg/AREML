import threading

# Runtime state only (caches and lock) - all settings live in _cfg()
_lock = threading.RLock()
_state = {'store': {}, 'hours': {}, 'loadedMs': 0}


# =============================================================================
# SETTINGS & HELPERS
# =============================================================================

# All fixed settings. EFB final dry uses the InterdryCycle tag.
def _cfg():
    load, cure, inter, dry, steam = 'kpi_loading_cycle', 'kpi_curing_cycle', 'kpi_interdry_cycle', 'kpi_dry_cycle', 'kpi_steam_cycle'
    return {
        'prefix': 'OV', 'historyHours': 120, 'exportHours': 720, 'cacheMs': 60000,
        'recipes': ['SLI', 'EFB', 'STEAM'],
        'flag': {'SLI': 'kpi_is_sli', 'EFB': 'kpi_is_efb', 'STEAM': 'kpi_is_steam'},
        'seq': {
            'SLI': [('loading', load), ('curing', cure), ('interdry', inter), ('dry', dry)],
            'EFB': [('loading', load), ('curing', cure), ('dry', inter)],
            'STEAM': [('loading', load), ('steam', steam)]
        },
        'label': {'loading': 'Loading', 'curing': 'Curing', 'interdry': 'Intermediate', 'dry': 'Dry', 'steam': 'Steam Cycle'},
        'status': {'running': 'Running', 'idle': 'Idle', 'down': 'Down', 'maint': 'Maintenance'},
        'boolKpi': {'sli': 'kpi_is_sli', 'efb': 'kpi_is_efb', 'steam': 'kpi_is_steam', 'wet': 'kpi_wet_cycle'},
        'stageKpi': {'load': 'LOADING', 'cure': 'CURING', 'inter': 'INTERDRY', 'dry': 'DRY'},
        'cycles': [('ALL', 'All cycles'), ('loading_sli', 'Loading - SLI'), ('loading_efb', 'Loading - EFB'),
                   ('loading_steam', 'Loading - STEAM'), ('curing', 'Curing'), ('interdry', 'Intermediate'),
                   ('dry', 'Dry'), ('steam', 'Steam Cycle')],
        'historyHeaders': ['Oven', 'Recipe', 'Cycle', 'Start', 'End', 'Actual (h)', 'Standard (h)', 'Deviation', 'Status']
    }


def _log():
    return system.util.getLogger('ABD2.KPI.Curing')


def _now():
    return system.date.toMillis(system.date.now())


def _clean(value):
    return unicode(value or '').strip().strip('"').strip("'").rstrip('/')


def _isTrue(value):
    return value is not None and unicode(value).strip().lower() in ('true', '1', '1.0', 'yes', 'on')


def _flags():
    c = _cfg()
    return [c['flag'][r] for r in c['recipes']]


def _cycleTags():
    return sorted(set(t for steps in _cfg()['seq'].values() for s, t in steps))


# Good-quality value of a tag in a {name: QualifiedValue} dict, else None
def _val(tags, name):
    q = tags.get(name)
    return q.value if q is not None and q.quality.isGood() else None


def _on(tags, name):
    return _isTrue(_val(tags, name))


def _text(tags, name):
    v = _val(tags, name)
    return unicode(v).strip() if v is not None else ''


def _read(base, names):
    return dict(zip(names, system.tag.readBlocking([base + '/' + n for n in names])))


def _ovenLabel(name):
    digits = ''.join(c for c in unicode(name) if c.isdigit())
    return 'Oven %d' % int(digits) if digits else unicode(name)


def _fmtH(h, signed=False):
    h = round(h, 1)
    value = '%d' % abs(h) if abs(h) == int(abs(h)) else '%.1f' % abs(h)
    return '%s%sh' % (('+' if h > 0 else '-' if h < 0 else '') if signed else '', value)


def _t12(ms):
    d = system.date.fromMillis(ms)
    return system.date.format(d, 'h a' if system.date.getMinute(d) == 0 else 'h:mm a')


# Recipe from the recipe flag tags
def _recipe(tags):
    c = _cfg()
    return next((r for r in c['recipes'] if _on(tags, c['flag'][r])), '')


# Active stage = last cycle of the recipe sequence that is ON
def _stage(tags, recipe=None):
    recipe = recipe or _recipe(tags)
    active = [s for s, t in _cfg()['seq'].get(recipe, []) if _on(tags, t)]
    return recipe, (active[-1].upper() if active else '')


# Recipe of one oven (direct tags)
def _ovenRecipe(base):
    try:
        return _recipe(_read(_clean(base), _flags()))
    except:
        return ''


# =============================================================================
# OVEN LIST
# =============================================================================

class OvenList(object):

    def __init__(self, sectionPath):
        p = _clean(sectionPath)
        self.base = p.rsplit('/', 1)[0] if p.split('/')[-1].lower().startswith('kpi_') else p

    def names(self):
        try:
            prefix = _cfg()['prefix']
            return sorted(unicode(r['name']) for r in system.tag.browse(self.base).getResults()
                          if r['hasChildren'] and unicode(r['name']).upper().startswith(prefix)) if self.base else []
        except:
            return []

    def path(self, name, tag=None):
        return '%s/%s/%s' % (self.base, name, tag) if tag else '%s/%s' % (self.base, name)

    def instances(self):
        return [{'id': n, 'ovenPath': self.path(n)} for n in self.names()]

    # {oven: {tag: QualifiedValue}} for all ovens in one read
    def readTags(self, tagNames):
        names = self.names()
        if not names or not tagNames:
            return {}
        try:
            values = system.tag.readBlocking([self.path(n, t) for n in names for t in tagNames])
            w = len(tagNames)
            return dict((n, dict(zip(tagNames, values[i * w:(i + 1) * w]))) for i, n in enumerate(names))
        except:
            return {}


def ovenList(basePath=None):
    try:
        return OvenList(basePath).instances()
    except Exception as e:
        _log().warn('ovenList: %s' % e)
        return []


def getOvenOptions(basePath=None):
    return [{'value': i['ovenPath'], 'label': i['id']} for i in ovenList(basePath)]


def getCycleOptions(ovenPath=None):
    return [{'value': v, 'label': l} for v, l in _cfg()['cycles']]


# Shift text from the shift tag. Bad quality / missing tag gives 'No Shift', never an error.
def getShift():
    try:
        q = system.tag.readBlocking(['[default]Shift/ShiftStartDate'])[0]
        if not q.quality.isGood() or q.value is None:
            return 'No Shift'
        v = system.date.parse(q.value, 'MMM d, yyyy, h:mm:ss a') if isinstance(q.value, basestring) else q.value
        h = system.date.getHour24(v)
        return 'Shift A - 06:00-14:00' if 6 <= h < 14 else 'Shift B - 14:00-22:00' if 14 <= h < 22 else 'Shift C - 22:00-06:00'
    except:
        return 'No Shift'


# =============================================================================
# STANDARD HOURS & DEVIATIONS
# =============================================================================

def _step(name):
    v = ' '.join(unicode(name or '').strip().lower().replace('-', ' ').replace('_', ' ').split())
    return {'intermediate': 'interdry', 'steam cycle': 'steam'}.get(v, v)


# Standard hours of a recipe step from CuringRecipeMaster (cached)
def _standard(recipe, step):
    now = _now()
    if not (_state['hours'] and now - _state['loadedMs'] < _cfg()['cacheMs']):
        try:
            result = {}
            for row in system.db.runQuery('SELECT Profile, StepName, StepSequence, TimeHours FROM dbo.CuringRecipeMaster ORDER BY Profile, StepSequence'):
                r, s = unicode(row['Profile'] or '').strip().upper(), _step(row['StepName'])
                if r and s and row['TimeHours'] is not None:
                    result.setdefault(r, {})[s] = float(row['TimeHours'])
            _state['hours'], _state['loadedMs'] = result, now
        except Exception as e:
            _log().warn('Standard hours query: %s' % e)
    return _state['hours'].get(unicode(recipe or '').strip().upper(), {}).get(_step(step))


# Active cycle compared with its standard hours (latest active step first)
def _evaluate(recipe, tags, nowMs):
    for step, tag in reversed(_cfg()['seq'].get(recipe, [])):
        v = tags.get(tag)
        if v is None or not v.quality.isGood() or not _isTrue(v.value) or v.timestamp is None:
            continue
        limit = _standard(recipe, step)
        if limit is None:
            continue
        start = system.date.toMillis(v.timestamp)
        elapsed = (nowMs - start) / 3600000.0
        return {'step': step, 'label': _cfg()['label'][step], 'elapsedHrs': elapsed, 'limitHrs': limit,
                'exceeded': elapsed > limit, 'overHrs': max(0.0, elapsed - limit), 'limitMs': start + int(limit * 3600000)}
    return None


# Dashboard rows for ovens whose active cycle exceeds standard hours, worst first
def _deviationRows(section):
    data, now, found = OvenList(section).readTags(_cycleTags() + _flags()), _now(), []
    for name, tags in data.items():
        recipe = _recipe(tags)
        res = _evaluate(recipe, tags, now) if recipe else None
        if res and res['exceeded']:
            since = system.date.format(system.date.fromMillis(res['limitMs']), 'HH:mm')
            found.append((res['overHrs'], {'title': '%s - Cycle time' % name, 'since': '%s - since %s' % (res['label'], since),
                                           'value': '%.1f h over limit' % res['overHrs'], 'color': '#f87171'}))
    return [row for over, row in sorted(found, key=lambda i: -i[0])]


def getDeviations(basePath=None):
    try:
        rows = _deviationRows(basePath)
    except Exception as e:
        _log().warn('getDeviations: %s' % e)
        rows = []
    n = len(rows)
    return {'rows': rows, 'ovens': n, 'total': n, 'cycle': n, 'summary': '%d on %d ovens' % (n, n)}


# =============================================================================
# KPI COUNTS
# =============================================================================

def _count(kind, ovens):
    c = _cfg()
    if kind in c['stageKpi']:
        data = ovens.readTags(_flags() + _cycleTags())
        return sum(1 for t in data.values() if _stage(t)[1] == c['stageKpi'][kind])
    if kind in c['status']:
        data = ovens.readTags(['kpi_oven_status'])
        return sum(1 for t in data.values() if _text(t, 'kpi_oven_status').lower() == c['status'][kind].lower())
    tag = c['boolKpi'].get(kind)
    return sum(1 for t in ovens.readTags([tag]).values() if _on(t, tag)) if tag else 0


# Section path of the calling UDT
def _sectionOfUdt(parentPath, instanceName):
    parent, inst = _clean(parentPath), _clean(instanceName)
    candidates = [parent + inst if parent.endswith(']') else '%s/%s' % (parent, inst)] if inst else []
    candidates.append(parent)
    return next((p for p in candidates if OvenList(p).names()), candidates[0])


def getCount(parentPath, instanceName, kind):
    try:
        kind, section = _clean(kind).lower(), _sectionOfUdt(parentPath, instanceName)
        if not section:
            return 0
        if kind == 'ovens':
            return len(OvenList(section).names())
        if kind == 'deviations':
            return len(_deviationRows(section))
        return _count(kind, OvenList(section))
    except Exception as e:
        _log().warn('getCount: %s' % e)
        return 0


# =============================================================================
# OVEN CARD (direct tags only - never raises, bad tags fall back to 'NO DATA')
# =============================================================================

def getOvenCard(ovenPath):
    card = {'status': 'NO DATA', 'recipe': '', 'stage': '', 'step': 0, 'total': 0, 'process': 'NO DATA',
            'sub': 'Tag quality bad / no data', 'phase': '', 'showBar': False, 'stageText': '',
            'segments': [], 'alertText': '', 'alertLevel': ''}
    try:
        base = _clean(ovenPath)
        if not base:
            return card
        c = _cfg()
        tags = _read(base, ['kpi_oven_status', 'kpi_recipie'] + _flags() + _cycleTags())

        raw = _text(tags, 'kpi_oven_status').upper()
        status = 'MAINT.' if raw == 'MAINTENANCE' else (raw or 'NO DATA')

        recipe = _recipe(tags)
        if not recipe and _text(tags, 'kpi_recipie').upper() in c['seq']:
            recipe = _text(tags, 'kpi_recipie').upper()
        recipe, stage = _stage(tags, recipe)

        names = [s for s, t in c['seq'].get(recipe, [])]
        total = len(names)
        step = names.index(stage.lower()) + 1 if stage.lower() in names else 0

        res = _evaluate(recipe, tags, _now()) if recipe else None
        alert = '%s %s' % ('Cycle time exceeded', _fmtH(round(res['elapsedHrs'] - res['limitHrs'], 1), True)) if res and res['exceeded'] else ''

        fixed = {'MAINT.': ('PLANNED PM', 'Under planned maintenance'), 'DOWN': ('OVEN DOWN', 'Auto mode off'),
                 'NO DATA': ('NO DATA', 'Tag quality bad / no data')}
        if status in fixed:
            process, sub = fixed[status]
        elif stage:
            process, sub = {'STEAM': 'STEAM CURING'}.get(stage, stage), ''
        else:
            process, sub = ('READY TO LOAD', 'No recipe running') if status == 'IDLE' else ('', '')

        card.update({'status': status, 'recipe': recipe, 'stage': stage, 'step': step, 'total': total,
                     'process': process, 'sub': sub, 'phase': c['label'].get(stage.lower(), '') if stage else 'Ready to load',
                     'showBar': status == 'RUNNING' and total > 0, 'stageText': '%s %d/%d' % (recipe, step, total),
                     'segments': [{'filled': i < step, 'alert': bool(alert)} for i in range(total)],
                     'alertText': alert, 'alertLevel': 'over' if alert else ''})
    except Exception as e:
        _log().warn('getOvenCard: %s' % e)
    return card


# =============================================================================
# BATCH HISTORY
# =============================================================================

# ON/OFF history of a tag as [(startMs, endMs or None)]
def _runs(path, now, hours=None):
    try:
        ds = system.tag.queryTagHistory(paths=[path], startDate=system.date.addHours(now, -(hours or _cfg()['historyHours'])), endDate=now,
                                        returnSize=-1, returnFormat='Tall', includeBoundingValues=True, noInterpolation=True)
        if ds is None or ds.getRowCount() == 0:
            return []
        cols = [unicode(c).lower() for c in ds.getColumnNames()]
        iv, it = cols.index('value'), cols.index('timestamp')
        runs, start = [], None
        for r in range(ds.getRowCount()):
            on, ms = _isTrue(ds.getValueAt(r, iv)), system.date.toMillis(ds.getValueAt(r, it))
            if on and start is None:
                start = ms
            elif not on and start is not None:
                runs.append((start, ms))
                start = None
        return runs + [(start, None)] if start is not None else runs
    except:
        return []


# Rebuilds earlier process steps from tag history
def _seed(base, recipe):
    steps, prev, now = {}, 0, system.date.now()
    for step, tag in _cfg()['seq'][recipe]:
        runs = [r for r in _runs(base + '/' + tag, now) if r[0] >= prev]
        if runs:
            steps[step] = [runs[-1][0], runs[-1][1] or 0]
            prev = runs[-1][0]
    return steps


# Tracks start/end of each step; a new run of a step clears the later steps
def _capture(base, recipe):
    seq = _cfg()['seq'].get(recipe)
    if not seq or not base:
        return None
    with _lock:
        rec = _state['store'].get(base)
        if rec is None or rec['recipe'] != recipe:
            rec = _state['store'][base] = {'recipe': recipe, 'steps': _seed(base, recipe)}
        steps = rec['steps']
        try:
            live = system.tag.readBlocking([base + '/' + t for s, t in seq])
        except:
            return rec
        now = _now()
        for i, (step, tag) in enumerate(seq):
            if not live[i].quality.isGood():
                continue
            stamp = system.date.toMillis(live[i].timestamp) if live[i].timestamp is not None else now
            on, (start, end) = _isTrue(live[i].value), steps.get(step, [0, 0])
            if on and (start == 0 or end > 0):
                for later, t in seq[i + 1:]:
                    steps.pop(later, None)
                steps[step] = [stamp, 0]
            elif not on and start > 0 and end == 0:
                steps[step] = [start, max(stamp, start)]
        return rec


def captureOven(ovenPath):
    base = _clean(ovenPath)
    recipe = _ovenRecipe(base)
    return _capture(base, recipe) if recipe else None


def getBatchDataset(ovenPath, showPending=False):
    headers = ['Oven', 'Recipe', 'Process', 'Start', 'End', 'Actual', 'Standard', 'Deviation', 'Status']
    rows = []
    try:
        base, label = _clean(ovenPath), _cfg()['label']
        recipe = _ovenRecipe(base) if base else ''
        rec = _capture(base, recipe) if recipe else None
        if rec:
            oven, now = _ovenLabel(base.split('/')[-1]), _now()
            for step, tag in _cfg()['seq'][recipe]:
                std = _standard(recipe, step)
                stdText = _fmtH(std) if std is not None else '--'
                start, end = rec['steps'].get(step, [0, 0])
                if start == 0:
                    if showPending:
                        rows.append([oven, recipe, label[step], '--', '--', '--', stdText, '--', 'Pending'])
                    continue
                actual = max(0.0, ((end if end > 0 else now) - start) / 3600000.0)
                rows.append([oven, recipe, label[step], _t12(start), _t12(end) if end > 0 else '--', _fmtH(actual), stdText,
                             _fmtH(actual - std, True) if std is not None else '--', 'Completed' if end > 0 else 'Running'])
    except Exception as e:
        _log().warn('getBatchDataset: %s' % e)
        rows = []
    return system.dataset.toDataSet(headers, rows)


# Live batch rows for one oven with Standard / Actual / Deviation in whole minutes.
# A step's row starts when its cycle tag turns ON and keeps counting until it turns OFF.
def getBatchDeviationMin(ovenPath):
    headers = ['Oven', 'Recipe', 'Process', 'Start', 'End', 'Standard (min)', 'Actual (min)', 'Deviation (min)', 'Status']
    rows = []
    try:
        base = _clean(ovenPath)
        recipe = _ovenRecipe(base) if base else ''
        rec = _capture(base, recipe) if recipe else None
        if rec:
            oven, now, label = _ovenLabel(base.split('/')[-1]), _now(), _cfg()['label']
            for step, tag in _cfg()['seq'][recipe]:
                start, end = rec['steps'].get(step, [0, 0])
                if start == 0:
                    continue
                std = _standard(recipe, step)
                actual = int(((end if end > 0 else now) - start) / 60000)
                stdMin = int(round(std * 60)) if std is not None else None
                rows.append([oven, recipe, label[step], _t12(start), _t12(end) if end > 0 else '--', stdMin, actual,
                             actual - stdMin if stdMin is not None else None, 'Completed' if end > 0 else 'Running'])
    except Exception as e:
        _log().warn('getBatchDeviationMin: %s' % e)
        rows = []
    return system.dataset.toDataSet(headers, rows)


# =============================================================================
# RECIPE / OVEN / STAGE DATASET
# =============================================================================

def getRecipeOvenDataset(basePath, recipe=None):
    headers, rows = ['Recipe', 'Oven', 'Stage', 'Start', 'Hours'], []
    try:
        c = _cfg()
        wanted = [_clean(recipe).upper()] if recipe else c['recipes']
        ovens = OvenList(basePath)
        data, now = ovens.readTags(sorted(set(_cycleTags() + _flags()))), _now()

        for name in sorted(data):
            tags = data[name]
            for rec in c['recipes']:
                if rec not in wanted or not _on(tags, c['flag'][rec]):
                    continue
                stage, start = '--', None
                for step, tag in c['seq'][rec]:
                    if _on(tags, tag):
                        stage = c['label'][step]
                        start = system.date.toMillis(tags[tag].timestamp) if tags[tag].timestamp is not None else None
                rows.append([rec, _ovenLabel(name), stage, system.date.fromMillis(start) if start else None,
                             round((now - start) / 3600000.0, 1) if start else None])

        rows.sort(key=lambda r: (c['recipes'].index(r[0]), r[1]))
    except Exception as e:
        _log().warn('getRecipeOvenDataset: %s' % e)
        rows = []
    return system.dataset.toDataSet(headers, rows)


# =============================================================================
# CYCLE HISTORY SCREEN
# =============================================================================

# Every cycle run of the oven (all recipes) from history, oldest first, filtered by the cycle dropdown
def _historyRows(ovenPath, cycle=None, hours=None):
    base = _clean(ovenPath)
    if not base:
        return []

    # (tag, step, recipe) - recipe None = taken from the loading run before it
    hist = [('kpi_loading_cycle', 'loading', None), ('kpi_curing_cycle', 'curing', None), ('kpi_interdry_cycle', 'interdry', None),
            ('kpi_dry_cycle', 'dry', None), ('kpi_steam_cycle', 'steam', 'STEAM')]
    now, label, raw = system.date.now(), _cfg()['label'], []
    for tag, step, rec in hist:
        raw += [[s, e or 0, step, rec] for s, e in _runs(base + '/' + tag, now, hours)]
    raw.sort(key=lambda r: r[0])

    # Recipe of a loading run = recipe flag that was ON at its start (else the oven's current recipe)
    fallback, want, rows, c = _ovenRecipe(base), _clean(cycle).lower(), [], _cfg()
    flagRuns = [(r, _runs(base + '/' + c['flag'][r], now, hours)) for r in c['recipes']]
    for r in raw:
        if r[2] == 'loading':
            r[3] = next((n for n, runs in flagRuns if any(s <= r[0] and (e is None or r[0] <= e) for s, e in runs)), fallback)
    loads = [r for r in raw if r[2] == 'loading']

    for start, end, step, rec in raw:
        if rec is None:
            prior = [l[3] for l in loads if l[0] <= start]
            rec = prior[-1] if prior else fallback
            if step == 'interdry' and rec == 'EFB':
                step = 'dry'   # EFB final dry uses InterdryCycle

        key, text = ('loading_' + rec.lower(), 'Loading - %s' % rec) if step == 'loading' else (step, label[step])
        if want and want != 'all' and want != key:
            continue
        rows.append({'start': start, 'end': end, 'step': step, 'recipe': rec or '', 'label': text})
    return rows


# History table rows for one oven; numeric=True gives real numbers (for Excel)
def _tableRows(base, cycle=None, hours=None, numeric=False):
    now, pattern, out = _now(), 'yyyy-MM-dd HH:mm' if numeric else 'dd-MMM HH:mm', []
    fmt = lambda ms: system.date.format(system.date.fromMillis(ms), pattern)

    for r in _historyRows(base, cycle, hours):
        done = r['end'] > 0
        actual = max(0.0, ((r['end'] if done else now) - r['start']) / 3600000.0)
        std = _standard(r['recipe'], r['step']) if r['recipe'] else None
        if numeric:
            a, s, d = round(actual, 1), (round(std, 1) if std is not None else None), (round(actual - std, 1) if std is not None else None)
        else:
            a, s, d = '%.1f' % actual, ('%.1f' % std if std is not None else '--'), ('%+.1f' % (actual - std) if std is not None else '--')
        out.append([base.split('/')[-1], r['recipe'] or '--', r['label'], fmt(r['start']), fmt(r['end']) if done else '--',
                    a, s, d, 'Completed' if done else 'Running'])
    return out


def getCycleHistory(ovenPath, cycle=None):
    try:
        base = _clean(ovenPath)
        rows = _tableRows(base, cycle) if base else []
    except Exception as e:
        _log().warn('getCycleHistory: %s' % e)
        rows = []
    return system.dataset.toDataSet(_cfg()['historyHeaders'], rows)


# Summary strip: oven, recipe, started, now, total hours, current stage
def getCycleHistorySummary(ovenPath, cycle=None):
    out = {'oven': '--', 'recipe': '--', 'started': '--', 'now': system.date.format(system.date.now(), 'dd-MMM HH:mm'),
           'totalHours': '0.0 h', 'current': '--'}
    try:
        base = _clean(ovenPath)
        if not base:
            return out
        rows = _historyRows(base, cycle)
        out['oven'] = base.split('/')[-1]
        out['recipe'] = (rows[-1]['recipe'] if rows else _ovenRecipe(base)) or '--'
        if rows:
            running = [r for r in rows if r['end'] == 0]
            last = running[-1] if running else rows[-1]
            out['started'] = system.date.format(system.date.fromMillis(rows[0]['start']), 'dd-MMM HH:mm')
            out['totalHours'] = '%.1f h' % ((_now() - rows[0]['start']) / 3600000.0)
            out['current'] = '%s (%s)' % (last['label'], 'Running' if running else 'Completed')
    except Exception as e:
        _log().warn('getCycleHistorySummary: %s' % e)
    return out


# =============================================================================
# EXCEL EXPORT
# =============================================================================

# Excel sheet names: max 31 chars, no []:*?/\ and unique
def _sheetName(name, used):
    clean = ''.join('_' if c in '[]:*?/\\' else c for c in unicode(name))[:31] or 'Sheet'
    out, n = clean, 1
    while out.lower() in used:
        n += 1
        out = '%s_%d' % (clean[:28], n)
    used.add(out.lower())
    return out


# Returns (fileName, bytes, message); bytes is None when there is nothing to export.
#   allOvens=True  -> every oven on its own sheet, all cycles
#   allOvens=False -> only the selected oven and cycle
def buildExport(basePath, ovenPath=None, cycle=None, allOvens=False):
    try:
        c, stamp, used = _cfg(), system.date.format(system.date.now(), 'yyyyMMdd_HHmm'), set()
        if allOvens:
            ol = OvenList(basePath)
            targets, cycle, fileName = [(n, ol.path(n)) for n in ol.names()], 'ALL', 'CycleHistory_AllOvens_%s.xlsx' % stamp
        else:
            base = _clean(ovenPath)
            label = dict(c['cycles']).get(_clean(cycle), 'All cycles').replace(' ', '')
            targets = [(base.split('/')[-1], base)] if base else []
            fileName = 'CycleHistory_%s_%s_%s.xlsx' % (base.split('/')[-1] if base else 'oven', label, stamp)
        if not targets:
            return '', None, 'No oven found to export.'

        data = [(_sheetName(n, used), _tableRows(p, cycle, c['exportHours'], True)) for n, p in targets]
        total = sum(len(rows) for n, rows in data)
        if total == 0:
            return '', None, 'No history found to export.'

        sets = [system.dataset.toDataSet(c['historyHeaders'], rows) for n, rows in data]
        file = system.dataset.toExcel(True, sets, [True] * len(sets), [n for n, rows in data])
        return fileName, file, 'Exported %d oven(s), %d row(s).' % (len(sets), total)
    except Exception as e:
        _log().warn('buildExport: %s' % e)
        return '', None, 'Export failed - see gateway log.'