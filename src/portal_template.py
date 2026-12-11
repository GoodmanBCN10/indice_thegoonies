import base64
import io
import json
from pathlib import Path
from PIL import Image


def _get_logo_b64(root_dir: Path) -> str:
    avatar_path = root_dir / "template" / "avatar.jpg"
    if avatar_path.exists():
        try:
            im = Image.open(avatar_path)
            if im.mode in ("RGBA", "P"):
                im = im.convert("RGB")
            im.thumbnail((160, 160), Image.Resampling.LANCZOS)
            buf = io.BytesIO()
            im.save(buf, format="JPEG", quality=82, optimize=True)
            return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode("utf-8")
        except Exception:
            pass
    return "template/avatar.jpg"


def render_portal_html(enriched_items: list, videos: list, root_dir: Path) -> str:
    logo_src = _get_logo_b64(root_dir)
    # Sort newest first by default so index 0..19 are the latest uploads
    sorted_items = sorted(enriched_items, key=lambda x: x.get("date", ""), reverse=True)
    catalog_json = json.dumps(sorted_items, ensure_ascii=False, separators=(",", ":"))
    videos_json = json.dumps(videos, ensure_ascii=False, separators=(",", ":"))

    html = """<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>The Goonies Hub — Biblioteca Switch ES, CFW & Tutoriales</title>

    <!-- Google tag (gtag.js) -->
    <script async src="https://www.googletagmanager.com/gtag/js?id=G-JW7GSTB35V"></script>
    <script>
      window.dataLayer = window.dataLayer || [];
      function gtag(){dataLayer.push(arguments);}
      gtag('js', new Date());
      gtag('config', 'G-JW7GSTB35V');
    </script>

    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@500;700&family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap" rel="stylesheet">

    <style>
        :root {
            /* Paleta oficial The Goonies App 3.0 */
            --bg-deep: #090b10;
            --bg-main: #0e111a;
            --bg-elevated: #151926;
            --card-bg: #171b29;
            --card-hover: #1e2436;
            --panel-bg: rgba(23, 27, 41, 0.86);
            --gold: #ffcc33;
            --gold-dim: rgba(255, 204, 51, 0.14);
            --gold-glow: rgba(255, 204, 51, 0.35);
            --cyan: #00d2f7;
            --cyan-dim: rgba(0, 210, 247, 0.14);
            --cyan-glow: rgba(0, 210, 247, 0.32);
            --green: #2ecc71;
            --green-dim: rgba(46, 204, 113, 0.16);
            --purple: #a55eea;
            --purple-dim: rgba(165, 94, 234, 0.18);
            --red: #ff4554;
            --red-dim: rgba(255, 69, 84, 0.18);
            --text-primary: #f5f6fa;
            --text-secondary: #afb5c8;
            --text-muted: #7b8299;
            --border: rgba(255, 255, 255, 0.08);
            --border-strong: rgba(255, 255, 255, 0.15);
            --radius-lg: 16px;
            --radius-md: 11px;
            --radius-sm: 8px;
        }

        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }

        body {
            font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif;
            background-color: var(--bg-deep);
            background-image:
                radial-gradient(ellipse 70% 45% at 15% 0%, rgba(255, 204, 51, 0.07), transparent 65%),
                radial-gradient(ellipse 65% 45% at 85% 5%, rgba(0, 210, 247, 0.07), transparent 65%);
            color: var(--text-primary);
            min-height: 100vh;
            overflow-x: hidden;
            line-height: 1.45;
        }

        /* ================= TOP NAVBAR ================= */
        .navbar {
            position: sticky;
            top: 0;
            z-index: 500;
            background: rgba(9, 11, 16, 0.86);
            backdrop-filter: blur(18px);
            -webkit-backdrop-filter: blur(18px);
            border-bottom: 1px solid var(--border);
            box-shadow: 0 8px 32px rgba(0, 0, 0, 0.45);
        }

        .navbar::after {
            content: '';
            display: block;
            height: 1px;
            background: linear-gradient(90deg, transparent, rgba(255, 204, 51, 0.45), rgba(0, 210, 247, 0.45), transparent);
        }

        .nav-inner {
            max-width: 1480px;
            margin: 0 auto;
            padding: 12px 28px;
            display: flex;
            align-items: center;
            justify-content: space-between;
            gap: 18px;
            flex-wrap: wrap;
        }

        .brand {
            display: flex;
            align-items: center;
            gap: 13px;
            cursor: pointer;
            text-decoration: none;
            color: inherit;
        }

        .brand-logo {
            width: 46px;
            height: 46px;
            border-radius: 12px;
            object-fit: cover;
            border: 2px solid var(--gold);
            box-shadow: 0 0 16px var(--gold-glow);
            flex-shrink: 0;
        }

        .brand-titles {
            display: flex;
            flex-direction: column;
        }

        .brand-name {
            font-size: 1.18rem;
            font-weight: 800;
            letter-spacing: -0.4px;
            display: flex;
            align-items: center;
            gap: 8px;
            color: #fff;
        }

        .brand-name span.gold {
            color: var(--gold);
        }

        .brand-sub {
            font-size: 0.72rem;
            font-weight: 700;
            letter-spacing: 1.6px;
            text-transform: uppercase;
            color: var(--cyan);
        }

        .nav-tabs {
            display: flex;
            align-items: center;
            gap: 6px;
            background: rgba(255, 255, 255, 0.03);
            padding: 5px;
            border-radius: 13px;
            border: 1px solid var(--border);
            flex-wrap: wrap;
        }

        .nav-tab {
            background: transparent;
            border: none;
            color: var(--text-secondary);
            font-family: inherit;
            font-size: 0.88rem;
            font-weight: 700;
            padding: 9px 15px;
            border-radius: 9px;
            cursor: pointer;
            display: inline-flex;
            align-items: center;
            gap: 7px;
            transition: all 0.2s ease;
            white-space: nowrap;
        }

        .nav-tab:hover {
            color: #fff;
            background: rgba(255, 255, 255, 0.05);
        }

        .nav-tab.active {
            background: linear-gradient(135deg, rgba(255, 204, 51, 0.2), rgba(0, 210, 247, 0.14));
            color: var(--gold);
            box-shadow: inset 0 0 0 1px rgba(255, 204, 51, 0.4);
        }

        .nav-count {
            font-family: 'JetBrains Mono', monospace;
            font-size: 0.72rem;
            padding: 2px 7px;
            border-radius: 20px;
            background: rgba(0, 210, 247, 0.16);
            color: var(--cyan);
            font-weight: 700;
        }

        .nav-actions {
            display: flex;
            align-items: center;
            gap: 10px;
        }

        .btn-pill {
            display: inline-flex;
            align-items: center;
            gap: 7px;
            padding: 9px 16px;
            border-radius: 999px;
            font-size: 0.84rem;
            font-weight: 700;
            text-decoration: none;
            transition: all 0.2s ease;
            border: 1px solid transparent;
            cursor: pointer;
            white-space: nowrap;
        }

        .btn-tg-nav {
            background: rgba(0, 210, 247, 0.13);
            color: var(--cyan);
            border-color: rgba(0, 210, 247, 0.35);
        }

        .btn-tg-nav:hover {
            background: var(--cyan);
            color: #061017;
            box-shadow: 0 0 18px var(--cyan-glow);
        }

        .btn-coffee-nav {
            background: var(--gold-dim);
            color: var(--gold);
            border-color: rgba(255, 204, 51, 0.35);
        }

        .btn-coffee-nav:hover {
            background: var(--gold);
            color: #161100;
            box-shadow: 0 0 18px var(--gold-glow);
        }

        /* ================= MAIN CONTAINER & VIEWS ================= */
        .container {
            max-width: 1480px;
            margin: 0 auto;
            padding: 24px 28px 70px;
        }

        .view-section {
            display: none;
            animation: fadeIn 0.22s ease;
        }

        .view-section.active {
            display: block;
        }

        @keyframes fadeIn {
            from { opacity: 0; transform: translateY(6px); }
            to { opacity: 1; transform: translateY(0); }
        }

        /* ================= CATALOG CONTROLS ================= */
        .catalog-hero {
            background: linear-gradient(135deg, rgba(23, 27, 41, 0.92), rgba(15, 19, 30, 0.92));
            border: 1px solid var(--border);
            border-radius: 20px;
            padding: 22px 26px;
            margin-bottom: 20px;
            display: flex;
            flex-direction: column;
            gap: 16px;
            box-shadow: 0 12px 32px rgba(0, 0, 0, 0.3);
        }

        .hero-top-row {
            display: flex;
            align-items: center;
            justify-content: space-between;
            gap: 20px;
            flex-wrap: wrap;
        }

        .hero-heading h1 {
            font-size: 1.55rem;
            font-weight: 800;
            letter-spacing: -0.5px;
            color: #fff;
        }

        .hero-heading h1 span {
            color: var(--gold);
        }

        .hero-heading p {
            font-size: 0.88rem;
            color: var(--text-secondary);
            margin-top: 3px;
        }

        .search-wrap {
            flex: 1;
            min-width: 280px;
            max-width: 520px;
            position: relative;
        }

        .search-icon {
            position: absolute;
            left: 16px;
            top: 50%;
            transform: translateY(-50%);
            color: var(--text-muted);
            font-size: 1rem;
            pointer-events: none;
        }

        #search-input {
            width: 100%;
            padding: 13px 42px 13px 44px;
            border-radius: 13px;
            background: rgba(9, 11, 16, 0.75);
            border: 1px solid var(--border-strong);
            color: #fff;
            font-family: inherit;
            font-size: 0.95rem;
            outline: none;
            transition: all 0.2s ease;
        }

        #search-input:focus {
            border-color: var(--gold);
            box-shadow: 0 0 0 3px rgba(255, 204, 51, 0.16);
            background: #0b0e16;
        }

        .clear-search {
            position: absolute;
            right: 12px;
            top: 50%;
            transform: translateY(-50%);
            background: rgba(255, 255, 255, 0.08);
            border: none;
            color: var(--text-secondary);
            width: 24px;
            height: 24px;
            border-radius: 50%;
            cursor: pointer;
            display: none;
            align-items: center;
            justify-content: center;
            font-size: 0.8rem;
        }

        .filters-row {
            display: flex;
            align-items: center;
            justify-content: space-between;
            gap: 14px;
            flex-wrap: wrap;
            padding-top: 4px;
            border-top: 1px solid var(--border);
        }

        .quick-pills {
            display: flex;
            align-items: center;
            gap: 8px;
            flex-wrap: wrap;
        }

        .q-pill {
            background: rgba(255, 255, 255, 0.04);
            border: 1px solid var(--border);
            color: var(--text-secondary);
            font-family: inherit;
            font-size: 0.81rem;
            font-weight: 700;
            padding: 7px 13px;
            border-radius: 9px;
            cursor: pointer;
            transition: all 0.18s ease;
            display: inline-flex;
            align-items: center;
            gap: 6px;
        }

        .q-pill:hover {
            border-color: rgba(255, 255, 255, 0.22);
            color: #fff;
        }

        .q-pill.active {
            background: var(--gold);
            color: #151000;
            border-color: var(--gold);
            box-shadow: 0 4px 14px rgba(255, 204, 51, 0.28);
        }

        .select-group {
            display: flex;
            align-items: center;
            gap: 9px;
            flex-wrap: wrap;
        }

        .filter-select {
            background: rgba(9, 11, 16, 0.8);
            color: var(--text-primary);
            border: 1px solid var(--border-strong);
            padding: 8px 12px;
            border-radius: 9px;
            font-family: inherit;
            font-size: 0.82rem;
            font-weight: 600;
            outline: none;
            cursor: pointer;
        }

        .filter-select:focus {
            border-color: var(--cyan);
        }

        /* A-Z Bar */
        .az-bar {
            display: flex;
            flex-wrap: wrap;
            gap: 5px;
            justify-content: center;
            margin-bottom: 16px;
        }

        .az-btn {
            background: var(--card-bg);
            border: 1px solid var(--border);
            color: var(--text-secondary);
            font-family: 'JetBrains Mono', monospace;
            font-size: 0.78rem;
            font-weight: 700;
            min-width: 33px;
            height: 31px;
            padding: 0 8px;
            border-radius: 7px;
            cursor: pointer;
            transition: all 0.16s ease;
        }

        .az-btn:hover {
            color: #fff;
            border-color: var(--cyan);
        }

        .az-btn.active {
            background: var(--cyan);
            color: #041218;
            border-color: var(--cyan);
            box-shadow: 0 0 12px var(--cyan-glow);
        }

        .results-bar {
            display: flex;
            align-items: center;
            justify-content: space-between;
            margin-bottom: 16px;
            color: var(--text-secondary);
            font-size: 0.86rem;
            padding: 0 4px;
        }

        .results-bar strong {
            color: var(--gold);
        }

        /* ================= 16:9 GAME CARDS GRID ================= */
        .games-grid {
            display: grid;
            grid-template-columns: repeat(auto-fill, minmax(305px, 1fr));
            gap: 20px;
        }

        .game-card {
            background: var(--card-bg);
            border: 1px solid var(--border);
            border-radius: var(--radius-lg);
            overflow: hidden;
            display: flex;
            flex-direction: column;
            cursor: pointer;
            transition: transform 0.22s ease, border-color 0.22s ease, box-shadow 0.22s ease, background 0.22s ease;
            position: relative;
        }

        .game-card:hover {
            transform: translateY(-5px);
            background: var(--card-hover);
            border-color: rgba(255, 204, 51, 0.55);
            box-shadow: 0 16px 36px rgba(0, 0, 0, 0.55), 0 0 22px rgba(255, 204, 51, 0.14);
        }

        /* 16:9 Stage */
        .card-stage {
            width: 100%;
            aspect-ratio: 16 / 9;
            position: relative;
            overflow: hidden;
            background: #0a0c12;
            border-bottom: 1px solid var(--border);
        }

        .card-banner {
            width: 100%;
            height: 100%;
            object-fit: cover;
            display: block;
            transition: transform 0.35s ease;
        }

        .game-card:hover .card-banner {
            transform: scale(1.04);
        }

        /* Dual-layer 16:9 presentation when only portrait cover is available */
        .card-blur-bg {
            position: absolute;
            inset: -16px;
            background-size: cover;
            background-position: center;
            filter: blur(16px) saturate(1.35) brightness(0.45);
            transform: scale(1.12);
        }

        .card-contain-img {
            position: relative;
            z-index: 1;
            width: 100%;
            height: 100%;
            object-fit: contain;
            padding: 6px;
            filter: drop-shadow(0 8px 18px rgba(0, 0, 0, 0.7));
            transition: transform 0.3s ease;
        }

        .game-card:hover .card-contain-img {
            transform: scale(1.04);
        }

        .card-stage::after {
            content: '';
            position: absolute;
            inset: 0;
            background: linear-gradient(180deg, rgba(8, 10, 16, 0.38) 0%, transparent 36%, transparent 62%, rgba(15, 18, 28, 0.85) 100%);
            pointer-events: none;
            z-index: 2;
        }

        .stage-badge-tl {
            position: absolute;
            top: 10px;
            left: 10px;
            z-index: 3;
            font-size: 0.68rem;
            font-weight: 800;
            letter-spacing: 0.6px;
            padding: 4px 9px;
            border-radius: 6px;
            text-transform: uppercase;
            box-shadow: 0 4px 12px rgba(0, 0, 0, 0.45);
        }

        .badge-base { background: #1fba66; color: #04180d; }
        .badge-sw2 { background: var(--red); color: #fff; }
        .badge-mod { background: var(--gold); color: #1a1300; }
        .badge-upd { background: var(--cyan); color: #03161c; }
        .badge-dlc { background: var(--purple); color: #fff; }

        .stage-badge-tr {
            position: absolute;
            top: 10px;
            right: 10px;
            z-index: 3;
            font-family: 'JetBrains Mono', monospace;
            font-size: 0.68rem;
            font-weight: 700;
            padding: 4px 8px;
            border-radius: 6px;
            background: rgba(9, 11, 16, 0.82);
            backdrop-filter: blur(6px);
            color: var(--text-primary);
            border: 1px solid rgba(255, 255, 255, 0.14);
        }

        .stage-badge-tr.is-new {
            background: rgba(255, 204, 51, 0.92);
            color: #161000;
            border-color: var(--gold);
            font-family: 'Plus Jakarta Sans', sans-serif;
            font-weight: 800;
        }

        /* Card Body */
        .card-body {
            padding: 14px 16px 16px;
            display: flex;
            flex-direction: column;
            flex: 1;
            gap: 10px;
        }

        .card-tags {
            display: flex;
            flex-wrap: wrap;
            gap: 6px;
            align-items: center;
        }

        .tag-chip {
            font-size: 0.71rem;
            font-weight: 700;
            padding: 3px 8px;
            border-radius: 6px;
            display: inline-flex;
            align-items: center;
            gap: 4px;
            white-space: nowrap;
        }

        .chip-console {
            background: rgba(0, 210, 247, 0.12);
            color: var(--cyan);
            border: 1px solid rgba(0, 210, 247, 0.25);
        }

        .chip-console.sw2 {
            background: var(--red-dim);
            color: #ff7682;
            border-color: rgba(255, 69, 84, 0.35);
        }

        .chip-genre {
            background: rgba(255, 255, 255, 0.05);
            color: var(--text-secondary);
            border: 1px solid rgba(255, 255, 255, 0.07);
        }

        .chip-upd {
            background: rgba(0, 210, 247, 0.15);
            color: #5ce1fa;
            border: 1px solid rgba(0, 210, 247, 0.32);
        }

        .chip-dlc {
            background: var(--purple-dim);
            color: #c997f7;
            border: 1px solid rgba(165, 94, 234, 0.35);
        }

        .card-title {
            font-size: 1.03rem;
            font-weight: 800;
            color: #fff;
            line-height: 1.3;
            display: -webkit-box;
            -webkit-line-clamp: 2;
            -webkit-box-orient: vertical;
            overflow: hidden;
            min-height: 2.6em;
        }

        .card-footer {
            margin-top: auto;
            display: flex;
            flex-direction: column;
            gap: 10px;
        }

        .card-specs {
            display: flex;
            align-items: center;
            justify-content: space-between;
            font-family: 'JetBrains Mono', monospace;
            font-size: 0.77rem;
            padding-top: 8px;
            border-top: 1px solid rgba(255, 255, 255, 0.06);
        }

        .spec-left {
            color: var(--text-muted);
        }

        .spec-size {
            color: var(--cyan);
            font-weight: 700;
        }

        .btn-card-ficha {
            width: 100%;
            padding: 10px 14px;
            border-radius: 10px;
            background: rgba(255, 255, 255, 0.04);
            border: 1px solid var(--border-strong);
            color: var(--text-primary);
            font-family: inherit;
            font-size: 0.83rem;
            font-weight: 700;
            display: inline-flex;
            align-items: center;
            justify-content: center;
            gap: 8px;
            cursor: pointer;
            transition: all 0.2s ease;
        }

        .game-card:hover .btn-card-ficha {
            background: linear-gradient(135deg, rgba(255, 204, 51, 0.18), rgba(0, 210, 247, 0.12));
            border-color: rgba(255, 204, 51, 0.55);
            color: var(--gold);
        }

        .load-more-wrap {
            margin-top: 32px;
            display: flex;
            justify-content: center;
        }

        .btn-load-more {
            background: var(--card-bg);
            border: 1px solid var(--gold);
            color: var(--gold);
            font-family: inherit;
            font-size: 0.92rem;
            font-weight: 800;
            padding: 13px 32px;
            border-radius: 12px;
            cursor: pointer;
            transition: all 0.2s ease;
        }

        .btn-load-more:hover {
            background: var(--gold);
            color: #161000;
            box-shadow: 0 0 22px var(--gold-glow);
        }

        /* ================= SHOWCASE SECTIONS (OS, APP, TUTORIALES) ================= */
        .showcase-hero {
            background: linear-gradient(135deg, rgba(25, 30, 46, 0.95), rgba(14, 17, 27, 0.96));
            border: 1px solid rgba(255, 204, 51, 0.28);
            border-radius: 22px;
            padding: 36px;
            margin-bottom: 26px;
            position: relative;
            overflow: hidden;
            box-shadow: 0 20px 50px rgba(0, 0, 0, 0.45);
        }

        .showcase-hero.cyan-accent {
            border-color: rgba(0, 210, 247, 0.3);
        }

        .showcase-tag {
            display: inline-flex;
            align-items: center;
            gap: 7px;
            font-size: 0.75rem;
            font-weight: 800;
            letter-spacing: 1.4px;
            text-transform: uppercase;
            padding: 5px 12px;
            border-radius: 999px;
            background: var(--gold-dim);
            color: var(--gold);
            border: 1px solid rgba(255, 204, 51, 0.35);
            margin-bottom: 14px;
        }

        .showcase-tag.cyan {
            background: var(--cyan-dim);
            color: var(--cyan);
            border-color: rgba(0, 210, 247, 0.35);
        }

        .showcase-hero h2 {
            font-size: 2.1rem;
            font-weight: 800;
            letter-spacing: -0.7px;
            margin-bottom: 10px;
            color: #fff;
        }

        .showcase-hero p.lead {
            font-size: 1.02rem;
            color: var(--text-secondary);
            max-width: 780px;
            margin-bottom: 24px;
        }

        .hero-cta-row {
            display: flex;
            flex-wrap: wrap;
            gap: 12px;
        }

        .btn-primary-gold {
            background: var(--gold);
            color: #161100;
            border: none;
            padding: 13px 24px;
            border-radius: 12px;
            font-family: inherit;
            font-size: 0.92rem;
            font-weight: 800;
            cursor: pointer;
            display: inline-flex;
            align-items: center;
            gap: 9px;
            text-decoration: none;
            transition: all 0.2s ease;
            box-shadow: 0 6px 20px rgba(255, 204, 51, 0.25);
        }

        .btn-primary-gold:hover {
            transform: translateY(-2px);
            box-shadow: 0 10px 26px var(--gold-glow);
        }

        .btn-primary-cyan {
            background: var(--cyan);
            color: #04131a;
            border: none;
            padding: 13px 24px;
            border-radius: 12px;
            font-family: inherit;
            font-size: 0.92rem;
            font-weight: 800;
            cursor: pointer;
            display: inline-flex;
            align-items: center;
            gap: 9px;
            text-decoration: none;
            transition: all 0.2s ease;
            box-shadow: 0 6px 20px rgba(0, 210, 247, 0.25);
        }

        .btn-primary-cyan:hover {
            transform: translateY(-2px);
            box-shadow: 0 10px 26px var(--cyan-glow);
        }

        .btn-secondary-dark {
            background: rgba(255, 255, 255, 0.06);
            color: #fff;
            border: 1px solid var(--border-strong);
            padding: 13px 22px;
            border-radius: 12px;
            font-family: inherit;
            font-size: 0.9rem;
            font-weight: 700;
            cursor: pointer;
            display: inline-flex;
            align-items: center;
            gap: 8px;
            text-decoration: none;
            transition: all 0.2s ease;
        }

        .btn-secondary-dark:hover {
            border-color: var(--gold);
            color: var(--gold);
        }

        .feature-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
            gap: 18px;
            margin-bottom: 26px;
        }

        .feature-card {
            background: var(--card-bg);
            border: 1px solid var(--border);
            border-radius: var(--radius-lg);
            padding: 22px;
            display: flex;
            flex-direction: column;
            gap: 10px;
        }

        .feature-icon {
            width: 44px;
            height: 44px;
            border-radius: 11px;
            background: var(--gold-dim);
            color: var(--gold);
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 1.3rem;
        }

        .feature-icon.cyan {
            background: var(--cyan-dim);
            color: var(--cyan);
        }

        .feature-card h3 {
            font-size: 1.06rem;
            font-weight: 800;
            color: #fff;
        }

        .feature-card p {
            font-size: 0.88rem;
            color: var(--text-secondary);
            flex: 1;
        }

        .dl-cards-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(310px, 1fr));
            gap: 18px;
        }

        .dl-box {
            background: linear-gradient(180deg, var(--card-bg), #131723);
            border: 1px solid var(--border-strong);
            border-radius: var(--radius-lg);
            padding: 22px;
            display: flex;
            flex-direction: column;
            gap: 12px;
        }

        .dl-box-top {
            display: flex;
            align-items: center;
            justify-content: space-between;
            gap: 10px;
        }

        .dl-version {
            font-family: 'JetBrains Mono', monospace;
            font-size: 0.74rem;
            padding: 3px 9px;
            border-radius: 6px;
            background: var(--cyan-dim);
            color: var(--cyan);
            font-weight: 700;
        }

        /* ================= YOUTUBE TUTORIALS GRID ================= */
        .yt-grid {
            display: grid;
            grid-template-columns: repeat(auto-fill, minmax(310px, 1fr));
            gap: 20px;
        }

        .yt-card {
            background: var(--card-bg);
            border: 1px solid var(--border);
            border-radius: var(--radius-lg);
            overflow: hidden;
            cursor: pointer;
            display: flex;
            flex-direction: column;
            transition: all 0.22s ease;
        }

        .yt-card:hover {
            transform: translateY(-5px);
            border-color: var(--red);
            box-shadow: 0 16px 34px rgba(0, 0, 0, 0.5), 0 0 20px rgba(255, 69, 84, 0.16);
        }

        .yt-thumb-wrap {
            width: 100%;
            aspect-ratio: 16 / 9;
            position: relative;
            background: #080a0f;
            overflow: hidden;
        }

        .yt-thumb-wrap img {
            width: 100%;
            height: 100%;
            object-fit: cover;
            display: block;
            transition: transform 0.3s ease;
        }

        .yt-card:hover .yt-thumb-wrap img {
            transform: scale(1.05);
        }

        .yt-play-badge {
            position: absolute;
            inset: 0;
            display: flex;
            align-items: center;
            justify-content: center;
            background: rgba(0, 0, 0, 0.28);
            transition: background 0.2s ease;
        }

        .yt-play-circle {
            width: 54px;
            height: 54px;
            border-radius: 50%;
            background: rgba(255, 69, 84, 0.92);
            color: #fff;
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 1.25rem;
            box-shadow: 0 6px 20px rgba(255, 69, 84, 0.5);
            transition: transform 0.2s ease;
        }

        .yt-card:hover .yt-play-circle {
            transform: scale(1.1);
        }

        .yt-body {
            padding: 15px 16px 17px;
            display: flex;
            flex-direction: column;
            gap: 8px;
            flex: 1;
        }

        .yt-meta {
            display: flex;
            align-items: center;
            justify-content: space-between;
            font-size: 0.74rem;
            color: var(--text-muted);
        }

        .yt-tag {
            background: var(--gold-dim);
            color: var(--gold);
            padding: 3px 8px;
            border-radius: 6px;
            font-weight: 700;
        }

        .yt-title {
            font-size: 0.98rem;
            font-weight: 800;
            color: #fff;
            line-height: 1.35;
        }

        /* ================= FICHA DEL JUEGO MODAL ================= */
        .modal-backdrop {
            display: none;
            position: fixed;
            inset: 0;
            z-index: 2000;
            background: rgba(5, 7, 12, 0.86);
            backdrop-filter: blur(10px);
            -webkit-backdrop-filter: blur(10px);
            align-items: center;
            justify-content: center;
            padding: 20px;
            overflow-y: auto;
        }

        .modal-backdrop.open {
            display: flex;
        }

        .ficha-dialog {
            background: #10131e;
            border: 1px solid rgba(255, 204, 51, 0.35);
            border-radius: 22px;
            width: 100%;
            max-width: 820px;
            max-height: 90vh;
            overflow-y: auto;
            position: relative;
            box-shadow: 0 28px 70px rgba(0, 0, 0, 0.78), 0 0 40px rgba(0, 210, 247, 0.1);
            animation: modalPop 0.2s ease;
        }

        @keyframes modalPop {
            from { opacity: 0; transform: scale(0.97) translateY(8px); }
            to { opacity: 1; transform: scale(1) translateY(0); }
        }

        .modal-close {
            position: absolute;
            top: 16px;
            right: 16px;
            z-index: 10;
            width: 38px;
            height: 38px;
            border-radius: 50%;
            background: rgba(9, 11, 16, 0.78);
            border: 1px solid rgba(255, 255, 255, 0.18);
            color: #fff;
            font-size: 1.2rem;
            cursor: pointer;
            display: flex;
            align-items: center;
            justify-content: center;
            transition: all 0.18s ease;
        }

        .modal-close:hover {
            background: var(--red);
            border-color: var(--red);
        }

        .ficha-hero {
            position: relative;
            height: 220px;
            overflow: hidden;
            background: #080a10;
        }

        .ficha-hero-bg {
            position: absolute;
            inset: 0;
            background-size: cover;
            background-position: center;
            filter: blur(4px) brightness(0.62);
            transform: scale(1.05);
        }

        .ficha-hero::after {
            content: '';
            position: absolute;
            inset: 0;
            background: linear-gradient(180deg, rgba(16, 19, 30, 0.15) 0%, rgba(16, 19, 30, 0.75) 68%, #10131e 100%);
        }

        .ficha-header-row {
            position: relative;
            z-index: 3;
            margin-top: -86px;
            padding: 0 28px 18px;
            display: flex;
            align-items: flex-end;
            gap: 20px;
            flex-wrap: wrap;
        }

        .ficha-avatar {
            width: 122px;
            height: 122px;
            border-radius: 18px;
            object-fit: cover;
            background: #0a0c12;
            border: 2px solid rgba(255, 204, 51, 0.6);
            box-shadow: 0 12px 28px rgba(0, 0, 0, 0.7);
            flex-shrink: 0;
        }

        .ficha-title-block {
            flex: 1;
            min-width: 220px;
        }

        .ficha-title-block h2 {
            font-size: 1.65rem;
            font-weight: 800;
            color: #fff;
            letter-spacing: -0.5px;
            margin-bottom: 10px;
            text-shadow: 0 2px 10px rgba(0, 0, 0, 0.8);
        }

        .ficha-pills {
            display: flex;
            flex-wrap: wrap;
            gap: 7px;
            align-items: center;
        }

        .f-pill {
            font-family: 'JetBrains Mono', monospace;
            font-size: 0.76rem;
            font-weight: 700;
            padding: 4px 10px;
            border-radius: 7px;
            background: rgba(255, 255, 255, 0.06);
            border: 1px solid var(--border-strong);
            color: var(--text-primary);
        }

        .f-pill.base {
            background: #1fba66;
            color: #04180d;
            border-color: #1fba66;
            font-family: 'Plus Jakarta Sans', sans-serif;
            font-weight: 800;
        }

        .f-pill.size {
            background: var(--cyan-dim);
            color: var(--cyan);
            border-color: rgba(0, 210, 247, 0.35);
        }

        .f-pill.gold {
            background: var(--gold-dim);
            color: var(--gold);
            border-color: rgba(255, 204, 51, 0.35);
        }

        .ficha-body {
            padding: 4px 28px 28px;
            display: flex;
            flex-direction: column;
            gap: 18px;
        }

        .meta-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(165px, 1fr));
            gap: 12px;
            background: rgba(255, 255, 255, 0.025);
            border: 1px solid var(--border);
            border-radius: 14px;
            padding: 15px 18px;
        }

        .meta-item span.lbl {
            display: block;
            font-size: 0.74rem;
            color: var(--text-muted);
            margin-bottom: 2px;
        }

        .meta-item span.val {
            font-size: 0.88rem;
            font-weight: 700;
            color: #fff;
        }

        .meta-item span.val.accent {
            color: var(--cyan);
        }

        .tid-bar {
            display: flex;
            align-items: center;
            gap: 10px;
            flex-wrap: wrap;
            font-size: 0.83rem;
            color: var(--text-secondary);
        }

        .tid-code {
            font-family: 'JetBrains Mono', monospace;
            background: rgba(0, 210, 247, 0.1);
            color: var(--cyan);
            border: 1px solid rgba(0, 210, 247, 0.28);
            padding: 5px 11px;
            border-radius: 8px;
            font-weight: 700;
            letter-spacing: 0.5px;
        }

        .btn-copy-tid {
            background: rgba(255, 255, 255, 0.06);
            border: 1px solid var(--border-strong);
            color: var(--text-primary);
            padding: 5px 11px;
            border-radius: 8px;
            font-family: inherit;
            font-size: 0.78rem;
            font-weight: 700;
            cursor: pointer;
            transition: all 0.16s ease;
        }

        .btn-copy-tid:hover {
            border-color: var(--gold);
            color: var(--gold);
        }

        .notes-alert {
            background: rgba(255, 204, 51, 0.08);
            border: 1px solid rgba(255, 204, 51, 0.32);
            border-left: 4px solid var(--gold);
            border-radius: 11px;
            padding: 13px 16px;
            font-size: 0.85rem;
            color: #eceff7;
            white-space: pre-line;
            line-height: 1.55;
        }

        /* Paquete de Descargas Box */
        .pack-container {
            background: #0c0f18;
            border: 1px solid rgba(0, 210, 247, 0.24);
            border-radius: 16px;
            padding: 18px 20px;
            display: flex;
            flex-direction: column;
            gap: 14px;
        }

        .pack-header {
            display: flex;
            align-items: center;
            justify-content: space-between;
            gap: 14px;
            flex-wrap: wrap;
            padding-bottom: 12px;
            border-bottom: 1px solid var(--border);
        }

        .pack-header-left {
            display: flex;
            align-items: center;
            gap: 12px;
        }

        .pack-icon {
            width: 40px;
            height: 40px;
            border-radius: 10px;
            background: var(--cyan-dim);
            color: var(--cyan);
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 1.15rem;
            border: 1px solid rgba(0, 210, 247, 0.3);
        }

        .pack-title-grp h3 {
            font-size: 1.02rem;
            font-weight: 800;
            color: #fff;
        }

        .pack-title-grp p {
            font-size: 0.79rem;
            color: var(--text-muted);
        }

        .pack-header-right {
            display: flex;
            align-items: center;
            gap: 9px;
            flex-wrap: wrap;
        }

        .btn-tg-all {
            background: linear-gradient(135deg, var(--gold), #ffaa00);
            color: #161000;
            text-decoration: none;
            font-size: 0.84rem;
            font-weight: 800;
            padding: 9px 16px;
            border-radius: 10px;
            display: inline-flex;
            align-items: center;
            gap: 7px;
            box-shadow: 0 4px 16px rgba(255, 204, 51, 0.3);
            transition: all 0.18s ease;
        }

        .btn-tg-all:hover {
            transform: translateY(-1px);
            box-shadow: 0 8px 22px var(--gold-glow);
        }

        .pack-rows {
            display: flex;
            flex-direction: column;
            gap: 10px;
        }

        .pack-row {
            background: #141826;
            border: 1px solid var(--border);
            border-left: 4px solid var(--green);
            border-radius: 12px;
            padding: 13px 16px;
            display: flex;
            align-items: center;
            justify-content: space-between;
            gap: 14px;
            flex-wrap: wrap;
        }

        .pack-row.kind-UPDATE {
            border-left-color: var(--cyan);
        }

        .pack-row.kind-DLC {
            border-left-color: var(--purple);
        }

        .pack-row-info {
            display: flex;
            flex-direction: column;
            gap: 4px;
        }

        .pack-row-top {
            display: flex;
            align-items: center;
            gap: 8px;
            flex-wrap: wrap;
        }

        .row-badge {
            font-size: 0.67rem;
            font-weight: 800;
            padding: 3px 8px;
            border-radius: 5px;
            text-transform: uppercase;
            background: var(--green-dim);
            color: #58e698;
        }

        .kind-UPDATE .row-badge {
            background: var(--cyan-dim);
            color: var(--cyan);
        }

        .kind-DLC .row-badge {
            background: var(--purple-dim);
            color: #c997f7;
        }

        .row-name {
            font-size: 0.92rem;
            font-weight: 700;
            color: #fff;
        }

        .row-sub {
            font-family: 'JetBrains Mono', monospace;
            font-size: 0.78rem;
            color: var(--text-secondary);
        }

        .row-sub strong {
            color: var(--cyan);
        }

        .btn-row-tg {
            background: rgba(0, 210, 247, 0.14);
            color: var(--cyan);
            border: 1px solid rgba(0, 210, 247, 0.35);
            text-decoration: none;
            font-size: 0.81rem;
            font-weight: 800;
            padding: 8px 14px;
            border-radius: 9px;
            display: inline-flex;
            align-items: center;
            gap: 6px;
            transition: all 0.18s ease;
            white-space: nowrap;
        }

        .btn-row-tg:hover {
            background: var(--cyan);
            color: #04131a;
        }

        .goonies-tip {
            font-size: 0.8rem;
            color: var(--text-muted);
            text-align: center;
            padding-top: 4px;
        }

        .goonies-tip strong {
            color: var(--gold);
        }

        /* ================= CONSTRUCTION & VIDEO MODALS ================= */
        .small-dialog {
            background: #121624;
            border: 1px solid var(--gold);
            border-radius: 20px;
            max-width: 480px;
            width: 100%;
            padding: 30px 26px;
            text-align: center;
            position: relative;
            box-shadow: 0 25px 60px rgba(0, 0, 0, 0.8), 0 0 30px rgba(255, 204, 51, 0.16);
            animation: modalPop 0.2s ease;
        }

        .const-icon {
            width: 62px;
            height: 62px;
            border-radius: 16px;
            background: var(--gold-dim);
            color: var(--gold);
            border: 1px solid rgba(255, 204, 51, 0.4);
            font-size: 1.8rem;
            display: flex;
            align-items: center;
            justify-content: center;
            margin: 0 auto 16px;
        }

        .small-dialog h3 {
            font-size: 1.25rem;
            font-weight: 800;
            color: #fff;
            margin-bottom: 10px;
        }

        .small-dialog p {
            font-size: 0.96rem;
            color: var(--text-secondary);
            line-height: 1.55;
            margin-bottom: 22px;
        }

        .video-dialog {
            background: #0d101a;
            border: 1px solid rgba(255, 69, 84, 0.45);
            border-radius: 18px;
            max-width: 920px;
            width: 100%;
            overflow: hidden;
            position: relative;
            box-shadow: 0 25px 70px rgba(0, 0, 0, 0.85);
        }

        .video-frame-wrap {
            width: 100%;
            aspect-ratio: 16 / 9;
            background: #000;
        }

        .video-frame-wrap iframe {
            width: 100%;
            height: 100%;
            border: 0;
        }

        .video-dialog-bar {
            padding: 14px 20px;
            display: flex;
            align-items: center;
            justify-content: space-between;
            gap: 14px;
            flex-wrap: wrap;
        }

        footer {
            text-align: center;
            padding: 26px 20px 40px;
            color: var(--text-muted);
            font-size: 0.82rem;
            border-top: 1px solid var(--border);
        }

        footer a {
            color: var(--gold);
            text-decoration: none;
            font-weight: 700;
        }

        @media (max-width: 860px) {
            .nav-inner { padding: 12px 16px; }
            .container { padding: 16px 14px 50px; }
            .games-grid { grid-template-columns: repeat(auto-fill, minmax(260px, 1fr)); gap: 14px; }
            .ficha-header-row { padding: 0 18px 14px; margin-top: -65px; }
            .ficha-avatar { width: 92px; height: 92px; }
            .ficha-body { padding: 4px 18px 22px; }
            .showcase-hero { padding: 24px 20px; }
            .showcase-hero h2 { font-size: 1.6rem; }
        }
    </style>
</head>
<body>

    <!-- ================= NAVBAR ================= -->
    <nav class="navbar">
        <div class="nav-inner">
            <a class="brand" onclick="switchTab('catalogo')">
                <img src="__LOGO_SRC__" alt="The Goonies Logo" class="brand-logo">
                <div class="brand-titles">
                    <div class="brand-name">THE <span class="gold">GOONIES</span></div>
                    <div class="brand-sub">Switch ES • Hub Oficial</div>
                </div>
            </a>

            <div class="nav-tabs" role="tablist">
                <button class="nav-tab active" data-tab="catalogo" onclick="switchTab('catalogo')">
                    🎮 Catálogo <span class="nav-count" id="nav-total-badge">0</span>
                </button>
                <button class="nav-tab" data-tab="os" onclick="switchTab('os')">
                    📦 The Goonies OS
                </button>
                <button class="nav-tab" data-tab="app" onclick="switchTab('app')">
                    📱 The Goonies App
                </button>
                <button class="nav-tab" data-tab="tutoriales" onclick="switchTab('tutoriales')">
                    📺 Tutoriales
                </button>
            </div>

            <div class="nav-actions">
                <a href="https://t.me/+4xc56RbThMg2YjVk" target="_blank" rel="noopener" class="btn-pill btn-tg-nav" onclick="if(typeof gtag==='function')gtag('event','click_grupo_telegram');">
                    ✈️ Telegram
                </a>
                <a href="https://ko-fi.com/goodmanbcn" target="_blank" rel="noopener" class="btn-pill btn-coffee-nav">
                    ☕ Apoyar
                </a>
            </div>
        </div>
    </nav>

    <main class="container">

        <!-- ================= VIEW 1: CATÁLOGO ================= -->
        <section id="view-catalogo" class="view-section active">
            <div class="catalog-hero">
                <div class="hero-top-row">
                    <div class="hero-heading">
                        <h1>Biblioteca de Juegos <span>The Goonies</span></h1>
                        <p>Catálogo completo actualizado automáticamente desde nuestra comunidad de Telegram Switch ES</p>
                    </div>
                    <div class="search-wrap">
                        <span class="search-icon">🔍</span>
                        <input type="text" id="search-input" placeholder="Buscar por título, género, editor o TitleID (0100...)...">
                        <button class="clear-search" id="clear-search" onclick="clearSearch()" title="Limpiar">✕</button>
                    </div>
                </div>

                <div class="filters-row">
                    <div class="quick-pills" id="quick-pills">
                        <button class="q-pill active" data-q="ALL" onclick="setQuickFilter('ALL', this)">🔥 Todos</button>
                        <button class="q-pill" data-q="NEW" onclick="setQuickFilter('NEW', this)">✨ Novedades</button>
                        <button class="q-pill" data-q="SW1" onclick="setQuickFilter('SW1', this)">🕹️ Switch 1</button>
                        <button class="q-pill" data-q="SW2" onclick="setQuickFilter('SW2', this)">⚡ Switch 2 / Ports</button>
                        <button class="q-pill" data-q="MOD" onclick="setQuickFilter('MOD', this)">🛠️ Mods & Packs</button>
                        <button class="q-pill" data-q="UPD" onclick="setQuickFilter('UPD', this)">🔄 Con Update</button>
                        <button class="q-pill" data-q="DLC" onclick="setQuickFilter('DLC', this)">🧩 Con DLC</button>
                    </div>

                    <div class="select-group">
                        <select id="genre-select" class="filter-select" onchange="applyCatalogFilters()">
                            <option value="">Todos los géneros</option>
                        </select>
                        <select id="format-select" class="filter-select" onchange="applyCatalogFilters()">
                            <option value="">Formato: Todos</option>
                            <option value="NSZ">NSZ</option>
                            <option value="NSP">NSP</option>
                            <option value="XCI">XCI</option>
                        </select>
                        <select id="sort-select" class="filter-select" onchange="applyCatalogFilters()">
                            <option value="date_desc">Orden: Más recientes</option>
                            <option value="title_asc">Orden: A – Z</option>
                            <option value="size_desc">Orden: Mayor tamaño</option>
                            <option value="size_asc">Orden: Menor tamaño</option>
                        </select>
                    </div>
                </div>
            </div>

            <div class="az-bar" id="az-bar"></div>

            <div class="results-bar">
                <div id="results-counter">Cargando catálogo...</div>
                <div id="active-filter-hint"></div>
            </div>

            <div class="games-grid" id="games-grid"></div>

            <div class="load-more-wrap" id="load-more-wrap" style="display:none;">
                <button class="btn-load-more" onclick="loadMoreCards()">Mostrar más juegos ↓</button>
            </div>
        </section>

        <!-- ================= VIEW 2: PACK THE GOONIES OS ================= -->
        <section id="view-os" class="view-section">
            <div class="showcase-hero">
                <div class="showcase-tag">🏴‍☠️ Custom Firmware Oficial</div>
                <h2>Pack The Goonies OS CFW</h2>
                <p class="lead">
                    El pack de Custom Firmware limpio, ligero y preconfigurado por <strong>GoodmanBCN</strong> para sacar el máximo partido a tu Nintendo Switch con total estabilidad y protección anti-baneo activa desde el primer arranque.
                </p>
                <div class="hero-cta-row">
                    <button class="btn-primary-gold" onclick="openConstructionModal('Pack The Goonies OS CFW')">
                        ⬇️ Descargar Pack The Goonies OS
                    </button>
                    <button class="btn-secondary-dark" onclick="openConstructionModal('The Goonies Pack Builder')">
                        🛠️ The Goonies Pack Builder
                    </button>
                    <button class="btn-secondary-dark" onclick="switchTab('tutoriales')">
                        📺 Ver Guía de Instalación
                    </button>
                </div>
            </div>

            <div class="feature-grid">
                <div class="feature-card">
                    <div class="feature-icon">🛡️</div>
                    <h3>Protección Anti-Baneo DNS MITM</h3>
                    <p>Configuración lista para bloquear telemetría y servidores de Nintendo en emuMMC manteniendo tus servicios homebrew y red local al 100%.</p>
                </div>
                <div class="feature-card">
                    <div class="feature-icon">⚡</div>
                    <h3>Atmosphère + Hekate + Sys-Patch</h3>
                    <p>Integración limpia y optimizada para los firmwares más recientes (hasta 23.5.0+), con parches automáticos y arranque rápido sin módulos innecesarios.</p>
                </div>
                <div class="feature-card">
                    <div class="feature-icon">🧰</div>
                    <h3>Herramientas Esenciales Incluidas</h3>
                    <p>Incluye DBI en español, The Goonies App 3.0, JKSV para partidas guardadas y soporte completo para mandos Bluetooth y overclock seguro.</p>
                </div>
            </div>

            <div class="dl-cards-grid">
                <div class="dl-box">
                    <div class="dl-box-top">
                        <h3>📦 The Goonies OS — Edición Completa</h3>
                        <span class="dl-version">FW 23.5.0 Ready</span>
                    </div>
                    <p style="color:var(--text-secondary); font-size:0.88rem; flex:1;">
                        Pack todo-en-uno listo para descomprimir en la raíz de tu tarjeta microSD. Ideal tanto para instalaciones desde cero como para actualizar tu consola.
                    </p>
                    <button class="btn-primary-gold" style="justify-content:center;" onclick="openConstructionModal('Pack The Goonies OS — Edición Completa')">
                        ⬇️ Descargar Pack Completo (.ZIP)
                    </button>
                </div>

                <div class="dl-box">
                    <div class="dl-box-top">
                        <h3>🛠️ The Goonies Pack Builder</h3>
                        <span class="dl-version">Personalizable</span>
                    </div>
                    <p style="color:var(--text-secondary); font-size:0.88rem; flex:1;">
                        Construye tu propio pack de magia seleccionando exactamente qué aplicaciones homebrew, módulos sysmodule y overlays deseas incluir en tu SD.
                    </p>
                    <button class="btn-secondary-dark" style="justify-content:center;" onclick="openConstructionModal('The Goonies Pack Builder')">
                        ⬇️ Descargar Pack Builder
                    </button>
                </div>

                <div class="dl-box">
                    <div class="dl-box-top">
                        <h3>🔄 The Goonies OS Updater</h3>
                        <span class="dl-version">OTA Switch</span>
                    </div>
                    <p style="color:var(--text-secondary); font-size:0.88rem; flex:1;">
                        Utilidad para actualizar los archivos de The Goonies OS y el firmware directamente sin perder tus juegos, temas ni partidas guardadas.
                    </p>
                    <button class="btn-secondary-dark" style="justify-content:center;" onclick="openConstructionModal('The Goonies OS Updater')">
                        ⬇️ Descargar Updater
                    </button>
                </div>
            </div>
        </section>

        <!-- ================= VIEW 3: THE GOONIES APP ================= -->
        <section id="view-app" class="view-section">
            <div class="showcase-hero cyan-accent">
                <div class="showcase-tag cyan">📱 Homebrew Todo-en-Uno</div>
                <h2>The Goonies App 3.0</h2>
                <p class="lead">
                    La navaja suiza definitiva para Nintendo Switch desarrollada con interfaz nativa Borealis a 60 FPS: instalador de alta velocidad USB/MTP/Red, actualizador del sistema, gestor de partidas, trucos, forwarders y tienda de Ports.
                </p>
                <div class="hero-cta-row">
                    <button class="btn-primary-cyan" onclick="openConstructionModal('The Goonies App 3.0 (.NRO)')">
                        ⬇️ Descargar The Goonies App (.NRO)
                    </button>
                    <button class="btn-secondary-dark" onclick="openConstructionModal('Forwarder The Goonies App (.NSP)')">
                        📲 Descargar Forwarder Menú (.NSP)
                    </button>
                    <button class="btn-secondary-dark" onclick="openVideoModal('nLbyzvg7Zks', 'El TOUR definitivo por THE GOONIES APP en Switch')">
                        ▶️ Ver Tour en Vídeo
                    </button>
                </div>
            </div>

            <div class="feature-grid">
                <div class="feature-card">
                    <div class="feature-icon cyan">🚀</div>
                    <h3>Instalador Turbo Write-Behind</h3>
                    <p>Instala NSP, NSZ, XCI y XCZ por USB, MTP o red local superponiendo descompresión y escritura en doble búfer para aprovechar la velocidad máxima de tu SD/NAND.</p>
                </div>
                <div class="feature-card">
                    <div class="feature-icon cyan">🕹️</div>
                    <h3>The Goonies Ports & Forwarders</h3>
                    <p>Descarga e instala ports nativos directamente en tu consola y crea accesos directos (Forwarders) en el menú HOME de Switch en segundos sin usar PC.</p>
                </div>
                <div class="feature-card">
                    <div class="feature-icon cyan">💾</div>
                    <h3>Saves, Trucos (Cheats) & OTA</h3>
                    <p>Haz copias de seguridad de tus partidas guardadas, descarga trucos actualizados para tus títulos instalados y mantén The Goonies OS siempre al día.</p>
                </div>
            </div>

            <div class="dl-cards-grid">
                <div class="dl-box">
                    <div class="dl-box-top">
                        <h3>📱 The Goonies App 3.0</h3>
                        <span class="dl-version">v3.0 • NRO</span>
                    </div>
                    <p style="color:var(--text-secondary); font-size:0.88rem; flex:1;">
                        Copia el archivo <code>.nro</code> dentro de la carpeta <code>/switch/TheGooniesApp/</code> de tu microSD y ábrelo desde el Homebrew Menu.
                    </p>
                    <button class="btn-primary-cyan" style="justify-content:center;" onclick="openConstructionModal('The Goonies App 3.0 (.NRO)')">
                        ⬇️ Descargar Aplicación (.NRO)
                    </button>
                </div>

                <div class="dl-box">
                    <div class="dl-box-top">
                        <h3>📲 Forwarder Menú HOME</h3>
                        <span class="dl-version">NSP Forwarder</span>
                    </div>
                    <p style="color:var(--text-secondary); font-size:0.88rem; flex:1;">
                        Acceso directo para lanzar The Goonies App con toda la memoria RAM (modo Applet Override) directamente desde el menú principal de la Switch.
                    </p>
                    <button class="btn-secondary-dark" style="justify-content:center;" onclick="openConstructionModal('Forwarder Menú HOME (.NSP)')">
                        ⬇️ Descargar Forwarder (.NSP)
                    </button>
                </div>

                <div class="dl-box">
                    <div class="dl-box-top">
                        <h3>💻 Cliente USB para PC</h3>
                        <span class="dl-version">Windows / Linux</span>
                    </div>
                    <p style="color:var(--text-secondary); font-size:0.88rem; flex:1;">
                        Envía tus backups NSZ/NSP/XCI desde el ordenador a The Goonies App por cable USB-C a máxima velocidad sin pasar archivos previos a la SD.
                    </p>
                    <button class="btn-secondary-dark" style="justify-content:center;" onclick="openConstructionModal('Cliente USB para PC')">
                        ⬇️ Descargar Cliente USB
                    </button>
                </div>
            </div>
        </section>

        <!-- ================= VIEW 4: TUTORIALES YOUTUBE ================= -->
        <section id="view-tutoriales" class="view-section">
            <div class="showcase-hero" style="border-color: rgba(255, 69, 84, 0.35); padding: 28px 32px;">
                <div class="hero-top-row">
                    <div>
                        <div class="showcase-tag" style="background:var(--red-dim); color:#ff7682; border-color:rgba(255,69,84,0.35);">
                            ▶️ Canal Oficial de YouTube
                        </div>
                        <h2 style="font-size:1.8rem; margin-bottom:6px;">Tutoriales GoodmanBCN</h2>
                        <p style="color:var(--text-secondary); font-size:0.94rem;">
                            Guías paso a paso en español para actualizar tu consola sin perder partidas, instalar The Goonies OS, configurar The Goonies App y solucionar errores comunes.
                        </p>
                    </div>
                    <a href="https://www.youtube.com/@GoodmanBCN?sub_confirmation=1" target="_blank" rel="noopener" class="btn-primary-gold" style="background:var(--red); color:#fff; box-shadow:0 6px 20px rgba(255,69,84,0.35);">
                        ▶️ Ir al Canal @GoodmanBCN
                    </a>
                </div>

                <div class="quick-pills" id="yt-filter-pills" style="margin-top:18px; padding-top:14px; border-top:1px solid var(--border);">
                    <button class="q-pill active" onclick="filterVideos('ALL', this)">Todos los vídeos</button>
                    <button class="q-pill" onclick="filterVideos('app', this)">📱 The Goonies App</button>
                    <button class="q-pill" onclick="filterVideos('os', this)">📦 The Goonies OS</button>
                    <button class="q-pill" onclick="filterVideos('cfw', this)">🔄 Actualizar CFW & Magia</button>
                    <button class="q-pill" onclick="filterVideos('guias', this)">✨ Guías & Utilidades</button>
                </div>
            </div>

            <div class="yt-grid" id="yt-grid"></div>
        </section>

    </main>

    <footer>
        <p><strong>The Goonies Hub • Biblioteca Switch ES</strong> — Comunidad administrada por <a href="https://www.youtube.com/@GoodmanBCN" target="_blank" rel="noopener">GoodmanBCN</a> • <a href="https://t.me/+4xc56RbThMg2YjVk" target="_blank" rel="noopener">Unirse a Telegram</a></p>
    </footer>

    <!-- ================= MODAL 1: FICHA DEL JUEGO ================= -->
    <div id="game-modal" class="modal-backdrop" onclick="if(event.target===this)closeGameModal()">
        <div class="ficha-dialog" id="ficha-content"></div>
    </div>

    <!-- ================= MODAL 2: EN CONSTRUCCIÓN ================= -->
    <div id="construction-modal" class="modal-backdrop" onclick="if(event.target===this)closeConstructionModal()">
        <div class="small-dialog">
            <button class="modal-close" onclick="closeConstructionModal()">✕</button>
            <div class="const-icon">🚧</div>
            <h3 id="const-title">Descarga Directa</h3>
            <p>En construcción. Entra en nuestra comunidad de Telegram para descargar este archivo.</p>
            <div style="display:flex; gap:10px; justify-content:center; flex-wrap:wrap;">
                <a href="https://t.me/+4xc56RbThMg2YjVk" target="_blank" rel="noopener" class="btn-primary-gold" onclick="closeConstructionModal()">
                    ✈️ Entrar a Telegram
                </a>
                <button class="btn-secondary-dark" onclick="closeConstructionModal()">Cerrar</button>
            </div>
        </div>
    </div>

    <!-- ================= MODAL 3: YOUTUBE PLAYER ================= -->
    <div id="video-modal" class="modal-backdrop" onclick="if(event.target===this)closeVideoModal()">
        <div class="video-dialog">
            <div class="video-frame-wrap" id="video-frame-wrap"></div>
            <div class="video-dialog-bar">
                <strong id="video-modal-title" style="color:#fff; font-size:0.95rem;"></strong>
                <div style="display:flex; gap:10px;">
                    <a id="video-ext-link" href="#" target="_blank" rel="noopener" class="btn-pill btn-coffee-nav">Abrir en YouTube ↗</a>
                    <button class="btn-pill btn-secondary-dark" style="padding:7px 14px;" onclick="closeVideoModal()">Cerrar ✕</button>
                </div>
            </div>
        </div>
    </div>

    <script>
        const CATALOG = __CATALOG_JSON__;
        const VIDEOS = __VIDEOS_JSON__;
        const PAGE_SIZE = 36;

        // Mark top 24 newest IDs for the "NUEVO" badge
        const NEWEST_IDS = new Set(CATALOG.slice(0, 24).map(g => g.id));
        const CATALOG_BY_ID = new Map(CATALOG.map(g => [String(g.id), g]));

        let state = {
            quick: 'ALL',
            letter: 'TODOS',
            genre: '',
            format: '',
            sort: 'date_desc',
            search: '',
            filtered: [],
            visibleCount: PAGE_SIZE
        };

        // Escape HTML helper
        function esc(str) {
            if (str === null || str === undefined) return '';
            return String(str)
                .replace(/&/g, '&amp;')
                .replace(/</g, '&lt;')
                .replace(/>/g, '&gt;')
                .replace(/"/g, '&quot;')
                .replace(/'/g, '&#39;');
        }

        // Tab Switching
        function switchTab(tabName) {
            document.querySelectorAll('.nav-tab').forEach(btn => {
                btn.classList.toggle('active', btn.dataset.tab === tabName);
            });
            document.querySelectorAll('.view-section').forEach(sec => {
                sec.classList.toggle('active', sec.id === 'view-' + tabName);
            });
            window.scrollTo({ top: 0, behavior: 'smooth' });
        }

        // Banner fallback to 16:9 blurred + contained Telegram cover
        window.fallbackBanner = function(imgEl, id) {
            const g = CATALOG_BY_ID.get(String(id));
            const stage = imgEl.parentElement;
            if (!g || !stage) return;
            const badgeTL = stage.querySelector('.stage-badge-tl');
            const badgeTR = stage.querySelector('.stage-badge-tr');
            stage.innerHTML = `
                <div class="card-blur-bg" style="background-image:url('${g.image}')"></div>
                <img class="card-contain-img" src="${g.image}" alt="${esc(g.title)}" loading="lazy">
            `;
            if (badgeTL) stage.appendChild(badgeTL);
            if (badgeTR) stage.appendChild(badgeTR);
        };

        // Populate Genres Dropdown & A-Z bar
        function initControls() {
            document.getElementById('nav-total-badge').textContent = CATALOG.length;

            // Count genres
            const gCounts = {};
            CATALOG.forEach(item => {
                (item.genres || []).forEach(g => {
                    if (g && g !== 'Switch') gCounts[g] = (gCounts[g] || 0) + 1;
                });
            });
            const genreSel = document.getElementById('genre-select');
            Object.entries(gCounts)
                .sort((a, b) => b[1] - a[1])
                .forEach(([gName, cnt]) => {
                    const opt = document.createElement('option');
                    opt.value = gName;
                    opt.textContent = `${gName} (${cnt})`;
                    genreSel.appendChild(opt);
                });

            // Build A-Z bar
            const azBar = document.getElementById('az-bar');
            const letters = ['TODOS', '#', ...'ABCDEFGHIJKLMNOPQRSTUVWXYZ'];
            letters.forEach(l => {
                const b = document.createElement('button');
                b.className = 'az-btn' + (l === 'TODOS' ? ' active' : '');
                b.textContent = l;
                b.onclick = () => {
                    state.letter = l;
                    document.querySelectorAll('.az-btn').forEach(x => x.classList.toggle('active', x.textContent === l));
                    applyCatalogFilters();
                };
                azBar.appendChild(b);
            });

            // Search listener
            const sInput = document.getElementById('search-input');
            const clearBtn = document.getElementById('clear-search');
            sInput.addEventListener('input', () => {
                state.search = sInput.value.trim().toLowerCase();
                clearBtn.style.display = state.search ? 'flex' : 'none';
                applyCatalogFilters();
            });

            // Infinite scroll observer
            window.addEventListener('scroll', () => {
                const catSec = document.getElementById('view-catalogo');
                if (!catSec.classList.contains('active')) return;
                if (state.visibleCount >= state.filtered.length) return;
                if ((window.innerHeight + window.scrollY) >= (document.body.offsetHeight - 650)) {
                    loadMoreCards();
                }
            }, { passive: true });
        }

        function clearSearch() {
            const sInput = document.getElementById('search-input');
            sInput.value = '';
            state.search = '';
            document.getElementById('clear-search').style.display = 'none';
            applyCatalogFilters();
        }

        function setQuickFilter(q, btn) {
            state.quick = q;
            document.querySelectorAll('#quick-pills .q-pill').forEach(b => b.classList.remove('active'));
            btn.classList.add('active');
            applyCatalogFilters();
        }

        function applyCatalogFilters() {
            state.genre = document.getElementById('genre-select').value;
            state.format = document.getElementById('format-select').value;
            state.sort = document.getElementById('sort-select').value;

            const term = state.search;

            let list = CATALOG.filter(item => {
                // Quick filter
                if (state.quick === 'NEW' && !NEWEST_IDS.has(item.id)) return false;
                if (state.quick === 'SW1' && item.cat === 'SWITCH2') return false;
                if (state.quick === 'SW2' && item.cat !== 'SWITCH2') return false;
                if (state.quick === 'MOD' && item.cat !== 'MOD') return false;
                if (state.quick === 'UPD' && !(item.upd > 0 || item.cat === 'UPDATE')) return false;
                if (state.quick === 'DLC' && !(item.dlc > 0 || item.cat === 'DLC')) return false;

                // Genre
                if (state.genre && !(item.genres || []).includes(state.genre)) return false;

                // Format
                if (state.format && item.fmt !== state.format) return false;

                // Letter
                if (state.letter !== 'TODOS') {
                    const first = (item.title || '').trim().charAt(0).toUpperCase();
                    if (state.letter === '#') {
                        if (!/^[0-9\\W]/.test(first)) return false;
                    } else if (first !== state.letter) {
                        return false;
                    }
                }

                // Search query (Title, Raw title, TitleID, Publisher, Genres)
                if (term) {
                    const hay = `${item.title} ${item.raw_title} ${item.tid} ${item.pub} ${(item.genres || []).join(' ')}`.toLowerCase();
                    if (!hay.includes(term)) return false;
                }

                return true;
            });

            // Sort
            if (state.sort === 'date_desc') {
                list.sort((a, b) => (b.date || '').localeCompare(a.date || ''));
            } else if (state.sort === 'title_asc') {
                list.sort((a, b) => a.title.localeCompare(b.title, 'es'));
            } else if (state.sort === 'size_desc') {
                list.sort((a, b) => (b.size_mb || 0) - (a.size_mb || 0));
            } else if (state.sort === 'size_asc') {
                list.sort((a, b) => (a.size_mb || 999999) - (b.size_mb || 999999));
            }

            state.filtered = list;
            state.visibleCount = PAGE_SIZE;
            renderCatalogGrid(true);
        }

        function getBadgeInfo(cat) {
            if (cat === 'SWITCH2') return { cls: 'badge-sw2', txt: 'SWITCH 2 PORT' };
            if (cat === 'MOD') return { cls: 'badge-mod', txt: 'MOD / PACK' };
            if (cat === 'UPDATE') return { cls: 'badge-upd', txt: 'ACTUALIZACIÓN' };
            if (cat === 'DLC') return { cls: 'badge-dlc', txt: 'EXPANSIÓN DLC' };
            return { cls: 'badge-base', txt: 'JUEGO BASE' };
        }

        function buildCardElement(g) {
            const card = document.createElement('article');
            card.className = 'game-card';
            card.onclick = () => openGameModal(g.id);

            const bInfo = getBadgeInfo(g.cat);
            const isNew = NEWEST_IDS.has(g.id);
            const trBadge = isNew
                ? `<span class="stage-badge-tr is-new">✨ NUEVO</span>`
                : (g.fw && g.fw !== '-' ? `<span class="stage-badge-tr">FW ${esc(g.fw)}</span>` : '');

            const mediaInner = g.banner
                ? `<img class="card-banner" src="${esc(g.banner)}" alt="${esc(g.title)}" loading="lazy" referrerpolicy="no-referrer" onerror="window.fallbackBanner(this,'${esc(g.id)}')">`
                : `<div class="card-blur-bg" style="background-image:url('${g.image}')"></div>
                   <img class="card-contain-img" src="${g.image}" alt="${esc(g.title)}" loading="lazy">`;

            const consoleChip = g.cat === 'SWITCH2'
                ? `<span class="tag-chip chip-console sw2">⚡ Switch 2 Port</span>`
                : `<span class="tag-chip chip-console">🕹️ Nintendo Switch</span>`;

            const genreChips = (g.genres || []).slice(0, 2).map(gn =>
                `<span class="tag-chip chip-genre">🏷️ ${esc(gn)}</span>`
            ).join('');

            const updChip = g.upd > 0 ? `<span class="tag-chip chip-upd">🔄 +${g.upd} Upd</span>` : '';
            const dlcChip = g.dlc > 0 ? `<span class="tag-chip chip-dlc">🧩 +${g.dlc} DLC</span>` : '';
            const extraRow = (updChip || dlcChip) ? `<div class="card-tags">${updChip}${dlcChip}</div>` : '';

            card.innerHTML = `
                <div class="card-stage">
                    ${mediaInner}
                    <span class="stage-badge-tl ${bInfo.cls}">${bInfo.txt}</span>
                    ${trBadge}
                </div>
                <div class="card-body">
                    <div class="card-tags">
                        ${consoleChip}
                        ${genreChips}
                    </div>
                    ${extraRow}
                    <h3 class="card-title">${esc(g.title)}</h3>
                    <div class="card-footer">
                        <div class="card-specs">
                            <span class="spec-left">${esc(g.ver)} • ${esc(g.fmt)}</span>
                            <span class="spec-size">${esc(g.size)}</span>
                        </div>
                        <button type="button" class="btn-card-ficha">
                            👁️ Ver Ficha del Juego
                        </button>
                    </div>
                </div>
            `;
            return card;
        }

        function renderCatalogGrid(reset) {
            const grid = document.getElementById('games-grid');
            const counter = document.getElementById('results-counter');
            const loadWrap = document.getElementById('load-more-wrap');

            counter.innerHTML = `Mostrando <strong>${state.filtered.length}</strong> publicaciones en el catálogo`;

            if (reset) {
                grid.innerHTML = '';
            }

            if (state.filtered.length === 0) {
                grid.innerHTML = `
                    <div style="grid-column:1/-1; text-align:center; padding:60px 20px; background:var(--card-bg); border-radius:16px; border:1px solid var(--border);">
                        <div style="font-size:2.4rem; margin-bottom:10px;">🔎</div>
                        <h3 style="color:#fff; margin-bottom:6px;">No se encontraron publicaciones</h3>
                        <p style="color:var(--text-secondary); font-size:0.9rem;">Prueba con otro término, TitleID o restablece los filtros activos.</p>
                    </div>`;
                loadWrap.style.display = 'none';
                return;
            }

            const alreadyRendered = grid.children.length;
            const slice = state.filtered.slice(alreadyRendered, state.visibleCount);
            const frag = document.createDocumentFragment();
            slice.forEach(g => frag.appendChild(buildCardElement(g)));
            grid.appendChild(frag);

            loadWrap.style.display = state.visibleCount < state.filtered.length ? 'flex' : 'none';
        }

        function loadMoreCards() {
            state.visibleCount += PAGE_SIZE;
            renderCatalogGrid(false);
        }

        // ================= FICHA DEL JUEGO MODAL =================
        function openGameModal(id) {
            const g = CATALOG_BY_ID.get(String(id));
            if (!g) return;

            if (typeof gtag === 'function') {
                gtag('event', 'click_imagen', { 'juego_titulo': g.title });
            }

            const heroBg = g.banner || g.image;
            const avatarSrc = g.icon || g.image;
            const bInfo = getBadgeInfo(g.cat);
            const pubDate = g.date ? new Date(g.date).toLocaleDateString('es-ES') : '-';

            const tidBlock = g.tid ? `
                <div class="tid-bar">
                    <span>Title ID:</span>
                    <code class="tid-code">${esc(g.tid)}</code>
                    <button type="button" class="btn-copy-tid" onclick="copyTid('${esc(g.tid)}', this)">📋 Copiar ID</button>
                </div>
            ` : '';

            const notesBlock = g.notes ? `
                <div class="notes-alert"><strong>📌 Notas de la publicación:</strong>\n${esc(g.notes)}</div>
            ` : '';

            const summaryPills = [
                g.upd > 0 ? `<span class="f-pill" style="border-color:rgba(0,210,247,0.35); color:var(--cyan);">${g.upd} Update${g.upd > 1 ? 's' : ''}</span>` : '',
                g.dlc > 0 ? `<span class="f-pill" style="border-color:rgba(165,94,234,0.4); color:#c997f7;">${g.dlc} DLC${g.dlc > 1 ? 's' : ''}</span>` : ''
            ].join('');

            const rowsHtml = (g.files || []).map(f => `
                <div class="pack-row kind-${esc(f.kind)}">
                    <div class="pack-row-info">
                        <div class="pack-row-top">
                            <span class="row-badge">${esc(f.badge)}</span>
                            <span class="row-name">${esc(f.name)}</span>
                        </div>
                        <div class="row-sub">${esc(f.meta)} • <strong>${esc(f.size)}</strong></div>
                    </div>
                    <a href="${esc(g.url)}" target="_blank" rel="noopener" class="btn-row-tg" onclick="trackTg('${esc(g.title)}')">
                        📥 Ir a Telegram
                    </a>
                </div>
            `).join('');

            const dialog = document.getElementById('ficha-content');
            dialog.innerHTML = `
                <button class="modal-close" onclick="closeGameModal()" title="Cerrar">✕</button>
                <div class="ficha-hero">
                    <div class="ficha-hero-bg" style="background-image:url('${heroBg}')"></div>
                </div>
                <div class="ficha-header-row">
                    <img class="ficha-avatar" src="${avatarSrc}" alt="${esc(g.title)}" referrerpolicy="no-referrer" onerror="this.src='${g.image}'">
                    <div class="ficha-title-block">
                        <h2>${esc(g.title)}</h2>
                        <div class="ficha-pills">
                            <span class="f-pill base">${bInfo.txt}</span>
                            <span class="f-pill">${esc(g.ver)}</span>
                            <span class="f-pill">${esc(g.fmt)}</span>
                            <span class="f-pill size">${esc(g.size)}</span>
                            <span class="f-pill gold">📅 ${esc(pubDate)}</span>
                        </div>
                    </div>
                </div>

                <div class="ficha-body">
                    <div class="meta-grid">
                        <div class="meta-item">
                            <span class="lbl">Consola</span>
                            <span class="val accent">${g.cat === 'SWITCH2' ? 'Switch 2 (Port SW1)' : 'Nintendo Switch'}</span>
                        </div>
                        <div class="meta-item">
                            <span class="lbl">Género</span>
                            <span class="val">${esc((g.genres || []).join(', '))}</span>
                        </div>
                        <div class="meta-item">
                            <span class="lbl">Editor / Estudio</span>
                            <span class="val">${esc(g.pub)}</span>
                        </div>
                        <div class="meta-item">
                            <span class="lbl">Lanzamiento</span>
                            <span class="val">${esc(g.rel)}</span>
                        </div>
                        <div class="meta-item">
                            <span class="lbl">Firmware Mínimo</span>
                            <span class="val">${esc(g.fw)}</span>
                        </div>
                        <div class="meta-item">
                            <span class="lbl">Idiomas</span>
                            <span class="val">${esc(g.lang)}</span>
                        </div>
                    </div>

                    ${tidBlock}
                    ${notesBlock}

                    <div class="pack-container">
                        <div class="pack-header">
                            <div class="pack-header-left">
                                <div class="pack-icon">📦</div>
                                <div class="pack-title-grp">
                                    <h3>Paquete de Descargas</h3>
                                    <p>Juego base, actualizaciones y DLCs vinculados en Telegram</p>
                                </div>
                            </div>
                            <div class="pack-header-right">
                                ${summaryPills}
                                <a href="${esc(g.url)}" target="_blank" rel="noopener" class="btn-tg-all" onclick="trackTg('${esc(g.title)}')">
                                    ✈️ Abrir en Telegram (${(g.files || []).length})
                                </a>
                            </div>
                        </div>
                        <div class="pack-rows">
                            ${rowsHtml}
                        </div>
                    </div>

                    <div class="goonies-tip">
                        💡 Recomendación <strong>The Goonies</strong>: Descarga todas las partes con <strong>Telegram Desktop</strong>, descomprime con <strong>7-Zip</strong> e instala usando <strong>The Goonies App</strong> o <strong>DBI</strong>.
                    </div>
                </div>
            `;

            document.getElementById('game-modal').classList.add('open');
            document.body.style.overflow = 'hidden';
        }

        function closeGameModal() {
            document.getElementById('game-modal').classList.remove('open');
            document.body.style.overflow = '';
        }

        function copyTid(tid, btn) {
            if (navigator.clipboard) {
                navigator.clipboard.writeText(tid);
            }
            const orig = btn.textContent;
            btn.textContent = '✅ ¡Copiado!';
            btn.style.borderColor = 'var(--gold)';
            btn.style.color = 'var(--gold)';
            setTimeout(() => {
                btn.textContent = orig;
                btn.style.borderColor = '';
                btn.style.color = '';
            }, 1600);
        }

        function trackTg(title) {
            if (typeof gtag === 'function') {
                gtag('event', 'click_telegram', { 'juego_titulo': title });
            }
        }

        // ================= EN CONSTRUCCIÓN MODAL =================
        function openConstructionModal(itemName) {
            document.getElementById('const-title').textContent = itemName || 'Descarga';
            document.getElementById('construction-modal').classList.add('open');
            document.body.style.overflow = 'hidden';
        }

        function closeConstructionModal() {
            document.getElementById('construction-modal').classList.remove('open');
            document.body.style.overflow = '';
        }

        // ================= YOUTUBE TUTORIALS & PLAYER =================
        function renderVideos(catFilter) {
            const grid = document.getElementById('yt-grid');
            const list = catFilter === 'ALL' ? VIDEOS : VIDEOS.filter(v => v.category === catFilter);
            grid.innerHTML = list.map(v => `
                <article class="yt-card" onclick="openVideoModal('${esc(v.id)}', '${esc(v.title)}')">
                    <div class="yt-thumb-wrap">
                        <img src="https://i.ytimg.com/vi/${esc(v.id)}/hqdefault.jpg" alt="${esc(v.title)}" loading="lazy">
                        <div class="yt-play-badge">
                            <div class="yt-play-circle">▶</div>
                        </div>
                    </div>
                    <div class="yt-body">
                        <div class="yt-meta">
                            <span class="yt-tag">${esc(v.tag)}</span>
                            <span>${esc(v.date)}</span>
                        </div>
                        <h3 class="yt-title">${esc(v.title)}</h3>
                    </div>
                </article>
            `).join('');
        }

        function filterVideos(cat, btn) {
            document.querySelectorAll('#yt-filter-pills .q-pill').forEach(b => b.classList.remove('active'));
            btn.classList.add('active');
            renderVideos(cat);
        }

        function openVideoModal(videoId, title) {
            const wrap = document.getElementById('video-frame-wrap');
            const watchUrl = `https://www.youtube.com/watch?v=${encodeURIComponent(videoId)}`;
            document.getElementById('video-modal-title').textContent = title;
            document.getElementById('video-ext-link').href = watchUrl;

            if (window.location.protocol === 'file:') {
                // YouTube blocks embedded iframes from file:// origins (Error 153), so offer 1-click launch + thumbnail preview
                wrap.innerHTML = `
                    <div style="width:100%;height:100%;position:relative;display:flex;flex-direction:column;align-items:center;justify-content:center;background:#000;">
                        <img src="https://i.ytimg.com/vi/${esc(videoId)}/maxresdefault.jpg" onerror="this.src='https://i.ytimg.com/vi/${esc(videoId)}/hqdefault.jpg'" style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover;opacity:0.42;">
                        <div style="position:relative;z-index:2;text-align:center;padding:24px;">
                            <p style="color:#fff;margin-bottom:14px;font-weight:700;">Vista local detectada (en GitHub Pages se reproduce incrustado aquí mismo)</p>
                            <a href="${watchUrl}" target="_blank" rel="noopener" class="btn-primary-gold" style="background:var(--red);color:#fff;">▶️ Reproducir Tutorial en YouTube</a>
                        </div>
                    </div>`;
            } else {
                wrap.innerHTML = `<iframe src="https://www.youtube-nocookie.com/embed/${encodeURIComponent(videoId)}?autoplay=1&rel=0" allow="autoplay; encrypted-media; picture-in-picture" allowfullscreen></iframe>`;
            }

            document.getElementById('video-modal').classList.add('open');
            document.body.style.overflow = 'hidden';
        }

        function closeVideoModal() {
            document.getElementById('video-frame-wrap').innerHTML = '';
            document.getElementById('video-modal').classList.remove('open');
            document.body.style.overflow = '';
        }

        // Escape key closes any active modal
        document.addEventListener('keydown', e => {
            if (e.key === 'Escape') {
                closeGameModal();
                closeConstructionModal();
                closeVideoModal();
            }
        });

        // Boot
        initControls();
        applyCatalogFilters();
        renderVideos('ALL');
    </script>
</body>
</html>"""

    return (
        html.replace("__LOGO_SRC__", logo_src)
        .replace("__CATALOG_JSON__", catalog_json)
        .replace("__VIDEOS_JSON__", videos_json)
    )
