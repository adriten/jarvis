"""Explicit, user-confirmed questions for one local Cloudroom Codex thread."""

import asyncio
import json
from pathlib import Path
import re
import secrets

CLI = Path("/Applications/Cloudroom.app/Contents/Resources/app.asar.unpacked/node_modules/room-runtime/host-daemon/dist/room-cli")
_PREFIX = re.compile(
    r"^[¡¿\s]*(?:(?:(?:hey|ey|oye|hola)\s+)?(?:jarvis|harvis|yarvis)\b[\s.,:!¡]*)?"
    r"(?:(?:preg[uú]nta(?:le)?|consulta)\s+a\s+|/)?"
    r"(?:chat\s*g\s*p\s*t|cloud\s*room|codex)(?=$|[\s:,.?!¿])"
    r"[\s:,.!]*(?:que\s+(?=¿))?", re.I)


def question(text):
    match = _PREFIX.match(text)
    return text[match.end():].strip() if match else None


async def cli(*args, message=None, timeout=12):
    process = await asyncio.create_subprocess_exec(
        str(CLI), "thread", *args, "--json",
        stdin=asyncio.subprocess.PIPE if message else asyncio.subprocess.DEVNULL,
        stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.DEVNULL)
    try:
        out, _ = await asyncio.wait_for(
            process.communicate(message.encode() if message else None), timeout)
    finally:
        if process.returncode is None:
            process.kill()
            await process.wait()
    if process.returncode:
        raise RuntimeError("Cloudroom CLI failed")
    return json.loads(out)


async def check(thread, host):
    info = await cli("show", thread)
    target = info["thread"]
    return (target["id"] == thread and target["providerId"] == "codex"
            and not target.get("archivedAt") and not target.get("deletedAt")
            and info["environment"]["hostId"] == host)


async def ask(thread, host, text):
    # Never substitute the most recent reply to a different question.
    tag = "JARVIS-" + secrets.token_hex(6)
    message = (
        "Consulta de voz desde Jarvis. Responde en español en dos frases breves, "
        "sin ejecutar acciones ni usar herramientas. Empieza tu respuesta final "
        f"con el identificador exacto {tag} seguido de un espacio.\nPregunta del usuario:\n{text}")
    sent = False
    try:
        if not await check(thread, host):
            return "El hilo local de Codex no está disponible. No envié la consulta."
        sent = True
        await cli("tell", thread, "--mode", "queue", "--message-file", "-", message=message)
        await cli("wait", thread, "--status", "idle", "--timeout", "180", timeout=190)
        result = await cli("output", thread)
        reply = (result.get("output") or "").strip()
        if not result.get("outputInProgress") and not result.get("error") and reply.startswith(tag):
            answer = reply[len(tag):].lstrip(" :–-\n")
            if answer:
                return answer
    except (OSError, ValueError, RuntimeError, TimeoutError, KeyError, TypeError, AttributeError):
        if not sent:
            return "No pude conectar con Cloudroom. Comprueba que esté abierto."
    return "No pude verificar la respuesta. Revisa el hilo de Cloudroom antes de repetir la consulta."
