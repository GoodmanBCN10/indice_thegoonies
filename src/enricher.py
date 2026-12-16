import gzip
import json
import os
import re
import unicodedata
import urllib.request
from pathlib import Path

GENRE_ALIASES = [
    ("disparos (shooter)", "Disparos"),
    ("shooter", "Disparos"),
    ("disparos", "Disparos"),
    ("juego de rol", "Rol (RPG)"),
    ("rol (rpg)", "Rol (RPG)"),
    ("rpg", "Rol (RPG)"),
    ("rol", "Rol (RPG)"),
    ("accion", "Acción"),
    ("aventura", "Aventura"),
    ("plataformas", "Plataformas"),
    ("puzles", "Puzles"),
    ("puzle", "Puzles"),
    ("puzzle", "Puzles"),
    ("carreras", "Carreras"),
    ("deportes", "Deportes"),
    ("simulacion", "Simulación"),
    ("estrategia", "Estrategia"),
    ("lucha", "Lucha"),
    ("arcade", "Arcade"),
    ("fiesta", "Fiesta"),
    ("musical", "Musical"),
    ("musica", "Musical"),
    ("terror", "Terror"),
    ("multijugador", "Multijugador"),
    ("primera persona", "Primera persona"),
    ("mesa", "Mesa"),
    ("educativo", "Educativo"),
    ("estilo de vida", "Estilo de vida"),
]

DEFAULT_YOUTUBE_VIDEOS = [
    {
        "id": "nLbyzvg7Zks",
        "title": "¡TIENES QUE INSTALAR ESTO YA! El TOUR definitivo por THE GOONIES APP en Switch",
        "date": "2026-11-06",
        "category": "app",
        "tag": "The Goonies App"
    },
    {
        "id": "S7WqFgf60F8",
        "title": "¡THE GOONIES APP 3.0 ES UNA LOCURA! Nuevas funciones, actualizaciones y mucho más",
        "date": "2026-11-01",
        "category": "app",
        "tag": "The Goonies App"
    },
    {
        "id": "RPpfl_n43f4",
        "title": "YA DISPONIBLE LA MAGIA PARA 23.5.0 — ¡Actualiza sin perder juegos ni partidas! Guía 2026",
        "date": "2026-11-11",
        "category": "cfw",
        "tag": "Actualizar CFW"
    },
    {
        "id": "RiPlKGafujo",
        "title": "¡Crea tu propio pack de magia con las apps que tú decidas! Bienvenido The Goonies Pack Builder",
        "date": "2026-10-21",
        "category": "os",
        "tag": "The Goonies OS"
    },
    {
        "id": "y7VQr1CTPqE",
        "title": "Archivos para MAGIA 23.0.1 con Atmosphère 1.12.1 disponibles — Solucionado error dns.mitm",
        "date": "2026-10-18",
        "category": "os",
        "tag": "The Goonies OS"
    },
    {
        "id": "glsBIj-GopU",
        "title": "¡Actualiza tu Switch Mágica a 23.0.0! Guía paso a paso sin perder la magia ni tus juegos",
        "date": "2026-09-28",
        "category": "cfw",
        "tag": "Actualizar CFW"
    },
    {
        "id": "W7KcDfR8M-4",
        "title": "¡Solución al Error Warmboot 23.0.0! Arregla el Modo Reposo fácil y rápido",
        "date": "2026-09-13",
        "category": "cfw",
        "tag": "Solución Errores"
    },
    {
        "id": "GHwu9T35nws",
        "title": "¡YouTube en tu Nintendo Switch! Instálalo en tu Switch con magia — Guía 2026",
        "date": "2026-10-30",
        "category": "guias",
        "tag": "Guías & Apps"
    },
    {
        "id": "hBoJ_BKa_LE",
        "title": "Juega Online GRATIS en tu Switch Mágica con Nextendo — Guía paso a paso",
        "date": "2026-09-22",
        "category": "guias",
        "tag": "Online & Redes"
    },
    {
        "id": "2otGFyESkxQ",
        "title": "Conecta cualquier mando Bluetooth a tu Nintendo Switch ¡Fácil y rápido!",
        "date": "2026-09-03",
        "category": "guias",
        "tag": "Accesorios"
    },
    {
        "id": "vST64rtJ8G4",
        "title": "FC 27 funcionando en 22.5.0 con el pack The Goonies OS",
        "date": "2026-09-26",
        "category": "os",
        "tag": "The Goonies OS"
    },
    {
        "id": "Ig4BU0blYBA",
        "title": "¡Ya se pueden ejecutar juegos de Switch 2 con kaiHEN!",
        "date": "2026-11-25",
        "category": "cfw",
        "tag": "Switch 2 / Noticias"
    },
]


