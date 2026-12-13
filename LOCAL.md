# Jarvis en este Mac

Abre `~/Applications/Jarvis.app` y pulsa el icono de la barra de menús. La aplicación usa el código de esta carpeta y el entorno de Python de `brain/.venv`. Si mueves el repositorio, vuelve a compilar la app con `bash app/build.sh` y copia la nueva versión a Aplicaciones.

Escribe «¿Qué hora es?» o pulsa «mic off» y di «Hey Jarvis» cuando el micrófono esté autorizado. «mic on» indica que escucha la palabra de activación. Pulsa de nuevo para apagarlo. Cada sesión comienza con el micrófono desactivado según el perfil de ejemplo.

El perfil inicial está en `config.local.example.json`. La aplicación lee `~/.jarvis/config.json` y guarda historial y memoria en `~/.jarvis/jarvis.db`. Para restaurar el perfil, cierra Jarvis, guarda una copia de tu configuración actual y sustituye el archivo de configuración por el ejemplo. Requiere Ollama con `gemma4:12b` y los modelos de voz descargados. El instalador original usa otros valores.

Prueba el estado con `jarvis status`. El servicio local se comunica por el puerto 8765. Otros programas del Mac pueden acceder a él. El perfil limita las herramientas a abrir apps, recordar, consultar recuerdos, programar y revisar temporizadores, notificar y controlar multimedia.
