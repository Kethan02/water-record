"""Bounded read-only queries and deterministic, auditable track-record measures."""
import json
import os
import re
import sqlite3
import statistics
from contextlib import closing
from datetime import date
from pathlib import Path

HERE=Path(__file__).parent
SDWA='https://echo.epa.gov/tools/data-downloads/sdwa-download-summary'
UCMR='https://www.epa.gov/dwucmr/occurrence-data-unregulated-contaminant-monitoring-rule'
GUIDANCE='https://www.epa.gov/dwucmr/fifth-unregulated-contaminant-monitoring-rule'
STATE_NAMES='Alabama|Alaska|Arizona|Arkansas|California|Colorado|Connecticut|Delaware|District of Columbia|Florida|Georgia|Hawaii|Idaho|Illinois|Indiana|Iowa|Kansas|Kentucky|Louisiana|Maine|Maryland|Massachusetts|Michigan|Minnesota|Mississippi|Missouri|Montana|Nebraska|Nevada|New Hampshire|New Jersey|New Mexico|New York|North Carolina|North Dakota|Ohio|Oklahoma|Oregon|Pennsylvania|Rhode Island|South Carolina|South Dakota|Tennessee|Texas|Utah|Vermont|Virginia|Washington|West Virginia|Wisconsin|Wyoming|Puerto Rico'.split('|')
STATE_CODES='AL AK AZ AR CA CO CT DE DC FL GA HI ID IL IN IA KS KY LA ME MD MA MI MN MS MO MT NE NV NH NJ NM NY NC ND OH OK OR PA RI SC SD TN TX UT VT VA WA WV WI WY PR'.split()
STATES=dict(zip((s.lower() for s in STATE_NAMES),STATE_CODES))
PWSID_PATTERN = r'(?:[A-Za-z]{2}|[0-9]{2})[0-9]{7}'
ZIP_PATTERN = r'[0-9]{5}(?:-[0-9]{4})?'

def ensure_database():
    """Ensure the read-only SQLite database is present before serving requests."""
    path = Path(os.getenv('WATER_DB', str(HERE / 'data' / 'water.sqlite'))).resolve()
    if path.is_file():
        return

    bucket_name = os.getenv('WATER_DB_GCS_BUCKET')
    object_name = os.getenv('WATER_DB_GCS_OBJECT', 'water.sqlite')
    if not bucket_name:
        raise RuntimeError(
            'EPA database is missing. Set WATER_DB_GCS_BUCKET and '
            'WATER_DB_GCS_OBJECT, or build data/water.sqlite locally.'
        )

    from google.cloud import storage

    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + '.download')
    try:
        storage.Client().bucket(bucket_name).blob(object_name).download_to_filename(temporary)
        temporary.replace(path)
    finally:
        temporary.unlink(missing_ok=True)

def connect():
    p=Path(os.getenv('WATER_DB',str(HERE/'data'/'water.sqlite'))).resolve()
    if not p.is_file(): raise ValueError('EPA dataset is not loaded. Run python build_data.py --download.')
    db=sqlite3.connect(p.as_uri()+'?mode=ro',uri=True); db.row_factory=sqlite3.Row
    db.create_function('city_key',1,city_key,deterministic=True)
    return db

def city_key(s):
    s=re.sub(r'-\d+$','',(s or '').strip().lower())
    s=re.sub(r'\s+(city|town|twp\.?|township|borough|village)$','',s)
    return re.sub(r'\s+',' ',s).strip()

def rows(db,sql,args=()): return [dict(r) for r in db.execute(sql,args)]

def manifest():
    with closing(connect()) as db: return json.loads(db.execute("SELECT value FROM metadata WHERE key='manifest'").fetchone()[0])

def state_code(s):
    if not isinstance(s, str): return ''
    s=s.strip(); return STATES.get(s.lower(),s.upper() if s.upper() in STATE_CODES else '')

