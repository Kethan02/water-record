"""Reproducible, streaming EPA bulk-data import. No model is involved."""
import argparse
import csv
import hashlib
import io
import json
import sqlite3
import urllib.request
import zipfile
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).parent
SOURCES = {
    'sdwa': 'https://echo.epa.gov/files/echodownloads/SDWA_latest_downloads.zip',
    'ucmr': 'https://www.epa.gov/system/files/other-files/2023-08/ucmr5-occurrence-data.zip',
}
SCHEMA = '''
CREATE TABLE systems(pwsid TEXT PRIMARY KEY,name TEXT,state TEXT,population INTEGER,source TEXT,snapshot TEXT);
CREATE TABLE areas(pwsid TEXT,state TEXT,city TEXT,zip TEXT,county TEXT,UNIQUE(pwsid,state,city,zip,county));
CREATE TABLE violations(pwsid TEXT,vid TEXT,begin_date TEXT,end_date TEXT,rtc_date TEXT,status TEXT,category TEXT,health TEXT,rule TEXT,contaminant TEXT,first_reported TEXT,snapshot TEXT,PRIMARY KEY(pwsid,vid));
CREATE TABLE actions(pwsid TEXT,vid TEXT,eid TEXT,date TEXT,category TEXT,code TEXT,originator TEXT,PRIMARY KEY(pwsid,vid,eid));
CREATE TABLE samples(pwsid TEXT,facility TEXT,point TEXT,sample_id TEXT,date TEXT,contaminant TEXT,sign TEXT,value REAL,mrl REAL,units TEXT,method TEXT,UNIQUE(pwsid,facility,point,sample_id,contaminant,method));
CREATE TABLE codes(type TEXT,code TEXT,description TEXT,PRIMARY KEY(type,code));
CREATE TABLE metadata(key TEXT PRIMARY KEY,value TEXT);
'''

def date(s):
    if not s or not s.strip(): return None
    try: return datetime.strptime(s.strip().split(' ')[0], '%m/%d/%Y').date().isoformat()
    except ValueError: return None

def number(s):
    try: return float(s)
    except (ValueError, TypeError): return None

def records(z, name, delimiter=','):
    # EPA UCMR uses Windows-1252 (not UTF-8), including the microgram symbol.
    with z.open(name) as f:
        yield from csv.DictReader(io.TextIOWrapper(f,encoding='cp1252' if delimiter=='\t' else 'utf-8-sig'),delimiter=delimiter)

