#!/usr/bin/env python3
"""Show experimental, read-only conversion counts from confirmed events on stdin."""
from __future__ import annotations

import argparse
from collections import Counter
from datetime import timedelta
import json
import sys

# A normal invocation must not create __pycache__ beside the installed skill.
if __name__ == '__main__':
    sys.dont_write_bytecode = True

from confirmed_events import (
    MILESTONES, MAX_RECORDS, InvalidInput, calendar_date, identifier, read_input,
    require, require_fields, review as confirmed_events_view,
)

APPLICATION, INTERVIEW, OFFER = MILESTONES
FIRST, SECOND = 'application_to_interview', 'interview_to_offer'
WINDOW_DAYS = 30
COUNT_KEYS = ('confirmed', 'open', 'missing', 'confirmed_no_event', 'conflict')
REASONS = {
    'coverage_unconfirmed': ('Application inventory not confirmed', 'Inventario de postulaciones sin confirmar'),
    'coverage_changed_since_review': ('Application inventory changed after coverage review',
                                      'El inventario de postulaciones cambió después de revisar la cobertura'),
    'ambiguous_application': ('Ambiguous reapplication', 'Repostulación ambigua'),
    'upstream_provisional': ('Interview denominator is provisional', 'Denominador de entrevistas provisional'),
    'open_windows': ('Open observation windows', 'Ventanas de observación abiertas'),
    'missing_evidence': ('Missing outcome evidence', 'Falta evidencia del resultado'),
    'chronology_conflict': ('Event order needs review', 'Orden de hitos por revisar'),
    'contradictory_review': ('An event contradicts a negative review', 'Un hito contradice una revisión negativa'),
}
LABELS = {
    'en': {FIRST: 'Application to interview', SECOND: 'Interview to offer',
           'provisional': 'observed counts, not a rate', 'not_applicable': 'not applicable: 0 eligible',
           'note': 'Only evidence confirmed by the cutoff is used. Rates describe this period and window, not future outcomes.'},
    'es': {FIRST: 'Postulación a entrevista', SECOND: 'Entrevista a oferta',
           'provisional': 'conteos observados, no es una tasa', 'not_applicable': 'no aplica: 0 casos elegibles',
           'note': 'Sólo se usa evidencia confirmada al corte. Las tasas describen este periodo y ventana, no resultados futuros.'},
}


def window_end(origin):
    try:
        return origin + timedelta(days=WINDOW_DAYS)
    except OverflowError:
        raise InvalidInput('window date') from None


def knowledge_day(record):
    key = 'corrected_on' if 'corrects' in record else 'confirmed_on'
    return calendar_date(record[key], key)


def replay_validated_ledger(ledger, cutoff):
    # The validated ledger requires a correction's target to precede it in
    # both file order and knowledge date, so the filtered history is closed.
    visible = {'schema_version': 1,
               'events': [r for r in ledger['events'] if knowledge_day(r) <= cutoff]}
    return confirmed_events_view(visible, 'en')['opportunities']


def validate_review(info, start, end, cutoff):
    require_fields(info, {'coverage', 'negatives'}, 'review fields')
    coverage = info['coverage']
    coverage_on = None
    if coverage is not None:
        require_fields(coverage, {'start', 'end', 'cutoff', 'confirmed_on', 'complete'}, 'coverage fields')
        require(coverage['complete'] is True, 'coverage confirmation')
        left, right, at, known = (calendar_date(coverage[k], 'coverage date')
                                  for k in ('start', 'end', 'cutoff', 'confirmed_on'))
        require(left <= right <= known <= at, 'coverage date order')
        if (left, right, at) == (start, end, cutoff):
            coverage_on = known
    negatives = info['negatives']
    require(isinstance(negatives, list) and len(negatives) <= MAX_RECORDS, 'negatives')
    visible = set()
    for row in negatives:
        require_fields(row, {'opportunity_id', 'transition', 'origin_on', 'window_end',
                             'confirmed_on', 'outcome'}, 'negative fields')
        job = identifier(row['opportunity_id'], 'opportunity_id')
        kind = row['transition']
        require(kind in (FIRST, SECOND), 'negative transition')
        require(row['outcome'] == 'confirmed_no_event', 'negative confirmation')
        origin, limit, known = (calendar_date(row[k], 'negative date')
                                for k in ('origin_on', 'window_end', 'confirmed_on'))
        require(limit == window_end(origin) and known >= limit, 'negative window or confirmation order')
        if known <= cutoff:
            visible.add((job, kind, origin, limit))
    return coverage_on, visible


def group_cohort(opportunities, start, end):
    cohort = []
    inventory = {}
    summary = dict(ambiguous_applications=0, without_application=0, outside_period=0,
                   offers_without_qualifying_interview=0)
    for row in opportunities:
        stages = {key: set() for key in MILESTONES}
        for event in row['observed']:
            stages[event['milestone']].add(calendar_date(event['occurred_on'], 'occurred_on'))
        applications = stages[APPLICATION]
        if not applications:
            summary['without_application'] += 1
        elif not any(start <= day <= end for day in applications):
            summary['outside_period'] += 1
        else:
            job = row['opportunity_id']
            inventory[job] = applications
            if len(applications) != 1:
                summary['ambiguous_applications'] += 1
            else:
                sent, = applications
                cohort.append((job, sent, stages[INTERVIEW], stages[OFFER]))
    return cohort, summary, inventory


