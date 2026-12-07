#!/usr/bin/env python3
"""Summarize a manually reviewed requirement sample and preview one practice."""
from __future__ import annotations

import argparse
from datetime import date
import json
import re
import sys
import unicodedata

MAX_BYTES = 100_000
STATES = {'confirmed_gap', 'missing_evidence', 'evidenced', 'unassessed'}
TOKEN = re.compile(r'[A-Za-z0-9][A-Za-z0-9_-]{0,63}', re.ASCII)
NOTICE = {
    'en': 'Counts describe only the reviewed sample, not the market. A practice or course completion does not establish professional experience. Review the resulting evidence separately.',
    'es': 'Los conteos describen sólo la muestra revisada, no el mercado. Ni una práctica ni un curso terminado acreditan experiencia profesional. Revisa la evidencia resultante por separado.',
}


class InvalidInput(ValueError):
    """Carry only static field names, never user values."""


def require(condition, field):
    if not condition:
        raise InvalidInput(field)


def unique_object(pairs):
    value = dict(pairs)
    require(len(value) == len(pairs), 'duplicate JSON key')
    return value


def no_constant(_value):
    raise InvalidInput('JSON constant')


def fields(value, required, optional, field):
    require(isinstance(value, dict) and required <= value.keys() <= required | optional, field)


def identifier(value, field):
    require(isinstance(value, str) and TOKEN.fullmatch(value), field)
    return value


def text(value, limit, field):
    require(isinstance(value, str) and len(value) <= limit and value.strip(), field)
    require(not any(unicodedata.category(c).startswith('C') or c in '\u2028\u2029' for c in value), field)
    return value


def summarize(payload, lang):
    fields(payload, {'sample'}, {'assessment', 'practice'}, 'sample / assessment / practice')
    sample = payload['sample']
    require(isinstance(sample, list) and 1 <= len(sample) <= 50, 'sample')
    ids = set()
    observations = {}
    for row in sample:
        fields(row, {'id', 'source', 'requirements'}, set(), 'sample item')
        key = identifier(row['id'], 'sample.id')
        require(key.casefold() not in ids, 'sample.id (duplicate)')
        ids.add(key.casefold())
        source = text(row['source'], 500, 'sample.source')
        requirements = row['requirements']
        require(isinstance(requirements, dict) and len(requirements) <= 30, 'sample.requirements')
        for req, excerpt in requirements.items():
            identifier(req, 'sample.requirements key')
            require(req == req.lower(), 'sample.requirements key')
            observations.setdefault(req, []).append({
                'id': key, 'source': source, 'excerpt': text(excerpt, 500, 'sample.requirements excerpt'),
            })

    assessment = payload.get('assessment', {})
    require(isinstance(assessment, dict) and assessment.keys() <= observations.keys(), 'assessment')
    for state in assessment.values():
        require(isinstance(state, str) and state in STATES, 'assessment status')

    practice = None
    if 'practice' in payload:
        practice = payload['practice']
        fields(practice, {'requirement', 'exercise', 'review_on', 'expected_evidence'}, set(), 'practice')
        req = identifier(practice['requirement'], 'practice.requirement')
        require(assessment.get(req) == 'confirmed_gap', 'practice.requirement (confirmed_gap required)')
        text(practice['exercise'], 500, 'practice.exercise')
        text(practice['expected_evidence'], 500, 'practice.expected_evidence')
        review_on = practice['review_on']
        require(isinstance(review_on, str) and re.fullmatch(r'[0-9]{4}-[0-9]{2}-[0-9]{2}', review_on),
                'practice.review_on')
        try:
            date.fromisoformat(review_on)
        except ValueError:
            raise InvalidInput('practice.review_on') from None
        practice = dict(practice, status='pending_review')

    return {
        'scope': 'reviewed_sample_only',
        'sample_size': len(sample),
        'requirements': [
            {'requirement': req, 'count': len(sources), 'status': assessment.get(req, 'unassessed'),
             'sources': sources}
            for req, sources in sorted(observations.items(), key=lambda item: (-len(item[1]), item[0]))
        ],
        'practice': practice,
        'note': NOTICE[lang],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--lang', choices=('en', 'es'), default='en')
    args = parser.parse_args()
    try:
        raw = sys.stdin.buffer.read(MAX_BYTES + 1)
        require(len(raw) <= MAX_BYTES, 'input size')
        try:
            payload = json.loads(raw.decode('utf-8'), object_pairs_hook=unique_object, parse_constant=no_constant)
        except InvalidInput:
            raise
        except (ValueError, RecursionError):
            raise InvalidInput('JSON') from None
        output = summarize(payload, args.lang)
    except InvalidInput as error:
        prefix = 'Entrada inválida' if args.lang == 'es' else 'Invalid input'
        print(f'{prefix}: {error}.', file=sys.stderr)
        return 2
    # ASCII escapes preserve exact Unicode on JSON decode without requiring a UTF-8 terminal.
    print(json.dumps(output, indent=2))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
