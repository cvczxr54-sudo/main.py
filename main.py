import requests
import time
import random
import os
import threading
from deep_translator import GoogleTranslator

# 🔹 بيانات البوت
BOT_TOKEN = "8307530904:AAGWj80dF2C_z6lEExPafyjiER5Nd2mYo-Y"
BOT_ID = 8307530904
FILES_CHANNEL_ID = "-1003016286213"
CHANNELS_FILE = "channels.txt"
FIXED_CHANNELS = ["-1002912329306", "-1002003475956", "-1003016286306"]
FORCE_CHANNEL = "@STARMODbth"

# 🔹 API Modrinth
MODRINTH_API = "https://api.modrinth.com/v2/search?limit=50&index=newest"

# 🔹 تحميل وحفظ القنوات
def load_channels():
    if os.path.exists(CHANNELS_FILE):
        with open(CHANNELS_FILE, "r") as f:
            return f.read().splitlines()
    return []

def save_channel(chat_id):
    with open(CHANNELS_FILE, "a") as f:
        f.write(str(chat_id) + "\n")

MAIN_CHANNELS = set(FIXED_CHANNELS + load_channels())

# 🔹 ترجمة وقاموس عراقي
def translate_to_arabic(text):
    try:
        return GoogleTranslator(source="en", target="ar").translate(text)
    except:
        return text

def iraqi_fix(text):
    replacements = {
        "كريبر": "كريبر 💥",
        "بوابة النهاية": "بوابة النهاية 🚪",
        "الغوغاء": "الموبات",
        "حِزم البيانات": "داتا باك",
        "حِزم الموارد": "ريسورس باك",
        "مودباك": "مودباك (حزمة مودات كاملة)",
        "اللعبة": "اللعبة (ماينكرافت)",
        "أرنب": "خرگوش 🐇",
        "قروي": "قچقچي 😅",
        "سيف": "چفل",
        "درع": "درع فولادي",
        "سحر": "إنچانت",
        "وحش": "موب",
    }
    for wrong, iraqi in replacements.items():
        text = text.replace(wrong, iraqi)
    return text

# 🔹 الكليشة
def get_caption(mod_name, description_ar, loader, project_type, ram_text, file_link, version):
    if len(description_ar) > 400:
        description_ar = description_ar[:400] + "..."
    return f"""━━━━━━━✦✦━━━━━━━
⚔️ MOD: {mod_name} 🐉
━━━━━━━✦✦━━━━━━━

🔥 {description_ar}

⚙️ المشغل: {loader}
📌 النوع: {project_type}
🧩 الإصدار: {version}
💾 الرام المطلوب: {ram_text}

📥 [تحميل هنا]({file_link})

━━━━━━━✦✦━━━━━━━
⚠️ ما أبرّي الذمّة لأي واحد ياخذ الكلايش بدون ذكر الحقوق

✅ تابع قناة المطور: {FORCE_CHANNEL}

✦ [star mod](https://t.me/STARMODbth)
━━━━━━━✦✦━━━━━━━"""

# 🔹 جلب مشروع عشوائي
def get_random_project():
    while True:
        r = requests.get(MODRINTH_API).json()
        mods = [m for m in r["hits"] if m["project_type"] in ["mod", "modpack"]]
        if not mods:
            time.sleep(1)
            continue
        mod = random.choice(mods)
        project_id = mod["project_id"]
        mod_name = mod["title"]
        description_ar = iraqi_fix(translate_to_arabic(mod["description"]))
        versions_url = f"https://api.modrinth.com/v2/project/{project_id}/version"
        v = requests.get(versions_url).json()[0]
        file_url = v["files"][0]["url"]
        loaders = v.get("loaders", [])
        loader = loaders[0] if loaders else "غير معروف"
        game_versions = v.get("game_versions", [])
        version = game_versions[0] if game_versions else "غير محدد"
        ram_text = "4GB وفوك" if mod["project_type"] == "modpack" else "2GB وفوك"
        icon_url = mod.get("icon_url")
        screenshots = mod.get("gallery", [])
        image_url = screenshots[0]["url"] if screenshots else icon_url
        return mod_name, description_ar, file_url, loader, mod["project_type"], ram_text, image_url, version

