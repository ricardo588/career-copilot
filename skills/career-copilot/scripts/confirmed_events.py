#!/usr/bin/env python3
"""Preview a private history of confirmed job-search events from JSON on stdin."""
from __future__ import annotations

import argparse
from datetime import date
import json
import re
import sys
import unicodedata


MAX_BYTES = 128 * 1024
MAX_RECORDS = 250
ID = re.compile(r'[a-z0-9][a-z0-9_-]{0,63}', re.ASCII)
DATE = re.compile(r'[0-9]{4}-[0-9]{2}-[0-9]{2}', re.ASCII)
MILESTONES = ('application_submitted', 'interview_held', 'offer_received')
EVIDENCE_KINDS = ('source_reference', 'manual_confirmation')
FACT_FIELDS = {'milestone', 'occurred_on', 'evidence'}
NOTES = {
    'en': 'Only supplied confirmations are shown. Not recorded does not mean did not happen. '
          'The command does not verify sources or calculate conversion rates.',
    'es': 'Sólo se muestran las confirmaciones aportadas. Sin registro no significa que no haya ocurrido. '
          'El comando no verifica fuentes ni calcula tasas de conversión.',
}


class InvalidInput(ValueError):
    """Diagnostics contain only fixed labels, never input values."""


def require(condition, field):
    if not condition:
        raise InvalidInput(field)


def require_fields(value, expected, field):
    require(isinstance(value, dict) and value.keys() == expected, field)


def identifier(value, field):
    require(isinstance(value, str) and ID.fullmatch(value), field)
    return value


def bounded_text(value, field):
    require(isinstance(value, str) and 0 < len(value) <= 256 and value.strip(), field)
    require(all(not unicodedata.category(c).startswith('C') and c not in '\u2028\u2029'
                for c in value), field)


def calendar_date(value, field):
    require(isinstance(value, str) and DATE.fullmatch(value), field)
    try:
        return date.fromisoformat(value)
    except ValueError:
        raise InvalidInput(field) from None


def validate_fact(fact, confirmation_day):
    require(fact['milestone'] in MILESTONES, 'milestone')
    occurred = calendar_date(fact['occurred_on'], 'occurred_on')
    require(occurred <= confirmation_day, 'confirmation order')
    evidence = fact['evidence']
    require_fields(evidence, {'kind', 'reference'}, 'evidence fields')
    require(evidence['kind'] in EVIDENCE_KINDS, 'evidence kind')
    bounded_text(evidence['reference'], 'evidence reference')


def review(ledger, lang):
    require_fields(ledger, {'schema_version', 'events'}, 'ledger fields')
    version = ledger['schema_version']
    require(type(version) is int and version == 1, 'schema_version')
    records = ledger['events']
    require(isinstance(records, list) and len(records) <= MAX_RECORDS, 'events')

    seen, active, audit = {}, {}, {}
    for record in records:
        require(isinstance(record, dict) and 'id' in record, 'record id')
        row_id = identifier(record['id'], 'id')
        if row_id in seen:
            require(record == seen[row_id], 'id conflict')
            continue
        if 'corrects' in record:
            require_fields(record, {'id', 'corrects', 'corrected_on', 'reason', 'replacement'},
                           'correction fields')
            target = identifier(record['corrects'], 'corrects')
            require(target in active, 'correction target (requires an earlier active record)')
            opportunity, previous_day, previous_fact = active[target]
            confirmed_day = calendar_date(record['corrected_on'], 'corrected_on')
            require(confirmed_day >= previous_day, 'correction order')
            bounded_text(record['reason'], 'reason')
            fact = record['replacement']
            require_fields(fact, FACT_FIELDS, 'replacement fields')
            validate_fact(fact, confirmed_day)
            require(fact != previous_fact, 'unchanged correction')
            del active[target]
        else:
            require_fields(record, FACT_FIELDS | {'id', 'opportunity_id', 'confirmed_on'}, 'event fields')
            opportunity = identifier(record['opportunity_id'], 'opportunity_id')
            confirmed_day = calendar_date(record['confirmed_on'], 'confirmed_on')
            fact = {k: record[k] for k in ('milestone', 'occurred_on', 'evidence')}
            validate_fact(fact, confirmed_day)
        seen[row_id] = record
        active[row_id] = (opportunity, confirmed_day, fact)
        audit.setdefault(opportunity, []).append(record)

    observed = {opportunity: [] for opportunity in audit}
    for row_id, (opportunity, _, fact) in active.items():
        observed[opportunity].append({'id': row_id, 'milestone': fact['milestone'],
                                      'occurred_on': fact['occurred_on']})

    opportunities = []
    for opportunity, entries in sorted(observed.items()):
        entries.sort(key=lambda e: (e['occurred_on'], e['id']))
        milestones = {e['milestone'] for e in entries}
        opportunities.append({'opportunity_id': opportunity, 'observed': entries,
                              'not_recorded': [k for k in MILESTONES if k not in milestones],
                              'audit': audit[opportunity]})
    return {'schema_version': 1, 'scope': 'confirmed_events_only', 'opportunities': opportunities,
            'note': NOTES[lang]}


def unique_object(pairs):
    value = dict(pairs)
    require(len(value) == len(pairs), 'duplicate JSON key')
    return value


def reject_constant(_token):
    raise InvalidInput('JSON')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--lang', choices=('en', 'es'), default='en')
    args = parser.parse_args()
    try:
        raw = sys.stdin.buffer.read(MAX_BYTES + 1)
        require(len(raw) <= MAX_BYTES, 'input size')
        try:
            ledger = json.loads(raw.decode('utf-8'), object_pairs_hook=unique_object,
                                parse_constant=reject_constant)
        except InvalidInput:
            raise
        except (ValueError, RecursionError):
            raise InvalidInput('JSON') from None
        result = review(ledger, args.lang)
    except InvalidInput as error:
        prefix = 'Entrada inválida' if args.lang == 'es' else 'Invalid input'
        print(f'{prefix}: {error}.', file=sys.stderr)
        return 2
    print(json.dumps(result, indent=2))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
