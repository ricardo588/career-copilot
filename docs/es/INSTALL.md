<a name="resumen-de-instalación"></a>

# Elige dónde instalar Career Copilot

[English version](../INSTALL.md)

El **host** es el entorno de agentes donde usarás Career Copilot. Si ya tienes un agente que puede instalar skills, empieza con el prompt de abajo. Si no, elige un método alternativo. Después de verificar la instalación, regresa a la [guía paso a paso](USER-GUIDE.md).

## Antes de instalar

Necesitas un host que permita instalar skills y Python 3.11 o posterior si quieres ejecutar los scripts locales. Mantén tu carpeta privada fuera de Git y separada de la instalación.

## Método por defecto: instala con un prompt

Pega este prompt en la sesión del agente del perfil o proyecto donde quieras usar Career Copilot. Le pide instalar la [última release estable de GitHub](https://github.com/ricardo588/career-copilot/releases/latest) con el método documentado de su propio entorno, sin iniciar el onboarding ni tocar tus archivos privados. No hay un comando común para todos los hosts: el prompt sirve para solicitar la instalación, pero no garantiza que tu entorno pueda hacerla.

```text
Instala sólo el skill Career Copilot desde su repositorio oficial:
https://github.com/ricardo588/career-copilot

1. Identifica el host real donde estás corriendo, su versión si puedes verificarla y el ámbito de instalación más limitado que sirva para esta sesión. Usa su método nativo documentado. No inventes comandos ni rutas.
2. Busca la última release estable publicada en GitHub (no un borrador ni una versión preliminar) y resuelve su tag al SHA completo del commit. Usa esa revisión exacta, no main, un fork ni una entrada de catálogo fijada a otra release.
3. Revisa el paquete antes de instalar. Usa el directorio completo skills/career-copilot/ con sus recursos, o un paquete oficial para el host cuyo origen corresponda a ese commit. No instales sólo SKILL.md ni un perfil completo. Detente si no puedes verificar el origen o si hacen falta permisos adicionales, dependencias, hooks, servidores MCP o cambios de configuración más amplios.
4. Instala sólo el skill en el ámbito indicado. Si la misma revisión ya está instalada y disponible ahí, verifica sin hacer cambios. Pídeme permiso antes de reemplazar una copia distinta o que no reconozcas.
5. Verifica que el host reconoce la copia instalada en el ámbito correcto y que corresponde a la release. Reporta host, ámbito, versión, commit y qué comprobaste. Si no puedes instalar o verificar, explica el bloqueo y el siguiente paso documentado. Leer o descargar archivos no es instalar.

No ejecutes el skill ni inicies el onboarding. No accedas a mi CV, credenciales ni carpeta privada, no habilites integraciones, no crees tareas programadas ni te saltes las protecciones del host.
```

Revisa cualquier solicitud de aprobación del host antes de aceptarla. Si el agente no puede instalar el skill o verificar su versión, prueba un método documentado de abajo en lugar de repetir el prompt o dar más permisos.

## Métodos alternativos de instalación

Usa una de estas rutas si prefieres instalar manualmente, si tu agente no puede hacerlo directamente o si necesitas un perfil dedicado. Algunas distribuciones se versionan por separado; comprueba qué versión instalan.

### Claude Code — marketplace público en Git

Si ya usas Claude Code, sigue su [guía](CLAUDE_CODE.md). Su marketplace en Git se versiona por separado; no es el directorio oficial de Anthropic.

### OpenClaw — skill de workspace

Si ya tienes un agente OpenClaw, sigue la [guía de instalación en su espacio de skills](OPENCLAW.md).

### Hermes Agent — perfil aislado o catálogo comunitario

<a name="hermes-agent--perfil-aislado"></a>

Si quieres un perfil dedicado, sigue la [instalación desde un tag revisado](HERMES.md). El [catálogo de Hermes](PLUGIN_MARKETPLACE.md) distribuye otro paquete, con su propio pin.

### Codex — marketplace local sólo-con-skills

Usa el [ZIP de la release en Codex dentro de ChatGPT Desktop en macOS](CODEX.md#instalar-en-chatgpt-desktop-en-macos) o sigue la [guía de Codex CLI](CODEX.md). Ninguna ruta usa el directorio público de OpenAI.

## ChatGPT — sólo guía

Consulta los [límites de hosts](AGENT-HOSTS.md#límite-de-hosts-locales). ChatGPT fuera de Codex no es una ruta de instalación de este skill.

## Ruta de registry no soportada: ClawHub

ClawHub no es una ruta de distribución soportada. Consulta el [límite de licencia](AGENT-HOSTS.md#límite-de-licencia-y-registry).

## Verifica el source antes de usarlo

Verifica la versión y el descubrimiento que indica cada guía antes de usar archivos privados. Para mantenimiento del proyecto, consulta la [verificación técnica](DEMO.md).
