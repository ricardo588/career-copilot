#!/usr/bin/env python3
"""Review one LinkedIn profile section using exact wording you approve for sharing."""
from __future__ import annotations

import argparse
from dataclasses import dataclass
import re
import sys

if __name__ == '__main__':
    sys.dont_write_bytecode = True

from linkedin_headline_review import DELIMITER, MAX_DRAFT, plain, split_headline

MAX_EVIDENCE = 6
MAX_CURRENT = 12
SECTION_RULES = {
    'headline': (100, 3),
    'about': (400, 4),
    'experience': (300, 5),
}
COPY = {
    'es': {
        'labels': ('Titular', 'Acerca de', 'Experiencia'),
        'intro': 'Revisión local: {section}. No compartas datos confidenciales. La terminal puede conservar lo que escribas. No se guardará ni publicará nada. /salir cancela.',
        'target': 'Rol objetivo (orienta tu selección; no acredita un cargo): ',
        'historical': 'Identifica un solo puesto histórico y su organización para esta revisión (no aparecerán en el borrador): ',
        'headline': 'Titular actual (separa fragmentos con | o deja vacío): ',
        'about': 'Párrafo actual en una línea (Enter al terminar): ',
        'experience': 'Viñeta actual en una línea (Enter al terminar): ',
        'source': 'Fuente de la próxima frase: 1 CV revisado, 2 historia aprobada, 3 confirmación tuya; Enter para terminar: ',
        'sources': ('CV revisado', 'Historia aprobada', 'Confirmación tuya'),
        'public': '¿El hecho está confirmado y puedes compartir su redacción? 1 sí, Enter para omitir: ',
        'same_entry': '¿La frase pertenece a este mismo puesto histórico, no al rol objetivo ni a otro puesto? 1 sí, Enter para omitir: ',
        'skip': 'No se pidió ni incorporó el texto.',
        'evidence_limit': 'Terminó la captura de frases. Ahora puedes elegir entre las que aprobaste.',
        'phrase': {'headline': 'Frase pública exacta: ', 'about': 'Párrafo público exacto en una línea: ', 'experience': 'Viñeta pública exacta en una línea, sin el marcador: '},
        'selection': 'Elige números separados por coma, en el orden deseado (hasta {limit}); Enter para no proponer: ',
        'bad_selection': 'Selección no válida; usa números distintos de la lista.',
        'current': 'Revisión del texto actual por posición (sin repetirlo):',
        'supported': 'Coincidencia literal con una frase pública ingresada',
        'unsupported': 'Sin respaldo literal en las frases públicas ingresadas',
        'none_current': 'No ingresaste texto actual.',
        'no_draft': 'Sin borrador para esta sección. Comparte sólo redacción confirmada que quieras usar.',
        'too_long': 'Sin borrador. El titular propuesto supera el límite interno; elige frases más cortas.',
        'keep': 'Puedes conservar la sección actual: las frases y el orden coinciden.',
        'support': 'Respaldo declarado para la redacción elegida:',
        'preview': 'Vista previa:',
        'disclaimer': 'Revisa el sentido del texto completo. La herramienta no verifica hechos ni pertinencia.',
        'accept_token': 'ACEPTO',
        'accept': 'Escribe [ACEPTO] para aceptar sólo este texto; Enter lo descarta: ',
        'accepted': 'Texto aceptado para copiar (no publicado):',
        'declined': 'Borrador descartado para esta sección.',
        'cancel': 'Revisión interrumpida. No se guardó ni publicó nada.',
        'invalid': 'Entrada no válida. No se generó texto para copiar.',
    },
    'en': {
        'labels': ('Headline', 'About', 'Experience'),
        'intro': 'Local review: {section}. Omit confidential material. Your terminal may retain typed text. Nothing will be saved or published. /quit cancels.',
        'target': 'Target role (guides your selection; not evidence of a title): ',
        'historical': 'Identify one historical role and organization for this review (they will not appear in the draft): ',
        'headline': 'Current headline (separate segments with |, or leave blank): ',
        'about': 'Current paragraph on one line (Enter when done): ',
        'experience': 'Current bullet on one line (Enter when done): ',
        'source': 'Source of the next phrase: 1 reviewed CV, 2 approved story, 3 your confirmation; Enter to finish: ',
        'sources': ('Reviewed CV', 'Approved story', 'Your confirmation'),
        'public': 'Is the statement confirmed and can you share its wording? 1 yes, Enter to skip: ',
        'same_entry': 'Does this wording belong to this exact historical role, not your target or another role? 1 yes, Enter to skip: ',
        'skip': 'The wording was not requested or used.',
        'evidence_limit': 'Evidence entry is complete. You can now select from the approved phrases.',
        'phrase': {'headline': 'Exact public wording: ', 'about': 'Exact public paragraph on one line: ', 'experience': 'Exact public bullet on one line, without a marker: '},
        'selection': 'Choose comma-separated numbers in your preferred order (up to {limit}); Enter for no draft: ',
        'bad_selection': 'Invalid selection; use distinct numbers from the list.',
        'current': 'Review of current text by position (without quoting it):',
        'supported': 'Verbatim match to a public phrase you entered',
        'unsupported': 'No verbatim support in the public phrases you entered',
        'none_current': 'No current text entered.',
        'no_draft': 'No draft for this section. Supply only confirmed wording you want to use.',
        'too_long': 'No draft. The proposed headline exceeds the internal limit; choose shorter phrases.',
        'keep': 'You can keep the current section: wording and order match.',
        'support': 'Declared support for your selected wording:',
        'preview': 'Preview:',
        'disclaimer': 'Review what the combined text means. The tool does not verify facts or relevance.',
        'accept_token': 'ACCEPT',
        'accept': 'Type [ACCEPT] to accept only this text; Enter discards it: ',
        'accepted': 'Accepted text to copy (not published):',
        'declined': 'Draft discarded for this section.',
        'cancel': 'Review interrupted. Nothing was saved or published.',
        'invalid': 'Invalid input. No text to copy was produced.',
    },
}