def lookup(location,kind='auto',state=''):
    q=location.strip(); st=state_code(state)
    try_exact_provider_name = kind == 'auto' and ',' not in q
    if state and not st: return {'error':'Use a US state name or two-letter abbreviation.'}
    if kind in ('auto', 'city', 'zip') and ',' in q:
        place, suffix = q.rsplit(',', 1)
        place_state = state_code(suffix)
        if not place_state:
            return {'error': 'Use a US state name or two-letter abbreviation after the location.'}
        if st and st != place_state:
            return {'error': 'The location and state fields specify different states. Which state did you mean?'}
        q, st = place.strip(), place_state
        if kind == 'auto':
            kind = 'zip' if re.fullmatch(ZIP_PATTERN, q) else 'city'
    if kind=='auto':
        if re.fullmatch(PWSID_PATTERN,q): kind='provider'
        elif re.fullmatch(ZIP_PATTERN,q): kind='zip'
        elif state_code(q): kind='state'; st=state_code(q)
        else: kind='city'
    if kind=='state':
        st=state_code(q) or st
        if not st: return {'error':'Specify a US state.'}
    if kind == 'zip':
        if not re.fullmatch(ZIP_PATTERN, q):
            return {'error': 'Enter a five-digit ZIP code.'}
        q = q[:5]
    with closing(connect()) as db:
        if kind=='state': found=rows(db,'SELECT * FROM systems WHERE state=? ORDER BY name',(st,))
        elif kind=='zip':
            sql = 'SELECT DISTINCT s.* FROM systems s JOIN areas a USING(pwsid) WHERE a.zip=?'
            if st:
                sql += " AND COALESCE(NULLIF(a.state, ''), s.state)=?"
            found = rows(db, sql + ' ORDER BY s.state,s.name', (q, st) if st else (q,))
        elif kind=='city':
            found=rows(db,'SELECT DISTINCT s.* FROM systems s JOIN areas a USING(pwsid) WHERE city_key(a.city)=?'+(' AND (a.state=? OR (a.state=\'\' AND s.state=?))' if st else '')+' ORDER BY s.state,s.name',(city_key(q),st,st) if st else (city_key(q),))
            if not found and try_exact_provider_name:
                found = rows(db, 'SELECT * FROM systems WHERE name=? COLLATE NOCASE' +
                             (' AND state=?' if st else '') + ' ORDER BY state,pwsid',
                             (q, st) if st else (q,))
                if found:
                    kind = 'provider'
        elif kind=='provider':
            found=rows(db,'SELECT * FROM systems WHERE (pwsid=? COLLATE NOCASE OR name LIKE ? ESCAPE \'\\\')'+(' AND state=?' if st else '')+' ORDER BY name',tuple([q,'%'+q.replace('\\','\\\\').replace('%','\\%').replace('_','\\_')+'%']+([st] if st else [])))
        else: return {'error':'Location type must be city, state, zip, or provider.'}
    return {'kind':kind,'query':q,'state':st,'count':len(found),'systems':found,'source':SDWA,'mapping_note':'City/ZIP served records identify candidate providers; they are not proof of service at a particular address. Administrative mailing addresses are not used.'}

def validate_window(start,end):
    try:
        parsed_start, parsed_end = date.fromisoformat(start), date.fromisoformat(end)
    except (ValueError, TypeError):
        raise ValueError('Enter valid dates in YYYY-MM-DD format.') from None
    if (start, end) != (parsed_start.isoformat(), parsed_end.isoformat()):
        raise ValueError('Enter valid dates in YYYY-MM-DD format.')
    if parsed_start > parsed_end: raise ValueError('Start date must be on or before the end date.')
    if start<manifest()['compliance_coverage_start']: raise ValueError('This build supports compliance windows beginning 2016-01-01 or later.')