def build(download=False):
    raw=HERE/'data'/'raw'; raw.mkdir(parents=True,exist_ok=True)
    paths={k:raw/u.rsplit('/',1)[1] for k,u in SOURCES.items()}
    if download:
        for k,u in SOURCES.items():
            print('Downloading',u,flush=True); urllib.request.urlretrieve(u,paths[k])
    for p in paths.values():
        if not p.exists(): raise SystemExit(f'Missing {p}. Run python build_data.py --download')
    dest=HERE/'data'/'water.sqlite'; temp=dest.with_suffix('.building')
    temp.unlink(missing_ok=True)
    db=sqlite3.connect(temp); db.executescript(SCHEMA)
    db.execute('PRAGMA journal_mode=OFF'); db.execute('PRAGMA synchronous=OFF')
    ids=set(); snapshots=set(); cutoff='2016-01-01'
    with zipfile.ZipFile(paths['sdwa']) as z:
        for r in records(z,'SDWA_PUB_WATER_SYSTEMS.csv'):
            if r['PWS_TYPE_CODE']!='CWS' or r['PWS_ACTIVITY_CODE']!='A': continue
            ids.add(r['PWSID']); snapshots.add(r['SUBMISSIONYEARQUARTER'])
            db.execute('INSERT OR REPLACE INTO systems VALUES (?,?,?,?,?,?)',(r['PWSID'],r['PWS_NAME'],r['STATE_CODE'],number(r['POPULATION_SERVED_COUNT']),r['PRIMARY_SOURCE_CODE'],r['SUBMISSIONYEARQUARTER']))
        print('Active community systems:',len(ids),flush=True)
        for r in records(z,'SDWA_GEOGRAPHIC_AREAS.csv'):
            if r['PWSID'] in ids:
                db.execute('INSERT OR IGNORE INTO areas VALUES (?,?,?,?,?)',(r['PWSID'],r['STATE_SERVED'],r['CITY_SERVED'],r['ZIP_CODE_SERVED'],r['COUNTY_SERVED']))
        for r in records(z,'SDWA_REF_CODE_VALUES.csv'):
            db.execute('INSERT OR REPLACE INTO codes VALUES (?,?,?)',(r['VALUE_TYPE'],r['VALUE_CODE'],r['VALUE_DESCRIPTION']))
        db.commit()
        for i,r in enumerate(records(z,'SDWA_VIOLATIONS_ENFORCEMENT.csv')):
            if i and i%1000000==0: db.commit(); print('Scanned violation/action rows:',i,flush=True)
            if r['PWSID'] not in ids: continue
            begin,end,rtc=map(date,[r['NON_COMPL_PER_BEGIN_DATE'],r['NON_COMPL_PER_END_DATE'],r['CALCULATED_RTC_DATE']])
            # Retain overlapping older issues and undated/unresolved records.
            if begin and begin<cutoff and end and end<cutoff and (not rtc or rtc<cutoff) and r['VIOLATION_STATUS'] in ('Resolved','Archived'): continue
            db.execute('INSERT OR REPLACE INTO violations VALUES (?,?,?,?,?,?,?,?,?,?,?,?)',(r['PWSID'],r['VIOLATION_ID'],begin,end,rtc,r['VIOLATION_STATUS'],r['VIOLATION_CATEGORY_CODE'],r['IS_HEALTH_BASED_IND'],r['RULE_CODE'],r['CONTAMINANT_CODE'],date(r['VIOL_FIRST_REPORTED_DATE']),r['SUBMISSIONYEARQUARTER']))
            if r['ENFORCEMENT_ID']:
                db.execute('INSERT OR REPLACE INTO actions VALUES (?,?,?,?,?,?,?)',(r['PWSID'],r['VIOLATION_ID'],r['ENFORCEMENT_ID'],date(r['ENFORCEMENT_DATE']),r['ENF_ACTION_CATEGORY'],r['ENFORCEMENT_ACTION_TYPE_CODE'],r['ENF_ORIGINATOR_CODE']))
    db.commit(); print('Compliance import complete',flush=True)
    with zipfile.ZipFile(paths['ucmr']) as z:
        for r in records(z,'UCMR5_ZIPCodes.txt','\t'):
            if r['PWSID'] in ids:
                db.execute('INSERT OR IGNORE INTO areas VALUES (?,?,?,?,?)',(r['PWSID'],'','',r['ZIPCODE'],''))
        for i,r in enumerate(records(z,'UCMR5_All.txt','\t')):
            if r['PWSID'] not in ids: continue
            db.execute('INSERT OR IGNORE INTO samples VALUES (?,?,?,?,?,?,?,?,?,?,?)',(r['PWSID'],r['FacilityID'],r['SamplePointID'],r['SampleID'],date(r['CollectionDate']),r['Contaminant'],r['AnalyticalResultsSign'],number(r['AnalyticalResultValue']),number(r['MRL']),r['Units'],r['MethodID']))
            if i and i%500000==0: db.commit(); print('Scanned measurements:',i,flush=True)
    db.executescript('CREATE INDEX area_city ON areas(city COLLATE NOCASE,state); CREATE INDEX area_zip ON areas(zip); CREATE INDEX area_id ON areas(pwsid); CREATE INDEX sample_system ON samples(pwsid,date); CREATE INDEX system_state ON systems(state);')
    manifest={'built_at_utc':datetime.now(timezone.utc).isoformat(),'sdwa_snapshots':sorted(snapshots),'compliance_coverage_start':cutoff,'scope':'Active community water systems; nationwide. Geographic matches are candidates, not address-level proof.','sources':{}}
    for k,p in paths.items():
        h=hashlib.sha256()
        with p.open('rb') as f:
            for chunk in iter(lambda:f.read(1024*1024),b''): h.update(chunk)
        manifest['sources'][k]={'url':SOURCES[k],'sha256':h.hexdigest(),'file':p.name}
    manifest['counts']={t:db.execute(f'SELECT COUNT(*) FROM {t}').fetchone()[0] for t in ('systems','areas','violations','actions','samples')}
    manifest['sample_dates']=list(db.execute('SELECT MIN(date),MAX(date) FROM samples').fetchone())
    db.execute('INSERT INTO metadata VALUES (?,?)',('manifest',json.dumps(manifest)))
    db.commit(); db.close(); temp.replace(dest)
    (HERE/'data'/'manifest.json').write_text(json.dumps(manifest,indent=2))
    print(json.dumps(manifest,indent=2),flush=True)

if __name__=='__main__':
    parser=argparse.ArgumentParser(); parser.add_argument('--download',action='store_true')
    build(parser.parse_args().download)
