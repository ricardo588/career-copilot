import csv
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import subprocess
import sys
import tempfile
from typing import Any
import unittest

SCRIPTS = Path(__file__).resolve().parents[1] / 'skills/career-copilot/scripts'
CLI = SCRIPTS / 'debrief_star.py'
HEADER = (SCRIPTS.parent / 'templates/tracker.template.csv').read_text().splitlines()[0].split(',')
Q = '¿Cómo resolviste un desacuerdo sobre la prioridad de un programa?'
BASE_STORY = {'id':'story-original', 'title':'Priorización en programa ficticio', 'context':'Proyecto ficticio de un equipo',
              'challenge':'Dos prioridades incompatibles', 'actions':['Documenté los criterios.'],
              'results':{'facts':['El equipo acordó la secuencia.']}, 'user_confirmed':True,
              'confidentiality':'candidate_private'}
CAPTURE: dict[str, Any] = {'title':'Secuencia de un proyecto ficticio', 'context':'Dos equipos compartían una dependencia.',
           'challenge':'Las dos fechas objetivo no podían coexistir.', 'actions':['Facilité una sesión para comparar dependencias.'],
           'results':{'facts':['Los equipos acordaron un orden de entrega.'], 'unknowns':['No se midió el ahorro de tiempo.']},
           'evidence_reference':'Nota ficticia de revisión de alcance'}


