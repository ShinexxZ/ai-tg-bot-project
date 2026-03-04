Phyton.py
# script.py — Каталог нейросетей (telebot) + Новости, Глоссарий, Гайды
import json
import os
import math
import telebot
from telebot import types

# ====== ТОКЕН БОТА ======
BOT_TOKEN = "TOKEN"

# ====== ЗАГРУЗКА ДАННЫХ ======
HERE = os.path.dirname(__file__)
DATA_PATH = os.path.join(HERE, "services.json")

with open(DATA_PATH, "r", encoding="utf-8") as f:
    DATA = json.load(f)

SERVICES = DATA.get("SERVICES", [])
PAGE_SIZE = int(DATA.get("PAGE_SIZE", 10))

# Категории: берём из файла, а недостающие — генерим из SERVICES
CATEGORIES = dict(DATA.get("CATEGORIES", {}))
DEFAULT_TITLES = {
    "coding": "Нейросети для кодинга",
    "qa": "Ответы на вопросы / ассистенты",
    "images": "Создание изображений",
    "video": "Видео / презентации",
}
present_cats = sorted({(s.get("category") or "").strip() for s in SERVICES if s.get("category")})
for cat in present_cats:
    if cat and cat not in CATEGORIES:
        CATEGORIES[cat] = DEFAULT_TITLES.get(cat, cat.capitalize())

# Новости / Глоссарий / Гайды
NEWS = DATA.get("NEWS", [])            # list[{title, summary, url, date}]
GLOSSARY = DATA.get("GLOSSARY", {})    # dict term -> definition
GUIDES = DATA.get("GUIDES", [])        # list[{id, title, body}]

SERVICE_BY_ID = {s.get("id"): s for s in SERVICES if s.get("id")}
GUIDE_BY_ID = {g.get("id"): g for g in GUIDES if g.get("id")}

bot = telebot.TeleBot(BOT_TOKEN, parse_mode="Markdown")

# ====== КЛАВИАТУРЫ ======
def main_menu_kb():
    kb = types.InlineKeyboardMarkup()
    base_order = ["coding", "qa", "images", "video"]
    rest = sorted([c for c in CATEGORIES if c not in base_order])
    ordered = [c for c in base_order if c in CATEGORIES] + rest
    for cat_id in ordered:
        kb.add(types.InlineKeyboardButton(text=CATEGORIES.get(cat_id, cat_id.capitalize()),
                                          callback_data=f"cat:{cat_id}:0"))
    # спец-разделы
    kb.add(types.InlineKeyboardButton("📰 Новости", callback_data="news:0"))
    kb.add(types.InlineKeyboardButton("📚 Глоссарий", callback_data="glossary:0"))
    kb.add(types.InlineKeyboardButton("🎯 Гайды", callback_data="guides:0"))
    return kb

def services_list_kb(cat_id: str, page: int = 0):
    items = [s for s in SERVICES if (s.get("category") or "").strip() == cat_id]
    start, end = page * PAGE_SIZE, page * PAGE_SIZE + PAGE_SIZE
    kb = types.InlineKeyboardMarkup()
    for s in items[start:end]:
        sid = s.get("id")
        name = s.get("name", "Без названия")
        if sid:
            kb.add(types.InlineKeyboardButton(text=name, callback_data=f"svc:{sid}:{cat_id}:{page}"))

    total_pages = max(1, math.ceil(len(items) / max(PAGE_SIZE, 1)))
    nav = []
    if page > 0:
        nav.append(types.InlineKeyboardButton("« Назад", callback_data=f"cat:{cat_id}:{page-1}"))
    if page < total_pages - 1:
        nav.append(types.InlineKeyboardButton("Далее »", callback_data=f"cat:{cat_id}:{page+1}"))
    if nav:
        kb.row(*nav)
    kb.add(types.InlineKeyboardButton("🏠 В главное меню", callback_data="home"))
    return kb

