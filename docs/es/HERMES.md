# Instalar con Hermes Agent

Original English version: [docs/HERMES.md](../HERMES.md).

Este es el adaptador específico de Hermes. Para Claude Code u OpenClaw, usa el [resumen de instalación](INSTALL.md) y la guía de su host; los comandos de host no son intercambiables.

## Qué instala esta ruta

Esta ruta instala el perfil completo y aislado de Career Copilot: configuración de perfil, documentación y el skill canónico `career-copilot`. No es una instalación desde Marketplace/catálogo Hermes. El lifecycle de instalación de perfil se verificó localmente con Hermes Agent 0.20.0+; la admisión al catálogo es un proceso aparte de revisión humana.

Instalar no crea un workspace de candidato, no configura un proveedor ni ejecuta una acción externa.

## Requisitos

- [Hermes Agent](https://hermes-agent.nousresearch.com/docs/installation) 0.20.0 o más reciente
- Python 3.11 o más reciente
- Git
- Un proveedor de modelos Hermes configurado por la persona antes de chatear
- Una ubicación de workspace privado del candidato fuera del checkout y del directorio de perfil Hermes

Verifica las herramientas locales:

```bash
hermes --version
git --version

if python3 -c 'import sys; raise SystemExit(sys.version_info < (3, 11))' 2>/dev/null; then
  CC_PYTHON=python3
elif python3.11 -c 'import sys; raise SystemExit(sys.version_info < (3, 11))' 2>/dev/null; then
  CC_PYTHON=python3.11
else
  unset CC_PYTHON
fi

if [ -n "${CC_PYTHON:-}" ]; then
  "$CC_PYTHON" --version
fi
```

Continúa sólo si el último comando muestra Python 3.11 o superior. Si no lo muestra, instala una versión compatible, o asigna a `CC_PYTHON` el comando de un intérprete compatible que ya tengas y verifica su versión. `python3` puede seguir apuntando al Python anterior del sistema. Para los comandos de Career Copilot de esta guía y las demás, usa el intérprete que verificaste; no necesitas cambiar tu `PATH`.

## Instala una release fijada

Abre la [última versión estable](https://github.com/ricardo588/career-copilot/releases/latest) y copia el nombre exacto del tag a `CC_TAG` en tu terminal. Usa esta ruta para un perfil nuevo, no para reemplazar uno existente.

```bash
: "${CC_TAG:?Asigna a CC_TAG el tag revisado}"
git clone --depth 1 --branch "$CC_TAG" \
  https://github.com/ricardo588/career-copilot.git "$HOME/src/career-copilot"

hermes profile install "$HOME/src/career-copilot" \
  --name my-career-copilot --alias

hermes -p my-career-copilot config migrate
hermes -p my-career-copilot skills list
```

Confirma que `career-copilot` esté disponible antes de iniciar un chat. Si buscas la ruta del catálogo oficial en lugar del perfil aislado, consulta [su versión y requisitos](PLUGIN_MARKETPLACE.md).

Para el paso del chat, ejecuta `hermes -p my-career-copilot setup` y configura el proveedor de modelos que quieras usar en este perfil. La carpeta privada y su checklist funcionan sin proveedor de modelos. Un modelo remoto puede procesar lo que compartas en el chat; esto es independiente del acceso opcional a Gmail, Obsidian o Sheets.

## Crea un workspace privado e inicia onboarding

Elige una ubicación que no sea el clon, ni el perfil instalado, ni un repositorio Git:

```bash
SKILL_DIR="$HOME/.hermes/profiles/my-career-copilot/skills/career-copilot"
WORKSPACE="$HOME/Documents/CareerCopilot"
"$CC_PYTHON" "$SKILL_DIR/scripts/bootstrap_workspace.py" --workspace "$WORKSPACE"
```

Para un CV nuevo en Markdown o texto, sigue la [ruta corta del primer CV](FIRST-CV.md) antes de `start`: revisa la vista previa, guarda un hecho pendiente y confírmalo por separado. Para el onboarding manual o la ruta completa de PDF/DOCX, ejecuta en cambio `"$CC_PYTHON" "$SKILL_DIR/scripts/onboarding.py" --workspace "$WORKSPACE" start`.

Una vez que hayas configurado el proveedor de modelos en este perfil, abre el chat:

```bash
hermes -p my-career-copilot chat -s career-copilot
```

Para empezar la conversación, usa el [mensaje de onboarding de la guía de usuario](USER-GUIDE.md#5-revisa-o-crea-tu-cv-base) y añade la ruta exacta que elegiste para `WORKSPACE`. El chat no recibe automáticamente la variable de la terminal.

`draft_only` bloquea las acciones externas. Una persona puede elegir explícitamente `confirm_each_external`, pero cada acción exacta y su destino todavía requieren confirmación fresca. Para un perfil que nunca deba cambiar de modo, inicia con `start --lock-draft-only`.

### Retoma y comprueba qué sigue

En una terminal nueva, repite la comprobación del intérprete y vuelve a asignar a `SKILL_DIR` y `WORKSPACE` las mismas rutas. Ejecuta `"$CC_PYTHON" "$SKILL_DIR/scripts/onboarding.py" --workspace "$WORKSPACE" status` para consultar el punto de control y la propuesta de CV pendiente, si existe; no uses `--reset` para retomar. Después vuelve a abrir el chat e indica la misma carpeta.

Para comprobar el avance sin escribir nada, ejecuta:

```bash
"$CC_PYTHON" -B "$SKILL_DIR/scripts/onboarding.py" --workspace "$WORKSPACE" readiness --lang es
```

Para que el informe muestre el CV base como revisado, añade `--confirm-reviewed-cv` sólo después de revisar el archivo registrado actual. La confirmación aplica únicamente a esa consulta. Después de [revisar y guardar tu primera historia STAR](USER-GUIDE.md#73-preparar-las-historias-star-antes-de-buscar-vacantes-activamente), comprueba que haya una historia reutilizable y lee `next_step` para saber qué sigue. Redactar o confirmar una historia en el chat no la guarda en el banco.

## Actualiza y retira de forma segura

Si instalaste desde un clon local como arriba, `hermes profile update` lee **esa misma carpeta**; no descarga la siguiente versión. Antes de actualizar, [crea y verifica un respaldo de tu carpeta privada](../../skills/career-copilot/references/encrypted-backups.md) y guarda la clave de recuperación por separado. Respalda aparte cualquier CV que esté fuera de la carpeta privada: una referencia no es una copia.

**1. Prueba la versión revisada por separado.** Verifica que `CC_TAG` sea el tag nuevo que revisaste en GitHub.

```bash
: "${CC_TAG:?Asigna a CC_TAG el tag revisado}"
git clone --depth 1 --branch "$CC_TAG" \
  https://github.com/ricardo588/career-copilot.git "$HOME/src/career-copilot-test"
hermes profile install "$HOME/src/career-copilot-test" \
  --name career-copilot-upgrade-test
hermes -p career-copilot-upgrade-test skills list
```

Verifica que `career-copilot` esté habilitado. Para probarlo, usa otra carpeta con datos ficticios; no apuntes el perfil de prueba a tu carpeta privada real.

**2. Actualiza el perfil original.** Usa estos pasos sólo si `hermes profile info my-career-copilot` indica que se instaló desde el clon local de abajo. Anota el tag instalado y asígnalo a `CC_PREVIOUS_TAG` antes de cambiar la copia local. Primero ejecuta `git -C "$HOME/src/career-copilot" status --short`. Si hay cambios locales, detente antes de cambiar de tag.

```bash
git -C "$HOME/src/career-copilot" fetch --depth 1 origin tag "$CC_TAG"
git -C "$HOME/src/career-copilot" switch --detach "$CC_TAG"
hermes profile update my-career-copilot
hermes profile info my-career-copilot
hermes -p my-career-copilot skills list
```

Confirma sólo si el aviso muestra el perfil y la fuente esperados. No uses `--force-config`. Verifica la versión y retoma el trabajo desde la misma carpeta. Si cancelas en el aviso, el perfil instalado no cambia, pero el clon sigue apuntando al tag nuevo. Si hay una interrupción después de confirmar, comprueba la versión instalada y el skill antes de continuar; no hay garantía de reversión automática. Para reinstalar el software anterior de este ejemplo, ejecuta `git -C "$HOME/src/career-copilot" switch --detach "$CC_PREVIOUS_TAG"` y repite los últimos tres comandos de arriba. Esto revierte el paquete instalado, no tus datos.

**3. Recupera los datos sólo si hace falta.** Restaura primero en una carpeta nueva y comprueba el resultado. El punto de control restaurado puede seguir apuntando a las rutas originales de documentos como el CV. Para retomarlo en la ruta original después de una pérdida, restaura ahí sólo si la ruta no existe o está vacía; conserva cualquier carpeta existente como copia aparte. No sobrescribas ni borres tu única copia. Consulta la guía de respaldo.

**Si la actualización interrumpida muestra `has no recorded source`:** no uses el perfil hasta comprobar el skill instalado y la fuente registrada. En Hermes 1.0.2, el skill puede quedar intacto aunque falte ese registro. Guarda primero el `config.yaml` del perfil en un lugar privado aparte; el respaldo del workspace no lo incluye. Si falta o no se puede leer, usa una copia privada confiable o detente antes de reinstalar. Comprueba que el clon local esté en el tag revisado que quieres usar. Sólo entonces previsualiza `hermes profile install "$HOME/src/career-copilot" --name my-career-copilot --force` y confirma la ruta y el perfil exactos. **Esto puede restablecer `config.yaml`; no es una actualización normal.** Restaura la configuración guardada en local y verifica su contenido, `hermes profile info my-career-copilot`, el skill instalado y que el workspace siga intacto antes de retomar. No borres el perfil ni compartas su configuración en chat.

Para quitar el perfil de prueba, ejecuta `hermes profile delete career-copilot-upgrade-test` y escribe su nombre exacto cuando te lo pida. Esto borra ese perfil Hermes, no la carpeta privada guardada por separado. No borres tu perfil de trabajo para actualizarlo.

## Verifica el aislamiento

- El estado de candidato existe sólo en el workspace privado elegido.
- Un CV fuente se queda en su ruta local elegida y nunca se copia al checkout ni al perfil.
- El checkout no contiene CV, contactos, datos de compensación ni credenciales.
- Las integraciones externas siguen deshabilitadas hasta que la persona las configure y autorice.

Consulta [evidencia por host](AGENT-HOSTS.md), [privacidad](PRIVACY.md) y [solución de problemas](TROUBLESHOOTING.md).