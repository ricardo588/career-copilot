"""Local prototype: rehearse one behavioral interview question, without storing answers."""
from __future__ import annotations

import argparse
import re
import sys
import unicodedata

MAX_ANSWER = 1500
MAX_QUOTE = 240
COPY = {
    'es': {
        'question': 'Cuéntame de un bloqueo en un proyecto, qué hiciste tú y cómo supiste qué resultado tuvo.',
        'criteria': ('Pertinencia', 'Acción propia', 'Evidencia del resultado'),
        'hints': ('un fragmento que responda a la pregunta', 'un fragmento con algo que hiciste tú',
                  'un fragmento que diga cómo observaste o comprobaste el resultado'),
        'probe': ('¿Qué parte de tu ejemplo responde directamente a la pregunta?',
                  '¿Qué hiciste tú, en lugar de lo que hizo el equipo?',
                  '¿Qué resultado puedes respaldar y cómo lo comprobaste?',
                  '¿Qué registro u observación respalda ese resultado y qué no demuestra?'),
        'states': ('sin fragmento en ambos', 'fragmento añadido', 'fragmento retirado', 'fragmento igual', 'fragmento distinto'),
        'follow': 'Repregunta (segundo intento)', 'report': 'Comparación de los dos intentos',
        'answer': 'Responde en una línea (o /salir): ', 'excerpt': 'Elige #n o copia {hint}; Enter para omitir: ',
        'ground': 'Fragmento señalado en el primer intento', 'none': 'sin fragmento',
        'segments': 'Fragmentos disponibles (ninguno está evaluado):',
        'invalid': 'Entrada no válida; no se generó una comparación.',
        'not_literal': 'El fragmento no aparece literalmente en este intento. Corrígelo o presiona Enter para omitir.',
        'bad_number': 'El número no está en este intento. Corrígelo o presiona Enter para omitir.',
        'long_mark': 'Selecciona hasta 240 caracteres o presiona Enter para omitir.',
        'scope': 'Esto compara fragmentos que tú señalaste; no verifica hechos, no califica la respuesta ni mide empleabilidad.',
        'notice': 'Práctica local: evita datos confidenciales. La herramienta no guarda respuestas. Puedes salir con /salir.',
        'cancel': 'Práctica interrumpida; no se generó una comparación.',
    },
    'en': {
        'question': 'Tell me about a project blocker, what you personally did, and how you knew the outcome.',
        'criteria': ('Relevance', 'Your own action', 'Evidence of the result'),
        'hints': ('an excerpt that answers the question', 'an excerpt showing something you personally did',
                  'an excerpt showing how you observed or checked the outcome'),
        'probe': ('Which part of your example directly answers the question?',
                  'What did you personally do, as distinct from the team?',
                  'What outcome can you support, and how did you verify it?',
                  'What record or observation supports that result, and what does it not establish?'),
        'states': ('no excerpt in either', 'added excerpt', 'removed excerpt', 'unchanged excerpt', 'different excerpt'),
        'follow': 'Follow-up (second attempt)', 'report': 'Comparison of the two attempts',
        'answer': 'Answer on one line (or /quit): ', 'excerpt': 'Choose #n or copy {hint}; Enter to skip: ',
        'ground': 'Excerpt marked in the first attempt', 'none': 'no excerpt',
        'segments': 'Available excerpts (none is evaluated):',
        'invalid': 'Invalid input; no comparison was generated.',
        'not_literal': 'The excerpt is not verbatim from this attempt. Correct it or press Enter to skip.',
        'bad_number': 'That number is not in this attempt. Correct it or press Enter to skip.',
        'long_mark': 'Select up to 240 characters or press Enter to skip.',
        'scope': 'This compares excerpts you marked; it does not verify facts, grade the answer, or measure employability.',
        'notice': 'Local practice: leave out confidential details. The tool does not store answers. Exit with /quit.',
        'cancel': 'Practice stopped; no comparison was generated.',
    },
}


class InvalidInput(ValueError):
    pass


class Quit(Exception):
    pass


def read(prompt: str, limit: int) -> str:
    print(prompt, end='', flush=True)
    line = sys.stdin.readline(limit + 2)
    if not line:
        raise Quit
    line = line.removesuffix('\n')
    if len(line) > limit or any(unicodedata.category(c)[0] == 'C' or c in '\u2028\u2029' for c in line):
        raise InvalidInput('invalid')
    if line.strip().casefold() in ('/salir', '/quit'):
        raise Quit
    return line.strip()


def mark(copy, answer, numbered, hint) -> str:
    while True:
        choice = read(copy['excerpt'].format(hint=hint), MAX_ANSWER)
        if not choice:
            return ''
        if len(choice) > MAX_QUOTE:
            print(copy['long_mark'])
        elif re.fullmatch(r'#[0-9]+', choice):
            if choice in numbered:
                return numbered[choice]
            print(copy['bad_number'])
        elif choice in answer:
            return choice
        else:
            print(copy['not_literal'])


def attempt(copy) -> list[str]:
    answer = read(copy['answer'], MAX_ANSWER)
    if not answer:
        raise InvalidInput('invalid')
    fragments = (part.strip() for part in re.split(r'(?<=[.!?;。！？])\s+', answer))
    numbered = {f'#{i}': piece for i, piece in enumerate((p for p in fragments if 0 < len(p) <= MAX_QUOTE), 1)}
    # Offer exact spans, not semantic recommendations or normalized quotes.
    if numbered:
        print(copy['segments'])
        for key, piece in numbered.items():
            print(f'{key} «{piece}»')
    return [mark(copy, answer, numbered, hint) for hint in copy['hints']]


def change(before: str, after: str) -> int:
    if not before:
        return 1 if after else 0
    if not after:
        return 2
    return 3 if before == after else 4


def run(lang: str) -> int:
    copy = COPY[lang]
    print(copy['notice'])
    print(f"{'Pregunta' if lang == 'es' else 'Question'}: {copy['question']}")
    try:
        first = attempt(copy)
        for criterion, quote in zip(copy['criteria'], first):
            print(f"{copy['ground']} — {criterion}: «{quote}»" if quote else f"{criterion}: {copy['none']}")
        focus = next((i for i, quote in enumerate(first) if not quote), 3)
        print(f"{copy['follow']}: {copy['probe'][focus]}")
        second = attempt(copy)
    except (Quit, KeyboardInterrupt):
        print(copy['cancel'])
        return 0
    except InvalidInput as exc:
        print(copy[str(exc)])
        return 2
    print(copy['report'])
    for criterion, before, after in zip(copy['criteria'], first, second):
        left = f'«{before}»' if before else copy['none']
        right = f'«{after}»' if after else copy['none']
        print(f"- {criterion}: 1) {left} → 2) {right} ({copy['states'][change(before, after)]}).")
    print(copy['scope'])
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--lang', choices=tuple(COPY), default='es')
    return run(parser.parse_args().lang)


if __name__ == '__main__':
    raise SystemExit(main())
