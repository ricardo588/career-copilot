from __future__ import annotations

from datetime import datetime, timedelta, timezone
import json
from pathlib import Path
import plistlib
import subprocess
import sys
import tempfile
import unittest

SCRIPTS = Path(__file__).resolve().parents[1] / 'skills/career-copilot/scripts'
sys.path.insert(0, str(SCRIPTS))
try:
    import radar_schedule as schedule  # pyright: ignore[reportMissingImports]
finally:
    sys.path.remove(str(SCRIPTS))

NOW = datetime(2026, 12, 9, 15, 5, tzinfo=timezone.utc)  # Wednesday 09:05 in Mexico City.


def fixture(**changes):
    return {'timezone': 'America/Mexico_City', 'time': '09:00', 'weekdays': [1, 3, 5], 'enabled': True,
            'search': {'boards': [{'provider': 'greenhouse', 'board': 'synthetic', 'company': 'Synthetic Board'}],
                       'role_phrases': ['Technical Program Manager']}, **changes}


def report(cfg, day, *, status='ok'):
    return {'as_of': day.isoformat(), 'status': status, 'outbound_get_attempts': len(cfg[0]),
            'external_writes': 0, 'returned': 0, 'observations': []}


class CalendarTests(unittest.TestCase):
    def test_mexico_time_weekdays_and_no_past_backfill(self):
        val, tz, _ = schedule.config(fixture())
        self.assertEqual(schedule.due(val, tz, None, NOW - timedelta(minutes=6)), ('not_due', '2026-12-09'))
        self.assertEqual(schedule.due(val, tz, None, NOW), ('due', '2026-12-09'))
        self.assertEqual(schedule.due(val, tz, None, NOW + timedelta(days=1)), ('not_due', '2026-12-10'))
        self.assertEqual(schedule.due(val, tz, None, NOW + timedelta(days=9)), ('due', '2026-12-18'))

    def test_spring_forward_runs_at_first_poll_after_gap(self):
        cfg, tz, _ = schedule.config(fixture(timezone='America/New_York', time='02:30', weekdays=[7]))
        before = datetime(2026, 3, 8, 6, 59, tzinfo=timezone.utc)
        self.assertEqual(schedule.due(cfg, tz, None, before)[0], 'not_due')
        self.assertEqual(schedule.due(cfg, tz, None, before + timedelta(minutes=1))[0], 'due')

    def test_fall_back_does_not_run_twice_and_handles_clock_rollback(self):
        cfg, tz, _ = schedule.config(fixture(timezone='America/New_York', time='01:30', weekdays=[7]))
        first = datetime(2026, 11, 1, 5, 30, tzinfo=timezone.utc)
        claim = {'local_day': '2026-11-01', 'started_at_utc': first.isoformat()}
        self.assertEqual(schedule.due(cfg, tz, None, first)[0], 'due')
        self.assertEqual(schedule.due(cfg, tz, claim, first + timedelta(hours=1))[0], 'already_claimed')
        self.assertEqual(schedule.due(cfg, tz, claim, first - timedelta(days=7))[0], 'already_claimed')

    def test_timezone_edit_cannot_repeat_within_short_window(self):
        cfg, tz, _ = schedule.config(fixture(timezone='Asia/Tokyo', time='00:00', weekdays=[4]))
        claim = {'local_day': '2026-12-09', 'started_at_utc': (NOW - timedelta(minutes=30)).isoformat()}
        self.assertEqual(schedule.due(cfg, tz, claim, NOW)[0], 'interval_guard')

    def test_reject_invalid_settings(self):
        for bad in (fixture(timezone='/etc/localtime'), fixture(timezone='No/Such_Zone'), fixture(time='9:30'),
                    fixture(weekdays=[True]), fixture(weekdays=[1, 1]), fixture(enabled='true'),
                    fixture(search={'boards': [{'provider': 'lever', 'board': 'https://injected.invalid', 'company': 'Bad'}]})):
            with self.subTest(bad=bad), self.assertRaises(schedule.Invalid):
                schedule.config(bad)


class ScheduleTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.workspace = Path(self.tmp.name).resolve()
        self.folder = self.workspace / schedule.DIRECTORY
        self.tracker = self.workspace / 'tracker.csv'
        self.tracker.write_bytes(b'SENTINEL: never read or write\xff\r\n')

    def cli(self, *args, payload=None, cwd=None):
        return subprocess.run([sys.executable, str(SCRIPTS/'radar_schedule.py'), '--workspace', str(cwd or self.workspace), *args],
                              input=json.dumps(payload) if payload is not None else '', text=True, capture_output=True, timeout=10)

    def enable(self, conf=None):
        conf = fixture() if conf is None else conf
        p = self.cli('configure', payload=conf)
        self.assertEqual(p.returncode, 0, p.stderr)
        out = self.cli('configure', '--apply-sha256', json.loads(p.stdout)['plan_sha256'], payload=conf)
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertTrue(json.loads(out.stdout)['verified_readback'])
        return out

    def test_preview_plist_resume_and_exact_config_approval(self):
        original = self.tracker.read_bytes()
        r = self.cli('configure', payload=fixture())
        self.assertEqual(r.returncode, 0, r.stderr)
        plan = json.loads(r.stdout)
        self.assertEqual(plan['outbound_get_attempts'], 0)
        self.assertEqual(plan['endpoints'], ['https://boards-api.greenhouse.io/v1/boards/synthetic/jobs'])
        self.assertFalse(self.folder.exists())
        r = self.cli('configure', '--apply-sha256', plan['plan_sha256'], payload=fixture(time='11:00'))
        self.assertEqual(r.returncode, 2)
        self.assertFalse(self.folder.exists())
        r = self.cli('launchd-plist')
        self.assertEqual(r.returncode, 0, r.stderr)
        plist = plistlib.loads(r.stdout.encode())
        self.assertEqual(plist['StartInterval'], 300)
        self.assertTrue(plist['RunAtLoad'])
        self.assertEqual(plist['ProgramArguments'][-4:], ['--workspace', str(self.workspace), 'tick', '--fetch'])
        self.assertFalse(self.folder.exists())
        self.enable()
        self.assertEqual(self.folder.stat().st_mode & 0o777, 0o700)
        self.assertEqual((self.folder/'config.json').stat().st_mode & 0o777, 0o600)
        self.assertEqual(self.cli('pause').returncode, 0)
        self.assertEqual(json.loads(self.cli('status').stdout)['status'], 'paused')
        self.assertEqual(self.cli('configure', '--apply-sha256', plan['plan_sha256'], payload=fixture()).returncode, 2)
        self.enable()
        self.assertEqual(json.loads(self.cli('status').stdout)['status'], 'enabled')
        self.assertEqual(self.tracker.read_bytes(), original)

    def test_repeat_exclusion_preview_pause_and_report(self):
        self.enable()
        calls = []
        def run(cfg, day):
            calls.append(day)
            claimed = json.loads((self.folder/'state.json').read_text())
            self.assertEqual(claimed['phase'], 'started')
            with schedule.workspace_access(str(self.workspace)) as second:
                self.assertEqual(schedule.tick(second, True, lambda: NOW, run)['status'], 'busy')
            return report(cfg, day)
        with schedule.workspace_access(str(self.workspace)) as ws:
            self.assertEqual(schedule.tick(ws, False, lambda: NOW, run)['status'], 'due')
            self.assertEqual(calls, [])
            self.assertFalse((self.folder/'state.json').exists())
            self.assertEqual(schedule.tick(ws, True, lambda: NOW, run)['status'], 'finished')
            self.assertEqual(schedule.tick(ws, True, lambda: NOW, run)['status'], 'already_claimed')
            self.assertEqual(len(calls), 1)
            self.assertEqual(schedule.inspect(ws, True)['as_of'], NOW.date().isoformat())
            schedule.pause(ws)
            self.assertEqual(schedule.tick(ws, True, lambda: NOW + timedelta(days=2), run)['status'], 'paused')
            self.assertEqual(len(calls), 1)
        self.assertEqual((self.folder/'state.json').stat().st_mode & 0o777, 0o600)
        self.assertEqual(self.tracker.read_bytes(), b'SENTINEL: never read or write\xff\r\n')

    def test_interrupted_attempt_keeps_last_report_and_never_retries_same_day(self):
        self.enable()
        later = NOW + timedelta(days=2)
        def interruption(*_):
            raise RuntimeError('synthetic interruption')
        with schedule.workspace_access(str(self.workspace)) as ws:
            schedule.tick(ws, True, lambda: NOW, report)
            with self.assertRaisesRegex(RuntimeError, 'synthetic interruption'):
                schedule.tick(ws, True, lambda: later, interruption)
            info = schedule.inspect(ws)
            self.assertEqual(info['last_run']['phase'], 'started')
            self.assertEqual(info['report_as_of'], NOW.date().isoformat())
            self.assertEqual(schedule.tick(ws, True, lambda: later, interruption)['status'], 'already_claimed')

    def test_failed_board_report_is_not_retried_and_never_touches_tracker(self):
        self.enable()
        with schedule.workspace_access(str(self.workspace)) as ws:
            out = schedule.tick(ws, True, lambda: NOW, lambda c,d: report(c,d,status='partial'))
            self.assertEqual(out['search_status'], 'partial')
            self.assertEqual(schedule.tick(ws, True, lambda: NOW + timedelta(minutes=5), report)['status'], 'already_claimed')
            self.assertEqual(schedule.inspect(ws, True)['status'], 'partial')
        self.assertEqual(self.tracker.read_bytes(), b'SENTINEL: never read or write\xff\r\n')

    def test_corrupt_state_and_unsafe_paths_fail_closed(self):
        self.enable()
        path = self.folder/'state.json'
        path.write_text('{"local_day":0}')
        path.chmod(0o600)
        self.assertEqual(self.cli('tick', '--fetch').returncode, 2)
        path.unlink()
        path.symlink_to(self.tracker)
        self.assertEqual(self.cli('tick', '--fetch').returncode, 2)
        path.unlink()
        (self.workspace/'.git').mkdir()
        self.assertEqual(self.cli('status').returncode, 2)
        self.assertEqual(self.tracker.read_bytes(), b'SENTINEL: never read or write\xff\r\n')


if __name__ == '__main__':
    unittest.main()
