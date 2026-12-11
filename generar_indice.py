import os
import sys
if sys.stdout.encoding != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')
import json
import re
import asyncio
import io
import base64
from datetime import datetime
from PIL import Image
from hydrogram import Client
from dotenv import load_dotenv

# Configuración inicial
load_dotenv()
API_ID = os.getenv('API_ID')
API_HASH = os.getenv('API_HASH')
SESSION_STRING = os.getenv('TELEGRAM_SESSION')
CHANNEL_ID = -1002861009856
TOPIC_ID = 36
HTML_OUTPUT = "index.html"
DB_FILE = "indice_juegos.json"

try:
    loop = asyncio.get_running_loop()
except RuntimeError:
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)

if SESSION_STRING:
    app = Client("my_session", session_string=SESSION_STRING, api_id=API_ID, api_hash=API_HASH)
else:
    app = Client("my_session", api_id=API_ID, api_hash=API_HASH)

DEFAULT_IMAGE_B64 = "data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAJYAAADIAQMAAAAwS4omAAAAA1BMVEWAgICQdD0xAAAANUlEQVR42u3BAQ0AAADCoPdPbQ8HFAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAB8GzXDAAHTSjU2AAAAAElFTkSuQmCC"

def optimize_image_b64(raw_data):
    try:
        img = Image.open(io.BytesIO(raw_data))
        if img.mode in ("RGBA", "P"): 
            img = img.convert("RGB")
        img.thumbnail((240, 360), Image.Resampling.LANCZOS)
        output = io.BytesIO()
        img.save(output, format="JPEG", quality=65, optimize=True)
        return f"data:image/jpeg;base64,{base64.b64encode(output.getvalue()).decode('utf-8')}"
    except Exception as e:
        print(f"Error optimizando imagen: {e}")
        return None

def clean_text_strictly(text):
    if not text: return ""
    text = re.sub(r'[^\w\s\d\.,:;\-\(\)\?¿!¡/\\\'"áéíóúÁÉÍÓÚñÑ]', '', text)
    text = re.sub(r'Portable\s*\(desde\s*Steam\)', '', text, flags=re.IGNORECASE)
    text = re.sub(r'Link\s*Steam', '', text, flags=re.IGNORECASE)
    text = re.sub(r' +', ' ', text)
    text = re.sub(r'\n\s*\n', '\n', text)
    return text.strip()

def clean_title(text):
    if not text: return "Sin Título"
    text = clean_text_strictly(text)
    first_line = text.split('\n')[0]
    title = re.sub(r'^SDCS Backups\s*', '', first_line, flags=re.IGNORECASE)
    return title.strip()

def generate_html(items):
    from pathlib import Path
    root_dir = Path(__file__).resolve().parent
    if str(root_dir) not in sys.path:
        sys.path.insert(0, str(root_dir))
    from src.enricher import TitleDBMatcher, enrich_item, fetch_goodmanbcn_videos
    from src.portal_template import render_portal_html

    matcher = TitleDBMatcher(root_dir / "template" / "titledb_es.json.gz")
    enriched_items = [enrich_item(it, matcher) for it in items]
    videos = fetch_goodmanbcn_videos()

    html = render_portal_html(enriched_items, videos, root_dir)
    with open(HTML_OUTPUT, 'w', encoding='utf-8') as f:
        f.write(html)
    print(f"✅ HTML generado exitosamente en: {HTML_OUTPUT} ({len(enriched_items)} juegos)")