def evaluate(job, kind, origin, dates, cutoff, negatives, used, counts, reasons):
    limit = window_end(origin)
    positive = min((day for day in dates if origin <= day <= limit), default=None)
    key = (job, kind, origin, limit)
    negative = key in negatives
    if negative:
        used.add(key)
    is_open = cutoff < limit
    counts['open'] += is_open
    if is_open:
        reasons.add('open_windows')
    bad_order = positive is None and any(day < origin for day in dates)
    contradictory = positive is not None and negative
    if bad_order or contradictory:
        counts['conflict'] += 1
        reasons.add('chronology_conflict' if bad_order else 'contradictory_review')
    elif positive is not None:
        counts['confirmed'] += 1
    elif negative:
        counts['confirmed_no_event'] += 1
    elif not is_open:
        counts['missing'] += 1
        reasons.add('missing_evidence')
    # A contradicted positive is still an observed event; the conflict blocks rates.
    return positive


def summarize(numerator, denominator, counts, reasons):
    rate = None
    if reasons:
        status = 'provisional'
    elif denominator == 0:
        status = 'not_applicable'
    else:
        status = 'complete'
        rate = {'numerator': numerator, 'denominator': denominator}
    return {'status': status, 'observed_numerator': numerator, 'observed_denominator': denominator,
            'counts': {key: counts[key] for key in COUNT_KEYS}, 'reasons': sorted(reasons), 'rate': rate}


def presentation(transitions, lang):
    labels = LABELS[lang]
    captions = {'note': labels['note']}
    for key, metric in transitions.items():
        n, d = metric['observed_numerator'], metric['observed_denominator']
        if metric['rate'] is not None:
            # Present one decimal, rounded half up, keeping the JSON rate exact.
            tenths = (2000 * n + d) // (2 * d)
            sep = ',' if lang == 'es' else '.'
            text = f'{tenths // 10}{sep}{tenths % 10}%'
        else:
            text = labels[metric['status']]
        reason_list = [REASONS[r][lang == 'es'] for r in metric['reasons']]
        suffix = '; ' + '; '.join(reason_list) if reason_list else ''
        captions[key] = f'{labels[key]}: {n}/{d} ({text}{suffix}).'
    return captions


def conversion_report(payload, start_value, end_value, cutoff_value, lang):
    require(isinstance(payload, dict) and set(payload) in ({'ledger'}, {'ledger', 'review'}), 'report fields')
    start, end, cutoff = (calendar_date(value, label) for value, label in
                          ((start_value, 'start'), (end_value, 'end'), (cutoff_value, 'cutoff')))
    require(start <= end <= cutoff, 'report date order')
    ledger = payload['ledger']
    # Validate the whole input, including records invisible at the report cutoff.
    confirmed_events_view(ledger, 'en')
    opportunities = replay_validated_ledger(ledger, cutoff)
    coverage_on, negatives = validate_review(payload.get('review', {'coverage': None, 'negatives': []}),
                                             start, end, cutoff)
    cohort, summary, inventory = group_cohort(opportunities, start, end)
    used = set()
    first, second = Counter(), Counter()
    first_reasons, second_reasons = set(), set()
    coverage_stale = False
    if coverage_on is None:
        first_reasons.add('coverage_unconfirmed')
    elif coverage_on < cutoff:
        _, _, reviewed_inventory = group_cohort(replay_validated_ledger(ledger, coverage_on), start, end)
        coverage_stale = reviewed_inventory != inventory
        if coverage_stale:
            first_reasons.add('coverage_changed_since_review')
    summary['coverage_confirmed'] = coverage_on is not None and not coverage_stale
    if summary['ambiguous_applications']:
        first_reasons.add('ambiguous_application')
    interviews = offers = 0
    for job, origin, interview_days, offer_days in cohort:
        interview = evaluate(job, FIRST, origin, interview_days, cutoff, negatives, used, first, first_reasons)
        if interview is None:
            summary['offers_without_qualifying_interview'] += bool(offer_days)
            continue
        interviews += 1
        if evaluate(job, SECOND, interview, offer_days, cutoff, negatives, used, second, second_reasons) is not None:
            offers += 1
    if first_reasons:
        second_reasons.add('upstream_provisional')
    transitions = {FIRST: summarize(interviews, len(cohort), first, first_reasons),
                   SECOND: summarize(offers, interviews, second, second_reasons)}
    return {'schema_version': 1, 'scope': 'confirmed_cohort_conversions',
            'parameters': {'start': start.isoformat(), 'end': end.isoformat(), 'cutoff': cutoff.isoformat(),
                           'window_days': WINDOW_DAYS}, 'cohort': summary, 'transitions': transitions,
            'unmatched_negative_reviews': len(negatives - used), 'presentation': presentation(transitions, lang)}


class ReportArguments(argparse.ArgumentParser):
    def error(self, message):
        # argparse's default error can echo accidentally pasted private values.
        self.print_usage(sys.stderr)
        self.exit(2, 'Invalid command arguments / Argumentos inválidos.\n')


def main():
    parser = ReportArguments(description=__doc__, allow_abbrev=False)
    parser.add_argument('--start', required=True, help='First application date (YYYY-MM-DD)')
    parser.add_argument('--end', required=True, help='Last application date (YYYY-MM-DD)')
    parser.add_argument('--cutoff', required=True, help='Evidence cutoff date (YYYY-MM-DD)')
    parser.add_argument('--lang', choices=('en', 'es'), default='en')
    args = parser.parse_args()
    try:
        result = conversion_report(read_input(sys.stdin.buffer), args.start, args.end, args.cutoff, args.lang)
    except InvalidInput as exc:
        prefix = 'Entrada inválida' if args.lang == 'es' else 'Invalid input'
        print(f'{prefix}: {exc}.', file=sys.stderr)
        return 2
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
