"""Explicit, read-only local skill requests."""
import re
import unicodedata
from pathlib import Path

ROOT = Path.home() / ".codex"
HELP = "Prueba «busca skills de multimedia» o «usa la skill método Salvorius para organizar mi semana»."


def key(value):
    plain = unicodedata.normalize("NFKD", value.casefold())
    plain = "".join(ch for ch in plain if unicodedata.category(ch) != "Mn")
    return " ".join(re.findall(r"[a-z0-9]+", plain))


def catalog():
    for folder, pattern in (("skills", "*/SKILL.md"), ("biblioteca-skills", "**/SKILL.md")):
        base = ROOT / folder
        for path in sorted(base.glob(pattern)):
            if path.is_file() and path.resolve().is_relative_to(base.resolve()):
                yield path


def request(text):
    text = re.sub(r"^(?:hey )?jarvis[, ]+", "", text.strip(), flags=re.I)
    search = re.fullmatch(r"(?:/skills|(?:busca |lista |muestra )?(?:mis )?skills)(?: +(?:de +)?(.+))?", text, re.I)
    use = re.fullmatch(r"(?:/skill|usa (?:la )?skill) +(.+?)(?::| para )\s*(.+)", text, re.I | re.S)
    if not search and not use:
        if re.match(r"^(?:/skill|usa (?:la )?skill)\b", text, re.I):
            return HELP
        return None
    query = key((search or use)[1] or "")
    paths = list(catalog())
    if search and not query:
        return f"Tienes {len(paths)} guías locales. " + HELP
    matches = []
    for path in paths:
        name = key(path.parent.name)
        if use and name == query:
            matches.append(path)
        elif search and all(word in key(" ".join(path.parent.relative_to(ROOT).parts[1:])) for word in query.split()):
            matches.append(path)
    if not matches:
        return "No encontré esa skill. " + HELP
    if search:
        names = ", ".join(p.parent.name for p in matches[:8])
        if len(matches) == 1:
            return f"1 coincidencia. {names}."
        return f"{len(matches)} coincidencias. {names}." + (" Afina la búsqueda." if len(matches) > 8 else "")
    if len(matches) != 1:
        return "Hay varias guías con ese nombre. No he aplicado ninguna."
    path = matches[0]
    with path.open(encoding="utf-8") as file:
        guide = file.read(16001)
    if not guide.strip() or len(guide) > 16000:
        return "La guía está vacía o supera el límite local de 16.000 caracteres."
    return path.parent.name, guide, use[2]
