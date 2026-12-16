import io
from PIL import Image, ImageDraw, ImageFont

TEXT = "Search On Telegram » @Techshyam"

def _font(size):
    try:
        return ImageFont.load_default(size=size)
    except TypeError:
        return ImageFont.load_default()

def add_text(img_bytes, text=TEXT):
    im = Image.open(io.BytesIO(img_bytes)).convert("RGB")
    w, h = im.size
    d = ImageDraw.Draw(im)
    size = max(18, w // 16)
    font = _font(size)
    while d.textlength(text, font=font) > w * 0.94 and size > 10:
        size -= 2
        font = _font(size)
    tw = d.textlength(text, font=font)
    d.text(((w - tw) / 2, h - size * 1.7), text, font=font,
           fill="white", stroke_width=max(2, size // 8), stroke_fill="black")
    out = io.BytesIO()
    out.name = "poster.jpg"
    im.save(out, "JPEG", quality=90)
    out.seek(0)
    return out

import asyncio, urllib.request

def _fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=15) as r:
        return r.read()

async def wm(photo):
    try:
        if not isinstance(photo, str) or not photo.startswith("http"):
            return photo
        data = await asyncio.to_thread(_fetch, photo)
        return add_text(data)
    except Exception:
        return photo

import json, os
_CF = os.path.join(os.path.dirname(os.path.abspath(__file__)), "cover_cache.json")
try:
    _cache = json.load(open(_CF))
except Exception:
    _cache = {}

async def wm_cover(client, cover):
    print('WM_COVER called, cover =', bool(cover), flush=True)
    if not cover:
        return cover
    if cover in _cache:
        return _cache[cover]
    try:
        from info import BIN_CHANNEL
        bio = await client.download_media(cover, in_memory=True)
        img = add_text(bytes(bio.getbuffer()))
        m = await client.send_photo(BIN_CHANNEL, img)
        new = m.photo.file_id
        _cache[cover] = new
        json.dump(_cache, open(_CF, "w"))
        return new
    except Exception as e:
        import traceback
        print('WM_COVER_FAIL', repr(e), flush=True)
        traceback.print_exc()
        return cover

import re

async def wm_cover2(client, cover, name):
    if cover:
        return await wm_cover(client, cover)
    try:
        m = re.search(r"^(.*?)[\s.(\[]*(?<!\d)((?:19|20)\d{2})(?!\d)", name or "")
        q = (m.group(1) + " " + m.group(2)) if m else (name or "")
        q = re.sub(r"[._]+", " ", q).strip()
        print("WM_COVER2 query =", q, flush=True)
        key = "q:" + q.lower()
        if key in _cache:
            return _cache[key]
        from utils import get_poster
        d = await get_poster(q)
        url = (d.get("backdrop") or d.get("poster")) if isinstance(d, dict) else None
        print("WM_COVER2 url =", url, flush=True)
        if not url:
            return None
        data = await asyncio.to_thread(_fetch, url)
        img = add_text(data)
        from info import BIN_CHANNEL
        msg = await client.send_photo(BIN_CHANNEL, img)
        new = msg.photo.file_id
        _cache[key] = new
        json.dump(_cache, open(_CF, "w"))
        return new
    except Exception as e:
        import traceback
        print("WM_COVER2_FAIL", repr(e), flush=True)
        traceback.print_exc()
        return None

def _tmdb(title, year):
    import urllib.parse
    k = os.environ.get("TMDB_API_KEY")
    if not k:
        return None
    def get(kind, y):
        p = {"api_key": k, "query": title}
        if y:
            p["year" if kind == "movie" else "first_air_date_year"] = y
        u = "https://api.tmdb.org/3/search/%s?%s" % (kind, urllib.parse.urlencode(p))
        return json.loads(_fetch(u)).get("results") or []
    for kind, y in (("movie", year), ("movie", None), ("tv", None)):
        for r in get(kind, y):
            path = r.get("backdrop_path") or r.get("poster_path")
            if path:
                return "https://image.tmdb.org/t/p/w780" + path
    return None

async def wm_cover2(client, cover, name):
    if cover:
        return await wm_cover(client, cover)
    try:
        m = re.search(r"^(.*?)[\s.(\[]*(?<!\d)((?:19|20)\d{2})(?!\d)", name or "")
        title = re.sub(r"[._]+", " ", m.group(1) if m else (name or "")).strip()
        year = m.group(2) if m else None
        key = "t:" + title.lower() + ":" + str(year)
        if key in _cache:
            return _cache[key]
        print("WM_COVER2 title/year =", title, year, flush=True)
        url = await asyncio.to_thread(_tmdb, title, year)
        print("WM_COVER2 url =", url, flush=True)
        if not url:
            return None
        data = await asyncio.to_thread(_fetch, url)
        img = add_text(data)
        from info import BIN_CHANNEL
        msg = await client.send_photo(BIN_CHANNEL, img)
        new = msg.photo.file_id
        _cache[key] = new
        json.dump(_cache, open(_CF, "w"))
        return new
    except Exception as e:
        import traceback
        print("WM_COVER2_FAIL", repr(e), flush=True)
        traceback.print_exc()
        return None

def _tmdb(title, year):
    import urllib.parse
    k = os.environ.get("TMDB_API_KEY")
    if not k:
        return None
    def get(kind, y):
        p = {"api_key": k, "query": title}
        if y:
            p["year" if kind == "movie" else "first_air_date_year"] = y
        u = "https://api.tmdb.org/3/search/%s?%s" % (kind, urllib.parse.urlencode(p))
        return json.loads(_fetch(u)).get("results") or []
    for kind, y in (("movie", year), ("movie", None), ("tv", None)):
        for r in get(kind, y):
            path = r.get("backdrop_path") or r.get("poster_path")
            if path:
                return "https://image.tmdb.org/t/p/w780" + path
    return None

async def wm_cover2(client, cover, name):
    if cover:
        return await wm_cover(client, cover)
    try:
        m = re.search(r"^(.*?)[\s.(\[]*(?<!\d)((?:19|20)\d{2})(?!\d)", name or "")
        title = re.sub(r"[._]+", " ", m.group(1) if m else (name or "")).strip()
        year = m.group(2) if m else None
        key = "t:" + title.lower() + ":" + str(year)
        if key in _cache:
            return _cache[key]
        print("WM_COVER2 title/year =", title, year, flush=True)
        url = await asyncio.to_thread(_tmdb, title, year)
        print("WM_COVER2 url =", url, flush=True)
        if not url:
            return None
        data = await asyncio.to_thread(_fetch, url)
        img = add_text(data)
        from info import BIN_CHANNEL
        msg = await client.send_photo(BIN_CHANNEL, img)
        new = msg.photo.file_id
        _cache[key] = new
        json.dump(_cache, open(_CF, "w"))
        return new
    except Exception as e:
        import traceback
        print("WM_COVER2_FAIL", repr(e), flush=True)
        traceback.print_exc()
        return None

import subprocess
def _fetch(url):
    r = subprocess.run(["curl", "-s", "-L", "-m", "25", "-A", "Mozilla/5.0", url], capture_output=True, timeout=30)
    if r.returncode != 0 or not r.stdout:
        raise RuntimeError("curl failed rc=%s" % r.returncode)
    return r.stdout


import re as _re
_AUD = [("Hindi", "hindi|hin"), ("Telugu", "telugu|tel"), ("Tamil", "tamil|tam"), ("Malayalam", "malayalam"), ("Kannada", "kannada"), ("English", "english"), ("Bengali", "bengali"), ("Punjabi", "punjabi"), ("Marathi", "marathi"), ("Bhojpuri", "bhojpuri"), ("Gujarati", "gujarati"), ("Korean", "korean"), ("Japanese", "japanese")]


def audio_from(files, fallback=""):
    try:
        found = []
        for f in (files or []):
            name = getattr(f, "file_name", None)
            if name is None and isinstance(f, dict):
                name = f.get("file_name")
            name = str(name or "").lower()
            for lang, pat in _AUD:
                if lang not in found and _re.search(r"(?<![a-z])(" + pat + r")(?![a-z])", name):
                    found.append(lang)
        if found:
            return ", ".join(found)
    except Exception:
        pass
    return fallback
