import asyncio
import json
import os
import sqlite3
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch,AsyncMock
import data_tools as data
import app
from build_data import SCHEMA

class DataTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); path=Path(self.tmp.name)/'water.sqlite'
        self.env=patch.dict(os.environ,{'WATER_DB':str(path)}); self.env.start()
        db=sqlite3.connect(path); db.executescript(SCHEMA)
        db.execute('INSERT INTO metadata VALUES (?,?)',('manifest',json.dumps({'compliance_coverage_start':'2016-01-01'})))
        db.executemany('INSERT INTO systems VALUES (?,?,?,?,?,?)',[('NJ0000001','Example NJ','NJ',100,'GW','2026Q3'),('IL0000001','Example IL','IL',100,'GW','2026Q3')])
        db.executemany('INSERT INTO areas VALUES (?,?,?,?,?)',[
            ('NJ0000001','NJ','SPRINGFIELD TOWN-1234','00123',''),('IL0000001','IL','Springfield','12345',''),
            ('NJ0000001','','','00124',''), ('IL0000001','','','00124',''),
        ])
        db.executemany('INSERT INTO violations VALUES (?,?,?,?,?,?,?,?,?,?,?,?)',[
            ('NJ0000001','v1','2024-01-01','2024-01-10','2024-01-10','Resolved','MR','N','420','','2024-01-20','2026Q3'),
            ('NJ0000001','v2','2024-02-01',None,None,'Resolved','MCL','Y','332','','2024-02-01','2026Q3'),
            ('NJ0000001','v3','2018-01-01',None,None,'Unaddressed','MR','N','420','','2018-02-01','2026Q3'),
            ('NJ0000001','v4',None,None,None,'Unaddressed','MR','N','420','',None,'2026Q3')])
        db.executemany('INSERT INTO actions VALUES (?,?,?,?,?,?,?)',[
            ('NJ0000001','v1','A','2024-01-05','Formal','SFO','S'),
            ('NJ0000001','v2','A','2024-01-05','Formal','SFO','S'),
            ('NJ0000001','v1','B','2024-01-10','Resolving','RTC','S')])
        db.executemany('INSERT INTO samples VALUES (?,?,?,?,?,?,?,?,?,?,?)',[
            ('NJ0000001','f','p','s1','2023-01-01','PFOS','<',.004,.004,'µg/L','EPA 533'),
            ('NJ0000001','f','p','s2','2023-04-01','PFOS','=',.007,.004,'µg/L','EPA 533')])
        db.commit();db.close()
        self.args={'pwsid':'NJ0000001','start':'2024-01-01','end':'2024-12-31'}
    def tearDown(self): self.env.stop(); self.tmp.cleanup()
    def tool(self,name): return data.query_tool(name,self.args,['NJ0000001'])
    def test_shared_action_not_double_counted_and_resolution_not_rtc(self):
        x=self.tool('get_enforcement')
        self.assertEqual(x['unique_actions'],2);self.assertEqual(x['cohort_violations'],2)
        self.assertEqual(x['rtc_fraction'],.5);self.assertEqual(x['followup_fraction'],1)
        self.assertEqual(x['median_days_begin_to_recorded_rtc'],9)
        self.assertEqual(x['delay_observation_count'],0)
        self.assertEqual(x['actions_before_first_report_excluded'],2)
    def test_nondetect_does_not_become_zero_or_quantified_result(self):
        x=self.tool('get_measurements')['results'][0]
        self.assertEqual(x['below_reporting_limit'],1);self.assertEqual(x['quantified_results'],1)
        self.assertEqual(x['maximum_quantified'],.007)
    def test_old_open_and_undated_are_separate_from_cohort(self):
        x=self.tool('get_compliance'); self.assertEqual(x['count'],2)
        self.assertEqual(x['undated_violations'],1);self.assertEqual(x['older_open_records'][0]['vid'],'v3')
    def test_city_normalization_and_cross_state_ambiguity(self):
        self.assertEqual(data.lookup('Springfield')['count'],2)
        self.assertEqual(data.lookup('Springfield, NJ')['count'],1)
        self.assertEqual(data.lookup('00123')['systems'][0]['pwsid'],'NJ0000001')
    def test_explicit_city_kind_accepts_a_state_suffix(self):
        for state in ('', 'NJ'):
            with self.subTest(state=state):
                found = data.lookup('Springfield, New Jersey', 'city', state)
                self.assertEqual([row['pwsid'] for row in found['systems']], ['NJ0000001'])
        self.assertIn('error', data.lookup('Springfield, NJ', 'city', 'IL'))
    def test_auto_lookup_accepts_exact_provider_names(self):
        found = data.lookup('example nj')
        self.assertEqual(found['kind'], 'provider')
        self.assertEqual([system['pwsid'] for system in found['systems']], ['NJ0000001'])
        self.assertEqual(data.lookup('example')['count'], 0)
    def test_zip_respects_state_and_accepts_zip_plus_four(self):
        self.assertEqual(data.lookup('00124')['count'], 2)
        found = data.lookup('00124-1234, NJ')
        self.assertEqual(found['kind'], 'zip')
        self.assertEqual([system['pwsid'] for system in found['systems']], ['NJ0000001'])
    def test_windows_reject_noncanonical_dates_before_querying(self):
        for start in ('20240101', '2024-W01-1', '2024-02-30', 20240101):
            with self.subTest(start=start), self.assertRaisesRegex(ValueError, 'YYYY-MM-DD'):
                data.validate_window(start, '2024-12-31')
    def test_scope_enforced(self):
        with self.assertRaises(ValueError): data.query_tool('get_measurements',{'pwsid':'IL0000001'},['NJ0000001'])
    def test_area_uses_whole_scope(self):
        x=data.area_evidence('get_area_enforcement',['NJ0000001','IL0000001'],'2024-01-01','2024-12-31')
        self.assertEqual(x['provider_count'],2);self.assertEqual(x['metrics']['cohort_violations'],2)
        self.assertEqual(sum(a['unique_actions'] for a in x['action_categories']),2)
    def test_zero_cohort_has_no_perfect_score(self):
        x=data.query_tool('get_enforcement',{'pwsid':'IL0000001','start':'2024-01-01','end':'2024-12-31'},['IL0000001'])
        self.assertIsNone(x['rtc_fraction']);self.assertIsNone(x['followup_fraction'])

