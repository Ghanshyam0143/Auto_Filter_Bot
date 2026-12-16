import os, re, json
from pyrogram import Client, filters

FILE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "premium_titles.json")


def _admins():
    return [int(x) for x in re.findall(r"\d+", os.environ.get("ADMINS", ""))]


def _load():
    try:
        with open(FILE) as f:
            return json.load(f)
    except Exception:
        return []


def _save(d):
    with open(FILE, "w") as f:
        json.dump(d, f, ensure_ascii=False)


def _words(s):
    return [w for w in re.findall(r"[^\W_]+", s.lower()) if not re.fullmatch(r"(19|20)\d{2}", w)]


def find_premium(query):
    q = set(_words(query))
    for t in _load():
        w = _words(t)
        if w and all(x in q for x in w):
            return t
    return None


def _is_admin(message):
    return bool(message.from_user and message.from_user.id in _admins())


@Client.on_message(filters.command("premium"), group=-1)
async def add_premium(client, message):
    if not _is_admin(message):
        return
    name = " ".join(message.command[1:]).strip()
    if not name:
        return await client.send_message(message.chat.id, "Use: /premium Movie Name 2026")
    d = _load()
    if name.lower() not in [x.lower() for x in d]:
        d.append(name)
        _save(d)
    await client.send_message(message.chat.id, "✅ Premium list mein add: <b>%s</b>" % name)


@Client.on_message(filters.command("unpremium"), group=-1)
async def del_premium(client, message):
    if not _is_admin(message):
        return
    name = " ".join(message.command[1:]).strip().lower()
    d = [x for x in _load() if x.lower() != name]
    _save(d)
    await client.send_message(message.chat.id, "🗑 Hata diya: <b>%s</b>" % name)


@Client.on_message(filters.command("premiumlist"), group=-1)
async def list_premium(client, message):
    if not _is_admin(message):
        return
    d = _load()
    txt = "\n".join("%d. %s" % (i + 1, x) for i, x in enumerate(d)) or "Khaali hai"
    await client.send_message(message.chat.id, "💎 Premium movies:\n\n" + txt)


def _link():
    try:
        with open(os.path.join(os.path.dirname(os.path.realpath(FILE)), "premium_link.txt")) as f:
            v = f.read().strip()
            if v:
                return v
    except Exception:
        pass
    return os.environ.get("PREMIUM_LINK", "").strip() or "https://t.me/om01433"


@Client.on_message(filters.command("setpremiumlink"), group=-1)
async def set_link(client, message):
    if not _is_admin(message):
        return
    v = " ".join(message.command[1:]).strip()
    if not v.startswith("http"):
        return await client.send_message(message.chat.id, "Use: /setpremiumlink https://t.me/+xxxx")
    with open(os.path.join(os.path.dirname(os.path.realpath(FILE)), "premium_link.txt"), "w") as f:
        f.write(v)
    await client.send_message(message.chat.id, "✅ Premium channel link set ho gaya")


async def premium_send(message, search):
    import html
    from pyrogram import enums
    from pyrogram.types import InlineKeyboardMarkup, InlineKeyboardButton
    name = find_premium(search) or search
    kb = InlineKeyboardMarkup([[InlineKeyboardButton("💎 SUBSCRIPTION LO", url=_link())]])
    _lp = os.path.join(_pdir(), _slug(name) + ".jpg")
    if os.path.exists(_lp):
        _cap = "🔒 <b>%s</b>\n\n❌ Ye movie group par nahi milegi.\n✅ Premium channel par upload ho chuki hai.\n💎 Subscription lekar dekho!" % html.escape(str(name))
        _ph = _lp
        try:
            from thumb_text import add_text
            _o = add_text(open(_lp, "rb").read())
            if inspect.isawaitable(_o):
                _o = await _o
            if isinstance(_o, (bytes, bytearray)):
                _o = io.BytesIO(_o)
            if hasattr(_o, "seek"):
                _o.seek(0)
                if not getattr(_o, "name", None):
                    _o.name = "poster.jpg"
            _ph = _o
        except Exception as e:
            print("PREMIUM watermark skipped", repr(e), flush=True)
            _ph = _lp
        try:
            return await message.reply_photo(photo=_ph, caption=_cap, reply_markup=kb, parse_mode=enums.ParseMode.HTML)
        except Exception as e:
            print("PREMIUM local poster error", repr(e), flush=True)
    info = {}
    try:
        from utils import get_poster
        _q = re.sub(r"[()\[\]]", " ", name)
        _q = re.sub(r"\s+", " ", _q).strip()
        for _try in (_q, re.sub(r"\b(19|20)\d{2}\b", "", _q).strip()):
            if not _try:
                continue
            info = await get_poster(_try) or {}
            print("PREMIUM get_poster", repr(_try), "->", bool(info), flush=True)
            if info:
                break
    except Exception as e:
        print("PREMIUM get_poster error", repr(e), flush=True)
        info = {}
    title = html.escape(str(info.get("title") or name))
    year = info.get("year") or ""
    cap = "🔒 <b>%s</b> %s\n" % (title, ("(%s)" % year) if year else "")
    if info.get("rating"):
        cap += "⭐ RATING : %s\n" % info.get("rating")
    if info.get("genres"):
        cap += "🎭 GENRE : %s\n" % info.get("genres")
    cap += "\n❌ Ye movie group par nahi milegi.\n✅ Premium channel par upload ho chuki hai.\n💎 Subscription lekar dekho!"
    poster = info.get("poster")
    if poster:
        try:
            from thumb_text import wm
            return await message.reply_photo(photo=await wm(poster), caption=cap, reply_markup=kb, parse_mode=enums.ParseMode.HTML)
        except Exception:
            pass
    return await message.reply_text(cap, reply_markup=kb, parse_mode=enums.ParseMode.HTML)


import io, inspect


def _pdir():
    d = os.path.join(os.path.dirname(os.path.realpath(FILE)), "premium_posters")
    os.makedirs(d, exist_ok=True)
    return d


def _slug(n):
    return re.sub(r"[^a-z0-9]+", "-", n.lower()).strip("-")


@Client.on_message(filters.regex(r"^/premiumposter"), group=-1)
async def set_poster(client, message):
    if not _is_admin(message):
        return
    text = message.text or message.caption or ""
    parts = text.split(None, 1)
    name = parts[1].strip() if len(parts) > 1 else ""
    rp = message.reply_to_message
    src = message if message.photo else (rp if rp and rp.photo else None)
    if not name or not src:
        return await client.send_message(message.chat.id, "Photo bhejo, caption mein: /premiumposter Movie Name 2026")
    path = os.path.join(_pdir(), _slug(name) + ".jpg")
    await client.download_media(src, file_name=path)
    d = _load()
    if name.lower() not in [x.lower() for x in d]:
        d.append(name)
        _save(d)
    await client.send_message(message.chat.id, "✅ Poster save: <b>%s</b>" % name)