def query_tool(name,args,allowed_ids):
    if name.startswith('get_area_'):
        return area_evidence(name,allowed_ids,args['start'],args['end'])
    pwsid=args.get('pwsid','')
    if name!='get_data_context' and pwsid not in allowed_ids: raise ValueError('Provider must belong to the confirmed research scope.')
    if name=='get_data_context':
        return {'manifest':manifest(),'source':GUIDANCE,'limits':['UCMR 5 occurrence detections do not establish compliance violations or current tap-water safety. Non-detects are below reporting limits, not zero.','SDWIS/ECHO records are quarterly snapshots and may lag events by months. No row does not prove no issue.','Resolved includes administrative resolution, a rule no longer applying, or no further action needed. Only CALCULATED_RTC_DATE explicitly records return to compliance.','Enforcement actions are regulatory records, not resident complaints. More actions is not by itself better or worse maintenance.','Only active community water systems are included; private wells and non-community systems are outside this build.']}
    with closing(connect()) as db:
        provider=rows(db,'SELECT * FROM systems WHERE pwsid=?',(pwsid,))[0]
        if name=='get_measurements':
            results=rows(db,"SELECT contaminant,units,COUNT(*) AS analytical_results,SUM(CASE WHEN sign='<' THEN 1 ELSE 0 END) AS below_reporting_limit,SUM(CASE WHEN sign IN ('=','') AND value IS NOT NULL THEN 1 ELSE 0 END) AS quantified_results,MIN(date) AS first_sample,MAX(date) AS last_sample,MAX(CASE WHEN sign IN ('=','') THEN value END) AS maximum_quantified,MIN(mrl) AS minimum_reporting_limit,MAX(mrl) AS maximum_reporting_limit FROM samples WHERE pwsid=? GROUP BY contaminant,units ORDER BY contaminant",(pwsid,))
            samples=rows(db,'SELECT * FROM samples WHERE pwsid=? ORDER BY date DESC,contaminant LIMIT 12',(pwsid,))
            return {'provider':provider,'source':UCMR,'table':'UCMR5_All.txt / samples','results':results,'example_records':samples,'note':'All available UCMR 5 sampling dates shown independently of the compliance window. Result counts are analytical results, not people or independent household tests. Empty results mean no matching UCMR 5 records. No regulatory threshold or household-safety rating is inferred.'}
        start,end=args['start'],args['end']; validate_window(start,end)
        cohort=rows(db,'SELECT * FROM violations WHERE pwsid=? AND begin_date BETWEEN ? AND ? ORDER BY begin_date,vid',(pwsid,start,end))
        if name=='get_compliance':
            return {'provider':provider,'source':SDWA,'table':'SDWA_VIOLATIONS_ENFORCEMENT.csv / violations','cohort_definition':'Unique violations whose noncompliance period BEGIN date is in the selected window; status is from the latest snapshot, not historical status at window end.','window':[start,end],'count':len(cohort),'status_counts':counts(cohort,'status'),'category_counts':counts(cohort,'category'),'violations':cohort[:80],'returned':min(80,len(cohort)),'truncated':len(cohort)>80,'undated_violations':db.execute('SELECT COUNT(*) FROM violations WHERE pwsid=? AND begin_date IS NULL',(pwsid,)).fetchone()[0],'older_open_records':rows(db,"SELECT * FROM violations WHERE pwsid=? AND begin_date<? AND status IN ('Addressed','Unaddressed') ORDER BY begin_date LIMIT 40",(pwsid,start)),'codes':rows(db,"SELECT * FROM codes WHERE type IN ('RULE_CODE','CONTAMINANT_CODE','VIOLATION_CATEGORY_CODE')")}
        if name=='get_enforcement':
            actions=rows(db,'SELECT a.* FROM actions a JOIN violations v ON a.pwsid=v.pwsid AND a.vid=v.vid WHERE a.pwsid=? AND v.begin_date BETWEEN ? AND ? ORDER BY a.date,a.eid',(pwsid,start,end))
            unique={(a['pwsid'],a['eid']):a for a in actions}
            rtc=[(date.fromisoformat(v['rtc_date'])-date.fromisoformat(v['begin_date'])).days for v in cohort if v['rtc_date'] and v['rtc_date']>=v['begin_date']]
            with_followup={a['vid'] for a in actions if a['category'] in ('Formal','Informal')}
            delays=[]; invalid=0
            for v in cohort:
                dates=[a['date'] for a in actions if a['vid']==v['vid'] and a['category'] in ('Formal','Informal') and a['date']]
                if dates and v['first_reported']:
                    d=(date.fromisoformat(min(dates))-date.fromisoformat(v['first_reported'])).days
                    if d>=0: delays.append(d)
                    else: invalid+=1
            n=len(cohort)
            return {'provider':provider,'source':SDWA,'table':'SDWA_VIOLATIONS_ENFORCEMENT.csv / violations + actions joined by PWSID and VIOLATION_ID','window':[start,end],'cohort_violations':n,'unique_actions':len(unique),'action_categories':counts(list(unique.values()),'category'),'violations_with_formal_or_informal_action':len(with_followup),'followup_fraction':len(with_followup)/n if n else None,'explicit_return_to_compliance_dates':len(rtc),'rtc_fraction':len(rtc)/n if n else None,'median_days_begin_to_recorded_rtc':statistics.median(rtc) if rtc else None,'median_days_first_reported_to_first_action':statistics.median(delays) if delays else None,'delay_observation_count':len(delays),'actions_before_first_report_excluded':invalid,'negative_rtc_intervals_excluded':sum(bool(v['rtc_date'] and v['rtc_date']<v['begin_date']) for v in cohort),'actions':actions[:80],'truncated':len(actions)>80,'note':'Actions are deduplicated by system + enforcement ID for totals; one action may link to several violations. Follow-up includes latest recorded actions, even after the selected cohort window. Delay measures are descriptive, not regulatory timeliness judgments. Resolved status alone is not counted as explicit return to compliance.'}
        if name=='get_record_page':
            offset=max(0,min(int(args.get('offset',0)),100000))
            return {'source':SDWA,'provider':provider,'offset':offset,'records':cohort[offset:offset+40],'total':len(cohort),'next_offset':offset+40 if offset+40<len(cohort) else None}
        raise ValueError('Unknown data tool')