def _strip_accents(s: str) -> str:
    nfkd = unicodedata.normalize("NFKD", s)
    return "".join(c for c in nfkd if not unicodedata.combining(c))


def _split_camel(s: str) -> str:
    s = re.sub(r"([a-z])([A-Z])", r"\1 \2", s)
    s = re.sub(r"([A-Z]+)([A-Z][a-z])", r"\1 \2", s)
    return s


def norm_title(s: str, loose: bool = False) -> str:
    if not s:
        return ""
    s = s.replace("_", " ").replace("x27", "'")
    s = _split_camel(s)
    s = _strip_accents(s).lower()
    if loose:
        s = re.sub(
            r"\b(for nintendo switch|nintendo switch edition|switch 2|port para switch 1|plantillas.*|update.*|dlc.*|mod)\b",
            " ",
            s,
        )
        s = re.sub(
            r"\b(remastered|remaster|definitive edition|complete edition|deluxe edition|collection|hd|nsw|switch|the|edition)\b",
            " ",
            s,
        )
        roman = {
            " ii ": " 2 ",
            " iii ": " 3 ",
            " iv ": " 4 ",
            " v ": " 5 ",
            " vi ": " 6 ",
            " vii ": " 7 ",
            " viii ": " 8 ",
            " ix ": " 9 ",
            " x ": " 10 ",
        }
        s = f" {s} "
        for rk, rv in roman.items():
            s = s.replace(rk, rv)
    s = re.sub(r"[^a-z0-9\s]", " ", s)
    return " ".join(s.split())


def prettify_raw_title(raw_title: str) -> str:
    t = (raw_title or "Sin Título").strip()
    t = t.replace("x27", "'")
    if "_" in t:
        t = t.replace("_", " ")
    elif " " not in t and len(t) > 10:
        t = _split_camel(t)
    t = re.sub(r"\s+", " ", t).strip()
    return t


class TitleDBMatcher:
    def __init__(self, gz_path: Path):
        self.by_tid = {}
        self.by_base_tid = {}
        self.by_strict = {}
        self.by_loose = {}
        self.by_word = {}
        if not gz_path.exists():
            return
        try:
            with gzip.open(gz_path, "rt", encoding="utf-8") as f:
                entries = json.load(f)
            for e in entries:
                tid = e.get("id", "")
                if not tid:
                    continue
                self.by_tid[tid] = e
                if tid.endswith("000"):
                    self.by_base_tid[tid[:13]] = e
                    ns = norm_title(e.get("n", ""), loose=False)
                    nl = norm_title(e.get("n", ""), loose=True)
                    if ns and (ns not in self.by_strict or (e.get("b") and not self.by_strict[ns].get("b"))):
                        self.by_strict[ns] = e
                    if nl and (nl not in self.by_loose or (e.get("b") and not self.by_loose[nl].get("b"))):
                        self.by_loose[nl] = e
            for ck, cv in self.by_loose.items():
                cwords = tuple(ck.split())
                item_pair = (set(cwords), cv)
                for w in set(cwords):
                    if len(w) > 2:
                        self.by_word.setdefault(w, []).append(item_pair)
        except Exception as exc:
            print(f"[!] Aviso: no se pudo cargar TitleDB local ({exc})")

    def match(self, raw_title: str, title_id: str = ""):
        tid = (title_id or "").strip().upper()
        if tid and len(tid) == 16:
            hit = self.by_tid.get(tid) or self.by_base_tid.get(tid[:13])
            if hit:
                return hit
        ns = norm_title(raw_title, loose=False)
        nl = norm_title(raw_title, loose=True)
        hit = self.by_strict.get(ns) or self.by_loose.get(nl)
        if hit:
            return hit
        if nl:
            words = [w for w in nl.split() if len(w) > 2 or w.isdigit()]
            nums = [w for w in words if w.isdigit()]
            non_num = [w for w in words if len(w) > 2 and not w.isdigit()]
            wset = set(words)
            if wset and non_num:
                # Pick rarest token bucket for instant candidate lookup
                anchor = min(non_num, key=lambda w: len(self.by_word.get(w, ())))
                best, best_s = None, 0.0
                for cw, cv in self.by_word.get(anchor, ()):
                    if nums and not all(n in cw for n in nums):
                        continue
                    inter = len(wset & cw)
                    if inter >= max(1, len(wset) - 1):
                        sc = inter / max(len(wset), len(cw))
                        if sc > best_s:
                            best_s = sc
                            best = cv
                if best_s >= 0.58:
                    return best
        return None


