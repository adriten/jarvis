# Jarvis en este Mac

Abre `~/Applications/Jarvis.app` y pulsa el icono de la barra de menús. La aplicación usa el código de esta carpeta y el entorno de Python de `brain/.venv`. Si mueves el repositorio, vuelve a compilar la app con `bash app/build.sh` y copia la nueva versión a Aplicaciones.

Escribe «¿Qué hora es?» o pulsa «mic off» y di «Hey Jarvis» cuando el micrófono esté autorizado. «mic on» indica que escucha la palabra de activación. Pulsa de nuevo para apagarlo. Cada sesión comienza con el micrófono desactivado según el perfil de ejemplo.

El perfil inicial está en `config.local.example.json`. La aplicación lee `~/.jarvis/config.json` y guarda historial y memoria en `~/.jarvis/jarvis.db`. Para restaurar el perfil, cierra Jarvis, guarda una copia de tu configuración actual y sustituye el archivo de configuración por el ejemplo. Requiere Ollama con `gemma4:12b` y los modelos de voz descargados. El instalador original usa otros valores.

Prueba el estado con `jarvis status`. El servicio local se comunica por el puerto 8765. Otros programas del Mac pueden acceder a él. El perfil limita las herramientas a abrir apps, recordar, consultar recuerdos, programar y revisar temporizadores, notificar y controlar multimedia.

## Consultar a Codex en Cloudroom

Di «Pregunta a ChatGPT, ¿qué es un bit?» o escribe «/codex ¿qué es un bit?». Revisa la transcripción en el panel y pulsa Enviar. Si cancelas o dejas pasar un minuto, Jarvis no envía la consulta. Este acceso requiere el panel, incluso si se desactivan las confirmaciones de otras herramientas.

La pregunta se añade al hilo local de Cloudroom configurado en `cloudroom.thread` y `cloudroom.host` en la configuración personal. Codex usa su sesión en línea y el contexto de ese hilo. Jarvis no adjunta audio, archivos ni su historial. Si el hilo está ocupado, la consulta queda en cola. Solo se muestra una respuesta con el identificador de esa solicitud. Si tardase más de tres minutos, consulta Cloudroom. Interrumpir Jarvis después del envío no cancela lo enviado.

## Si falla Qwen

Para preguntas de voz o del panel, Jarvis ofrece enviar la pregunta original a Codex si el modelo local falla, corta la respuesta, no devuelve contenido útil ni resultado de herramienta, agota sus pasos o pasa 120 segundos sin generar texto. El límite se aplica a cada ronda del modelo y se ajusta con `cloudroom.stall_seconds`. Pulsa Enviar para autorizar o Cancelar para mantener la consulta local. No se repiten acciones ya realizadas. Una respuesta incorrecta pero completa no activa este mecanismo. En ese caso usa «Pregunta a ChatGPT» y formula la pregunta.