def counts(items,key):
    result={}
    for item in items:
        value=item.get(key) or 'Unknown'; result[value]=result.get(value,0)+1
    return result

def overview(ids,start,end):
    validate_window(start,end)
    with closing(connect()) as db:
        db.execute('CREATE TEMP TABLE chosen(pwsid TEXT PRIMARY KEY)')
        db.executemany('INSERT INTO chosen VALUES (?)',[(i,) for i in ids])
        totals=rows(db,"SELECT COUNT(*) AS cohort_violations,COUNT(DISTINCT v.pwsid) AS systems_with_cohort_violations,SUM(CASE WHEN health='Y' THEN 1 ELSE 0 END) AS health_based_violations,SUM(CASE WHEN status IN ('Addressed','Unaddressed') THEN 1 ELSE 0 END) AS currently_open_cohort_violations FROM violations v JOIN chosen c USING(pwsid) WHERE begin_date BETWEEN ? AND ?",(start,end))[0]
        attention=rows(db,"SELECT s.pwsid,s.name,COUNT(*) AS cohort_violations,SUM(CASE WHEN v.status IN ('Addressed','Unaddressed') THEN 1 ELSE 0 END) AS latest_open FROM violations v JOIN chosen c USING(pwsid) JOIN systems s USING(pwsid) WHERE begin_date BETWEEN ? AND ? GROUP BY s.pwsid ORDER BY latest_open DESC,cohort_violations DESC,s.pwsid LIMIT 10",(start,end))
    return {'source':SDWA,'provider_count':len(ids),'window':[start,end],'totals':totals,'providers_to_explore':attention,'note':'Aggregates cover all selected providers. Listed providers are ordered by recorded open cohort violations, not a safety or maintenance ranking. A full detailed report requires selecting up to five providers.'}