def _parse_genres_text(raw_g: str):
    if not raw_g:
        return []
    low = _strip_accents(raw_g).lower()
    found = []
    for needle, canonical in GENRE_ALIASES:
        if needle in low:
            if canonical not in found:
                found.append(canonical)
            low = low.replace(needle, " ")
    return found[:3]


def _to_mb(num_str: str, unit: str) -> float:
    try:
        val = float(num_str.replace(",", "."))
    except ValueError:
        return 0.0
    return val * 1024.0 if unit.upper() == "GB" else val


def _fmt_mb(mb: float) -> str:
    if mb <= 0:
        return "N/D"
    if mb >= 1000:
        return f"{mb / 1024.0:.2f} GB"
    return f"{mb:.0f} MB" if mb >= 100 else f"{mb:.1f} MB"


def enrich_item(item: dict, matcher: TitleDBMatcher) -> dict:
    raw_title = item.get("title", "Sin Título")
    desc_html = item.get("description", "") or ""
    lines = [ln.strip() for ln in re.split(r"<br\s*/?>|\n", desc_html) if ln.strip()]

    # Extract TitleID from caption if present
    m_tid = re.search(r"\b(0100[0-9A-Fa-f]{12})\b", desc_html)
    tid = m_tid.group(1).upper() if m_tid else ""

    tdb = matcher.match(raw_title, tid)
    if not tid and tdb:
        tid = tdb.get("id", "")

    pretty_title = prettify_raw_title(raw_title)

    # Determine category type (BASE, SWITCH2, MOD, UPDATE, DLC)
    # Solo catalogar como SWITCH2 los ports explícitos de Switch 2 indicados
    SWITCH2_PORTS_WHITELIST = (
        "pokopia",
        "donkey kong bananza",
        "mario tennis fever",
    )
    low_title = pretty_title.lower()
    low_title_norm = _strip_accents(pretty_title).lower()
    low_desc = desc_html.lower()
    if any(sw2_key in low_title_norm for sw2_key in SWITCH2_PORTS_WHITELIST):
        cat_type = "SWITCH2"
    elif re.search(r"\b(mod|plantillas|traduccion|español mod)\b", low_title):
        cat_type = "MOD"
    elif re.search(r"\bdlc\b", low_title) and "juego base" not in low_desc:
        cat_type = "DLC"
    elif re.search(r"\bupdate\b", low_title) and "juego base" not in low_desc:
        cat_type = "UPDATE"
    else:
        cat_type = "BASE"

    # Use official TitleDB casing/accents if it's a normal BASE game without custom suffix
    if cat_type == "BASE" and tdb and tdb.get("n"):
        # Only replace if normalized strings are close so we don't overwrite edition names carelessly
        if norm_title(pretty_title, loose=True) == norm_title(tdb["n"], loose=True):
            pretty_title = tdb["n"]

    # Extract metadata lines
    publisher = ""
    release_date = ""
    firmware = ""
    fmt = ""
    genres = []
    languages = ""
    players = ""
    extra_notes = []

    in_pack_section = False
    pack_total_str = ""
    pack_lines = []
    legacy_size_line = ""

    for idx_ln, ln in enumerate(lines):
        if idx_ln == 0:
            continue
        low = ln.lower()

        if "archivos en este pack" in low:
            in_pack_section = True
            m_pt = re.search(r"\(([\d\.,]+\s*(?:GB|MB))\)", ln, re.I)
            if m_pt:
                pack_total_str = m_pt.group(1).replace(",", ".").upper()
            continue

        if in_pack_section:
            if low.startswith("instalacion") or low.startswith("instrucciones") or low.startswith("atención") or low.startswith("¡atención"):
                in_pack_section = False
                extra_notes.append(ln)
                continue
            # Skip final hashtag line (single word with no spaces)
            if " " not in ln and len(ln) > 3:
                continue
            pack_lines.append(ln)
            continue

        if low.startswith("editor:"):
            publisher = ln.split(":", 1)[1].strip()
        elif low.startswith("lanzamiento:") or low.startswith("fecha de lanzamiento:"):
            release_date = ln.split(":", 1)[1].strip()
        elif low.startswith("géneros:") or low.startswith("generos:"):
            genres = _parse_genres_text(ln.split(":", 1)[1].strip())
        elif "titleid:" in low or low.startswith("fw:") or low.startswith("firmware mínimo:") or low.startswith("firmware minimo:"):
            m_fw = re.search(r"(?:FW|Firmware m[íi]nimo):\s*([^|<]+)", ln, re.I)
            if m_fw:
                fw_val = m_fw.group(1).strip()
                fw_val = re.sub(r"\bJugadores:.*$", "", fw_val, flags=re.I).strip()
                if fw_val:
                    firmware = fw_val
        elif low.startswith("formato:"):
            m_fmt = re.search(r"\b(NSZ|NSP|XCI|RAR|ZIP)\b", ln, re.I)
            if m_fmt:
                fmt = m_fmt.group(1).upper()
        elif low.startswith("tamaño:") or low.startswith("tamano:"):
            legacy_size_line = ln.split(":", 1)[1].strip()
        elif low.startswith("idiomas:"):
            languages = ln.split(":", 1)[1].strip()
        elif low.startswith("jugadores:"):
            val_p = ln.split(":", 1)[1].strip()
            val_p = re.sub(r"\s*Edad:\s*\S*.*$", "", val_p, flags=re.I).strip()
            players = val_p
        elif any(low.startswith(p) for p in ("incluye", "atención", "¡atención", "instrucciones", "instalacion", "instalación", "requisitos", "nota:")):
            extra_notes.append(ln)
        elif extra_notes and not any(x in low for x in ("recuerda", "telegram desktop", "goonies os cfw", "subir al indice", "subir al índice", "paypal")):
            if len(extra_notes) < 8:
                extra_notes.append(ln)

    # Enrich missing fields from TitleDB
    if not publisher and tdb:
        publisher = tdb.get("p", "")
    if (not release_date or release_date.lower() == "disponible") and tdb and tdb.get("r"):
        release_date = tdb["r"]
    if not genres and tdb and tdb.get("g"):
        genres = list(tdb["g"])
    if not genres:
        genres = ["Switch"]
    if not languages and tdb and tdb.get("l"):
        languages = tdb["l"]
    if not players and tdb and tdb.get("pl"):
        players = f"hasta {tdb['pl']}"

    # Parse package files, total_size, upd_count, dlc_count
    package_files = []
    upd_count = 0
    dlc_count = 0
    total_mb = 0.0
    base_version = "v0"

    if pack_lines:
        base_parts = 0
        for pln in pack_lines:
            up_pln = pln.upper()
            m_sz = re.search(r"([\d\.,]+)\s*(GB|MB)", pln, re.I)
            sz_mb = _to_mb(m_sz.group(1), m_sz.group(2)) if m_sz else 0.0
            sz_txt = _fmt_mb(sz_mb) if sz_mb > 0 else "Incluido"
            total_mb += sz_mb

            m_fmt_in = re.search(r"\b(XCI|NSZ|NSP)\b", up_pln)
            if m_fmt_in and not fmt:
                fmt = m_fmt_in.group(1)

            m_ver = re.search(r"\b(v\d+(?:\.\d+)*)\b", pln, re.I)
            ver_str = m_ver.group(1) if m_ver else ""

            if "JUEGO BASE" in up_pln and ("UPDATE" in up_pln or "DLC" in up_pln):
                if "UPDATE" in up_pln:
                    upd_count = max(upd_count, 1)
                if "DLC" in up_pln:
                    dlc_count = max(dlc_count, 1)
                package_files.append({
                    "kind": "BASE",
                    "badge": "PACK COMPLETO",
                    "name": pretty_title,
                    "meta": f"Base + {'Update' if upd_count else ''}{' + DLC' if dlc_count else ''} • {fmt or 'XCI'}",
                    "size": sz_txt
                })
            elif "JUEGO BASE" in up_pln:
                base_parts += 1
                if ver_str:
                    base_version = ver_str
                package_files.append({
                    "kind": "BASE",
                    "badge": "JUEGO BASE",
                    "name": pretty_title,
                    "meta": f"{ver_str or 'Base'} • {fmt or 'NSZ'}",
                    "size": sz_txt
                })
            elif "UPDATE" in up_pln or "ACTUALIZ" in up_pln:
                upd_count += 1
                package_files.append({
                    "kind": "UPDATE",
                    "badge": "ACTUALIZACIÓN",
                    "name": pretty_title,
                    "meta": f"{ver_str or 'Update'} • {fmt or 'NSZ'}",
                    "size": sz_txt
                })
            elif "DLC" in up_pln:
                m_ndlc = re.search(r"(\d+)\s*DLC", up_pln)
                n_d = int(m_ndlc.group(1)) if m_ndlc else 1
                dlc_count += n_d
                package_files.append({
                    "kind": "DLC",
                    "badge": f"{n_d} DLCs" if n_d > 1 else "DLC",
                    "name": f"Contenido descargable ({pretty_title})",
                    "meta": f"{ver_str or 'DLC'} • {fmt or 'NSZ'}",
                    "size": sz_txt
                })

        if base_parts > 1:
            part_idx = 0
            for pf in package_files:
                if pf["badge"] == "JUEGO BASE":
                    part_idx += 1
                    pf["badge"] = f"JUEGO BASE (P{part_idx})"

    elif legacy_size_line:
        sizes = re.findall(r"([\d\.,]+)\s*(GB|MB)", legacy_size_line, re.I)
        for num_s, unit_s in sizes:
            total_mb += _to_mb(num_s, unit_s)

        has_upd = bool(re.search(r"\b(UPDATE|ACTUALIZACI[ÓO]N|PARCHE\s+V\d+)\b", legacy_size_line + " " + desc_html, re.I))
        m_dlc_num = re.search(r"(\d+)\s*DLC", legacy_size_line + " " + desc_html, re.I)
        has_dlc = bool(m_dlc_num or re.search(r"\bDLC\b", legacy_size_line + " " + desc_html, re.I))

        if cat_type == "DLC":
            dlc_count = int(m_dlc_num.group(1)) if m_dlc_num else 1
            package_files.append({
                "kind": "DLC",
                "badge": "EXPANSIÓN / DLC",
                "name": pretty_title,
                "meta": f"DLC • {fmt or 'NSZ'}",
                "size": _fmt_mb(total_mb)
            })
        elif cat_type == "UPDATE":
            upd_count = 1
            package_files.append({
                "kind": "UPDATE",
                "badge": "ACTUALIZACIÓN",
                "name": pretty_title,
                "meta": f"Update • {fmt or 'NSZ'}",
                "size": _fmt_mb(total_mb)
            })
        else:
            if sizes:
                b_mb = _to_mb(sizes[0][0], sizes[0][1])
                package_files.append({
                    "kind": "BASE",
                    "badge": "JUEGO BASE",
                    "name": pretty_title,
                    "meta": f"v0 • {fmt or 'NSZ'}",
                    "size": _fmt_mb(b_mb)
                })
                if has_upd:
                    upd_count = 1
                    u_sz = _fmt_mb(_to_mb(sizes[1][0], sizes[1][1])) if len(sizes) >= 2 else "Incluido"
                    package_files.append({
                        "kind": "UPDATE",
                        "badge": "ACTUALIZACIÓN",
                        "name": f"Update — {pretty_title}",
                        "meta": f"Update • {fmt or 'NSZ'}",
                        "size": u_sz
                    })
                if has_dlc:
                    dlc_count = int(m_dlc_num.group(1)) if m_dlc_num else 1
                    d_sz = _fmt_mb(_to_mb(sizes[2][0], sizes[2][1])) if len(sizes) >= 3 else (
                        _fmt_mb(_to_mb(sizes[1][0], sizes[1][1])) if (len(sizes) == 2 and not has_upd) else "Incluido"
                    )
                    package_files.append({
                        "kind": "DLC",
                        "badge": f"{dlc_count} DLCs" if dlc_count > 1 else "DLC",
                        "name": f"Paquete DLC — {pretty_title}",
                        "meta": f"DLC • {fmt or 'NSZ'}",
                        "size": d_sz
                    })

    if not fmt:
        fmt = "NSZ"

    if pack_total_str:
        m_pt2 = re.match(r"([\d\.]+)\s*(GB|MB)", pack_total_str)
        if m_pt2:
            total_mb = _to_mb(m_pt2.group(1), m_pt2.group(2))
        total_size = pack_total_str
    else:
        total_size = _fmt_mb(total_mb)

    if not package_files:
        badge_default = "PORT SWITCH 2" if cat_type == "SWITCH2" else ("MOD / PACK" if cat_type == "MOD" else "JUEGO BASE")
        package_files.append({
            "kind": "BASE",
            "badge": badge_default,
            "name": pretty_title,
            "meta": f"{base_version} • {fmt}",
            "size": total_size
        })

    banner_url = (tdb.get("b") or "") if tdb else ""
    icon_url = (tdb.get("i") or "") if tdb else ""

    return {
        "id": str(item.get("id", "")),
        "title": pretty_title,
        "raw_title": raw_title,
        "cat": cat_type,
        "fmt": fmt,
        "ver": base_version,
        "fw": firmware or "-",
        "tid": tid,
        "pub": publisher or "-",
        "rel": release_date or "-",
        "genres": genres,
        "lang": languages or "Español / Multi",
        "players": players or "-",
        "size": total_size,
        "size_mb": round(total_mb, 1),
        "upd": upd_count,
        "dlc": dlc_count,
        "files": package_files,
        "notes": "\n".join(extra_notes[:6]),
        "banner": banner_url,
        "icon": icon_url,
        "image": item.get("image", ""),
        "url": item.get("telegram_url", ""),
        "date": item.get("date", ""),
    }


