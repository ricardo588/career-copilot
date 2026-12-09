from __future__ import annotations

from datetime import date
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPTS = Path(__file__).resolve().parents[1] / 'skills/career-copilot/scripts'
sys.path.insert(0, str(SCRIPTS))
try:
    import onboarding_sources as sources  # pyright: ignore[reportMissingImports]
    import onboarding  # pyright: ignore[reportMissingImports]
finally:
    sys.path.remove(str(SCRIPTS))

DAY = date(2026, 12, 9)
ALPHA = 'https://job-boards.greenhouse.io/example-cloud'
LEVER = 'https://jobs.lever.co/example-beta'
MANUAL = 'https://careers.example.test/jobs'


def answers():
    return {'profile': {'target_roles': ['Technical Program Manager', 'Gerente de Programas Técnicos'],
                        'target_industries': ['Technology'], 'display_name': 'SECRET_NAME', 'strengths': ['SECRET_CV']},
            'constraints': {'countries': ['México'], 'locations': ['Monterrey'], 'work_modes': ['Remote'],
                            'job_eligibility': {'work_authorization': ['SECRET_AUTH']}},
            'search': {'target_companies': ['Example Cloud']},
            'compensation': {'currency': 'SECRET_PAY'}}


def public(label, link, kind='employer', query_index=0):
    return {'label': label, 'url': link, 'kind': kind, 'query_index': query_index}


def feed(fit=True):
    return {'jobs': [{'id': 101, 'title': 'Technical Program Manager' if fit else 'Engineer', 'company_name':'Example Cloud',
                      'absolute_url': ALPHA + '/jobs/101', 'location': {'name':'Monterrey, Mexico'}}], 'meta': {'total':1}}


def cli(script, args, payload=None):
    return subprocess.run([sys.executable, str(SCRIPTS/script), *args], input=json.dumps(payload) if payload is not None else '',
                          capture_output=True, text=True, timeout=15)


