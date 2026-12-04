#!/usr/bin/env python3
"""Review a LinkedIn headline locally against candidate-approved public wording."""
from __future__ import annotations

import argparse
import json
import re
import sys
import unicodedata

MAX_INPUT = 16_384
MAX_DRAFT = 180  # Prototype limit, not a platform limit.
DELIMITER = ' | '
ID = re.compile(r'E[1-9][0-9]?')
SOURCES = {'reviewed_cv', 'approved_story', 'user_confirmed'}
EVIDENCE_STATES = {'confirmed_public': 'supported', 'private': 'not_public', 'unverified': 'unverified'}
COPY = {
    'es': {
        'draft': 'Revisa el borrador antes de copiarlo. Omite los segmentos del titular actual sin respaldo literal y público.',
        'keep_current': 'Puedes conservar el titular: coincide con las frases públicas que elegiste para el rol objetivo.',
        'needs_public_selection': 'No hay borrador. Elige únicamente frases confirmadas y aprobadas para compartir.',
        'draft_too_long': 'No hay borrador. Elige menos frases o aprueba una redacción más breve; no se recortó texto.',
        'note': 'El rol objetivo orienta tu selección, pero no acredita un cargo. La revisión no verifica hechos ni mide pertinencia. No publica ni guarda el resultado.',
        'invalid': 'Entrada inválida. Revisa el esquema, las referencias y los límites del prototipo.',
    },
    'en': {
        'draft': 'Review the draft before copying it. Omit current headline segments without verbatim public support.',
        'keep_current': 'You can keep the headline: it matches the public phrases you selected for the target role.',
        'needs_public_selection': 'No draft. Choose only confirmed phrases approved for sharing.',
        'draft_too_long': 'No draft. Choose fewer phrases or approve shorter wording; no text was truncated.',
        'note': 'The target role guides your selection but is not evidence of a job title. This review does not verify facts or measure relevance. It does not publish or save the result.',
        'invalid': 'Invalid input. Check the schema, evidence references, and prototype limits.',
    },
}


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError
        result[key] = value
    return result


def plain(value, limit, *, empty=False):
    if (not isinstance(value, str) or len(value) > limit or value != value.strip() or (not value and not empty)
            or any(unicodedata.category(c)[0] == 'C' or c in '\u2028\u2029' for c in value)):
        raise ValueError
    return value


def split_headline(current):
    segments = [part.strip() for part in current.split('|')] if current else []
    if not all(segments) or len(segments) > 12:
        raise ValueError
    return segments


def load(raw):
    if len(raw) > MAX_INPUT:
        raise ValueError
    source = json.loads(raw.decode('utf-8-sig'), object_pairs_hook=unique_object)
    if (not isinstance(source, dict) or source.keys() != {'schema_version', 'target_role', 'current_headline', 'evidence', 'selected'}
            or type(source['schema_version']) is not int or source['schema_version'] != 1):
        raise ValueError
    plain(source['target_role'], 100)
    segments = split_headline(plain(source['current_headline'], 400, empty=True))
    if not isinstance(source['evidence'], list) or len(source['evidence']) > 12:
        raise ValueError
    evidence, lookup, seen = {}, {}, set()
    for item in source['evidence']:
        if not isinstance(item, dict) or item.keys() != {'id', 'phrase', 'status', 'source'}:
            raise ValueError
        key = plain(item['id'], 3)
        phrase = plain(item['phrase'], 100)
        normalized = unicodedata.normalize('NFKC', ' '.join(phrase.split())).casefold()
        if (not ID.fullmatch(key) or key in evidence or normalized in seen or '|' in phrase
                or plain(item['status'], 20) not in EVIDENCE_STATES or plain(item['source'], 20) not in SOURCES):
            raise ValueError
        seen.add(normalized)
        evidence[key] = item
        lookup[phrase] = EVIDENCE_STATES[item['status']]
    selected = source['selected']
    if not isinstance(selected, list) or len(selected) > 3:
        raise ValueError
    keys = [plain(key, 3) for key in selected]
    if len(keys) != len(set(keys)) or any(key not in evidence for key in keys):
        raise ValueError
    return segments, lookup, [evidence[key] for key in keys]


def review(raw, lang):
    current, lookup, selected = load(raw)
    draft, support = None, []
    if not selected or any(item['status'] != 'confirmed_public' for item in selected):
        status = 'needs_public_selection'
    else:
        phrases = [item['phrase'] for item in selected]
        candidate = DELIMITER.join(phrases)
        if len(candidate) > MAX_DRAFT:
            status = 'draft_too_long'
        else:
            support = [{'phrase': item['phrase'], 'evidence_id': item['id'], 'source': item['source']} for item in selected]
            if current == phrases:
                status = 'keep_current'
            else:
                status, draft = 'draft', candidate
    copy = COPY[lang]
    return {
        'schema_version': 1, 'status': status, 'draft_headline': draft,
        'current_review': [{'position': i, 'status': lookup.get(phrase, 'no_exact_support')}
                           for i, phrase in enumerate(current, 1)],
        'support': support, 'guidance': copy[status], 'note': copy['note'],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--lang', choices=tuple(COPY), default='es')
    args = parser.parse_args()
    try:
        result = review(sys.stdin.buffer.read(MAX_INPUT + 1), args.lang)
    except (OSError, ValueError, RecursionError):
        print(COPY[args.lang]['invalid'], file=sys.stderr)
        return 2
    sys.stdout.buffer.write((json.dumps(result, ensure_ascii=False, indent=2) + '\n').encode('utf-8'))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
