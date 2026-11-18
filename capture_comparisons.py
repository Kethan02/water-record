"""Capture genuine, same-model baseline and /chat answers for the README."""
import asyncio
import argparse
import json
import hashlib
import re
import time
from datetime import datetime,timezone
from pathlib import Path
from app import ChatRequest,chat,complete,MODEL,RESEARCHER_MODEL
import data_tools as data

HERE=Path(__file__).parent
CASES=[
 ('newark','NJ0714001','Investigate NEWARK WATER DEPARTMENT (PWSID NJ0714001), New Jersey. For violations beginning January 1, 2021 through December 31, 2025, report unique violations, linked enforcement actions, and explicit return-to-compliance dates. Also summarize all available UCMR 5 PFOA and PFOS measurements. Explain limits on judging provider performance.'),
 ('flint','MI0002310','Investigate FLINT, CITY OF (PWSID MI0002310), Michigan. For violations beginning January 1, 2021 through December 31, 2025, what recorded follow-up and return-to-compliance dates exist? What do the available UCMR 5 PFOA and PFOS results establish, and what do they not establish?'),
 ('boston','MA3035000','Investigate BOSTON WATER AND SEWER COMMISSION (MWRA), PWSID MA3035000, Massachusetts. For violations beginning January 1, 2021 through December 31, 2025, report the documented compliance and enforcement track record. Summarize all available UCMR 5 PFOA and PFOS results. Does an absence of violation records prove current tap-water safety?'),
]

def app_code_hash():
    return hashlib.sha256((HERE / 'app.py').read_bytes() + (HERE / 'data_tools.py').read_bytes()).hexdigest()

def normalize_answer(text):
    return re.sub(r'[^a-z0-9]+', ' ', (text or '').lower()).strip()

async def main(force=False):
    folder=HERE/'reports'; folder.mkdir(exist_ok=True)
    code_hash=app_code_hash()
    for name,pwsid,question in CASES:
        path=folder/(name+'.json')
        existing={}
        if path.exists():
            existing=json.loads(path.read_text())
            if (not force and existing.get('status') == 'complete' and existing.get('model') == MODEL
                    and existing.get('code_sha256') == code_hash and existing.get('question') == question):
                print('Already captured', name, flush=True)
                continue
        record={'question':question,'model':MODEL,'researcher_model':RESEARCHER_MODEL,'captured_at_utc':datetime.now(timezone.utc).isoformat(),'data_manifest':data.manifest(),'code_sha256':code_hash}
        args={'pwsid':pwsid,'start':'2021-01-01','end':'2025-12-31'}
        record['expected_evidence']={t:data.query_tool(t,args,[pwsid]) for t in ('get_compliance','get_enforcement','get_measurements')}
        try:
            # Exactly one user message: no tools and no system prompt.
            if existing.get('model')==MODEL and existing.get('question')==question and existing.get('baseline'):
                record['baseline']=existing['baseline'];record['baseline_captured_at_utc']=existing.get('baseline_captured_at_utc',existing['captured_at_utc'])
            else:
                baseline=await complete([{'role':'user','content':question}],model=MODEL)
                record['baseline']=baseline.content;record['baseline_captured_at_utc']=record['captured_at_utc']
            print('Baseline captured:',name,flush=True)
            started = time.perf_counter()
            try:
                agent = await asyncio.wait_for(chat(ChatRequest(message=question)), timeout=295)
            finally:
                record['agent_elapsed_seconds'] = round(time.perf_counter() - started, 2)
            record['agent']=agent.model_dump()
            record['baseline_validation']={
                'request_shape':'one user message; no system prompt; no tools',
                'normalized_exact_match_with_saved_agent':normalize_answer(record.get('baseline')) == normalize_answer(agent.response),
            }
            successful={t['name'] for t in agent.tool_calls if isinstance(t['result'],dict) and not t['result'].get('error')}
            record['status']='complete' if {'citation_validation','get_compliance','get_enforcement','get_measurements'}<=successful and 'run_error' not in successful else 'incomplete'
        except Exception as error:
            record['status']='failed'; record['error']=type(error).__name__+': '+str(error)[:300]
        if (record['status'] != 'complete' and existing.get('status') == 'complete'
                and existing.get('question') == question and existing.get('model') == MODEL):
            print(name, record['status'], 'during refresh; kept the previous complete comparison', flush=True)
            continue
        path.write_text(json.dumps(record,indent=2,ensure_ascii=False))
        print(name,record['status'],record.get('agent_elapsed_seconds'),'seconds',flush=True)
    inject_readme()

