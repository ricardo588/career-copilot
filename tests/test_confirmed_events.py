import copy
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


SKILL = Path(__file__).resolve().parents[1] / 'skills/career-copilot'
SCRIPT = SKILL / 'scripts/confirmed_events.py'
EXAMPLE = SKILL / 'examples/synthetic/confirmed-events.json'


def event(event_id='evt-1', opportunity='job-1', milestone='interview_held',
          date='2026-10-02', confirmed='2026-10-03'):
    return {'id': event_id, 'opportunity_id': opportunity, 'milestone': milestone,
            'occurred_on': date, 'confirmed_on': confirmed,
            'evidence': {'kind': 'manual_confirmation', 'reference': 'fictional appointment A'}}


def correction(event_id='fix-1', target='evt-1', corrected='2026-10-04', date='2026-10-01'):
    return {'id': event_id, 'corrects': target, 'corrected_on': corrected,
            'reason': 'Corrected the date from a fictional note',
            'replacement': {'milestone': 'interview_held', 'occurred_on': date,
                            'evidence': {'kind': 'source_reference', 'reference': 'mock note'}}}


class ConfirmedEventsTests(unittest.TestCase):
    def cli(self, records, lang='en'):
        payload = records if isinstance(records, (str, bytes)) else json.dumps(
            {'schema_version': 1, 'events': records})
        raw = payload.encode('utf-8') if isinstance(payload, str) else payload
        with tempfile.TemporaryDirectory() as scratch:
            env = os.environ.copy()
            env.pop('PYTHONDONTWRITEBYTECODE', None)
            result = subprocess.run([sys.executable, str(SCRIPT), '--lang', lang], input=raw,
                                    capture_output=True, cwd=scratch, env=env, timeout=5)
            self.assertEqual(list(Path(scratch).iterdir()), [])
        return result

    def view(self, records, lang='en'):
        result = self.cli(records, lang)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stderr, b'')
        return json.loads(result.stdout)

    def rejected(self, records, field):
        result = self.cli(records, 'es')
        self.assertEqual(result.returncode, 2, result.stderr)
        self.assertEqual(result.stdout, b'')
        message = result.stderr.decode('utf-8')
        self.assertIn('Entrada inválida', message)
        self.assertIn(field, message)
        self.assertNotIn('PRIVATE-VALUE', message)

    def test_missing_stages_stay_unrecorded_and_repeated_interviews_are_retained(self):
        view = self.view([event('z-second', date='2026-10-03'), event('a-first'),
                          event('offer', 'job-2', 'offer_received')])
        self.assertEqual(set(view), {'schema_version', 'scope', 'opportunities', 'note'})
        self.assertEqual(view['scope'], 'confirmed_events_only')
        first, second = view['opportunities']
        self.assertEqual(first['opportunity_id'], 'job-1')
        self.assertEqual([e['id'] for e in first['observed']], ['a-first', 'z-second'])
        self.assertEqual(first['not_recorded'], ['application_submitted', 'offer_received'])
        self.assertEqual(second['opportunity_id'], 'job-2')
        self.assertEqual([e['milestone'] for e in second['observed']], ['offer_received'])
        self.assertEqual(second['not_recorded'], ['application_submitted', 'interview_held'])

    def test_exact_duplicates_are_ignored_but_conflicting_ids_reject_the_whole_batch(self):
        initial = event()
        revised = correction()
        expected = self.view([initial, revised])
        self.assertEqual(self.view([initial, revised, dict(reversed(list(initial.items()))),
                                    copy.deepcopy(revised)]), expected)
        conflict = dict(initial, opportunity_id='private-value', occurred_on='2026-10-01')
        self.rejected([initial, conflict], 'id conflict')
        self.rejected([initial, revised, dict(revised, reason='PRIVATE-VALUE')], 'id conflict')

    def test_correction_chain_preserves_original_evidence_and_shows_only_latest_fact(self):
        initial = event()
        revised = correction()
        last = correction('fix-2', 'fix-1', '2026-10-06', '2026-10-05')
        last['replacement']['milestone'] = 'application_submitted'
        view, = self.view([initial, revised, last])['opportunities']
        self.assertEqual(view['audit'], [initial, revised, last])
        self.assertEqual(view['observed'], [{'id': 'fix-2', 'milestone': 'application_submitted',
                                            'occurred_on': '2026-10-05'}])
        self.assertEqual(view['not_recorded'], ['interview_held', 'offer_received'])

    def test_rejects_orphan_forward_fork_and_noop_corrections(self):
        initial = event()
        revised = correction()
        self.rejected([revised, initial], 'correction target')
        self.rejected([initial, correction(target='fix-1')], 'correction target')
        self.rejected([initial, revised, correction('fix-2')], 'correction target')
        same = dict(revised, replacement={k: initial[k] for k in ('milestone', 'occurred_on', 'evidence')})
        self.rejected([initial, same], 'unchanged correction')
        self.rejected([initial, dict(revised, opportunity_id='job-2')], 'correction fields')
        self.rejected([initial, dict(revised, reason='  ')], 'reason')

    def test_rejects_invalid_dates_and_contradictory_confirmation_order(self):
        for invalid in ('2026-02-29', '20261002', '2026-1-02', '2026-10-02T08:00:00', '0000-01-01'):
            with self.subTest(invalid=invalid):
                self.rejected([event(date=invalid)], 'occurred_on')
        self.rejected([event(date='2026-10-04')], 'confirmation order')
        self.rejected([event(), correction(corrected='2026-10-02')], 'correction order')
        self.rejected([event(), correction(date='2026-10-05')], 'confirmation order')
        self.assertEqual(self.view([event(date='2024-02-29')])['opportunities'][0]['observed'][0]['occurred_on'],
                         '2024-02-29')

    def test_rejects_missing_evidence_unknown_status_and_control_characters(self):
        missing = event()
        del missing['evidence']
        self.rejected([missing], 'event fields')
        for evidence in ({'kind': 'manual_confirmation', 'reference': ' '},
                         {'kind': 'source_reference', 'reference': 'PRIVATE-VALUE\x1b[2J'},
                         {'kind': 'assumption', 'reference': 'PRIVATE-VALUE'}, None):
            with self.subTest(evidence=evidence):
                self.rejected([dict(event(), evidence=evidence)], 'evidence')
        fix = correction()
        del fix['replacement']['evidence']
        self.rejected([event(), fix], 'replacement fields')
        self.rejected([event(milestone='interview_scheduled')], 'milestone')

    def test_empty_history_and_bilingual_shipped_fixture(self):
        self.assertEqual(self.view([])['opportunities'], [])
        payload = EXAMPLE.read_bytes()
        en, es = self.view(payload, 'en'), self.view(payload, 'es')
        self.assertNotEqual(en.pop('note'), es.pop('note'))
        self.assertEqual(en, es)
        self.assertEqual([x['opportunity_id'] for x in en['opportunities']], ['job-demo-a', 'job-demo-b'])
        self.assertIn('application_submitted', en['opportunities'][1]['not_recorded'])
        self.assertEqual(en['opportunities'][0]['observed'][-1]['id'], 'fix-demo-a')

    def test_rejects_snapshot_unknown_schema_duplicate_keys_and_excess_input(self):
        for payload, field in [('{"schema_version":1,"rows":[]}', 'ledger fields'),
                               ('{"schema_version":true,"events":[]}', 'schema_version'),
                               ('{"schema_version":2,"events":[]}', 'schema_version'),
                               ('{"schema_version":1,"events":[],"events":[]}', 'duplicate JSON key'),
                               ('{"schema_version":1,"events":[NaN]}', 'JSON'),
                               (b'\xff', 'JSON'), (' ' * 131073, 'input size'),
                               ([event(f'e-{i}') for i in range(251)], 'events')]:
            with self.subTest(field=field):
                self.rejected(payload, field)
