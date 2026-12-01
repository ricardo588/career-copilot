# Resumen de instalación

Original English version: [docs/INSTALL.md](../INSTALL.md).

Career Copilot tiene un único núcleo portable canónico, [`skills/career-copilot/`](../../skills/career-copilot/), y layouts de distribución delgados por host. Elige **una** ruta de host; los comandos no son intercambiables.

El core liberado vigente es [`v0.19.1`](https://github.com/ricardo588/career-copilot/releases/tag/v0.19.1). Todos los artifactos oficiales de Career Copilot usan Apache-2.0. Un registro que aplique otra licencia no es una ruta de instalación para este proyecto.

## Antes de instalar

- Usa una release vigente del host elegido y Python 3.11+ para los scripts deterministas de Career Copilot.
- Mantén el workspace de candidato fuera de este checkout, del paquete/caché del host y de todos los repositorios Git.
- Instalar nunca crea un workspace de candidato ni habilita acciones externas. Bootstrap/onboarding requieren una ruta privada explícita.
- El modo externo predeterminado es `draft_only`; `confirm_each_external` requiere confirmación fresca para cada acción externa exacta.

## Claude Code — marketplace público en Git

**Estado:** lifecycle ejecutable verificado con Claude Code `2.1.326`. Es un marketplace público hospedado en Git, no una ficha del Directorio de Anthropic.

```bash
claude plugin marketplace add ricardo588/career-copilot-claude-marketplace
claude plugin install career-copilot@ricardo-career-copilot --scope user
claude plugin list
```

Inicia una sesión nueva de Claude Code tras instalar. Para inspeccionar o retirarlo:

```bash
claude plugin details career-copilot@ricardo-career-copilot
claude plugin disable career-copilot@ricardo-career-copilot --scope user
claude plugin uninstall career-copilot@ricardo-career-copilot --scope user
claude plugin marketplace remove ricardo-career-copilot --scope user
```

Lee [distribución para Claude Code](CLAUDE_CODE.md) para procedencia del artifacto, límite de actualización y ruta de builder local.

## OpenClaw — skill de workspace

**Estado:** lifecycle ejecutable verificado con OpenClaw `2026.5.18` mediante el descubrimiento documentado de skills de workspace/state. Instala el skill canónico en el **workspace existente del agente que lo usará**, no en un workspace de candidato.

```bash
# Fija el source al release actual; elige cualquier directorio fuente no privado.
git clone --depth 1 --branch v0.19.1 \
  https://github.com/ricardo588/career-copilot.git "$HOME/src/career-copilot"

# Apunta al agente OpenClaw existente y a su workspace configurado; nunca a datos de candidato.
OPENCLAW_AGENT="id-de-tu-agente-openclaw"
OPENCLAW_WORKSPACE="/ruta/absoluta/al-workspace-del-agente-openclaw"
mkdir -p "$OPENCLAW_WORKSPACE/skills"
cp -R "$HOME/src/career-copilot/skills/career-copilot" \
  "$OPENCLAW_WORKSPACE/skills/career-copilot"

openclaw skills --agent "$OPENCLAW_AGENT" check
openclaw skills --agent "$OPENCLAW_AGENT" info career-copilot
```

Para actualizar, reemplaza sólo `$OPENCLAW_WORKSPACE/skills/career-copilot` por una copia de un tag nuevo revisado. Para retirar, elimina exactamente ese directorio de skill instalado; no borres el checkout fuente ni el workspace de candidato. Inicia una sesión nueva (o reinicia el Gateway si su snapshot de skills no se ha actualizado). Lee [distribución para OpenClaw](OPENCLAW.md) para alcance, verificación y límites de versión del CLI.

## Hermes Agent — perfil aislado

**Estado:** lifecycle ejecutable verificado con Hermes Agent 0.20.0+. Clona el release deseado e instala el perfil aislado completo desde ese checkout local:

```bash
git clone --depth 1 --branch v0.19.1 \
  https://github.com/ricardo588/career-copilot.git "$HOME/src/career-copilot"
hermes profile install "$HOME/src/career-copilot" \
  --name my-career-copilot --alias
hermes -p my-career-copilot setup
hermes -p my-career-copilot skills list
```

Después elige un workspace privado e inicia onboarding. La configuración completa y el límite de actualización/retiro están en [distribución para Hermes Agent](HERMES.md). La instalación directa de perfil es independiente de la admisión al catálogo Hermes.

## Codex — marketplace local sólo-con-skills

**Estado:** lifecycle ejecutable verificado desde este checkout canónico con builder Apache-2.0 local y estado desechable con gates. No es una ficha pública de directorio de OpenAI.

```bash
cd "$HOME/src/career-copilot"
OUTPUT="$(mktemp -d)/career-copilot-codex-marketplace"
python3 scripts/build_codex_marketplace.py --output "$OUTPUT"
codex plugin marketplace add "$OUTPUT"
codex plugin add career-copilot@career-copilot-local
```

Lee [distribución para Codex](CODEX.md) para controles obligatorios de estado desechable, límite de login personal, lifecycle seguro, actualización y retiro.

## ChatGPT — sólo guía

ChatGPT puede usar la guía de flujo, pero este repositorio no afirma que ChatGPT instale un skill local, ejecute scripts ni acceda a un workspace privado. Lee [soporte y portabilidad de hosts](AGENT-HOSTS.md#límite-de-hosts-locales).

## Ruta de registry no soportada: ClawHub

No instales Career Copilot desde ClawHub. Su documentación actual de formato de skills declara `MIT-0`; esto entra en conflicto con el requisito Apache-2.0 de Career Copilot. La ruta OpenClaw soportada es la instalación de skill de workspace anterior.

## Verifica el source antes de usarlo

```bash
cd "$HOME/src/career-copilot"
python3 scripts/validate_bundle.py
python3 -m unittest discover -s tests -v
python3 skills/career-copilot/scripts/privacy_scan.py .
```

La demo sintética es segura sólo en un directorio de salida temporal y debe reportar cero acciones externas:

```bash
OUTPUT_DIR="$(mktemp -d)/career-copilot-demo"
python3 skills/career-copilot/scripts/run_synthetic_demo.py --output-dir "$OUTPUT_DIR"
```