def area_evidence(name,ids,start,end):
    if name=='get_area_compliance': return overview(ids,start,end)
    validate_window(start,end)
    with closing(connect()) as db:
        db.execute('CREATE TEMP TABLE chosen(pwsid TEXT PRIMARY KEY)')
        db.executemany('INSERT INTO chosen VALUES (?)',[(i,) for i in ids])
        if name=='get_area_measurements':
            results=rows(db,"SELECT contaminant,units,COUNT(*) analytical_results,COUNT(DISTINCT m.pwsid) systems_sampled,COUNT(DISTINCT CASE WHEN sign IN ('=','') AND value IS NOT NULL THEN m.pwsid END) systems_with_quantified_results,SUM(CASE WHEN sign='<' THEN 1 ELSE 0 END) below_reporting_limit,MIN(date) first_sample,MAX(date) last_sample FROM samples m JOIN chosen c USING(pwsid) GROUP BY contaminant,units ORDER BY contaminant")
            return {'source':UCMR,'provider_count':len(ids),'results':results,'note':'All available UCMR 5 measurement dates, independent of compliance window. A measured detection is not a compliance finding. Providers not sampled cannot be counted as having no contamination.'}
        if name=='get_area_enforcement':
            result=rows(db,"WITH cohort AS (SELECT v.* FROM violations v JOIN chosen c USING(pwsid) WHERE begin_date BETWEEN ? AND ?) SELECT COUNT(*) cohort_violations,SUM(CASE WHEN rtc_date IS NOT NULL AND rtc_date>=begin_date THEN 1 ELSE 0 END) explicit_rtc_dates,SUM(CASE WHEN EXISTS(SELECT 1 FROM actions a WHERE a.pwsid=v.pwsid AND a.vid=v.vid AND a.category IN ('Formal','Informal')) THEN 1 ELSE 0 END) violations_with_formal_or_informal_action FROM cohort v",(start,end))[0]
            actions=rows(db,"SELECT category,COUNT(*) unique_actions FROM (SELECT DISTINCT a.pwsid,a.eid,a.category FROM actions a JOIN violations v ON a.pwsid=v.pwsid AND a.vid=v.vid JOIN chosen c ON a.pwsid=c.pwsid WHERE v.begin_date BETWEEN ? AND ?) GROUP BY category",(start,end))
            return {'source':SDWA,'provider_count':len(ids),'window':[start,end],'metrics':result,'action_categories':actions,'note':'Unique violation cohort begins within the window. Latest follow-up actions may occur after the window. Explicit RTC dates differ from administrative Resolved status. Counts do not measure residents’ complaints or government effectiveness.'}
        raise ValueError('Unknown area tool')

TOOL_DEFINITIONS=[]
for name,description in [('get_measurements','Read UCMR 5 measurements, dates, units and reporting limits.'),('get_compliance','Read violation cohort, latest statuses and older open issues.'),('get_enforcement','Read linked enforcement records and deterministic follow-up/return-to-compliance metrics.'),('get_record_page','Read another page of violation evidence when the summary was truncated.'),('get_data_context','Read dataset provenance and interpretation limitations.')]:
    props={} if name=='get_data_context' else {'pwsid':{'type':'string'}}
    required=list(props)
    if name in ('get_compliance','get_enforcement','get_record_page'):
        props.update({'start':{'type':'string'},'end':{'type':'string'}}); required+=['start','end']
    if name=='get_record_page': props['offset']={'type':'integer','minimum':0}
    TOOL_DEFINITIONS.append({'type':'function','function':{'name':name,'description':description,'parameters':{'type':'object','properties':props,'required':required,'additionalProperties':False}}})
for name in ('get_area_compliance','get_area_measurements','get_area_enforcement'):
    TOOL_DEFINITIONS.append({'type':'function','function':{'name':name,'description':'Aggregate '+name.replace('get_area_','')+' across EVERY provider in the confirmed area. Use for state or area scopes with more than five providers.','parameters':{'type':'object','properties':{'start':{'type':'string'},'end':{'type':'string'}},'required':['start','end'],'additionalProperties':False}}})
