# Distribución Windows

Versión inicial de empaquetado: 1.0.0 (actualizar version_info.txt e Inno Setup antes de cada release). No se declara una empresa publicadora sin autorización.

Instalar dependencias en un entorno virtual y opcionalmente Inno Setup 6. Ejecutar desde PowerShell: `./scripts/build-windows.ps1 -Installer`. Genera instalador por usuario sin elevación, ZIP portable y hashes SHA256. El ZIP debe extraerse completo. GitHub Actions compila en Windows, ejecuta pruebas y conserva artefactos; tags v* crean releases en borrador, no públicos automáticamente. Revisar dependencias y artefactos antes de publicar. Las dependencias todavía usan rangos, no son reproducibles bit a bit.

Firma opcional: instalar Windows SDK (signtool.exe en PATH), disponer de certificado de firma de código reconocido en el almacén personal y configurar REDCOM_SIGN_THUMBPRINT con su huella. Ejecutar `./scripts/build-windows.ps1 -Installer -Sign`. El script firma el ejecutable antes de empaquetar y luego el instalador, con sello de tiempo y verificación. Los proveedores de firma remota pueden requerir otra integración. No guardar claves privadas en Git. CI no firma por defecto.

Smart App Control puede bloquear binarios sin reputación o firma reconocida. Metadatos, hashes e instalador no sustituyen la firma. No desactivar protecciones. Revisar el archivo con Get-AuthenticodeSignature y enviar falsos positivos a https://www.microsoft.com/en-us/wdsi/filesubmission si corresponde. No se garantiza ausencia de bloqueos.