class DebriefStar(unittest.TestCase):
    def setUp(self):
        self.root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.ws = self.root / 'private'; self.ws.mkdir(mode=0o700)
        self.ledger = self.ws / 'debrief-star.json'
        self.bank = self.ws/'stories.jsonl'
        self.tracker = self.ws/'tracker.csv'
        with self.tracker.open('w', newline='') as stream:
            writer = csv.DictWriter(stream, fieldnames=HEADER)
            writer.writeheader(); writer.writerow(dict(id='opp-demo', company='Northstar Demo', role='Program Lead', status='interview'))
        self.source = self.ws/'debrief.json'
        self.document = {'outcome':'ambiguous','opportunity_id':'opp-demo','round_id':'panel-1','interview_on':'2025-06-17',
                         'unanswered_questions':['Who is the hiring manager?'], 'star_gaps':[Q]}
        self.write(self.source, self.document)
        self.request = {'debrief':'debrief.json', 'question':Q}
        self.before_bank = (json.dumps(BASE_STORY) + '\n').encode()
        self.bank.write_bytes(self.before_bank); self.bank.chmod(0o600)

    def write(self, name, obj):
        name.write_text(json.dumps(obj, ensure_ascii=False)); name.chmod(0o600)

    def proc(self, mode, payload=None, token=None, flags=(), workspace=None):
        command = [sys.executable,str(CLI),mode,'--workspace',str(workspace or self.ws),'--lang','es',*flags]
        if token is not None:
            command += ['--apply-sha256',token]
        return subprocess.run(command, input=None if payload is None else json.dumps(payload, ensure_ascii=False),
                              encoding='utf-8', capture_output=True, timeout=10)

    def cli(self, mode, payload=None, token=None, flags=(), rc=0, workspace=None):
        p = self.proc(mode,payload,token,flags,workspace)
        self.assertEqual(p.returncode,rc,p.stderr)
        return json.loads(p.stdout) if rc == 0 else p.stderr

    def save(self, mode, payload):
        p = self.cli(mode,payload)
        self.assertFalse(p['applied'])
        return self.cli(mode,payload,p['plan_sha256'])

    def test_resume_existing_and_close_without_bank_or_tracker_changes(self):
        baseline = self.tracker.read_bytes()
        p = self.cli('record',self.request)
        self.assertFalse(self.ledger.exists())
        self.assertEqual(self.bank.read_bytes(), self.before_bank)
        self.assertEqual(self.cli('record',self.request,p['plan_sha256'])['pending_writes'],1)
        self.assertEqual(self.ledger.stat().st_mode & 0o777,0o600)
        key = p['after']['id']
        self.assertEqual(self.cli('view',flags=('--opportunity-id','opp-demo'))['records'], [p['after']])
        self.assertEqual(self.cli('view',flags=('--opportunity-id','another-opportunity'))['records'], [])
        self.assertEqual(self.cli('record',self.request)['status'],'no_change')
        self.source.unlink()
        self.assertEqual(self.save('link',{'pending_id':key,'story_id':'story-original'})['after']['status'],'resolved_existing_story')
        self.assertEqual(self.bank.read_bytes(),self.before_bank)
        self.cli('close',{'pending_id':key,'reason':'No source'},rc=2)
        self.document['round_id'] = 'panel-2'; self.write(self.source,self.document)
        another = self.save('record',self.request)['after']['id']
        self.assertNotEqual(another,key)
        self.assertEqual(self.save('close',{'pending_id':another,'reason':'No hay evidencia verificable'})['after']['status'],'closed_without_story')
        self.assertEqual(self.tracker.read_bytes(),baseline)
        self.assertEqual(self.bank.read_bytes(), self.before_bank)

    def test_draft_and_exact_confirmation_append_one_and_resume(self):
        key = self.save('record',self.request)['after']['id']
        stored = self.ledger.read_bytes()
        req = {'pending_id':key, 'capture':CAPTURE}
        draft = self.cli('draft',req)
        self.assertFalse(draft['story']['user_confirmed'])
        self.assertFalse(draft['story']['evidence_sources'][0]['confirmed_by_user'])
        self.assertIsNone(draft['plan_sha256'])
        partial = CAPTURE | {'actions': [], 'results': {'facts': [], 'unknowns': ['Sin resultado confirmado.']}, 'evidence_reference': ''}
        waiting = self.cli('draft', {'pending_id': key, 'capture': partial})
        self.assertEqual(waiting['missing'], ['actions', 'results.facts', 'evidence_reference'])
        self.assertFalse(waiting['story']['user_confirmed'])
        self.assertEqual(self.bank.read_bytes(),self.before_bank)
        self.assertEqual(self.ledger.read_bytes(),stored)
        self.cli('draft', req, '0'*64, rc=2)
        preview = self.cli('confirm-story',req)
        self.assertFalse(preview['story']['user_confirmed'])
        self.assertEqual(self.cli('view')['records'][0]['status'],'pending')
        stale = req | {'capture': CAPTURE | {'title':'Título distinto'}}
        self.cli('confirm-story',stale,preview['plan_sha256'],rc=2)
        self.assertEqual(self.bank.read_bytes(),self.before_bank)
        with ThreadPoolExecutor(max_workers=2) as pool:
            replies = list(pool.map(lambda _:self.proc('confirm-story',req,preview['plan_sha256']),range(2)))
        self.assertEqual(sorted(p.returncode for p in replies),[0,2])
        applied = json.loads(next(p.stdout for p in replies if p.returncode == 0))
        self.assertEqual((applied['story_writes'],applied['pending_writes']),(1,0))
        self.assertEqual(self.ledger.read_bytes(),stored)
        self.assertTrue(self.bank.read_bytes().startswith(self.before_bank))
        lines = [json.loads(x) for x in self.bank.read_text().splitlines()]
        self.assertEqual(len(lines),2)
        self.assertTrue(lines[1]['user_confirmed'])
        self.assertTrue(lines[1]['evidence_sources'][0]['confirmed_by_user'])
        self.assertEqual(lines[1]['results'],CAPTURE['results'])
        self.assertEqual(lines[1]['confirmed_metrics'],[])
        resolved = self.cli('view',flags=('--pending-id',key))['records'][0]
        self.assertEqual((resolved['status'],resolved['story_id']),('resolved_new_story',lines[1]['id']))
        self.cli('confirm-story',req,preview['plan_sha256'],rc=2)
        self.assertEqual(len(self.bank.read_text().splitlines()),2)

        profile = self.ws / 'profile.yaml'
        self.write(profile, {'profile':{}})
        consumer = subprocess.run([sys.executable,'-B',str(SCRIPTS/'story_bank.py'),'--profile',str(profile),
                                   '--mode','interview','--limit','10'], capture_output=True, text=True, timeout=10)
        self.assertEqual(consumer.returncode,0,consumer.stderr)
        report = json.loads(consumer.stdout)
        self.assertTrue(report['read_only'])
        self.assertIn(CAPTURE['title'],consumer.stdout)
        self.assertIn(CAPTURE['results']['facts'][0],consumer.stdout)

    def test_exact_inputs_unique_identity_and_private_sources(self):
        self.cli('record',self.request | {'question':self.document['unanswered_questions'][0]},rc=2)
        p = self.cli('record',self.request)
        self.write(self.source,self.document | {'unknown_extra':'edición'})
        self.cli('record',self.request,p['plan_sha256'],rc=2)
        p = self.cli('record',self.request)
        old = self.tracker.read_bytes(); self.tracker.write_bytes(old.replace(b'Northstar',b'Changed'))
        self.cli('record',self.request,p['plan_sha256'],rc=2)
        self.tracker.write_bytes(old)
        other = self.root/'other'; other.mkdir()
        for x in (self.source,self.tracker,self.bank):
            (other/x.name).write_bytes(x.read_bytes()); (other/x.name).chmod(0o600)
        self.cli('record',self.request,p['plan_sha256'],rc=2,workspace=other)
        self.assertFalse(self.ledger.exists())
        self.source.chmod(0o644); self.cli('record',self.request,rc=2)
        self.source.chmod(0o600)
        alias = self.ws/'alias.json'; alias.symlink_to(self.source)
        self.cli('record',self.request | {'debrief':alias.name},rc=2)
        self.cli('record',self.request | {'debrief':'../debrief.json'},rc=2)
        self.write(self.source,self.document | {'opportunity_id':'not-tracked'})
        self.cli('record',self.request,rc=2)
        self.write(self.source,self.document | {'interview_on':'2999-01-01'})
        self.cli('record',self.request,rc=2)
        self.assertFalse(self.ledger.exists())
        self.assertEqual(self.bank.read_bytes(),self.before_bank)

    def test_refuse_incomplete_or_unconfirmed_stories(self):
        key = self.save('record',self.request)['after']['id']
        possibilities = [BASE_STORY | {'user_confirmed': False}, BASE_STORY | {'actions':[]},
                         BASE_STORY | {'confidentiality':'restricted'}, BASE_STORY | {'provenance':{'source_kind':'legacy_profile'}}]
        for story in possibilities:
            self.bank.write_text(json.dumps(story)+'\n')
            self.cli('link',{'pending_id':key,'story_id':story['id']},rc=2)
        for detail in ({'actions':[]},{'results':{'facts':[],'unknowns':['Sin resultado confirmado']}},{'evidence_reference':''}):
            self.cli('confirm-story',{'pending_id':key,'capture':CAPTURE|detail},rc=2)
        self.assertEqual(self.cli('view')['records'][0]['status'],'pending')
        p = self.cli('close',{'pending_id':key,'reason':'No hay caso defendible'})
        self.bank.write_bytes(self.before_bank)
        self.cli('close',{'pending_id':key,'reason':'No hay caso defendible'},p['plan_sha256'],rc=2)


if __name__ == '__main__':
    unittest.main()