def news_list_kb(page: int = 0, per_page: int = 5):
    start, end = page * per_page, page * per_page + per_page
    kb = types.InlineKeyboardMarkup()
    for idx, item in list(enumerate(NEWS))[start:end]:
        title = item.get("title", "Без названия")
        kb.add(types.InlineKeyboardButton(title, callback_data=f"newsitem:{idx}:{page}"))
    total_pages = max(1, math.ceil(len(NEWS) / max(per_page, 1)))
    nav = []
    if page > 0:
        nav.append(types.InlineKeyboardButton("« Назад", callback_data=f"news:{page-1}"))
    if page < total_pages - 1:
        nav.append(types.InlineKeyboardButton("Далее »", callback_data=f"news:{page+1}"))
    if nav:
        kb.row(*nav)
    kb.add(types.InlineKeyboardButton("🏠 В главное меню", callback_data="home"))
    return kb

def glossary_list_kb(page: int = 0, per_page: int = 10):
    terms = sorted(GLOSSARY.keys(), key=lambda x: x.lower())
    start, end = page * per_page, page * per_page + per_page
    kb = types.InlineKeyboardMarkup()
    for term in terms[start:end]:
        kb.add(types.InlineKeyboardButton(term, callback_data=f"term:{term}:{page}"))
    total_pages = max(1, math.ceil(len(terms) / max(per_page, 1)))
    nav = []
    if page > 0:
        nav.append(types.InlineKeyboardButton("« Назад", callback_data=f"glossary:{page-1}"))
    if page < total_pages - 1:
        nav.append(types.InlineKeyboardButton("Далее »", callback_data=f"glossary:{page+1}"))
    if nav:
        kb.row(*nav)
    kb.add(types.InlineKeyboardButton("🏠 В главное меню", callback_data="home"))
    return kb

def guides_list_kb(page: int = 0, per_page: int = 6):
    start, end = page * per_page, page * per_page + per_page
    kb = types.InlineKeyboardMarkup()
    for g in GUIDES[start:end]:
        kb.add(types.InlineKeyboardButton(g.get("title", "Гайд"), callback_data=f"guide:{g.get('id')}:{page}"))
    total_pages = max(1, math.ceil(len(GUIDES) / max(per_page, 1)))
    nav = []
    if page > 0:
        nav.append(types.InlineKeyboardButton("« Назад", callback_data=f"guides:{page-1}"))
    if page < total_pages - 1:
        nav.append(types.InlineKeyboardButton("Далее »", callback_data=f"guides:{page+1}"))
    if nav:
        kb.row(*nav)
    kb.add(types.InlineKeyboardButton("🏠 В главное меню", callback_data="home"))
    return kb

# ====== ТЕКСТОВКИ ======
def service_card_text(svc: dict) -> str:
    pros = "\n".join([f"• {p}" for p in svc.get("pros", [])]) or "—"
    cons = "\n".join([f"• {c}" for c in svc.get("cons", [])]) or "—"
    name = str(svc.get("name", "Без названия")).replace("[", "\\[").replace("]", "\\]")
    desc = str(svc.get("desc", "")).replace("[", "\\[").replace("]", "\\]")
    site = svc.get("site") or ""
    site_line = f"[Официальный сайт]({site})" if site else ""
    return (
        f"*{name}*\n\n"
        f"_{desc}_\n\n"
        f"*Плюсы:*\n{pros}\n\n"
        f"*Минусы:*\n{cons}\n\n"
        f"{site_line}"
    ).strip()

def news_card_text(item: dict) -> str:
    title = str(item.get("title", "Без названия")).replace("[", "\\[").replace("]", "\\]")
    date = item.get("date", "")
    summary = str(item.get("summary", "")).replace("[", "\\[").replace("]", "\\]")
    url = item.get("url", "")
    link = f"[Читать новость]({url})" if url else ""
    date_line = f"*Дата:* {date}\n" if date else ""
    return f"*{title}*\n{date_line}\n{summary}\n\n{link}".strip()

def guide_text(guide: dict) -> str:
    title = guide.get("title", "Гайд")
    body = guide.get("body", "")
    return f"*{title}*\n\n{body}"