class SourcesTests(unittest.TestCase):
    def test_minimized_queries_and_local_portals_change_with_geography(self):
        state = answers()
        plan = sources.build_plan(sources.context(state))
        dump = json.dumps(plan, ensure_ascii=False)
        self.assertEqual(len(plan['queries']), 3)
        self.assertIn('Technical Program Manager', dump)
        self.assertIn('Monterrey', dump)
        self.assertIn('Example Cloud', dump)
        self.assertNotIn('SECRET_', dump)
        self.assertIn('occ_mundial', {p['id'] for p in plan['catalog_suggestions']})
        state['constraints'].update(countries=['United States'], locations=['Boston'])
        different = sources.build_plan(sources.context(state))
        self.assertNotEqual(plan['context_sha256'], different['context_sha256'])
        self.assertNotIn('occ_mundial', {p['id'] for p in different['catalog_suggestions']})
        self.assertIn('Boston', json.dumps(different['queries']))
        self.assertIn('we_work_remotely', {p['id'] for p in different['catalog_suggestions']})

    def test_exact_hosts_only_and_dedupe_board_and_detail(self):
        ctx = sources.context(answers())
        plan = sources.build_plan(ctx)
        items = [public('Alias', ALPHA+'/jobs/101'), public('Duplicate', ALPHA), public('Example Beta', LEVER),
                 public('Manual', MANUAL), public('Not official ATS', 'https://jobs.lever.co.example.test/alpha')]
        items = sources.candidates({'context_sha256':plan['context_sha256'], 'candidates':items},plan)
        self.assertEqual([b for _, b in items], [('greenhouse','example-cloud'), ('lever','example-beta'), None, None])
        called = []
        def fetch(u):
            called.append(u)
            return feed() if 'greenhouse' in u else []
        result = sources.probe(ctx, items, DAY, fetch)
        self.assertEqual(called,[sources.greenhouse_url('example-cloud'), sources.lever_url('example-beta')+'&limit=100'])
        ranked = result['sources'][0]
        self.assertEqual((ranked['name'], ranked['reason_key'], ranked['role_location_matches']), ('Example Cloud','target_and_matching',1))
        self.assertEqual(ranked['employer_name_source'],'feed')
        self.assertEqual((ranked['url'], ranked['discovery_url']), (ALPHA, ALPHA+'/jobs/101'))
        self.assertTrue(any(x['status']=='feed_without_supported_postings' and not x['radar_board'] for x in result['sources']))
        self.assertTrue(any(x['url']==MANUAL and x['kind']=='employer_page' and not x['radar_board'] for x in result['sources']))
        for bad in (ALPHA+'/jobs/0', ALPHA+'?token=value', ALPHA+'/jobs/999/apply', 'https://workspace.internal/jobs'):
            with self.subTest(bad=bad), self.assertRaises(sources.Invalid):
                sources.candidates({'context_sha256':plan['context_sha256'], 'candidates':[public('Example',bad)]},plan)

    def test_reference_lists_and_budget_do_not_fabricate_live_result(self):
        ctx = sources.context(answers()); plan = sources.build_plan(ctx)
        items = [public(f'Synthetic {n}',f'https://job-boards.greenhouse.io/corp{n}') for n in range(6)]
        prepared = sources.candidates({'context_sha256':plan['context_sha256'], 'candidates':items},plan)
        def blocked(_):
            raise sources.FeedError('inaccessible')
        result = sources.probe(ctx,prepared,DAY,blocked)
        self.assertEqual(result['outbound_get_attempts'],5)
        self.assertEqual(sum(x['status']=='inaccessible' for x in result['sources']),5)
        self.assertEqual(sum(x['status']=='verification_budget' for x in result['sources']),1)
        self.assertFalse(any(x['radar_board'] for x in result['sources']))

    def test_save_and_export_are_exact_and_do_not_touch_tracker_or_schedule(self):
        with tempfile.TemporaryDirectory() as tmp:
            ws = Path(tmp).resolve()
            state = onboarding.new_state(lock_draft_only=True)
            state['answers'] = answers()
            checkpoint = onboarding.state_file(ws)
            checkpoint.write_text(json.dumps(state))
            (ws/'tracker.csv').write_bytes(b'NOT TRACKER DATA\x80\n')
            base = ['--workspace',str(ws),'radar-sources']
            plan = json.loads(cli('onboarding.py', base+['plan']).stdout)
            prepared = {'context_sha256':plan['context_sha256'], 'candidates': [public('Example Cloud',ALPHA+'/jobs/101'),public('Manual',MANUAL)]}
            review = cli('onboarding.py',base+['review'],prepared)
            self.assertEqual(review.returncode,0,review.stderr)
            parsed = json.loads(review.stdout)
            self.assertEqual(parsed['outbound_get_attempts'],0)
            self.assertEqual(parsed['feed_preview'],[sources.greenhouse_url('example-cloud')])
            ctx = sources.context(answers())
            report = sources.probe(ctx,sources.candidates(prepared,plan),DAY,lambda _:feed())
            selected = [p['id'] for p in report['sources'] if p['radar_board'] or p['id']=='occ_mundial' or p['url']==MANUAL]
            data = {'report':report, 'selected_ids':selected}
            before = {p.name: p.read_bytes() for p in ws.iterdir()}
            preview = cli('onboarding.py',base+['save'],data)
            self.assertEqual(preview.returncode,0,preview.stderr)
            proposal = json.loads(preview.stdout)
            self.assertEqual({p['kind'] for p in proposal['configuration']['manual_sources']},{'employer_page','portal_manual'})
            self.assertEqual(proposal['configuration']['automatic_sources'][0]['url'],ALPHA)
            self.assertFalse((ws/sources.FILENAME).exists())
            apply = base+['save','--apply-sha256',proposal['plan_sha256']]
            stale = cli('onboarding.py',apply,{**data,'selected_ids':selected[:-1]})
            self.assertEqual(stale.returncode,2)
            self.assertFalse((ws/sources.FILENAME).exists())
            committed = cli('onboarding.py',apply,data)
            self.assertEqual(committed.returncode,0,committed.stderr)
            self.assertTrue(json.loads(committed.stdout)['verified_readback'])
            self.assertNotEqual(cli('onboarding.py',apply,data).returncode,0)
            current = json.loads(cli('onboarding.py',base+['save'],data).stdout)
            noop = cli('onboarding.py',base+['save','--apply-sha256',current['plan_sha256']],data)
            self.assertEqual(json.loads(noop.stdout)['status'],'no_change')
            self.assertEqual({p.name: p.read_bytes() for p in ws.iterdir() if p.name!=sources.FILENAME},before)
            self.assertEqual((ws/sources.FILENAME).stat().st_mode & 0o777,0o600)
            saved_all = cli('onboarding.py',base+['show-saved'])
            self.assertEqual(saved_all.returncode,0,saved_all.stderr)
            self.assertEqual(json.loads(saved_all.stdout),proposal['configuration'])
            exported = cli('onboarding.py',base+['export-radar'])
            self.assertEqual(exported.returncode,0,exported.stderr)
            self.assertEqual(json.loads(exported.stdout)['boards'],[{'provider':'greenhouse','board':'example-cloud','company':'Example Cloud'}])
            downstream = cli('radar_search.py',[],json.loads(exported.stdout))
            self.assertEqual(downstream.returncode,0,downstream.stderr)
            self.assertEqual(json.loads(downstream.stdout)['outbound_get_attempts'],0)
            direct = cli('radar_search.py',['--workspace',str(ws)])
            self.assertEqual(direct.returncode,0,direct.stderr)
            self.assertEqual(json.loads(direct.stdout),json.loads(downstream.stdout))
            state['answers']['constraints']['locations']=['Puebla']
            checkpoint.write_text(json.dumps(state))
            self.assertNotEqual(cli('onboarding.py',base+['save'],data).returncode,0)

    def test_manual_only_selection_is_valid_but_not_automatic(self):
        ctx = sources.context(answers()); plan = sources.build_plan(ctx)
        prepared = sources.candidates({'context_sha256':plan['context_sha256'],
                                       'candidates':[public('Example Cloud',MANUAL)]},plan)
        report = sources.probe(ctx,prepared,DAY,lambda _: self.fail('manual link queried'))
        target = report['sources'][0]
        self.assertEqual(target['reason_key'],'declared_target_manual')
        stored = sources.selected_config(ctx,{'report':report,'selected_ids':[target['id'],'occ_mundial']})
        self.assertEqual({p['kind'] for p in stored['manual_sources']},{'employer_page','portal_manual'})
        self.assertEqual(stored['automatic_sources'],[])
        self.assertIsNone(stored['radar'])

    def test_save_rejects_nonmatching_payload_and_repository(self):
        ctx=sources.context(answers()); plan=sources.build_plan(ctx)
        prepared=sources.candidates({'context_sha256':plan['context_sha256'], 'candidates':[public('Example Cloud',ALPHA)]},plan)
        report=sources.probe(ctx,prepared,DAY,lambda _:feed())
        verified=report['sources'][0]
        verified['radar_board']['board']='another-employer'
        with self.assertRaisesRegex(sources.Invalid,'source and board disagree'):
            sources.selected_config(ctx,{'report':report,'selected_ids':[verified['id']]})
        with tempfile.TemporaryDirectory() as tmp:
            ws=Path(tmp).resolve(); (ws/'.git').mkdir()
            result=cli('onboarding.py',['--workspace',str(ws),'radar-sources','plan'])
            self.assertEqual(result.returncode,2)
            self.assertFalse((ws/sources.FILENAME).exists())


if __name__=='__main__':
    unittest.main()