def expected_answer(evidence):
    enforcement = evidence['get_enforcement']
    count = enforcement['cohort_violations']
    actions = enforcement['unique_actions']
    categories = ', '.join(f'{total} {category.lower()}' for category, total in
                           sorted(enforcement['action_categories'].items()))
    breakdown = f' ({categories})' if categories else ''
    parts = [f'Expect **{count}** recorded violation{"s" if count != 1 else ""} and '
             f'**{actions}** distinct linked action{"s" if actions != 1 else ""}{breakdown}.']
    if count:
        dates = sorted(row['rtc_date'] for row in evidence['get_compliance']['violations']
                       if row['rtc_date'] and row['rtc_date'] >= row['begin_date'])
        date_list = f' ({", ".join(dates)})' if dates else ''
        parts.append(f'Records give explicit return-to-compliance dates for **{enforcement["explicit_return_to_compliance_dates"]} of {count}**{date_list}.')
    else:
        parts.append('With no violations in the window, the follow-up rate is undefined.')

    measurements = {row['contaminant']: row for row in evidence['get_measurements']['results']}
    for contaminant in ('PFOA', 'PFOS'):
        row = measurements.get(contaminant)
        if row is None:
            parts.append(f'No {contaminant} results are available.')
        elif row['below_reporting_limit'] == row['analytical_results']:
            low, high = row['minimum_reporting_limit'], row['maximum_reporting_limit']
            limit = f'{low:g}' if low == high else f'{low:g}–{high:g}'
            parts.append(f'All {row["analytical_results"]} {contaminant} results are below their reporting limits ({limit} {row["units"]}).')
        elif row['quantified_results']:
            parts.append(f'{row["quantified_results"]} of {row["analytical_results"]} {contaminant} results are quantified '
                         f'(maximum {row["maximum_quantified"]:g} {row["units"]}).')
    return ' '.join(parts)

def inject_readme():
    path = HERE / 'README.md'
    if not path.exists():
        return
    text = path.read_text()
    marker = '<!-- GENERATED COMPARISONS -->'
    if marker not in text:
        return
    chunks = [marker]
    code_hash = app_code_hash()
    for number, (name, pwsid, question) in enumerate(CASES, start=1):
        report_path = HERE / 'reports' / (name + '.json')
        if not report_path.exists():
            chunks.append(f'### {number}. {name.title()} ({pwsid})\n\n> {question}\n\nComparison pending.')
            continue
        report = json.loads(report_path.read_text())
        answer = report.get('agent', {}).get('response', 'No agent answer returned.')
        answer = re.sub(r'\]\(/evidence/[^)]+\)', f'](reports/{name}.json)', answer)
        baseline = report.get('baseline', 'No baseline returned.')
        matches = report.get('baseline_validation', {}).get('normalized_exact_match_with_saved_agent')
        comparison = 'different' if matches is False else 'matches' if matches is True else 'not checked'
        status = '' if report.get('status') == 'complete' else '\n\n*This comparison is incomplete.*'
        agent_label = 'WaterRecord answer' if report.get('code_sha256') == code_hash else 'WaterRecord answer (earlier capture)'
        elapsed = report.get('agent_elapsed_seconds')
        timing = f'\n\nAgent run completed in {elapsed:.2f} seconds.' if elapsed is not None else ''
        chunks.append(f'''### {number}. {name.title()} ({pwsid})

> {question}

{expected_answer(report['expected_evidence'])}

Sources for `{pwsid}` are `SDWA_VIOLATIONS_ENFORCEMENT.csv` (`violations`, `actions`) and `UCMR5_All.txt` (`samples`).{status}{timing}

<details>
<summary>{agent_label}</summary>

{answer}

</details>

<details>
<summary>Plain {report.get('model', 'configured model').split('/')[-1]} baseline — no system prompt or tools; not fact-checked</summary>

*Normalized-text comparison against the saved WaterRecord answer: {comparison}.*

{baseline}

</details>

[Saved answers and evidence trace](reports/{name}.json)''')
    path.write_text(text.split(marker, 1)[0] + '\n\n'.join(chunks) + '\n')

if __name__=='__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--force', action='store_true', help='Rerun all agent answers, keeping matching baselines.')
    asyncio.run(main(force=parser.parse_args().force))