# ====== КОМАНДЫ ======
@bot.message_handler(commands=["start", "menu"])
def cmd_start(message: telebot.types.Message):
    bot.send_message(message.chat.id, "Привет! Я каталог нейросетей. Выбери раздел:", reply_markup=main_menu_kb())

@bot.message_handler(commands=["search"])
def cmd_search(message: telebot.types.Message):
    parts = message.text.split(maxsplit=1)
    if len(parts) < 2:
        bot.send_message(message.chat.id, "Использование: `/search запрос`\nНапример: `/search презентации`", parse_mode="Markdown")
        return
    needle = parts[1].strip().lower()
    found = [s for s in SERVICES if needle in (s.get("name","").lower()) or needle in (s.get("desc","").lower())]
    if not found:
        bot.send_message(message.chat.id, "Ничего не нашлось. Попробуй другое слово.")
        return
    kb = types.InlineKeyboardMarkup()
    for s in found[:50]:
        cat = s.get("category", "")
        title = CATEGORIES.get(cat, cat.capitalize() or "Категория")
        sid = s.get("id")
        if sid:
            kb.add(types.InlineKeyboardButton(f"{s.get('name','Без названия')} — {title}",
                                              callback_data=f"svc:{sid}:{cat}:0"))
    bot.send_message(message.chat.id, f"Нашёл {len(found)}:", reply_markup=kb)

@bot.message_handler(commands=["news"])
def cmd_news(message: telebot.types.Message):
    if not NEWS:
        bot.send_message(message.chat.id, "Пока нет новостей. Загляни позже!")
        return
    bot.send_message(message.chat.id, "📰 *Новости и обновления*:", reply_markup=news_list_kb(0), parse_mode="Markdown")

@bot.message_handler(commands=["glossary"])
def cmd_glossary(message: telebot.types.Message):
    if not GLOSSARY:
        bot.send_message(message.chat.id, "Глоссарий пока пуст.")
        return
    bot.send_message(message.chat.id, "📚 *Глоссарий по ИИ* — выбери термин:", reply_markup=glossary_list_kb(0), parse_mode="Markdown")

@bot.message_handler(commands=["guides"])
def cmd_guides(message: telebot.types.Message):
    if not GUIDES:
        bot.send_message(message.chat.id, "Гайды пока пусты.")
        return
    bot.send_message(message.chat.id, "🎯 *Гайды и шпаргалки*:", reply_markup=guides_list_kb(0), parse_mode="Markdown")

@bot.message_handler(commands=["debug"])
def cmd_debug(message: telebot.types.Message):
    counts = {}
    for s in SERVICES:
        c = (s.get("category") or "").strip()
        counts[c] = counts.get(c, 0) + 1
    lines = ["Сводка по категориям:"]
    for cid, title in CATEGORIES.items():
        lines.append(f"• {title} ({cid}) — {counts.get(cid, 0)}")
    lines.append(f"\nНовости: {len(NEWS)} | Терминов глоссария: {len(GLOSSARY)} | Гайдов: {len(GUIDES)}")
    bot.send_message(message.chat.id, "\n".join(lines))

# ====== КНОПКИ ======
@bot.callback_query_handler(func=lambda c: c.data == "home")
def cb_home(call: telebot.types.CallbackQuery):
    try:
        bot.edit_message_text("Главное меню — выбери раздел:", chat_id=call.message.chat.id,
                              message_id=call.message.message_id, reply_markup=main_menu_kb())
    except telebot.apihelper.ApiTelegramException:
        bot.send_message(call.message.chat.id, "Главное меню — выбери раздел:", reply_markup=main_menu_kb())
    bot.answer_callback_query(call.id)

@bot.callback_query_handler(func=lambda c: c.data.startswith("cat:"))
def cb_category(call: telebot.types.CallbackQuery):
    try:
        _, cat_id, page_str = call.data.split(":")
        page = int(page_str)
    except Exception:
        bot.answer_callback_query(call.id, "Ошибка параметров.", show_alert=True)
        return
    title = CATEGORIES.get(cat_id, cat_id.capitalize() or "Категория")
    text = f"*{title}*\nВыбери сервис:"
    try:
        bot.edit_message_text(text, chat_id=call.message.chat.id, message_id=call.message.message_id,
                              reply_markup=services_list_kb(cat_id, page), parse_mode="Markdown")
    except telebot.apihelper.ApiTelegramException:
        bot.send_message(call.message.chat.id, text, reply_markup=services_list_kb(cat_id, page), parse_mode="Markdown")
    bot.answer_callback_query(call.id)

