import copy
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SKILL = Path(__file__).resolve().parents[1] / 'skills/career-copilot'
SCRIPT = SKILL / 'scripts/conversion_report.py'
FIXTURE = SKILL / 'examples/synthetic/conversion-report.json'
FIRST = 'application_to_interview'
SECOND = 'interview_to_offer'
APP, INT, OFFER = 'application_submitted', 'interview_held', 'offer_received'


def event(row, job, milestone, day, confirmed=None):
    return {'id': row, 'opportunity_id': job, 'milestone': milestone, 'occurred_on': day,
            'confirmed_on': confirmed or day,
            'evidence': {'kind': 'manual_confirmation', 'reference': 'PRIVATE-VALUE'}}


def correction(row, target, milestone, day, confirmed):
    return {'id': row, 'corrects': target, 'corrected_on': confirmed, 'reason': 'PRIVATE-VALUE',
            'replacement': {'milestone': milestone, 'occurred_on': day,
                            'evidence': {'kind': 'manual_confirmation', 'reference': 'PRIVATE-VALUE'}}}


def negative(job, transition, origin, end, confirmed=None):
    return {'opportunity_id': job, 'transition': transition, 'origin_on': origin,
            'window_end': end, 'confirmed_on': confirmed or end, 'outcome': 'confirmed_no_event'}


def input_for(events=(), *, negatives=(), coverage=True, cutoff='2026-12-15'):
    return {'ledger': {'schema_version': 1, 'events': list(events)}, 'review': {
        'coverage': {'start': '2026-10-01', 'end': '2026-10-10', 'cutoff': cutoff,
                     'confirmed_on': cutoff, 'complete': True} if coverage else None,
        'negatives': list(negatives)}}