class AgentTests(unittest.IsolatedAsyncioTestCase):
    async def test_parallel_dispatch_then_targeted_followup(self):
        active=0;peak=0;calls=[]
        async def worker(task,scope,run,number):
            nonlocal active,peak
            active+=1;peak=max(peak,active);calls.append(number)
            await asyncio.sleep(.01);active-=1
            run.record(f'Researcher {number}','get_measurements',{}, {'source':data.UCMR,'result':'evidence'})
            return {'findings':'Evidence found'}
        summary = [{'text':'The database contains historical records.','evidence_ids':['E1']},
                   {'text':'Dataset limitations apply.','evidence_ids':['E1']}]
        report = {'summary':summary, 'sections':[{'title':'Findings', 'claims':[
            {'text':'Coverage varies by provider.','evidence_ids':['E1']},
            {'text':'Reporting can lag.','evidence_ids':['E1']},
        ]}]}
        plans=[{'tasks':None},{'tasks':[{'focus':['bad shape'],'task':'Skip this'}, {'focus':'enforcement','task':'Resolve missing action link'}]},{'tasks':[],'done':True},{'sections':['invalid shape']},report]
        run=app.ResearchRun()
        with patch.object(app,'json_model',AsyncMock(side_effect=plans)),patch.object(app,'researcher',worker),patch.object(data,'query_tool',return_value={'source':data.GUIDANCE,'limits':['limits']}):
            result=await app.deep_research('question',{'ids':['NJ0000001'],'start':'2024-01-01','end':'2024-12-31'},run)
        self.assertEqual(peak,3);self.assertEqual(calls,[1,2,3,4])
        summary_text, heading, bullets = result.split('\n\n')
        self.assertEqual(summary_text.count('[E1]'), 2)
        self.assertEqual(heading, '## Findings')
        self.assertTrue(bullets.startswith('- Coverage varies'))
        self.assertIn('\n- Reporting can lag.', bullets)
        self.assertTrue(all('agent' in t for t in run.traces))
    async def test_vague_question_stops_before_research(self):
        with patch.object(app,'json_model',AsyncMock(return_value={'clarification':'Which state?'})),patch.object(app,'deep_research',AsyncMock()) as research:
            result=await app.handle(app.ChatRequest(message='Springfield'),{'history':[]},app.ResearchRun())
            self.assertEqual(result,'Which state?');research.assert_not_awaited()
    async def test_followup_reuses_location_and_updates_dates(self):
        scope = {'ids':['NJ0000001'],'label':'Springfield','start':'2020-01-01','end':'2023-12-31'}
        session = {'history': [], 'scope': scope}
        intent = {'reuse_scope': True, 'start': '2024-01-01', 'end': '2024-12-31'}
        with patch.object(app, 'json_model', AsyncMock(return_value=intent)), \
             patch.object(data, 'manifest', return_value={'compliance_coverage_start':'2016-01-01'}), \
             patch.object(app, 'deep_research', AsyncMock(return_value='report')) as research:
            result = await app.handle(app.ChatRequest(message='What about 2024?'), session, app.ResearchRun())
        self.assertEqual(result, 'report')
        self.assertEqual(research.await_args.args[1], scope | {'start':'2024-01-01','end':'2024-12-31'})
        self.assertEqual(session['scope'], research.await_args.args[1])
    async def test_explicit_zip_switch_overrides_stale_scope(self):
        scope = {'ids':['NJ0714001'],'label':'07102','start':'2021-01-01','end':'2025-12-31'}
        session = {'history': [], 'scope': scope}
        intent = {'reuse_scope': True, 'location':'', 'kind':'auto'}
        found = {'count':1,'systems':[{'pwsid':'NJ1111001','state':'NJ'}],'kind':'zip','state':''}
        with patch.object(app, 'json_model', AsyncMock(return_value=intent)), \
             patch.object(data, 'lookup', return_value=found) as lookup, \
             patch.object(data, 'manifest', return_value={'compliance_coverage_start':'2016-01-01'}), \
             patch.object(app, 'deep_research', AsyncMock(return_value='report')) as research:
            await app.handle(app.ChatRequest(message='What about ZIP 08608?'), session, app.ResearchRun())
        lookup.assert_called_once_with('08608', 'zip', '')
        self.assertEqual(research.await_args.args[1]['ids'], ['NJ1111001'])
    async def test_clarification_keeps_the_original_research_goal(self):
        original = 'What enforcement actions followed violations in Newark during that quarter?'
        session = {'history':[{'role':'user','content':original},
                              {'role':'assistant','content':'Which quarter and year?'}]}
        resolved = 'What enforcement actions followed violations in Newark, NJ in the second quarter of 2022?'
        intent = {'location':'Newark','kind':'city','state':'NJ', 'research_question':resolved,
                  'start':'2022-04-01','end':'2022-06-30'}
        found = {'count':1,'systems':[{'pwsid':'NJ0714001','state':'NJ'}],'kind':'city','state':'NJ'}
        with patch.object(app, 'json_model', AsyncMock(return_value=intent)), \
             patch.object(data, 'lookup', return_value=found), \
             patch.object(data, 'manifest', return_value={'compliance_coverage_start':'2016-01-01'}), \
             patch.object(app, 'deep_research', AsyncMock(return_value='report')) as research:
            await app.handle(app.ChatRequest(message='The second quarter of 2022, in New Jersey.'),
                             session, app.ResearchRun())
        self.assertEqual(research.await_args.args[0], resolved)
        self.assertEqual(research.await_args.args[1]['end'], '2022-06-30')
    def test_open_ended_past_window_starts_at_available_coverage(self):
        with patch.object(data, 'manifest', return_value={'compliance_coverage_start':'2016-01-01'}):
            window = app.compliance_window({'end':'2018-12-31'}, 5, app.date(2026, 11, 10))
        self.assertEqual(window, {'start':'2016-01-01', 'end':'2018-12-31'})
    async def test_switching_locations_clears_a_stale_provider_selection(self):
        pending = {'systems':[{'pwsid':'NJ0000001'}],'label':'Springfield'}
        session = {'history': [], 'pending': pending}
        intent = {'location':'Newark','kind':'city','state':'NJ'}
        found = {'count':1,'systems':[{'pwsid':'NJ0714001','state':'NJ'}],'kind':'city','state':'NJ'}
        with patch.object(app, 'json_model', AsyncMock(return_value=intent)), \
             patch.object(data, 'lookup', return_value=found), \
             patch.object(data, 'manifest', return_value={'compliance_coverage_start':'2016-01-01'}), \
             patch.object(app, 'deep_research', AsyncMock(return_value='report')):
            await app.handle(app.ChatRequest(message='Investigate Newark, NJ instead'), session, app.ResearchRun())
        self.assertNotIn('pending', session)
        self.assertEqual(session['scope']['ids'], ['NJ0714001'])
    async def test_unknown_citations_rejected(self):
        valid = {'text':'Known claim.','evidence_ids':['E1']}
        invalid = {'text':'Unknown claim.','evidence_ids':['E999']}
        for summary, bullet in (([valid, invalid], valid), ([valid, valid], invalid)):
            report = {'summary':summary,'sections':[{'claims':[bullet]}]}
            with self.assertRaisesRegex(ValueError, 'missing evidence'):
                app.render_report(report, {'E1':{'source':data.SDWA}})

if __name__=='__main__': unittest.main()