@bot.callback_query_handler(func=lambda c: c.data.startswith("svc:"))
def cb_service(call: telebot.types.CallbackQuery):
    try:
        _, svc_id, cat_id, page_str = call.data.split(":")
        page = int(page_str)
    except Exception:
        bot.answer_callback_query(call.id, "Ошибка параметров.", show_alert=True)
        return
    svc = SERVICE_BY_ID.get(svc_id)
    if not svc:
        bot.answer_callback_query(call.id, "Сервис не найден.", show_alert=True)
        return
    kb = types.InlineKeyboardMarkup()
    kb.add(types.InlineKeyboardButton("« Назад к списку", callback_data=f"cat:{cat_id}:{page}"))
    kb.add(types.InlineKeyboardButton("🏠 В главное меню", callback_data="home"))
    card = service_card_text(svc)
    try:
        bot.edit_message_text(card, chat_id=call.message.chat.id, message_id=call.message.message_id,
                              reply_markup=kb, parse_mode="Markdown", disable_web_page_preview=False)
    except telebot.apihelper.ApiTelegramException:
        bot.send_message(call.message.chat.id, card, reply_markup=kb, parse_mode="Markdown", disable_web_page_preview=False)
    bot.answer_callback_query(call.id)

@bot.callback_query_handler(func=lambda c: c.data.startswith("news:"))
def cb_news_list(call: telebot.types.CallbackQuery):
    _, page_str = call.data.split(":")
    page = int(page_str)
    try:
        bot.edit_message_text("📰 *Новости и обновления*:", chat_id=call.message.chat.id, message_id=call.message.message_id,
                              reply_markup=news_list_kb(page), parse_mode="Markdown")
    except telebot.apihelper.ApiTelegramException:
        bot.send_message(call.message.chat.id, "📰 *Новости и обновления*:", reply_markup=news_list_kb(page), parse_mode="Markdown")
    bot.answer_callback_query(call.id)

@bot.callback_query_handler(func=lambda c: c.data.startswith("newsitem:"))
def cb_news_item(call: telebot.types.CallbackQuery):
    _, idx_str, page_str = call.data.split(":")
    idx, page = int(idx_str), int(page_str)
    if idx < 0 or idx >= len(NEWS):
        bot.answer_callback_query(call.id, "Новость не найдена.", show_alert=True)
        return
    item = NEWS[idx]
    kb = types.InlineKeyboardMarkup()
    if item.get("url"):
        kb.add(types.InlineKeyboardButton("🔗 Читать на сайте", url=item["url"]))
    kb.add(types.InlineKeyboardButton("« Назад к новостям", callback_data=f"news:{page}"))
    kb.add(types.InlineKeyboardButton("🏠 В главное меню", callback_data="home"))
    card = news_card_text(item)
    try:
        bot.edit_message_text(card, chat_id=call.message.chat.id, message_id=call.message.message_id,
                              reply_markup=kb, parse_mode="Markdown", disable_web_page_preview=False)
    except telebot.apihelper.ApiTelegramException:
        bot.send_message(call.message.chat.id, card, reply_markup=kb, parse_mode="Markdown", disable_web_page_preview=False)
    bot.answer_callback_query(call.id)

@bot.callback_query_handler(func=lambda c: c.data.startswith("glossary:"))
def cb_glossary_list(call: telebot.types.CallbackQuery):
    _, page_str = call.data.split(":")
    page = int(page_str)
    try:
        bot.edit_message_text("📚 *Глоссарий по ИИ* — выбери термин:", chat_id=call.message.chat.id,
                              message_id=call.message.message_id, reply_markup=glossary_list_kb(page), parse_mode="Markdown")
    except telebot.apihelper.ApiTelegramException:
        bot.send_message(call.message.chat.id, "📚 *Глоссарий по ИИ* — выбери термин:",
                         reply_markup=glossary_list_kb(page), parse_mode="Markdown")
    bot.answer_callback_query(call.id)