async def main():
    print("🚀 Iniciando Gestor de Colecciones Telegram...")
    
    existing_data = []
    if os.path.exists(DB_FILE):
        try:
            with open(DB_FILE, 'r', encoding='utf-8') as f:
                existing_data = json.load(f)
            print(f"📦 Base de datos cargada con {len(existing_data)} elementos.")
        except:
            print("⚠️ Base de datos corrupta o vacía. Se creará una nueva.")

    # Mapeo por ID para verificar eliminaciones y ediciones
    db_by_id = {str(item['id']): item for item in existing_data}

    async with app:
        print("📡 Conectando a Telegram...")
        try:
            chat = await app.get_chat(CHANNEL_ID)
            print(f"✅ Conectado al canal: {chat.title}")

            # -------------------------------------------------------------
            # PASO 1: VERIFICAR Y ACTUALIZAR JUEGOS EXISTENTES
            # (Detectar eliminados en Telegram y mensajes editados/corregidos)
            # -------------------------------------------------------------
            all_ids = [int(msg_id) for msg_id in db_by_id.keys()]
            deleted_ids = set()
            updated_count = 0

            if all_ids:
                print(f"🔍 Verificando estado de {len(all_ids)} juegos en Telegram...")
                # Lotes de 200 mensajes (límite de la API de Telegram)
                for i in range(0, len(all_ids), 200):
                    batch_ids = all_ids[i:i+200]
                    try:
                        messages = await app.get_messages(CHANNEL_ID, batch_ids)
                        if not isinstance(messages, list):
                            messages = [messages]

                        for msg in messages:
                            if not msg:
                                continue
                            msg_id = str(msg.id)
                            current_doc = db_by_id.get(msg_id)
                            if not current_doc:
                                continue

                            # Si fue eliminado en Telegram o es un mensaje de servicio/vacío
                            if getattr(msg, "empty", False) or getattr(msg, "service", False):
                                deleted_ids.add(msg_id)
                                continue

                            has_media = msg.photo or (msg.web_page and msg.web_page.photo)
                            text_content = msg.caption or msg.text

                            # Si ya no tiene contenido o no cumple los requisitos (#)
                            if not (has_media and text_content and "#" in text_content):
                                deleted_ids.add(msg_id)
                                continue

                            # Comprobar si el mensaje fue editado en Telegram o le faltaba la imagen
                            needs_image_update = (
                                not current_doc.get("image") 
                                or current_doc.get("image") == DEFAULT_IMAGE_B64
                            )
                            msg_edited = getattr(msg, "edit_date", None) is not None

                            if msg_edited or needs_image_update:
                                title = clean_title(text_content)
                                img_b64 = None
                                try:
                                    await asyncio.sleep(0.3)
                                    img_data = await msg.download(in_memory=True)
                                    if img_data:
                                        img_b64 = optimize_image_b64(img_data.getbuffer())
                                except Exception as e:
                                    print(f"⚠️ Error al actualizar imagen del msg {msg_id}: {e}")

                                if not img_b64 or img_b64 == DEFAULT_IMAGE_B64:
                                    # Si sigue sin imagen válida, eliminarlo del catálogo
                                    deleted_ids.add(msg_id)
                                    continue

                                current_doc["title"] = title
                                current_doc["description"] = clean_text_strictly(text_content).replace('\n', '<br>')
                                current_doc["image"] = img_b64
                                current_doc["date"] = msg.date.isoformat()
                                updated_count += 1
                                print(f"🔄 Actualizado/Corregido con éxito: {title}")
                    except Exception as e:
                        print(f"⚠️ Error verificando lote de mensajes existentes: {e}")

            # Eliminar del catálogo los que fueron borrados en Telegram o no tienen imagen
            for del_id in deleted_ids:
                if del_id in db_by_id:
                    del_title = db_by_id[del_id].get("title", del_id)
                    del db_by_id[del_id]
                    print(f"🗑️ Eliminado del catálogo (borrado en Telegram): {del_title}")

            # Purga adicional de seguridad por si queda alguno sin imagen válida
            db_by_id = {
                msg_id: doc for msg_id, doc in db_by_id.items()
                if doc.get("image") and doc["image"] != DEFAULT_IMAGE_B64
            }
            indexed_ids = set(db_by_id.keys())

            # -------------------------------------------------------------
            # PASO 2: ESCANEAR MENSAJES NUEVOS EN TELEGRAM
            # -------------------------------------------------------------
            print("📥 Escaneando nuevas publicaciones en Telegram...")
            new_items_count = 0
            consecutive_indexed = 0

            async for message in app.get_chat_history(CHANNEL_ID):
                msg_id = str(message.id)

                # Filtrar por topic de juegos
                msg_topic = getattr(message, "message_thread_id", None)
                if msg_topic != TOPIC_ID:
                    continue

                if msg_id in indexed_ids:
                    consecutive_indexed += 1
                    if consecutive_indexed >= 25:
                        break
                    continue
                else:
                    consecutive_indexed = 0

                has_media = message.photo or (message.web_page and message.web_page.photo)
                text_content = message.caption or message.text

                if has_media and text_content and "#" in text_content:
                    title = clean_title(text_content)

                    img_b64 = None
                    try:
                        await asyncio.sleep(0.5)
                        img_data = await message.download(in_memory=True)
                        if img_data:
                            img_b64 = optimize_image_b64(img_data.getbuffer())
                    except Exception as e:
                        print(f"⚠️ Error al descargar imagen del msg {msg_id}: {e}")

                    if not img_b64 or img_b64 == DEFAULT_IMAGE_B64:
                        print(f"⚠️ Omitiendo '{title}' (msg {msg_id}) por no tener imagen válida.")
                        continue

                    telegram_url = f"https://t.me/c/{str(chat.id)[4:]}/{msg_id}" if str(chat.id).startswith("-100") else f"https://t.me/{chat.id}/{msg_id}"

                    doc = {
                        "id": msg_id,
                        "title": title,
                        "description": clean_text_strictly(text_content).replace('\n', '<br>'),
                        "image": img_b64,
                        "telegram_url": telegram_url,
                        "date": message.date.isoformat()
                    }

                    db_by_id[msg_id] = doc
                    indexed_ids.add(msg_id)
                    print(f"➕ Añadido: {title}")
                    new_items_count += 1

        except Exception as e:
            print(f"❌ Error fatal: {e}")

    final_data = list(db_by_id.values())

    with open(DB_FILE, 'w', encoding='utf-8') as f:
        json.dump(final_data, f, ensure_ascii=False, indent=4)

    print(f"💾 Guardado completado: {len(final_data)} juegos válidos ({new_items_count} nuevos, {updated_count} corregidos, {len(deleted_ids)} eliminados).")
    
    generate_html(final_data)
    
if __name__ == "__main__":
    if "--html-only" in sys.argv:
        os.chdir(os.path.dirname(os.path.abspath(__file__)))
        with open(DB_FILE, 'r', encoding='utf-8') as f:
            items = json.load(f)
        generate_html(items)
    else:
        app.run(main())
