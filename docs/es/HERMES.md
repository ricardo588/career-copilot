# Instalar con Hermes Agent

Original English version: [docs/HERMES.md](../HERMES.md).

Este es el adaptador específico de Hermes. Para Claude Code u OpenClaw, usa el [resumen de instalación](INSTALL.md) y la guía de su host; los comandos de host no son intercambiables.

## Qué instala esta ruta

Esta ruta instala el perfil completo y aislado de Career Copilot: configuración de perfil, documentación y el skill canónico `career-copilot`. No es una instalación desde Marketplace/catálogo Hermes. El lifecycle de instalación de perfil se verificó localmente con Hermes Agent 0.20.0+; la admisión al catálogo es un proceso aparte de revisión humana.

Instalar no crea un workspace de candidato, no configura un proveedor ni ejecuta una acción externa.

## Requisitos

- Hermes Agent 0.20.0 o más reciente
- Python 3.11 o más reciente
- Git
- Un proveedor de modelos Hermes configurado por la persona antes de chatear
- Una ubicación de workspace privado del candidato fuera del checkout y del directorio de perfil Hermes

Verifica las herramientas locales:

```bash
hermes --version
python3 --version
git --version
```

## Instala una release fijada

Clona el release inmutable deseado. El ejemplo usa el core liberado vigente, `v0.19.0`.

```bash
git clone --depth 1 --branch v0.19.0 \
  https://github.com/ricardo588/career-copilot.git "$HOME/src/career-copilot"

hermes profile install "$HOME/src/career-copilot" \
  --name my-career-copilot --alias

hermes -p my-career-copilot setup
hermes -p my-career-copilot config migrate
hermes -p my-career-copilot skills list
```

Confirma que `career-copilot` esté disponible antes de iniciar un chat. No presentes `hermes plugins install career-copilot` como comando vigente de catálogo: sólo será válido después de una admisión de catálogo revisada por separado.

## Crea un workspace privado e inicia onboarding

Elige una ubicación que no sea el clon, ni el perfil instalado, ni un repositorio Git:

```bash
SKILL_DIR="$HOME/.hermes/profiles/my-career-copilot/skills/career-copilot"
WORKSPACE="$HOME/Documents/CareerCopilot"
python3 "$SKILL_DIR/scripts/bootstrap_workspace.py" --workspace "$WORKSPACE"
python3 "$SKILL_DIR/scripts/onboarding.py" --workspace "$WORKSPACE" start
hermes -p my-career-copilot chat -s career-copilot
```

Mensaje inicial sugerido:

> Continúa mi onboarding de Career Copilot. Primero pregúntame si ya tengo un CV; si lo tengo, extrae localmente la información admitida y pídeme confirmar o corregirla. Después haz una sola pregunta corta por sección para todo lo que falte, guarda cada respuesta confirmada en puntos de control y mantén el modo draft-only por defecto.

`draft_only` bloquea las acciones externas. Una persona puede elegir explícitamente `confirm_each_external`, pero cada acción exacta y su destino todavía requieren confirmación fresca. Para un perfil que nunca deba cambiar de modo, inicia con `start --lock-draft-only`.

## Actualiza y retira de forma segura

Para actualizar, clona el tag nuevo revisado en un directorio fuente separado, instálalo en un perfil de prueba desechable y verifícalo antes de reemplazar un perfil en uso:

```bash
git clone --depth 1 --branch <tag-revisado> \
  https://github.com/ricardo588/career-copilot.git "$HOME/src/career-copilot-test"
hermes profile install "$HOME/src/career-copilot-test" \
  --name career-copilot-upgrade-test
hermes -p career-copilot-upgrade-test skills list
```

Retirar el perfil/paquete debe eliminar sólo archivos de instalación gestionados por el host. El workspace de candidato es deliberadamente externo y los comandos de lifecycle no deben eliminarlo, migrarlo ni inspeccionarlo.

## Verifica el aislamiento

- El estado de candidato existe sólo en el workspace privado elegido.
- Un CV fuente se queda en su ruta local elegida y nunca se copia al checkout ni al perfil.
- El checkout no contiene CV, contactos, datos de compensación ni credenciales.
- Las integraciones externas siguen deshabilitadas hasta que la persona las configure y autorice.

Consulta [evidencia por host](AGENT-HOSTS.md), [privacidad](PRIVACY.md) y [solución de problemas](TROUBLESHOOTING.md).
