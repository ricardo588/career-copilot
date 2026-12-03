<a name="paquete-de-plugin-para-hermes-marketplace"></a>

# Plugin del catálogo oficial de Hermes

[English version](../PLUGIN_MARKETPLACE.md)

La [entrada del catálogo oficial](https://github.com/NousResearch/hermes-agent/blob/main/plugin-catalog/career-copilot.yaml) está publicada: `career-copilot`, versión `0.17.0`, commit `0d7940d0fe5ef0d9ddafff392a4a84b73b863c6b`, Hermes `>=0.22.2`. El [PR de incorporación](https://github.com/NousResearch/hermes-agent/pull/160502) se fusionó. El catálogo **no instala el último core** automáticamente. Para usar el core más reciente que indica este checkout, sigue la [ruta de perfil aislado](HERMES.md).

## Estructura del paquete

El paquete portable Agent Plugins v1 usa [`plugin.json`](../../plugin.json) y el [núcleo único](../../skills/career-copilot/). Es sólo un skill: no registra herramientas, hooks, MCP, servicios ni telemetría, ni configura un proveedor o pide credenciales al instalarse.

## Instalar, habilitar, deshabilitar y eliminar

Estos son los comandos de la ruta de catálogo. Verificar la entrada publicada no equivale a haber probado una instalación desde el catálogo. Inicia una sesión nueva para descubrir el skill habilitado.

```bash
hermes plugins install career-copilot
hermes plugins enable career-copilot
hermes plugins disable career-copilot
hermes plugins remove career-copilot
```

## Convivencia y namespaces

El plugin expone el skill bajo un namespace propio. No sustituye el perfil completo ni la ruta de skill de skills.sh; tampoco sincroniza el estado con ellos. El `config.yaml` raíz pertenece sólo a la ruta de perfil completo.

## Privacidad, acciones e integraciones opcionales

El plugin no elige ni crea tu carpeta privada. Para usarlo después de habilitarlo, confirma una ruta externa a Git y a la instalación. Consulta la [guía de usuario](USER-GUIDE.md) y el [contrato de privacidad](PRIVACY.md).

## Protección para rollback y desinstalación

Deshabilitar retira la disponibilidad del plugin; eliminar retira sólo los archivos del paquete. Administra y respalda por separado el espacio privado.

## La validación no es admisión al catálogo

La validación local verifica un paquete, no publica ni actualiza la entrada. Cualquier cambio del pin requiere una release revisada y un PR separado. Consulta el [procedimiento de actualización del catálogo](../../catalog-submission/README.md).