def fetch_goodmanbcn_videos() -> list:
    """Obtiene los últimos tutoriales reales del canal @GoodmanBCN vía RSS, con fallback local."""
    import ssl
    rss_url = "https://www.youtube.com/feeds/videos.xml?channel_id=UCZEDq2-t9Jqrr2qAqgm4G1Q"
    try:
        ctx = ssl._create_unverified_context()
        req = urllib.request.Request(rss_url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, context=ctx, timeout=4) as r:
            xml = r.read().decode("utf-8", errors="ignore")
        entries = re.findall(r"<entry>(.*?)</entry>", xml, re.S)
        videos = []
        seen = set()
        for ent in entries:
            vid = re.search(r"<yt:videoId>(.*?)</yt:videoId>", ent)
            tit = re.search(r"<title>(.*?)</title>", ent)
            pub = re.search(r"<published>(.*?)</published>", ent)
            if not (vid and tit):
                continue
            v_id = vid.group(1).strip()
            v_title = tit.group(1).strip()
            v_date = pub.group(1)[:10] if pub else ""
            low_t = v_title.lower()
            if "goonies app" in low_t:
                cat, tag = "app", "The Goonies App"
            elif "goonies" in low_t or "pack builder" in low_t:
                cat, tag = "os", "The Goonies OS"
            elif any(k in low_t for k in ("actualiza", "magia", "23.", "22.", "warmboot", "kaihen", "switch 2")):
                cat, tag = "cfw", "Actualizar / CFW"
            else:
                cat, tag = "guias", "Guías & Utilidades"
            videos.append({"id": v_id, "title": v_title, "date": v_date, "category": cat, "tag": tag})
            seen.add(v_id)
        for dv in DEFAULT_YOUTUBE_VIDEOS:
            if dv["id"] not in seen:
                videos.append(dv)
        return videos[:16] if videos else DEFAULT_YOUTUBE_VIDEOS
    except Exception:
        return DEFAULT_YOUTUBE_VIDEOS