class ConversionReportTests(unittest.TestCase):
    def cli(self, data, *, cutoff='2026-12-15', lang='en', start='2026-10-01', end='2026-10-10'):
        raw = data if isinstance(data, bytes) else json.dumps(data).encode()
        with tempfile.TemporaryDirectory() as work:
            env = os.environ.copy()
            env.pop('PYTHONDONTWRITEBYTECODE', None)
            result = subprocess.run([sys.executable, str(SCRIPT), '--lang', lang, '--start', start,
                                     '--end', end, '--cutoff', cutoff], input=raw, capture_output=True,
                                    cwd=work, env=env, timeout=5)
            self.assertEqual(list(Path(work).iterdir()), [])
            return result

    def report(self, data, **kwargs):
        result = self.cli(data, **kwargs)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stderr, b'')
        self.assertNotIn(b'PRIVATE-VALUE', result.stdout)
        return json.loads(result.stdout)

    def rejected(self, data, **kwargs):
        result = self.cli(data, **kwargs)
        self.assertEqual(result.returncode, 2, result.stderr)
        self.assertEqual(result.stdout, b'')
        self.assertNotIn(b'PRIVATE-VALUE', result.stderr)

    def ratios(self, report, first, second):
        for key, pair in zip((FIRST, SECOND), (first, second)):
            metric = report['transitions'][key]
            self.assertEqual((metric['observed_numerator'], metric['observed_denominator']), pair)

    def test_bilingual_complete_reference_and_redacted_aggregate_output(self):
        data = json.loads(FIXTURE.read_bytes())
        en, es = (self.report(data, lang=lang) for lang in ('en', 'es'))
        self.ratios(en, (3, 10), (1, 3))
        self.assertEqual(en['transitions'], es['transitions'])
        self.assertEqual(en['parameters'], es['parameters'])
        self.assertNotEqual(en['presentation'], es['presentation'])
        for key, ratio, percent in [(FIRST, (3, 10), '30.0%'), (SECOND, (1, 3), '33.3%')]:
            self.assertEqual(en['transitions'][key]['rate'], dict(zip(('numerator', 'denominator'), ratio)))
            self.assertIn(percent, en['presentation'][key])
        self.assertNotIn('job-demo-', json.dumps(en))

    def test_partial_coverage_and_missing_negative_do_not_manufacture_rates(self):
        data = json.loads(FIXTURE.read_bytes())
        data['review']['negatives'] = [n for n in data['review']['negatives'] if n['transition'] == FIRST]
        result = self.report(data)
        self.ratios(result, (3, 10), (1, 3))
        a, b = (result['transitions'][k] for k in (FIRST, SECOND))
        self.assertEqual(a['status'], 'complete')
        self.assertIsNone(b['rate'])
        self.assertEqual(b['counts']['missing'], 2)
        result = self.report({'ledger': data['ledger']})
        self.ratios(result, (3, 10), (1, 3))
        self.assertIn('coverage_unconfirmed', result['transitions'][FIRST]['reasons'])
        self.assertIn('upstream_provisional', result['transitions'][SECOND]['reasons'])

    def test_day_zero_thirty_thirty_one_and_independent_maturity(self):
        data = json.loads(FIXTURE.read_bytes())
        data['review']['coverage'].update(cutoff='2026-11-09', confirmed_on='2026-11-09')
        result = self.report(data, cutoff='2026-11-09')
        self.assertEqual(result['transitions'][FIRST]['status'], 'complete')
        b = result['transitions'][SECOND]
        self.assertEqual(b['observed_numerator'], 1)
        self.assertEqual(b['counts']['open'], 1)
        self.assertIsNone(b['rate'])
        data = input_for([event('a', 'one', APP, '2026-10-01'), event('i', 'one', INT, '2026-10-01'),
                          event('o', 'one', OFFER, '2026-10-01')], cutoff='2026-10-10')
        result = self.report(data, cutoff='2026-10-10')
        for key in (FIRST, SECOND):
            metric = result['transitions'][key]
            self.assertEqual(metric['counts']['open'], 1)
            self.assertEqual(metric['counts']['confirmed'], 1)
            self.assertIsNone(metric['rate'])

    def test_late_confirmation_and_correction_replay_the_same_cutoff(self):
        data = input_for([event('a', 'one', APP, '2026-10-01'),
                          event('i', 'one', INT, '2026-10-31', '2026-12-16'),
                          correction('fix1', 'i', INT, '2026-11-01', '2026-12-17'),
                          correction('fix2', 'fix1', INT, '2026-10-02', '2026-12-18')])
        first = self.report(data)
        self.ratios(first, (0, 1), (0, 0))
        self.ratios(self.report(data, cutoff='2026-12-16'), (1, 1), (0, 1))
        self.ratios(self.report(data, cutoff='2026-12-17'), (0, 1), (0, 0))
        self.ratios(self.report(data, cutoff='2026-12-18'), (1, 1), (0, 1))
        self.assertEqual(self.report(data), first)
        data['ledger']['events'].append(correction('fix-app', 'a', APP, '2026-09-30', '2026-12-19'))
        self.assertEqual(self.report(data), first)
        self.ratios(self.report(data, cutoff='2026-12-19'), (0, 0), (0, 0))

    def test_stale_negative_and_positive_negative_conflict(self):
        events = [event('a', 'one', APP, '2026-10-01'), event('i', 'one', INT, '2026-10-03')]
        data = input_for(events, negatives=[negative('one', FIRST, '2026-10-01', '2026-10-31')])
        metric = self.report(data)['transitions'][FIRST]
        self.assertEqual(metric['observed_numerator'], 1)
        self.assertEqual(metric['counts']['conflict'], 1)
        self.assertIsNone(metric['rate'])
        data = input_for([events[0], correction('fix', 'a', APP, '2026-10-02', '2026-11-03')],
                         negatives=data['review']['negatives'])
        result = self.report(data)
        self.assertEqual(result['unmatched_negative_reviews'], 1)
        self.assertEqual(result['transitions'][FIRST]['counts']['missing'], 1)
        self.assertIsNone(result['transitions'][FIRST]['rate'])

    def test_identity_order_and_hitos_without_origin(self):
        a = event('a', 'one', APP, '2026-10-01')
        data = input_for([a, copy.deepcopy(a), event('same-day', 'one', APP, '2026-10-01'),
                          event('early-int', 'one', INT, '2026-09-30'),
                          event('repeat-a', 'two', APP, '2026-10-10'),
                          event('repeat-b', 'two', APP, '2026-10-11'),
                          event('o', 'three', OFFER, '2026-10-20'),
                          event('before', 'four', APP, '2026-09-30'),
                          event('before-int', 'four', INT, '2026-10-01'),
                          event('a5', 'five', APP, '2026-10-10'),
                          event('i5', 'five', INT, '2026-10-20'),
                          event('o5', 'five', OFFER, '2026-10-19'),
                          event('a6', 'six', APP, '2026-10-10'),
                          event('o6', 'six', OFFER, '2026-10-19')])
        result = self.report(data)
        self.ratios(result, (1, 3), (0, 1))
        self.assertEqual(result['cohort']['ambiguous_applications'], 1)
        self.assertEqual(result['cohort']['without_application'], 1)
        self.assertEqual(result['cohort']['outside_period'], 1)
        self.assertEqual(result['cohort']['offers_without_qualifying_interview'], 1)
        for key in (FIRST, SECOND):
            metric = result['transitions'][key]
            self.assertEqual(metric['counts']['conflict'], 1)
            self.assertIn('chronology_conflict', metric['reasons'])
            self.assertIsNone(metric['rate'])

    def test_empty_unknown_real_zero_and_zero_denominator(self):
        missing = self.report(input_for(coverage=False))
        self.assertEqual(missing['transitions'][FIRST]['status'], 'provisional')
        known = self.report(input_for())
        self.assertEqual([known['transitions'][k]['status'] for k in (FIRST, SECOND)],
                         ['not_applicable', 'not_applicable'])
        data = input_for([event('a', 'one', APP, '2026-10-01')],
                         negatives=[negative('one', FIRST, '2026-10-01', '2026-10-31')])
        result = self.report(data)
        self.assertEqual(result['transitions'][FIRST]['rate'], {'numerator': 0, 'denominator': 1})
        self.assertIn('0.0%', result['presentation'][FIRST])
        self.assertEqual(result['transitions'][SECOND]['status'], 'not_applicable')
        data['review']['negatives'][0]['confirmed_on'] = '2026-12-16'
        self.assertIsNone(self.report(data)['transitions'][FIRST]['rate'])

    def test_bad_input_or_late_malformed_record_rejects_whole_envelope(self):
        a = event('a', 'one', APP, '2026-10-01')
        for data in (input_for([a, dict(a, opportunity_id='private-value', confirmed_on='2027-01-01')]),
                     input_for([a, correction('fix', 'not-a', INT, '2026-10-01', '2027-01-01')]),
                     input_for([event('x', 'one', 'interview_scheduled', '2026-10-01')]),
                     input_for([a], negatives=[negative('one', FIRST, '2026-10-01', '2026-10-30')]),
                     input_for([a], negatives=[negative('one', FIRST, '2026-10-01', '2026-10-31', '2026-10-30')]),
                     b'{"ledger":{},"ledger":{"PRIVATE-VALUE":true}}', b' ' * (128 * 1024 + 1)):
            with self.subTest(kind=type(data)):
                self.rejected(data)
        self.rejected(input_for(), start='PRIVATE-VALUE')
        self.rejected(input_for(), cutoff='2026-10-01')
        self.rejected(input_for([event('x', 'one', APP, '9999-12-31')], coverage=False),
                      start='9999-12-31', end='9999-12-31', cutoff='9999-12-31')
        self.rejected(input_for(), cutoff='2026-10-1')

    def test_coverage_only_applies_to_its_reviewed_range_and_cutoff(self):
        data = input_for()
        for options in ({'cutoff': '2026-12-16'}, {'start': '2026-09-30'}, {'end': '2026-10-11'}):
            report = self.report(data, **options)
            self.assertFalse(report['cohort']['coverage_confirmed'])
            self.assertIsNone(report['transitions'][FIRST]['rate'])
        data['review']['coverage']['complete'] = 1
        self.rejected(data)
        data['review']['coverage'].update(complete=True, confirmed_on='2026-10-09')
        self.rejected(data)

    def test_coverage_review_becomes_stale_when_a_late_confirmation_adds_a_submission(self):
        data = input_for([event('a', 'one', APP, '2026-10-01', '2026-12-14')],
                         negatives=[negative('one', FIRST, '2026-10-01', '2026-10-31')])
        data['review']['coverage']['confirmed_on'] = '2026-12-13'
        result = self.report(data)
        self.ratios(result, (0, 1), (0, 0))
        self.assertFalse(result['cohort']['coverage_confirmed'])
        self.assertEqual(result['transitions'][FIRST]['reasons'], ['coverage_changed_since_review'])
        self.assertIsNone(result['transitions'][FIRST]['rate'])
        self.assertEqual(result['transitions'][SECOND]['status'], 'provisional')
        data['review']['coverage']['confirmed_on'] = '2026-12-15'
        self.assertEqual(self.report(data)['transitions'][FIRST]['rate'], {'numerator': 0, 'denominator': 1})

    def test_coverage_review_becomes_stale_when_a_correction_moves_or_removes_a_submission(self):
        for milestone, day, pair in ((APP, '2026-09-30', (0, 0)), (INT, '2026-10-01', (0, 0)),
                                     (APP, '2026-10-02', (0, 1))):
            with self.subTest(milestone=milestone, day=day):
                data = input_for([event('a', 'one', APP, '2026-10-01'),
                                  correction('fix', 'a', milestone, day, '2026-12-14')],
                                 negatives=[negative('one', FIRST, '2026-10-02', '2026-11-01')])
                data['review']['coverage']['confirmed_on'] = '2026-12-13'
                result = self.report(data)
                self.ratios(result, pair, (0, 0))
                self.assertFalse(result['cohort']['coverage_confirmed'])
                self.assertIn('coverage_changed_since_review', result['transitions'][FIRST]['reasons'])
                self.assertEqual(result['transitions'][FIRST]['status'], 'provisional')

    def test_unchanged_inventory_keeps_coverage_after_unrelated_late_records(self):
        data = input_for([event('a', 'one', APP, '2026-10-01'),
                          event('outside', 'two', APP, '2026-09-30', '2026-12-14'),
                          event('duplicate', 'one', APP, '2026-10-01', '2026-12-14'),
                          event('i', 'one', INT, '2026-10-03', '2026-12-14')],
                         negatives=[negative('one', SECOND, '2026-10-03', '2026-11-02')])
        data['review']['coverage']['confirmed_on'] = '2026-12-13'
        result = self.report(data)
        self.ratios(result, (1, 1), (0, 1))
        self.assertTrue(result['cohort']['coverage_confirmed'])
        self.assertEqual([result['transitions'][key]['status'] for key in (FIRST, SECOND)],
                         ['complete', 'complete'])
