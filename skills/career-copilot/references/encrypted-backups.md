# Encrypted private-workspace backups

[English](#dependency) · [Español](#español)

Use `workspace_backup.py` only for a private Career Copilot workspace outside a Git repository and outside the installed profile/distribution. It uses the established authenticated-encryption tool [`age`](https://age-encryption.org/); it never uploads a backup.

## Dependency

Install `age` and keep its identity key outside the workspace, source clone and any synced public folder.

- macOS: `brew install age`
- Debian/Ubuntu/WSL: install the distribution `age` package.
- Linux/WSL/macOS: verify `age --version` and `age-keygen --help`.

Losing every identity key or a passphrase makes the backup unrecoverable. Keep at least one tested recovery key in an independently protected location. Do not commit, paste, log, or send an identity key or passphrase.

## Recipient-key workflow (recommended)

Set `SKILL_DIR` to the absolute path of the installed skill and `WORKSPACE` to the absolute path of the existing private workspace. Use Python 3.11 or later. Choose a secure key directory outside both and outside shared storage; choose a separate backup destination. Set the variables below to your own absolute paths before proceeding. Create the key's private parent directory first if it does not already exist. Reuse a protected existing identity if you already have one; execute the `age-keygen -o` line only for a new identity, never to replace the key for another backup. The second command derives the public recipient, not the private key.

```bash
age-keygen -o "$IDENTITY"
RECIPIENT=$(age-keygen -y "$IDENTITY")
```

Set `ARCHIVE` to a new encrypted backup filename outside the source and `RESTORE_TO` to a new or empty private destination, separate from the active workspace. Create, verify, and restore as separate steps; stop if any command fails:

```bash
BACKUP="$SKILL_DIR/scripts/workspace_backup.py"
python3.11 -B "$BACKUP" create --source "$WORKSPACE" --output "$ARCHIVE" --recipient "$RECIPIENT"
python3.11 -B "$BACKUP" verify --archive "$ARCHIVE" --identity "$IDENTITY"
python3.11 -B "$BACKUP" restore --archive "$ARCHIVE" --identity "$IDENTITY" --target "$RESTORE_TO"
```

Passphrase mode is also available with `--passphrase`. `age` prompts directly in the terminal; this script never accepts a passphrase as an argument, environment variable, or repository file.

## Safety and recovery

- The encrypted archive contains a manifest with file paths, sizes and SHA-256 checksums.
- Create rejects symlinks and unsafe workspace paths. It will not replace an output unless `--overwrite-output` is explicit.
- Verify decrypts to a temporary location and validates the manifest before reporting success.
- Restore rejects unsafe archive entries before extraction, stages the entire restore, requires a new/empty target, normalizes directories to `0700` and files to `0600`, then verifies the manifest after restore.
- Test restoration into a fresh temporary directory before relying on a backup for recovery.
- Backup media and identity keys need independent protection; encryption does not protect against deletion, endpoint compromise, or key loss.

Look for `backup verified` and `backup restored`, then open the restored copy and compare representative files before relying on it. A backup contains files inside `WORKSPACE`, not external files referenced by paths in its state. If the target isn't empty, pick a different path. If verification fails, keep the original and archive intact, and check the corresponding identity and archive before trying again. A software rollback does not restore data.

## Español

Usa el respaldo antes de actualizar o cuando quieras poder recuperar tu carpeta privada. Necesitas Python 3.11 o posterior y [`age`](https://age-encryption.org/): en macOS, `brew install age`; en Linux o WSL, instala el paquete de tu distribución. Comprueba `age --version` y `age-keygen --help`. El comando no sube nada. No guardes la identidad privada ni la frase secreta en chat, Git, el skill instalado ni una carpeta pública sincronizada. Conserva por separado una identidad probada; si pierdes todas las identidades o la frase secreta, no podrás restaurar.

1. Asigna rutas absolutas: `SKILL_DIR` al directorio instalado, `WORKSPACE` a la carpeta privada existente fuera de Git y de la instalación, `IDENTITY` al archivo de identidad en una carpeta segura que ya exista y `ARCHIVE` a un archivo nuevo de respaldo fuera de la carpeta de origen. Para `RESTORE_TO`, elige una carpeta privada nueva o vacía, no la activa. Por ejemplo, prueba con una carpeta ficticia y recupera a otra carpeta de prueba antes de confiar en el respaldo.
2. En los [comandos compartidos](#recipient-key-workflow-recommended), ejecuta `age-keygen -o` **sólo para una identidad nueva**; si ya tienes una, reutilízala. La siguiente línea genera `RECIPIENT`, el destinatario público. Ejecuta `create`, `verify` y `restore` por separado, comprueba el resultado y detente si falla un paso. El modo alternativo `--passphrase` pide la frase en la terminal de `age`, nunca como argumento o dato de chat.
3. Busca `backup verified` y `backup restored`; abre la copia y revisa archivos antes de confiar en ella. La restauración no sobrescribe una carpeta no vacía, rechaza rutas inseguras y verifica los archivos restaurados (`0700` para carpetas, `0600` para archivos). Si el destino no está vacío, elige otro sin borrar el original. Si falla la verificación, conserva el original y el respaldo y verifica la identidad que le corresponde. El respaldo no incluye archivos fuera de `WORKSPACE` aunque el estado tenga sus rutas. Volver a una versión anterior del programa no restaura tus datos.