@bot.callback_query_handler(func=lambda c: c.data.startswith("term:"))
def cb_glossary_term(call: telebot.types.CallbackQuery):
    _, term, page_str = call.data.split(":")
    page = int(page_str)
    definition = GLOSSARY.get(term, "Определение не найдено.")
    text = f"*{term}*\n\n{definition}"
    kb = types.InlineKeyboardMarkup()
    kb.add(types.InlineKeyboardButton("« Назад к глоссарию", callback_data=f"glossary:{page}"))
    kb.add(types.InlineKeyboardButton("🏠 В главное меню", callback_data="home"))
    try:
        bot.edit_message_text(text, chat_id=call.message.chat.id, message_id=call.message.message_id,
                              reply_markup=kb, parse_mode="Markdown")
    except telebot.apihelper.ApiTelegramException:
        bot.send_message(call.message.chat.id, text, reply_markup=kb, parse_mode="Markdown")
    bot.answer_callback_query(call.id)

@bot.callback_query_handler(func=lambda c: c.data.startswith("guides:"))
def cb_guides_list(call: telebot.types.CallbackQuery):
    _, page_str = call.data.split(":")
    page = int(page_str)
    try:
        bot.edit_message_text("🎯 *Гайды и шпаргалки*:", chat_id=call.message.chat.id, message_id=call.message.message_id,
                              reply_markup=guides_list_kb(page), parse_mode="Markdown")
    except telebot.apihelper.ApiTelegramException:
        bot.send_message(call.message.chat.id, "🎯 *Гайды и шпаргалки*:", reply_markup=guides_list_kb(page), parse_mode="Markdown")
    bot.answer_callback_query(call.id)

@bot.callback_query_handler(func=lambda c: c.data.startswith("guide:"))
def cb_guide(call: telebot.types.CallbackQuery):
    _, gid, page_str = call.data.split(":")
    page = int(page_str)
    guide = GUIDE_BY_ID.get(gid)
    if not guide:
        bot.answer_callback_query(call.id, "Гайд не найден.", show_alert=True)
        return
    text = guide_text(guide)
    kb = types.InlineKeyboardMarkup()
    kb.add(types.InlineKeyboardButton("« Назад к гайдам", callback_data=f"guides:{page}"))
    kb.add(types.InlineKeyboardButton("🏠 В главное меню", callback_data="home"))
    try:
        bot.edit_message_text(text, chat_id=call.message.chat.id, message_id=call.message.message_id,
                              reply_markup=kb, parse_mode="Markdown")
    except telebot.apihelper.ApiTelegramException:
        bot.send_message(call.message.chat.id, text, reply_markup=kb, parse_mode="Markdown")
    bot.answer_callback_query(call.id)

# ====== СТАРТ ======
if __name__ == "__main__":
    print("Бот запущен. Доступно: /start, /menu, /search, /news, /glossary, /guides, /debug")
    bot.infinity_polling(skip_pending=True)