class Cancelled(Exception):
    pass


@dataclass(frozen=True)
class Wording:
    phrase: str
    source: int


def ask(prompt, limit, *, empty=True):
    print(prompt, end='', flush=True)
    line = sys.stdin.readline(limit + 2)
    if not line:
        raise Cancelled
    line = line.removesuffix('\n')
    if len(line) > limit:
        raise ValueError
    # Only ordinary surrounding spaces are ignored; do not strip unsafe controls.
    line = plain(line.strip(' '), limit, empty=True)
    if line in ('/salir', '/quit'):
        raise Cancelled
    if not empty and not line:
        raise ValueError
    return line


def current_text(section, copy, paragraph_limit):
    if section == 'headline':
        return split_headline(ask(copy[section], 400))
    current = []
    for _ in range(MAX_CURRENT + 1):
        item = ask(copy[section], paragraph_limit + (2 if section == 'experience' else 0))
        if not item:
            return current
        if section == 'experience':
            item = item.removeprefix('- ')
        current.append(plain(item, paragraph_limit))
    raise ValueError


def approved_wording(section, copy, limit):
    evidence = []
    seen = set()
    # Bound the number of prompts even when sources are withheld.
    for _ in range(MAX_EVIDENCE):
        source = ask(copy['source'], 1)
        if not source:
            break
        if source not in ('1', '2', '3'):
            raise ValueError
        if ask(copy['public'], 1) != '1' or (section == 'experience' and ask(copy['same_entry'], 1) != '1'):
            print(copy['skip'])
            continue
        phrase = ask(copy['phrase'][section], limit, empty=False)
        key = phrase.casefold()
        if key in seen or (section == 'headline' and '|' in phrase) or (section == 'experience' and phrase.startswith(('- ', '• '))):
            raise ValueError
        seen.add(key)
        evidence.append(Wording(phrase, int(source)-1))
    else:
        print(copy['evidence_limit'])
    return evidence


def choose(copy, evidence, limit):
    if not evidence:
        return []
    for i, item in enumerate(evidence, 1):
        print(f'{i}. {item.phrase}')
    while True:
        raw = ask(copy['selection'].format(limit=limit), 24)
        if not raw:
            return []
        if re.fullmatch(r'[1-6](?: *, *[1-6])*', raw):
            keys = [int(key.strip()) for key in raw.split(',')]
            if len(keys) <= limit and len(set(keys)) == len(keys) and max(keys) <= len(evidence):
                return keys
        print(copy['bad_selection'])


def review_section(section, copy):
    item_limit, selection_limit = SECTION_RULES[section]
    print(copy['intro'].format(section=copy['labels'][tuple(SECTION_RULES).index(section)]))
    ask(copy['target'], 100, empty=False)
    if section == 'experience':
        ask(copy['historical'], 160, empty=False)
    current = current_text(section, copy, item_limit)
    evidence = approved_wording(section, copy, item_limit)
    supported = {item.phrase for item in evidence}
    if current:
        print(copy['current'])
        for i, line in enumerate(current, 1):
            print(f"{i}. {copy['supported' if line in supported else 'unsupported']}")
    else:
        print(copy['none_current'])
    selected = choose(copy, evidence, selection_limit)
    if not selected:
        print(copy['no_draft'])
        return
    items = [(i, evidence[i-1]) for i in selected]
    phrases = [item.phrase for _, item in items]
    if section == 'headline':
        draft = DELIMITER.join(phrases)
        if len(draft) > MAX_DRAFT:
            print(copy['too_long'])
            return
    elif section == 'about':
        draft = '\n\n'.join(phrases)
    else:
        draft = '\n'.join('- ' + phrase for phrase in phrases)
    print(copy['support'])
    for i, item in items:
        print(f"- E{i} · {copy['sources'][item.source]}: {item.phrase}")
    print(copy['disclaimer'])
    if current == phrases:
        print(copy['keep'])
        return
    print(f"{copy['preview']}\n{draft}")
    if ask(copy['accept'], 24) == copy['accept_token']:
        print(f"{copy['accepted']}\n{draft}")
    else:
        print(copy['declined'])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--section', choices=tuple(SECTION_RULES), required=True)
    parser.add_argument('--lang', choices=tuple(COPY), default='es')
    args = parser.parse_args()
    copy = COPY[args.lang]
    try:
        review_section(args.section, copy)
    except (Cancelled, KeyboardInterrupt):
        print(copy['cancel'])
    except (ValueError, OSError):
        print(copy['invalid'], file=sys.stderr)
        return 2
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
