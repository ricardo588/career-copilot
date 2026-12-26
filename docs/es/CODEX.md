# Distribución local de plugin para Codex

English version: [docs/CODEX.md](../CODEX.md).

Career Copilot puede generarse como un **marketplace local de plugin sólo-con-skills para Codex** desde el núcleo canónico. Esta ruta usa Apache-2.0, no contiene servidor MCP, hooks, apps, telemetría, credenciales ni datos de candidato, y no es una ficha de marketplace público.

## Instalar en ChatGPT Desktop en macOS

1. Descarga el ZIP `career-copilot-codex-desktop-<tag>.zip` y `SHA256SUMS` de la misma [última versión estable](https://github.com/ricardo588/career-copilot/releases/latest). Verifica con `shasum -a 256 -c SHA256SUMS` en la carpeta de descargas y descomprime en una ubicación permanente. Mantén la carpeta extraída separada del workspace privado. El Radar requiere Python 3.11+.
2. Abre **Codex** dentro de ChatGPT Desktop en macOS. Agrega la carpeta extraída `career-copilot-codex-desktop` como proyecto local. Reinicia la app si hace falta. En **Plugins** elige **Career Copilot Local** y luego **Career Copilot → Instalar**. Si no aparece la fuente, usa el comando `codex plugin marketplace add` de abajo con `OUTPUT` apuntando a la carpeta extraída y regresa a **Plugins**. No instales otro plugin ni conectes servicios para esta prueba.
3. Empieza un chat nuevo en Codex. Pídele ejecutar `scripts/radar_search.py` del skill instalado con `examples/synthetic/radar-search-config.json`, usando Python 3.11+, **sin `--fetch`**, sin conectores y sin escrituras. Revisa la salida de la herramienta: `status: planned`, dos destinos ficticios, cero intentos GET y ningún cambio al tracker. La inferencia de Codex usa el servicio del host; esta vista previa no consulta las bolsas de trabajo.
4. Para retirarlo, abre **Plugins → Instalados → Career Copilot → Desinstalar** y confirma que ya no salga en Instalados. Si registraste explícitamente el marketplace, retira esa fuente por separado como se muestra abajo. No borres tu workspace privado.

Esta ruta es para **Codex dentro de ChatGPT Desktop**, no para ChatGPT/Work, el chat web ni el directorio público de OpenAI.

Para generar los archivos de la release desde un checkout limpio: `python3 -B scripts/package_codex_desktop.py --output /ruta/a/carpeta-nueva`.

## Estado y límite

El checkout actual incluye un builder reproducible de marketplace y un lifecycle local con gates. El lifecycle requiere un **login personal de ChatGPT** para invocar Codex, por lo que el flujo es intencionalmente de dos etapas: el script prepara estado desechable restrictivo; la persona completa el login en el navegador; después el script ejecuta la operación sintética y elimina la autenticación temporal.

Esto sólo es evidencia ejecutable local. No establece submission, aprobación, visibilidad, endorsement ni instalación alojada de Career Copilot en un directorio público de plugins de OpenAI.

## Requisitos

- Un checkout revisado de Career Copilot y Python 3.11+.
- Codex CLI disponible en `PATH`.
- Login de ChatGPT completado personalmente dentro del estado desechable al ejecutar el lifecycle.
- Un workspace de candidato privado fuera del checkout, del estado/caché de Codex y de todo repositorio Git.

Nunca pegues una contraseña, código OAuth o API key en un prompt, issue o chat. El lifecycle usa sólo login de ChatGPT; no acepta ni requiere API key.

## Generar un marketplace local

```bash
cd "$HOME/src/career-copilot"
OUTPUT="$(mktemp -d)/career-copilot-codex-marketplace"
python3 scripts/build_codex_marketplace.py --output "$OUTPUT"
```

La salida contiene:

```text
career-copilot-codex-marketplace/
├── .agents/plugins/marketplace.json
├── plugins/career-copilot/
│   ├── plugin.json
│   └── skills/career-copilot/   # copia del núcleo canónico comprobada por hash
├── LICENSE                      # Apache-2.0
└── SOURCE.json                  # procedencia de versión/revisión fuente
```

Para agregar este marketplace local a tu configuración normal de Codex e instalar el plugin:

```bash
codex plugin marketplace add "$OUTPUT"
codex plugin add career-copilot@career-copilot-local
codex plugin list --json
```

Para retirarlo, elimina sólo el plugin y marketplace gestionados por el host. **No** elimines un workspace de candidato separado:

```bash
codex plugin remove career-copilot@career-copilot-local
codex plugin marketplace remove career-copilot-local
```

## Lifecycle reproducible con gates

El lifecycle deshabilita deliberadamente superficies externas opcionales *antes* del login:

- apps y conectores de cuenta;
- catálogo remoto de plugins;
- hooks;
- subagentes;
- búsqueda web.

Crea sólo un workspace sintético, invoca el skill instalado mediante `codex exec` con sandbox de sólo lectura, valida salida estructurada y trace de comandos, retira plugin/marketplace, comprueba hashes del workspace y luego borra toda su raíz temporal incluida la autenticación temporal.

```bash
cd "$HOME/src/career-copilot"
ROOT="$(mktemp -d)/career-copilot-codex-lifecycle"
python3 scripts/codex_lifecycle.py --prepare --root "$ROOT"

# Ejecuta el comando exacto impreso por --prepare y completa personalmente el login en navegador.
# Será equivalente a:
CODEX_HOME="$ROOT/codex-home" codex login

# Sólo después de que `codex login status` muestre Logged in:
python3 scripts/codex_lifecycle.py --run --root "$ROOT"
```

Si el login falla o decides no continuar, elimina el estado desechable sin ejecutar el modelo:

```bash
python3 scripts/codex_lifecycle.py --cleanup --root "$ROOT"
```

La conexión de inferencia hacia Codex/ChatGPT es necesaria para la operación sintética de Codex. El lifecycle prohíbe y verifica que no se use web search, apps/conectores, MCP, otro plugin, Git, acción externa de Career Copilot ni escritura en el workspace.

## Límites de seguridad

- No debilites los controles de `config.toml` generados antes de ejecutar el lifecycle.
- El lifecycle rechaza una sesión con plugins ya instalados porque no podría demostrar que un conector de cuenta no participará.
- El lifecycle usa sólo un workspace sintético; no es una forma segura de probar un workspace real de candidato.
- El artifacto generado es local. Publicar, enviar al directorio, aceptar términos o realizar una acción de registro público requiere autorización separada.

## Verificación

```bash
python3 scripts/validate_bundle.py
python3 -m unittest tests/test_codex_marketplace.py tests/test_codex_lifecycle.py -v
```

Referencias oficiales:

- [OpenAI: Build skills](https://developers.openai.com/codex/build-skills)
- [OpenAI: Package your plugin](https://developers.openai.com/plugins/build/plugins)
- [OpenAI: Codex CLI](https://developers.openai.com/codex/cli)
- [OpenAI: Managed configuration](https://developers.openai.com/codex/enterprise/managed-configuration)