# 🔹 البحث
def search_mod(query, chat_id):
    if "مود" not in query:
        return None
    try:
        query_en = GoogleTranslator(source="ar", target="en").translate(query)
    except:
        query_en = query
    r = requests.get(f"https://api.modrinth.com/v2/search?query={query_en}&limit=1").json()
    if not r.get("hits"):
        return None
    mod = r["hits"][0]
    project_id = mod["project_id"]
    mod_name = mod["title"]
    description_ar = iraqi_fix(translate_to_arabic(mod["description"]))
    v = requests.get(f"https://api.modrinth.com/v2/project/{project_id}/version").json()[0]
    file_url = v["files"][0]["url"]
    loader = v.get("loaders", ["غير معروف"])[0]
    version = v.get("game_versions", ["غير محدد"])[0]

    # تحميل الملف وإرساله للمستخدم
    filename = file_url.split("/")[-1]
    rfile = requests.get(file_url)
    with open(filename, "wb") as f:
        f.write(rfile.content)

    url_doc = f"https://api.telegram.org/bot{BOT_TOKEN}/sendDocument"
    with open(filename, "rb") as f:
        requests.post(url_doc, data={"chat_id": chat_id, "caption": f"📦 {mod_name}"}, files={"document": f}).json()

    caption = get_caption(mod_name, description_ar, loader, mod["project_type"], "2GB وفوك", "📂 الملف مرفق أعلاه", version)
    image_url = mod.get("icon_url")
    return caption, image_url

# 🔹 إرسال
def send_message_with_photo(chat_id, text, photo_url=None):
    if photo_url:
        url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendPhoto"
        requests.post(url, data={"chat_id": chat_id, "caption": text, "photo": photo_url, "parse_mode": "Markdown"})
    else:
        url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
        requests.post(url, data={"chat_id": chat_id, "text": text, "parse_mode": "Markdown"})

# 🔹 فحص القنوات الأدمن
def get_admin_channels():
    channels = []
    for ch in MAIN_CHANNELS:
        try:
            res = requests.get(f"https://api.telegram.org/bot{BOT_TOKEN}/getChatMember",
                               params={"chat_id": ch, "user_id": BOT_ID}).json()
            if res.get("ok") and res["result"]["status"] in ["administrator", "creator"]:
                channels.append(ch)
        except:
            continue
    return list(set(channels))

# 🔹 معالجة الرسائل (بحث)
def message_loop():
    update_id = None
    while True:
        try:
            res = requests.get(f"https://api.telegram.org/bot{BOT_TOKEN}/getUpdates",
                               params={"offset": update_id, "timeout": 5}).json()
            if res.get("ok"):
                for update in res["result"]:
                    if "message" in update:
                        msg = update["message"]
                        chat_id = msg["chat"]["id"]
                        text = msg.get("text", "")

                        if msg["chat"]["type"] in ["group", "supergroup", "channel"]:
                            if str(chat_id) not in MAIN_CHANNELS:
                                MAIN_CHANNELS.add(str(chat_id))
                                save_channel(chat_id)
                                print(f"✅ انضافت قناة جديدة: {chat_id}")

                        if chat_id > 0 and text:
                            result = search_mod(text, chat_id)
                            if result:
                                caption, photo = result
                                send_message_with_photo(chat_id, caption, photo_url=photo)

                    update_id = update["update_id"] + 1
        except Exception as e:
            print("❌ خطأ بالبحث:", e)
            time.sleep(2)

# 🔹 نشر تلقائي
def auto_post_loop():
    posted = set()
    while True:
        try:
            mod_name, description_ar, file_url, loader, project_type, ram_text, image_url, version = get_random_project()
            if mod_name in posted:
                continue
            posted.add(mod_name)

            filename = file_url.split("/")[-1]
            r = requests.get(file_url)
            with open(filename, "wb") as f:
                f.write(r.content)

            with open(filename, "rb") as f:
                res_doc = requests.post(
                    f"https://api.telegram.org/bot{BOT_TOKEN}/sendDocument",
                    data={"chat_id": FILES_CHANNEL_ID, "caption": f"📦 {mod_name}"},
                    files={"document": f}
                ).json()

            file_link = f"https://t.me/c/{FILES_CHANNEL_ID[4:]}/{res_doc['result']['message_id']}" if "result" in res_doc else "❌ رابط غير متوفر"
            caption = get_caption(mod_name, description_ar, loader, project_type, ram_text, file_link, version)

            for channel in get_admin_channels():
                send_message_with_photo(channel, caption, photo_url=image_url)

            print(f"✅ نشر: {mod_name}")
            time.sleep(480)
        except Exception as e:
            print("❌ خطأ بالنشر:", e)
            time.sleep(5)

# 🔹 تشغيل بخطين متوازيين
if __name__ == "__main__":
    threading.Thread(target=message_loop, daemon=True).start()
    auto_post_loop()