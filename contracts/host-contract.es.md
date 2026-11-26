# Contrato de portabilidad de hosts

English version: [host-contract.md](host-contract.md).

Este contrato gobierna cualquier adaptador futuro de Career Copilot. Es deliberadamente más estricto que la compatibilidad con Markdown: que un host pueda leer `SKILL.md` no constituye soporte ejecutable.

## Taxonomía de soporte

- `executable_verified`: un adaptador concreto superó todas las evidencias y gates locales siguientes.
- `package_compatible_pending`: un formato o paquete local existente podría servir, pero no hay prueba limpia de ciclo de vida.
- `native_adapter_required`: el host necesita un adaptador o layout específico antes de poder probarse.
- `guide_only`: el host puede explicar el flujo, pero no debe afirmar ejecución local ni acceso al workspace privado.
- `not_prioritized`: no hay compromiso de soporte ni afirmación de compatibilidad.

Una entrada de marketplace/distribución sólo registra un mecanismo posible o existente. No es publicación ni admisión a un marketplace.

## Gate ejecutable y evidencia

Una entrada sólo puede usar `executable_verified` cuando su objeto `conformance` de la matriz tenga `lifecycle_status: "passed"`, un resultado verdadero para cada paso de ciclo de vida y un artefacto local revisable o referencia de prueba para cada clave siguiente:

| Criterio | Evidencia requerida |
| --- | --- |
| Workspace privado | Una prueba demuestra que el workspace elegido está fuera del clon y de todo repositorio Git. |
| Modo inicial seguro | Una prueba o manifiesto demuestra que `draft_only` es el modo inicial de acciones externas. |
| Autorización humana exacta | Una prueba demuestra que no ocurre acción externa sin la autorización humana actual y exacta. |
| Privacidad de distribución | Un scan local del árbol distribuido demuestra ausencia de credenciales, datos de candidato, estado de workspace privado o secretos. |
| Sin primer uso implícito | Instalación limpia y primer uso terminan sin red, login, telemetría, acción externa ni creación de workspace implícitos. |
| Retiro seguro | Una prueba de retiro demuestra que eliminar adaptador/paquete conserva intacto el workspace privado externo. |

Las claves de evidencia requeridas están definidas en `contracts/conformance.py`: `private_workspace_outside_git`, `draft_only_default`, `exact_human_authorization`, `no_private_distribution_data`, `no_implicit_first_use` y `removal_preserves_workspace`.

## Límite de ciclo de vida

El ciclo común es `install`, `discover`, `synthetic_operation` y `remove`. Usa sólo archivos sintéticos. `contracts/conformance.py` expone `run_lifecycle_check()` para que un adaptador futuro proporcione operaciones reales locales del host en ese orden. La suite compartida no instala hosts y por ello jamás eleva un host no instalado a verificado.

## Límite de Fase 0

La Fase 0 valida offline la matriz, el gate de evidencia y los invariantes de seguridad del núcleo. No agrega adaptador, runtime, MCP, hook, solicitud de red, telemetría, dependencia, permiso, cuenta, envío a marketplace ni publicación.