Phyton.json
{
  "PAGE_SIZE": 10,
  "CATEGORIES": {
    "coding": "Нейросети для кодинга",
    "qa": "Ответы на вопросы / ассистенты",
    "images": "Создание изображений",
    "video": "Видео / презентации"
  },
  "SERVICES": [
    {
      "id": "github_copilot",
      "name": "GitHub Copilot",
      "category": "coding",
      "desc": "Автодополнение кода и подсказки в IDE на базе моделей GitHub/OpenAI.",
      "pros": ["Глубокая интеграция с IDE", "Понимает контекст проекта", "Подсказывает тесты и шаблоны"],
      "cons": ["Платно после триала", "Иногда придумывает API"],
      "site": "https://github.com/features/copilot"
    },
    {
      "id": "codeium",
      "name": "Codeium",
      "category": "coding",
      "desc": "Бесплатное (для индивидов) автодополнение и чат-помощник для кода.",
      "pros": ["Есть бесплатный план", "Много языков и IDE"],
      "cons": ["Качество подсказок нестабильно", "Контекст больших монореп ловит не всегда"],
      "site": "https://codeium.com/"
    },
    {
      "id": "tabnine",
      "name": "Tabnine",
      "category": "coding",
      "desc": "Локальные и облачные модели автодополнения кода с упором на приватность.",
      "pros": ["Локальные модели", "Гибкая политика приватности"],
      "cons": ["Подсказки слабее Copilot", "Требует настройки под команду"],
      "site": "https://www.tabnine.com/"
    },
    {
      "id": "replit_ghostwriter",
      "name": "Replit Ghostwriter",
      "category": "coding",
      "desc": "AI-помощник в онлайн-IDE Replit: дописывает и объясняет код.",
      "pros": ["Удобно для прототипов", "Всё в браузере"],
      "cons": ["Привязка к Replit", "Не для enterprise-кейсов"],
      "site": "https://replit.com/site/ghostwriter"
    },
    {
      "id": "amazon_q_developer",
      "name": "Amazon Q Developer",
      "category": "coding",
      "desc": "Помощник от AWS: генерация кода, ответы по AWS, миграции, разбор логов.",
      "pros": ["Глубокая интеграция с AWS", "Ускоряет облачную разработку"],
      "cons": ["Полезнее в AWS-стеке", "Подписка"],
      "site": "https://aws.amazon.com/q/developer/"
    },

    {
      "id": "chatgpt",
      "name": "ChatGPT",
      "category": "qa",
      "desc": "Многоцелевой ассистент: ответы, идеи, тексты, код, разбор данных.",
      "pros": ["Сильное рассуждение", "Широкие навыки", "Есть интеграции"],
      "cons": ["Без веб-доступа факты могут устаревать", "Иногда уверенно ошибается"],
      "site": "https://chatgpt.com/"
    },
    {
      "id": "claude",
      "name": "Claude",
      "category": "qa",
      "desc": "Ассистент от Anthropic: аккуратный стиль, очень большой контекст.",
      "pros": ["Большие контексты", "Силен в анализе документов", "Осторожный стиль"],
      "cons": ["Гео-ограничения", "Платные лимиты"],
      "site": "https://claude.ai/"
    },
    {
      "id": "perplexity",
      "name": "Perplexity",
      "category": "qa",
      "desc": "Поисково-ориентированный ассистент с источниками и быстрыми обзорами.",
      "pros": ["Выдаёт ссылки на источники", "Быстрый ресёрч"],
      "cons": ["Качество зависит от поиска", "Ответы местами поверхностные"],
      "site": "https://www.perplexity.ai/"
    },
    {
      "id": "copilot",
      "name": "Microsoft Copilot",
      "category": "qa",
      "desc": "Ассистент от Microsoft: поиск, Windows/Office, Edge, GitHub.",
      "pros": ["Глубоко в экосистеме MS", "Есть бесплатный доступ"],
      "cons": ["Оптимален в продуктах MS", "Качество ответов непостоянно"],
      "site": "https://copilot.microsoft.com/"
    },
    {
      "id": "gemini",
      "name": "Google Gemini",
      "category": "qa",
      "desc": "Ассистент от Google с интеграцией в сервисы и сильным веб-поиском.",
      "pros": ["Интеграции с Google", "Хорош в обобщении информации"],
      "cons": ["Региональные ограничения", "Платные лимиты"],
      "site": "https://gemini.google.com/"
    },

    {
      "id": "midjourney",
      "name": "Midjourney",
      "category": "images",
      "desc": "Генерация изображений через Discord с узнаваемым художественным стилем.",
      "pros": ["Высокое качество", "Крутая композиция"],
      "cons": ["Через Discord", "Нет нормального бесплатного тарифа"],
      "site": "https://www.midjourney.com/"
    },
    {
      "id": "dalle",
      "name": "DALL·E",
      "category": "images",
      "desc": "Генерация и редактирование картинок от OpenAI, удобные правки.",
      "pros": ["Удобный инпейнтинг", "Нормально работает с текстом"],
      "cons": ["Квоты/стоимость", "Стиль иногда сглаженный"],
      "site": "https://openai.com/"
    },
    {
      "id": "stability",
      "name": "Stable Diffusion / Stability",
      "category": "images",
      "desc": "Опенсорс экосистема для генерации изображений (SDXL и др.).",
      "pros": ["Можно запускать локально", "Гибкая кастомизация, LoRA/ControlNet"],
      "cons": ["Нужно настраивать", "Желательно GPU"],
      "site": "https://stability.ai/"
    },
    {
      "id": "adobe_firefly",
      "name": "Adobe Firefly",
      "category": "images",
      "desc": "Генерация и эффекты в экосистеме Adobe (Photoshop, Illustrator, Express).",
      "pros": ["Интеграция с Adobe", "Куча стилей и эффектов"],
      "cons": ["Подписка Adobe", "Контент-кредиты"],
      "site": "https://www.adobe.com/products/firefly.html"
    },
    {
      "id": "leonardo",
      "name": "Leonardo AI",
      "category": "images",
      "desc": "Платформа для генерации/редактирования арта и игровых ассетов.",
      "pros": ["Много пресетов", "Удобна для концепт-арта"],
      "cons": ["Кредиты/лимиты", "Бывают очереди"],
      "site": "https://leonardo.ai/"
    },

    {
      "id": "runway",
      "name": "Runway (Gen-3)",
      "category": "video",
      "desc": "Текст-в-видео, монтаж и эффекты нового поколения.",
      "pros": ["Крутое качество видео", "Инструменты монтажа"],
      "cons": ["Кредиты/платные планы", "Иногда артефакты движения"],
      "site": "https://runwayml.com/"
    },
    {
      "id": "pika",
      "name": "Pika",
      "category": "video",
      "desc": "Генерация коротких клипов из текста/картинок с контролем стиля.",
      "pros": ["Быстрые предпросмотры", "Простой интерфейс"],
      "cons": ["Короткие клипы", "Могут быть артефакты"],
      "site": "https://pika.art/"
    },
    {
      "id": "synthesia",
      "name": "Synthesia",
      "category": "video",
      "desc": "Видео с AI-аватарами и дикторами для уроков и презентаций.",
      "pros": ["Много аватаров/языков", "Собрать ролик очень просто"],
      "cons": ["Выглядит «синтетично»", "Подписка"],
      "site": "https://www.synthesia.io/"
    },
    {
      "id": "heygen",
      "name": "HeyGen",
      "category": "video",
      "desc": "Генерация видео с говорящими аватарами и клонированием голоса.",
      "pros": ["Удобный сценарный конструктор", "Много языков и голосов"],
      "cons": ["Подписка/кредиты", "Натуральность аватаров не всегда идеальна"],
      "site": "https://www.heygen.com/"
    },
    {
      "id": "luma",
      "name": "Luma AI (Dream Machine)",
      "category": "video",
      "desc": "Текст-в-видео и преобразование картинок в видео на базе Dream Machine.",
      "pros": ["Эффектные сцены и движения", "Простая подача промптов"],
      "cons": ["Очереди и лимиты", "Иногда «рваные» движения"],
      "site": "https://lumalabs.ai/"
    }
  ],

  "NEWS": [
    { "title": "Runway представил Gen-3 с улучшенной динамикой", "summary": "Новая версия модели генерирует более плавные движения и сложные сцены.", "url": "https://runwayml.com/", "date": "2025-06-20" },
    { "title": "Adobe Firefly расширил поддержку стилей", "summary": "Добавлены новые пресеты и улучшен рендер текста на изображениях.", "url": "https://www.adobe.com/products/firefly.html", "date": "2025-05-28" },
    { "title": "Perplexity обновил поиск с улучшенными цитатами", "summary": "Ответы теперь сопровождаются более точными ссылками на источники.", "url": "https://www.perplexity.ai/", "date": "2025-05-10" },
    { "title": "Codeium добавил поддержку новой IDE", "summary": "Расширена совместимость и улучшен контекст крупных проектов.", "url": "https://codeium.com/", "date": "2025-04-30" },
    { "title": "Luma Dream Machine ускорил генерацию роликов", "summary": "Снижен средний тайм-ту-видео и улучшена стабильность.", "url": "https://lumalabs.ai/", "date": "2025-04-12" }
  ],

  "GLOSSARY": {
    "Промпт": "Текстовый запрос к модели, который определяет результат.",
    "Промпт-инжиниринг": "Подбор формулировок и структуры запроса для получения лучшего ответа/изображения.",
    "Токен": "Минимальная единица текста, на которую модель разбивает ввод (слоги/части слова).",
    "Контекстное окно": "Максимальный объём текста, который модель учитывает одновременно.",
    "Инференс": "Выполнение запроса моделью и получение результата.",
    "Дообучение (Fine-tuning)": "Дополнительное обучение модели на узких данных для конкретной задачи.",
    "LoRA": "Лёгкий способ дообучения модели маленькими весами для стиля/персонажа.",
    "Эмбеддинг": "Числовой вектор, представляющий смысл слова/фразы/картинки.",
    "Галлюцинации": "Уверенные, но неверные факты, которые модель «придумывает».",
    "RAG": "Поиск по базе + генерация ответа моделью на основе найденных источников.",
    "Диффузионная модель": "Генерирует картинку, постепенно убирая шум и добавляя детали.",
    "Inpainting": "Редактирование части изображения по маске с учётом окружения.",
    "Outpainting": "Расширение изображения за его границы в том же стиле.",
    "ControlNet": "Модуль к Stable Diffusion для управления позой/контуром/глубиной.",
    "GAN": "Состязательные сети (генератор и дискриминатор) создают реалистичные данные.",
    "Zero-shot": "Выполнение новой задачи без дополнительного обучения.",
    "Few-shot": "Подача пары примеров в промпте, чтобы направить модель.",
    "Температура": "Параметр «случайности» ответа: выше — креативнее, ниже — точнее.",
    "Top-p (nucleus sampling)": "Ограничение выбора слов наиболее вероятным «ядром» распределения.",
    "Кадр (frame) в видео-ИИ": "Отдельное изображение в последовательности, из которых строится ролик.",
    "Sora/Video Diffusion": "Подходы к генерации видео — диффузия по времени и пространству."
  },

  "GUIDES": [
    {
      "id": "guide_prompts_images",
      "title": "Как писать промпты для картинок (Midjourney/SD)",
      "body": "Видео на русском: https://www.youtube.com/watch?v=x0wdJ8i7mHk\nКратко: сюжет → стиль → ракурс → свет → детали → negative prompt."
    },
    {
      "id": "guide_choose_assistant",
      "title": "Как выбрать ассистента для вопросов (ChatGPT/Claude/Perplexity)",
      "body": "Объяснения на русском: https://www.youtube.com/watch?v=Iq4vI8lm6II\nГде что лучше: источники — Perplexity; большие документы — Claude; универсальность — ChatGPT."
    },
    {
      "id": "guide_video_runway",
      "title": "Быстрый старт в Runway: текст-в-видео",
      "body": "Обзор на русском: https://www.youtube.com/watch?v=x1p9hgQ3y7k\nШаги: короткий сценарий → ассеты → черновик → правки → экспорт."
    },
    {
      "id": "guide_sd_local",
      "title": "Как запустить Stable Diffusion локально",
      "body": "Пошагово: https://www.youtube.com/watch?v=6cp4dUAS0QQ\nУстановка WebUI, модели SDXL, базовые параметры."
    },
    {
      "id": "guide_prompt_chatgpt",
      "title": "Промпт-шаблоны для ChatGPT",
      "body": "Примеры и лайфхаки: https://www.youtube.com/watch?v=wm0dHy5Tx6E\nИспользуйте роли, ограничения, формат ответа."
    },
    {
      "id": "guide_presentation_ai",
      "title": "Делаем презентацию с ИИ (Gamma/Tome/Canva)",
      "body": "Разбор инструментов: https://www.youtube.com/watch?v=UgXj57nfqg4\nКак из текста быстро получить приличные слайды."
    }
  ]
}

