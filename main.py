import os
import re
import sys
import time
import json
import wave
import math
import struct
import asyncio
import requests
import subprocess
from google import genai
from google.genai import types
from playwright.async_api import async_playwright

# edge-tts না থাকলে স্বয়ংক্রিয়ভাবে ইনস্টল করে নেবে (১০০% একক ও স্থির বাংলাদেশি পুরুষ কণ্ঠের জন্য)
try:
    import edge_tts
except ImportError:
    subprocess.check_call([sys.executable, "-m", "pip", "install", "-q", "edge-tts"])
    import edge_tts

GEMINI_API_KEY = "AQ.Ab8RN6IPEYrK9gvGVL18GI7P-H8DjQZcKDo1qSvwRHlaWA80Zg"
TELEGRAM_BOT_TOKEN = "9244326114:AAHkfrSYV8icxghUmiGmXK3bYWuNnAU1Ucc"
TELEGRAM_CHAT_ID = "5582076880"

HISTORY_FILE = "history.json"
SAMPLE_RATE = 24000
VOICE_NAME = "bn-BD-PradeepNeural"  # ১০০% স্থির, স্পষ্ট ও স্বাভাবিক বাংলাদেশি পুরুষ কণ্ঠ

# Astafar স্টাইলের ডার্ক-নেভি ও প্রিমিয়াম স্টুডিও গ্রেডিয়েন্ট থিম
COLOR_THEMES = [
    {
        "name": "Deep Indigo Studio",
        "bg": "radial-gradient(circle at 22% 22%, #241748 0%, #0d0b1a 55%, #07060f 100%)",
        "accent": "#a78bfa",
        "accent_soft": "rgba(167, 139, 250, 0.16)",
        "hl_color": "#f59e0b",
        "green": "#10b981",
        "red": "#f43f5e"
    },
    {
        "name": "Midnight Slate & Amber",
        "bg": "radial-gradient(circle at 22% 22%, #182338 0%, #0b101b 55%, #06090f 100%)",
        "accent": "#38bdf8",
        "accent_soft": "rgba(56, 189, 248, 0.15)",
        "hl_color": "#fb923c",
        "green": "#10b981",
        "red": "#f43f5e"
    },
    {
        "name": "Obsidian Teal Studio",
        "bg": "radial-gradient(circle at 22% 22%, #0d2b30 0%, #071418 55%, #040a0c 100%)",
        "accent": "#2dd4bf",
        "accent_soft": "rgba(45, 212, 191, 0.15)",
        "hl_color": "#fde047",
        "green": "#22c55e",
        "red": "#fb7185"
    }
]

# মাস-অ্যাপিল ভাইরাল টপিক ব্যাংক
VIRAL_REELS_TOPICS = [
    "বন্ধু বা বাসার কেউ ফোন হাতে নিলে যাতে গ্যালারি বা চ্যাটে ঢুকতে না পারে তার ৩টি অফিশিয়াল প্রাইভেসি সেটিংস",
    "এআই ভয়েস ক্লোনিং স্ক্যাম থেকে পরিবারকে বাঁচানোর ৩টি জরুরি উপায় ও ফ্যামিলি কোডওয়ার্ড নিয়ম",
    "ফোনের গুগল কিবোর্ড বা জিবোর্ডের ৩টি গোপন ফিচার, বাংলায় লিখলে ইংরেজি হবে এবং টাইপিং স্পিড হবে দ্বিগুণ",
    "সাধারণ ফোনের ক্যামেরায় DSLR এর মতো ছবি তোলার ৩টি অফিশিয়াল প্রো-মোড সেটিংস, কোনো অ্যাপ ছাড়াই",
    "ফোনের স্ক্রিনে আসা বিরক্তিকর অ্যাডস চিরতরে বন্ধ করার ৩টি অফিশিয়াল সেটিংস, কোনো অ্যাপ ছাড়াই",
    "মোবাইল ইন্টারনেট স্লো হলে সুপার ফাস্ট করার ৩টি গোপন অফিশিয়াল সেটিংস, কোনো অ্যাপ ছাড়াই",
    "ফোন চুরি হলে চোর কিছুতেই ফোন বন্ধ করতে বা সিম খুলতে পারবে না, এই ৩টি অফিশিয়াল সেটিংস অন করুন",
    "বাংলাদেশের প্রাইভেট ও কর্পোরেট চাকরির বাজারে আগামী ২ বছরে কেন AI জানা ছাড়া ভালো চাকরি পাওয়া কঠিন হবে",
    "হোয়াটসঅ্যাপে ডিলিট করা মেসেজ পড়ুন কোনো থার্ড-পার্টি অ্যাপ ছাড়াই ফোনের অফিশিয়াল সেটিংস থেকে",
    "ভিডিও কলে ডিপফেইক প্রতারণা মাত্র ১ সেকেন্ডে ধরার গোপন হ্যান্ড-ওয়েভ টেস্ট ও বাঁচার উপায়",
    "ফোনের চার্জ দ্রুত শেষ হওয়া বন্ধ করে ব্যাটারি ব্যাকআপ দ্বিগুণ করার ৩টি অফিশিয়াল সেটিংস",
    "ChatGPT-তে এই ৩টি সিক্রেট প্রম্পট ব্যবহার করলে অফিসের ২ ঘণ্টার কাজ ৫ মিনিটে শেষ হবে",
    "আপনার কল অন্য কেউ শুনছে কি না *#21# কোড দিয়ে চেক করুন এবং ##002# দিয়ে চিরতরে বন্ধ করুন",
    "এআই দিয়ে বানানো ভুয়া ফটো চেনার ৪টি সূক্ষ্ম জায়গা যা খেয়াল করলে ১ সেকেন্ডেই ধরা যায়",
    "ফোনের স্টোরেজ ফুল হয়ে গেলে একটি ছবিও না মুছে ১০ জিবি খালি করার ৩টি অফিশিয়াল সেটিংস"
]

# ক্লিন ভেক্টর SVG আইকন লাইব্রেরি (কোনো ইমোজি নয়)
SVG_ICONS = {
    "pin": '<svg viewBox="0 0 24 24" width="38" height="38" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><line x1="12" y1="17" x2="12" y2="22"/><path d="M5 17h14v-1.76a2 2 0 0 0-1.11-1.79l-1.78-.9A2 2 0 0 1 15 10.76V6h1a2 2 0 0 0 0-4H8a2 2 0 0 0 0 4h1v4.76a2 2 0 0 1-1.11 1.79l-1.78.9A2 2 0 0 0 5 15.24Z"/></svg>',
    "lock": '<svg viewBox="0 0 24 24" width="38" height="38" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="11" width="18" height="11" rx="2" ry="2"/><path d="M7 11V7a5 5 0 0 1 10 0v4"/></svg>',
    "shield": '<svg viewBox="0 0 24 24" width="38" height="38" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/></svg>',
    "settings": '<svg viewBox="0 0 24 24" width="38" height="38" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="3"/><path d="M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 0 1-2.83 2.83l-.06-.06a1.65 1.65 0 0 0-1.82-.33 1.65 1.65 0 0 0-1 1.51V21a2 2 0 0 1-4 0v-.09A1.65 1.65 0 0 0 9 19.4a1.65 1.65 0 0 0-1.82.33l-.06.06a2 2 0 0 1-2.83-2.83l.06-.06a1.65 1.65 0 0 0 .33-1.82 1.65 1.65 0 0 0-1.51-1H3a2 2 0 0 1 0-4h.09A1.65 1.65 0 0 0 4.6 9a1.65 1.65 0 0 0-.33-1.82l-.06-.06a2 2 0 0 1 2.83-2.83l.06.06a1.65 1.65 0 0 0 1.82.33H9a1.65 1.65 0 0 0 1-1.51V3a2 2 0 0 1 4 0v.09a1.65 1.65 0 0 0 1 1.51 1.65 1.65 0 0 0 1.82-.33l.06-.06a2 2 0 0 1 2.83 2.83l-.06.06a1.65 1.65 0 0 0-.33 1.82V9a1.65 1.65 0 0 0 1.51 1H21a2 2 0 0 1 0 4h-.09a1.65 1.65 0 0 0-1.51 1z"/></svg>',
    "bolt": '<svg viewBox="0 0 24 24" width="38" height="38" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polygon points="13 2 3 14 12 14 11 22 21 10 12 10 13 2"/></svg>',
    "camera": '<svg viewBox="0 0 24 24" width="38" height="38" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M23 19a2 2 0 0 1-2 2H3a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h4l2-3h6l2 3h4a2 2 0 0 1 2 2z"/><circle cx="12" cy="13" r="4"/></svg>',
    "chat": '<svg viewBox="0 0 24 24" width="38" height="38" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/></svg>',
    "warning": '<svg viewBox="0 0 24 24" width="38" height="38" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M10.29 3.86L1.82 18a2 2 0 0 0 1.71 3h16.94a2 2 0 0 0 1.71-3L13.71 3.86a2 2 0 0 0-3.42 0z"/><line x1="12" y1="9" x2="12" y2="13"/><line x1="12" y1="17" x2="12.01" y2="17"/></svg>',
    "check": '<svg viewBox="0 0 24 24" width="24" height="24" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"><polyline points="20 6 9 17 4 12"/></svg>'
}

def get_icon(name):
    return SVG_ICONS.get(name, SVG_ICONS["settings"])

def load_history():
    if os.path.exists(HISTORY_FILE):
        with open(HISTORY_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
            if "used_video_indices" not in data:
                data["used_video_indices"] = []
            return data
    return {"used_topics": [], "used_video_indices": []}

def save_history(history):
    history["used_topics"] = history["used_topics"][-300:]
    with open(HISTORY_FILE, "w", encoding="utf-8") as f:
        json.dump(history, f, ensure_ascii=False, indent=2)

def get_available_flash_models(client):
    models_to_try = ['gemini-2.5-flash', 'gemini-3-flash-preview', 'gemini-flash-latest']
    try:
        for m in client.models.list():
            m_name = m.name.replace("models/", "")
            if "gemini" in m_name and ("flash" in m_name or "pro" in m_name) and "tts" not in m_name and "native" not in m_name and "live" not in m_name and m_name not in models_to_try:
                models_to_try.append(m_name)
    except Exception:
        pass
    return models_to_try

def extract_json_safely(raw_text):
    clean = re.sub(r'^```(?:json)?\s*|\s*```$', '', raw_text.strip(), flags=re.MULTILINE)
    start = clean.find('{')
    end = clean.rfind('}')
    if start != -1 and end != -1:
        clean = clean[start:end+1]
    return json.loads(clean)

def generate_with_retry(client, prompt, config, retries_per_round=3):
    models = get_available_flash_models(client)
    for attempt in range(retries_per_round):
        for model_name in models:
            try:
                res = client.models.generate_content(
                    model=model_name,
                    contents=prompt,
                    config=config
                )
                return extract_json_safely(res.text)
            except Exception as e:
                print(f"Model {model_name} failed (round {attempt+1}): {e}")
                continue
        wait_sec = 10 * (attempt + 1)
        print(f"⏳ সার্ভার ব্যস্ত আছে, {wait_sec} সেকেন্ড পর আবার চেষ্টা করা হচ্ছে...")
        time.sleep(wait_sec)
    raise Exception("All models failed after retries")

# ================= 100% CONSISTENT BANGLADESHI STUDIO VOICE (BEAT-BY-BEAT) =================
async def synthesize_beat_wav(text, out_wav):
    """
    প্রতিটি বিটের জন্য একদম একই বাংলাদেশি পুরুষ কণ্ঠ (bn-BD-PradeepNeural) তৈরি করে
    এবং তার নিখুঁত দৈর্ঘ্য (সেকেন্ডে) রিটার্ন করে।
    """
    clean_text = text.replace("/", "").replace("*", "").strip()
    if not clean_text:
        clean_text = "দেখুন।"
    mp3_path = out_wav.replace(".wav", ".mp3")
    communicate = edge_tts.Communicate(clean_text, VOICE_NAME, rate="+6%", pitch="-2Hz")
    await communicate.save(mp3_path)

    # ক্লিন স্টুডিও EQ এবং নীরবতা ছাটাই (যাতে দুই বিটের মাঝে অযথা গ্যাপ না থাকে)
    subprocess.run([
        "ffmpeg", "-y", "-i", mp3_path,
        "-af", (
            "silenceremove=start_periods=1:start_silence=0.05:start_threshold=-45dB,"
            "highpass=f=75,equalizer=f=150:width_type=h:width=90:g=2.5,"
            "equalizer=f=3000:width_type=h:width=600:g=1.8,"
            "acompressor=threshold=-18dB:ratio=2.2:makeup=2.5dB"
        ),
        "-ar", str(SAMPLE_RATE), "-ac", "1", "-c:a", "pcm_s16le", out_wav
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    with wave.open(out_wav, "rb") as wf:
        return wf.getnframes() / float(wf.getframerate())

def make_sfx_samples(kind):
    sr = SAMPLE_RATE
    out = []
    if kind == "whoosh":
        dur = 0.20
        for i in range(int(sr * dur)):
            t = i / sr
            env = math.sin(math.pi * t / dur) ** 1.6
            freq = 140 + 420 * (t / dur)
            val = env * (0.42 * math.sin(2 * math.pi * freq * t) + 0.24 * math.sin(2 * math.pi * (freq * 1.5) * t))
            out.append(int(max(-1, min(1, val)) * 11500))
    elif kind == "pop":
        dur = 0.065
        for i in range(int(sr * dur)):
            t = i / sr
            env = math.exp(-40 * t)
            freq = 440 + 520 * (t / dur)
            val = env * math.sin(2 * math.pi * freq * t)
            out.append(int(max(-1, min(1, val)) * 13500))
    elif kind == "click":
        dur = 0.045
        for i in range(int(sr * dur)):
            t = i / sr
            env = math.exp(-62 * t)
            val = env * (0.65 * math.sin(2 * math.pi * 1300 * t) + 0.35 * math.sin(2 * math.pi * 2600 * t))
            out.append(int(max(-1, min(1, val)) * 15000))
    elif kind == "ding":
        dur = 0.16
        for i in range(int(sr * dur)):
            t = i / sr
            env = math.exp(-18 * t)
            val = env * (0.55 * math.sin(2 * math.pi * 880 * t) + 0.35 * math.sin(2 * math.pi * 1320 * t))
            out.append(int(max(-1, min(1, val)) * 12500))
    return out

def assemble_scene_audio_with_sfx(beat_wavs, sfx_kinds, out_wav):
    """
    একটি দৃশ্যের সব বিটের অডিও জোড়া দিয়ে প্রতি বিটের নিখুঁত শুরুর সময় (beat_starts_sec)
    বের করে এবং ঠিক সেই মিলিসেকেন্ডে ক্রিস্প SFX মিক্স করে (কোনো BGM নেই)।
    """
    gap_samples = int(SAMPLE_RATE * 0.14)  # বিটের মাঝে স্বাভাবিক ০.১৪ সেকেন্ডের শ্বাস নেওয়ার বিরতি
    combined = []
    beat_starts = []
    sfx_events = [(0.02, "whoosh")]

    for idx, wav_path in enumerate(beat_wavs):
        start_sec = len(combined) / float(SAMPLE_RATE)
        beat_starts.append(round(start_sec, 3))
        if idx < len(sfx_kinds) and sfx_kinds[idx]:
            sfx_events.append((start_sec + 0.04, sfx_kinds[idx]))

        with wave.open(wav_path, "rb") as wf:
            n_frames = wf.getnframes()
            samples = list(struct.unpack(f"<{n_frames}h", wf.readframes(n_frames)))
        combined.extend(samples)
        combined.extend([0] * gap_samples)

    total_samples = len(combined)
    for delay_sec, sfx_kind in sfx_events:
        sfx_data = make_sfx_samples(sfx_kind)
        start_idx = int(delay_sec * SAMPLE_RATE)
        for j, s_val in enumerate(sfx_data):
            pos = start_idx + j
            if 0 <= pos < total_samples:
                combined[pos] += s_val

    out_bytes = bytearray()
    for val in combined:
        out_bytes.extend(struct.pack("<h", max(-32700, min(32700, val))))

    with wave.open(out_wav, "wb") as wf:
        wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(SAMPLE_RATE)
        wf.writeframes(out_bytes)

    total_dur = total_samples / float(SAMPLE_RATE)
    return beat_starts, total_dur

# ================= STORYTELLING BEAT-BY-BEAT SCRIPT GENERATOR =================
def generate_story_script(history):
    client = genai.Client(api_key=GEMINI_API_KEY)
    used_indices = history.get("used_video_indices", [])
    if len(used_indices) >= len(VIRAL_REELS_TOPICS):
        used_indices = []

    next_idx = 0
    for i in range(len(VIRAL_REELS_TOPICS)):
        if i not in used_indices:
            next_idx = i
            break

    topic = VIRAL_REELS_TOPICS[next_idx]
    past_str = ", ".join(history.get("used_topics", [])[-30:])

    prompt = f"""
    আজকের ফুল এইচডি (16:9) ভিডিওর বিষয়: "{topic}"।
    আগের পোস্ট: [{past_str}]

    তোমার কাজ হলো: একজন বন্ধুর মতো সহজ, আন্তরিক ও গল্প বলার ভঙ্গিতে একটি **বিট-বাই-বিট (Beat-by-Beat) সিঙ্কড ভিডিও স্ক্রিপ্ট** তৈরি করা।

    কঠোর নিয়মাবলি (অবশ্যই মানবে):
    ১. **কোনো বইয়ের ভাষা বা নিউজরিডার টোন চলবে না!** *"আজকের এই ভিডিওতে আমি আপনাদের দেখাবো"*, *"চলুন বিস্তারিত দেখে নেয়া যাক"*, *"বিষয়টি অস্বস্তিকর হতে পারে"*—এইসব রোবটিক বাক্য একদম নিষিদ্ধ!
    ২. **বন্ধুর মতো গল্প বলো:** *"আচ্ছা, একটা কথা বলুন তো..."*, *"ধরুন আপনার বন্ধু ফোনটা হাতে নিলো..."*, *"তখন মনের ভেতর একটা চাপা ভয় কাজ করে না?"*, *"ভয় পাওয়ার কিচ্ছু নেই..."*, *"ব্যাস, কাজ শেষ!"*—এই ধরনের প্রাণবন্ত বাংলাদেশি কথ্য ভাষায় লিখবে।
    ৩. **প্রতিটি দৃশ্যে `beats` অ্যারে থাকবে**, যেখানে প্রতিটি বিট হবে **মাত্র ১টি ছোট বাক্য (৮ থেকে ১৪ শব্দ)**। বক্তা যে বিটটি বলবে, স্ক্রিনে ঠিক সেই মুহূর্তে ওই বিটের গ্রাফিক্স বা ধাপটি ভেসে উঠবে!
    ৪. এম-ড্যাশ (—) ব্যবহার করবে না। শুধুমাত্র `fb_caption`-এ সংবেদনশীল শব্দে '/' দেবে (যেমন: প্র/তা/র/ণা, হ্যা/ক, বি/কা/শ, ন/গ/দ, ফাঁ/দ)। ভিডিওর ভেতরের টেক্সট বা বিটে '/' দেবে না।

    JSON ফরম্যাট (ঠিক ৭টি দৃশ্য, প্রতিটি দৃশ্যে ৩-৪টি বিট):
    {{
      "topic_title": "শিরোনাম",
      "thumb_top_tag": "৩টি official settings",
      "thumb_line_1": "প্রথম লাইন (২-৩ শব্দ)",
      "thumb_line_2": "দ্বিতীয় লাইন (২-৩ শব্দ)",
      "thumb_sub_pill": "কোনো অ্যাপ ছাড়াই",
      "thumb_icon_name": "pin বা lock বা shield বা settings বা bolt বা camera বা chat",
      "fb_caption": "ফেসবুকের জন্য বন্ধুসুলভ ক্যাপশন (হুক + 1️⃣, 2️⃣, 3️⃣ পয়েন্ট + কমেন্ট প্রশ্ন + হ্যাশট্যাগ)।",
      "scenes": [
        {{
          "layout": "story_hook",
          "heading": "গল্পের হুক শিরোনাম (৪-৫ শব্দ)",
          "highlight_word": "হাইলাইট শব্দ",
          "phone_header": "Phone / Gallery / Call",
          "pills": ["প্রথম দুশ্চিন্তা (৩-৪ শব্দ)", "দ্বিতীয় দুশ্চিন্তা (৩-৪ শব্দ)", "আসল ঝুঁকি (৩-৪ শব্দ)"],
          "beats": [
            "বিট ১: বন্ধুর মতো প্রশ্ন বা গল্প দিয়ে শুরু (৮-১৩ শব্দ)।",
            "বিট ২: প্রথম পিলের সাথে মিল রেখে কথা (৮-১৩ শব্দ)।",
            "বিট ৩: দ্বিতীয় পিলের সাথে মিল রেখে কথা (৮-১৩ শব্দ)।",
            "বিট ৪: তৃতীয় লাল সতর্কতার সাথে মিল রেখে কথা (৮-১৩ শব্দ)।"
          ]
        }},
        {{
          "layout": "visual_meter",
          "heading": "কেন এটি এত জরুরি? (৪-৬ শব্দ)",
          "meter_label_1": "ঝুঁকি / সমস্যা (যেমন: সাধারণ অবস্থা)",
          "meter_pct_1": 85,
          "meter_label_2": "নিরাপত্তা / সমাধান (যেমন: সেটিংস অন করলে)",
          "meter_pct_2": 100,
          "stamp_text": "৯৯% মানুষই জানেন না!",
          "beats": [
            "বিট ১: সাধারণ মানুষ কী ভুল করে (৮-১৩ শব্দ)।",
            "বিট ২: প্রথম বার চার্টের ব্যাখ্যা (৮-১৩ শব্দ)।",
            "বিট ৩: লাল স্ট্যাম্পের সাথে দারুণ তথ্য (৮-১৩ শব্দ)।"
          ]
        }},
        {{
          "layout": "three_pillars",
          "heading": "ফোনেই আছে ৩টি অফিশিয়াল সমাধান",
          "highlight_word": "৩টি",
          "cards": [
            {{"icon": "pin", "title": "সমাধান ১"}},
            {{"icon": "lock", "title": "সমাধান ২"}},
            {{"icon": "shield", "title": "সমাধান ৩"}}
          ],
          "bottom_pill": "এক টাকাও খরচ নেই, কোনো অ্যাপ লাগবে না",
          "beats": [
            "বিট ১: ভয় পাওয়ার কিচ্ছু নেই, ফোনেই আছে ৩টি অফিশিয়াল উপায় (৯-১৩ শব্দ)।",
            "বিট ২: প্রথম কার্ডের নাম বলে ছোট্ট পরিচয় (৭-১১ শব্দ)।",
            "বিট ৩: দ্বিতীয় কার্ডের নাম বলে ছোট্ট পরিচয় (৭-১১ শব্দ)।",
            "বিট ৪: তৃতীয় কার্ডের নাম এবং কোনো অ্যাপ লাগবে না জানানো (৮-১২ শব্দ)।"
          ]
        }},
        {{
          "layout": "step_demo",
          "step_badge": "১ নম্বর",
          "step_title": "১ম সেটিংসের নাম",
          "phone_title": "Settings",
          "checklist": ["ধাপ ১ (যেমন: ফোনের Settings-এ যান)", "ধাপ ২ (যেমন: Security অপশনে ঢুকুন)", "ধাপ ৩ (যেমন: অপশনটি চালু করুন)"],
          "phone_rows": ["প্রথম মেনু", "দ্বিতীয় মেনু", "টার্গেট সুইচ"],
          "target_row": 2,
          "beats": [
            "বিট ১: প্রথমেই যেটা করবেন, সরাসরি ফোনের সেটিংসে চলে যান (৯-১৩ শব্দ)।",
            "বিট ২: দ্বিতীয় ধাপটি পরিষ্কারভাবে বলো (৯-১৩ শব্দ)।",
            "বিট ৩: তৃতীয় ধাপে সুইচটি অন করার নির্দেশ দাও (৯-১৩ শব্দ)।",
            "বিট ৪: এটি অন করলে ঠিক কী সুবিধা হবে তা ১ লাইনে বলো (৯-১৩ শব্দ)।"
          ]
        }},
        {{
          "layout": "step_demo",
          "step_badge": "২ নম্বর",
          "step_title": "২য় সেটিংসের নাম",
          "phone_title": "Privacy",
          "checklist": ["ধাপ ১", "ধাপ ২", "ধাপ ৩"],
          "phone_rows": ["অপশন ১", "টার্গেট সুইচ", "অপশন ৩"],
          "target_row": 1,
          "beats": [
            "বিট ১: এবার আসি দুই নম্বর দারুণ সেটিংসে (৯-১৩ শব্দ)।",
            "বিট ২: দ্বিতীয় ধাপটি সহজ করে বলো (৯-১৩ শব্দ)।",
            "বিট ৩: সুইচটি চালু করার কথা বলো (৯-১৩ শব্দ)।",
            "বিট ৪: এর বাস্তব উপকারিতা ১ লাইনে বলো (৯-১৩ শব্দ)।"
          ]
        }},
        {{
          "layout": "step_demo",
          "step_badge": "৩ নম্বর",
          "step_title": "৩য় সেটিংসের নাম",
          "phone_title": "Advanced",
          "checklist": ["ধাপ ১", "ধাপ ২", "ধাপ ৩"],
          "phone_rows": ["টার্গেট সুইচ", "অপশন ২", "অপশন ৩"],
          "target_row": 0,
          "beats": [
            "বিট ১: সবশেষ এবং সবচেয়ে কাজের তিন নম্বর সেটিংস (৯-১৩ শব্দ)।",
            "বিট ২: দ্বিতীয় ধাপটি বলো (৯-১৩ শব্দ)।",
            "বিট ৩: সুইচটি চালু করে দিন (৯-১৩ শব্দ)।",
            "বিট ৪: ব্যাস, এখন আপনার ফোন একদম প্রো-লেভেলের মতো কাজ করবে (৯-১৩ শব্দ)।"
          ]
        }},
        {{
          "layout": "smart_outro",
          "heading": "এই ৩টির মধ্যে কোনটা আপনার আগে জানা ছিল?",
          "summary_pills": ["১০০% অফিশিয়াল", "কোনো অ্যাপ ছাড়াই", "এখনই ট্রাই করুন"],
          "cta_pill": "কমেন্টে জানান এবং ভিডিওটি শেয়ার করুন",
          "beats": [
            "বিট ১: দেখলেন তো, কোনো বাড়তি অ্যাপ ছাড়াই কাজটা কত সহজ!",
            "বিট ২: এই তিনটার মধ্যে কোন সেটিংসটা আপনার আগে থেকেই জানা ছিল, কমেন্টে অবশ্যই জানাবেন।",
            "বিট ৩: আর ভিডিওটা কাজের মনে হলে শেয়ার করে বন্ধুদেরও জানার সুযোগ করে দিন।"
          ]
        }}
      ]
    }}
    """

    config = types.GenerateContentConfig(response_mime_type="application/json", temperature=0.78)
    data = generate_with_retry(client, prompt, config)
    return data, next_idx

def format_hl(text, hl, color):
    text = text.replace("/", "")
    hl = (hl or "").replace("/", "")
    if hl and hl in text:
        return text.replace(hl, f'<span style="color:{color};">{hl}</span>')
    return text

# ================= MILLISECOND BEAT-SYNCED MOTION GRAPHICS RENDERER =================
def build_beat_synced_scene_html(scene, beat_starts, total_dur, theme):
    """
    প্রতিটি HTML এলিমেন্ট এবং ফোনের ক্লিক/টগল অ্যানিমেশন ঠিক `beat_starts` (মিলিসেকেন্ড)
    অনুযায়ী ট্রিগার হয়, ফলে ভয়েসের সাথে স্ক্রিনের ১০০% নিখুঁত মিল থাকে!
    """
    layout = scene.get("layout", "story_hook")
    # নিরাপদভাবে অন্তত ৪টি টাইমস্ট্যাম্প রাখা
    bs = list(beat_starts)
    while len(bs) < 4:
        bs.append(round(bs[-1] + 2.0, 2) if bs else 0.2)

    b0, b1, b2, b3 = [int(x * 1000) for x in bs[:4]]

    base_css = f"""
        @import url('https://fonts.googleapis.com/css2?family=Hind+Siliguri:wght@500;600;700&display=swap');
        * {{ box-sizing: border-box; margin: 0; padding: 0; }}
        body {{
            width: 1920px; height: 1080px;
            background: {theme['bg']};
            font-family: 'Hind Siliguri', 'Noto Sans Bengali', sans-serif;
            color: #f8fafc; overflow: hidden;
            padding: 85px 115px;
            display: flex; flex-direction: column; justify-content: center;
            position: relative;
        }}
        .ambient-orb {{
            position: absolute; width: 700px; height: 700px; border-radius: 50%;
            background: radial-gradient(circle, {theme['accent_soft']} 0%, transparent 70%);
            top: -120px; left: -100px; pointer-events: none;
            animation: orbFloat 6s ease-in-out infinite alternate;
        }}
        @keyframes orbFloat {{
            0% {{ transform: translate(0, 0) scale(1); }}
            100% {{ transform: translate(60px, 40px) scale(1.12); }}
        }}
        @keyframes floatPhone {{
            0%, 100% {{ transform: translateY(0px); }}
            50% {{ transform: translateY(-10px); }}
        }}
        .glass {{
            background: rgba(255, 255, 255, 0.045);
            border: 2px solid rgba(255, 255, 255, 0.12);
            backdrop-filter: blur(12px);
            border-radius: 24px;
            transition: all 0.5s cubic-bezier(0.22, 1, 0.36, 1);
        }}
        .reveal {{
            opacity: 0; transform: translateY(28px) scale(0.96);
            transition: all 0.48s cubic-bezier(0.22, 1, 0.36, 1);
        }}
        .reveal.show {{ opacity: 1; transform: translateY(0) scale(1); }}

        .step-card {{
            opacity: 0; transform: translateX(-30px);
            transition: all 0.48s cubic-bezier(0.22, 1, 0.36, 1);
        }}
        .step-card.active {{
            opacity: 1; transform: translateX(0) scale(1.02);
            border-color: {theme['hl_color']} !important;
            background: rgba(255, 255, 255, 0.09) !important;
            box-shadow: 0 12px 35px rgba(0,0,0,0.45);
        }}
        .step-card.done {{
            opacity: 0.58; transform: translateX(0) scale(0.98);
            border-color: rgba(16, 185, 129, 0.45) !important;
        }}
        .step-card.done .step-badge-circle {{
            background: {theme['green']} !important; color: #052e16 !important;
        }}

        .phone-frame {{
            width: 480px; height: 820px;
            background: #0c0e18;
            border: 8px solid rgba(255, 255, 255, 0.15);
            border-radius: 54px; padding: 28px 24px;
            display: flex; flex-direction: column;
            box-shadow: 0 35px 90px rgba(0,0,0,0.75), 0 0 60px {theme['accent_soft']};
            animation: floatPhone 4.5s ease-in-out infinite;
            position: relative;
        }}
        .p-row {{
            padding: 24px 22px; border-radius: 18px;
            display: flex; justify-content: space-between; align-items: center;
            font-size: 28px; font-weight: 600;
            background: rgba(255,255,255,0.05); border: 2px solid rgba(255,255,255,0.08);
            transition: all 0.4s ease;
            position: relative;
        }}
        .p-row.lit {{
            background: rgba(16,185,129,0.18); border-color: {theme['green']};
            transform: scale(1.03);
        }}
        .sw-track {{
            width: 70px; height: 38px; border-radius: 24px; padding: 4px;
            background: #334155; transition: background 0.35s ease;
        }}
        .sw-knob {{
            width: 30px; height: 30px; border-radius: 50%; background: #fff;
            transition: transform 0.35s cubic-bezier(0.34, 1.56, 0.64, 1);
        }}
        .sw-track.on {{ background: {theme['green']}; }}
        .sw-track.on .sw-knob {{ transform: translateX(32px); }}

        .tap-dot {{
            position: absolute; right: 24px; top: 18px;
            width: 50px; height: 50px; border-radius: 50%;
            background: rgba(253, 224, 71, 0.85); border: 4px solid #fff;
            opacity: 0; transform: scale(1.6);
            transition: all 0.35s ease; pointer-events: none;
        }}
        .tap-dot.tapping {{
            opacity: 1; transform: scale(0.85);
            box-shadow: 0 0 0 22px rgba(253, 224, 71, 0.35);
        }}

        .bar-fill {{
            height: 100%; width: 0%; border-radius: 14px;
            transition: width 1.1s cubic-bezier(0.22, 1, 0.36, 1);
        }}
        .stamp {{
            opacity: 0; transform: scale(2.2) rotate(-8deg);
            transition: all 0.4s cubic-bezier(0.22, 1, 0.36, 1);
        }}
        .stamp.slam {{ opacity: 1; transform: scale(1) rotate(-4deg); }}
    """

    js_timeline = ""

    if layout == "story_hook":
        pills = scene.get("pills", ["পিল ১", "পিল ২", "পিল ৩"])
        while len(pills) < 3:
            pills.append("গুরুত্বপূর্ণ তথ্য")

        rows = "".join([
            f'<div id="pr{i}" class="p-row" style="margin-bottom:14px;"><div style="display:flex;align-items:center;gap:14px;"><div style="width:36px;height:36px;border-radius:50%;background:{c};"></div><div style="width:180px;height:14px;background:rgba(255,255,255,0.28);border-radius:8px;"></div></div><span style="color:#64748b;">›</span></div>'
            for i, c in enumerate(["#f43f5e", "#38bdf8", "#f59e0b", "#10b981"])
        ])

        body_html = f"""
        <div style="display:flex;align-items:center;justify-content:space-between;gap:90px;z-index:2;">
            <div style="flex:1.25;display:flex;flex-direction:column;gap:28px;">
                <div id="h0" class="reveal" style="font-size:66px;font-weight:700;line-height:1.22;">
                    {format_hl(scene.get('heading', ''), scene.get('highlight_word', ''), theme['hl_color'])}
                </div>
                <div id="p1" class="glass reveal" style="padding:22px 34px;font-size:36px;font-weight:600;width:fit-content;">{pills[0].replace('/', '')}</div>
                <div id="p2" class="glass reveal" style="padding:22px 34px;font-size:36px;font-weight:600;width:fit-content;">{pills[1].replace('/', '')}</div>
                <div id="p3" class="reveal" style="padding:22px 36px;font-size:36px;font-weight:700;width:fit-content;border-radius:24px;background:rgba(244,63,94,0.18);border:2px solid {theme['red']};color:#fda4af;">{pills[2].replace('/', '')}</div>
            </div>
            <div class="phone-frame">
                <div style="width:120px;height:22px;background:#000;border-radius:14px;margin:0 auto 24px auto;"></div>
                <div style="font-size:30px;font-weight:700;color:{theme['accent']};margin-bottom:24px;padding-bottom:12px;border-bottom:1px solid rgba(255,255,255,0.12);">{scene.get('phone_header', 'Phone Apps').replace('/', '')}</div>
                {rows}
            </div>
        </div>"""

        js_timeline = f"""
        setTimeout(() => document.getElementById('h0').classList.add('show'), {max(30, b0)});
        setTimeout(() => {{ document.getElementById('p1').classList.add('show'); document.getElementById('pr0').classList.add('lit'); }}, {b1});
        setTimeout(() => {{ document.getElementById('p2').classList.add('show'); document.getElementById('pr0').classList.remove('lit'); document.getElementById('pr1').classList.add('lit'); }}, {b2});
        setTimeout(() => {{ document.getElementById('p3').classList.add('show'); document.getElementById('pr1').classList.remove('lit'); document.getElementById('pr2').classList.add('lit'); }}, {b3});
        """

    elif layout == "visual_meter":
        p1 = min(max(int(scene.get("meter_pct_1", 85)), 20), 100)
        p2 = min(max(int(scene.get("meter_pct_2", 100)), 20), 100)
        body_html = f"""
        <div style="display:flex;flex-direction:column;align-items:center;justify-content:center;gap:44px;z-index:2;width:100%;">
            <div id="mh" class="reveal" style="font-size:70px;font-weight:700;text-align:center;">{scene.get('heading', '').replace('/', '')}</div>
            <div class="glass" style="width:1280px;padding:46px 56px;display:flex;flex-direction:column;gap:36px;">
                <div>
                    <div style="display:flex;justify-content:space-between;font-size:34px;font-weight:700;margin-bottom:14px;">
                        <span>{scene.get('meter_label_1', 'সাধারণ অবস্থা').replace('/', '')}</span><span style="color:{theme['red']};">{p1}%</span>
                    </div>
                    <div style="height:34px;background:rgba(255,255,255,0.1);border-radius:14px;overflow:hidden;">
                        <div id="bf1" class="bar-fill" style="background:linear-gradient(90deg, #e11d48, #fb7185);"></div>
                    </div>
                </div>
                <div>
                    <div style="display:flex;justify-content:space-between;font-size:34px;font-weight:700;margin-bottom:14px;">
                        <span>{scene.get('meter_label_2', 'সঠিক সেটিংসের পর').replace('/', '')}</span><span style="color:{theme['green']};">{p2}%</span>
                    </div>
                    <div style="height:34px;background:rgba(255,255,255,0.1);border-radius:14px;overflow:hidden;">
                        <div id="bf2" class="bar-fill" style="background:linear-gradient(90deg, #059669, #34d399);"></div>
                    </div>
                </div>
            </div>
            <div id="mst" class="stamp" style="padding:18px 50px;border:4px solid {theme['red']};border-radius:16px;font-size:46px;font-weight:700;color:{theme['red']};">
                {scene.get('stamp_text', '৯৯% মানুষই জানেন না!').replace('/', '')}
            </div>
        </div>"""

        js_timeline = f"""
        setTimeout(() => document.getElementById('mh').classList.add('show'), {max(30, b0)});
        setTimeout(() => {{ document.getElementById('bf1').style.width = '{p1}%'; }}, {b1});
        setTimeout(() => {{ document.getElementById('bf2').style.width = '{p2}%'; document.getElementById('mst').classList.add('slam'); }}, {b2});
        """

    elif layout == "three_pillars":
        cards = scene.get("cards", [{"icon": "pin", "title": "ধাপ ১"}, {"icon": "lock", "title": "ধাপ ২"}, {"icon": "shield", "title": "ধাপ ৩"}])
        while len(cards) < 3:
            cards.append({"icon": "settings", "title": "স্মার্ট সেটিংস"})

        cards_html = ""
        for i, c in enumerate(cards[:3]):
            cards_html += f"""
            <div id="tc{i}" class="glass reveal" style="flex:1;padding:54px 36px;display:flex;flex-direction:column;align-items:center;text-align:center;gap:28px;border-color:rgba(167,139,250,0.3);">
                <div style="width:96px;height:96px;border-radius:50%;background:{theme['accent_soft']};border:2px solid {theme['accent']};display:flex;align-items:center;justify-content:center;color:{theme['accent']};">
                    {get_icon(c.get('icon', 'settings'))}
                </div>
                <div style="font-size:38px;font-weight:700;line-height:1.3;">{c.get('title', '').replace('/', '')}</div>
            </div>"""

        body_html = f"""
        <div style="display:flex;flex-direction:column;align-items:center;gap:50px;z-index:2;">
            <div id="th" class="reveal" style="font-size:64px;font-weight:700;text-align:center;">
                {format_hl(scene.get('heading', ''), scene.get('highlight_word', ''), theme['accent'])}
            </div>
            <div style="display:flex;gap:36px;width:100%;">{cards_html}</div>
            <div id="tbot" class="reveal" style="padding:18px 48px;border-radius:50px;background:{theme['green']};color:#052e16;font-size:36px;font-weight:700;">
                ✓ {scene.get('bottom_pill', 'শতভাগ অফিশিয়াল ও নিরাপদ').replace('/', '')}
            </div>
        </div>"""

        js_timeline = f"""
        setTimeout(() => document.getElementById('th').classList.add('show'), {max(30, b0)});
        setTimeout(() => document.getElementById('tc0').classList.add('show'), {b1});
        setTimeout(() => document.getElementById('tc1').classList.add('show'), {b2});
        setTimeout(() => {{ document.getElementById('tc2').classList.add('show'); document.getElementById('tbot').classList.add('show'); }}, {b3});
        """

    elif layout == "step_demo":
        checklist = scene.get("checklist", ["ধাপ ১", "ধাপ ২", "ধাপ ৩"])
        while len(checklist) < 3:
            checklist.append("সেটিংস চালু করুন")
        rows = scene.get("phone_rows", ["অপশন ১", "অপশন ২", "টার্গেট সুইচ"])
        t_row = min(scene.get("target_row", 2), len(rows) - 1)

        steps_html = ""
        for i, st in enumerate(checklist[:3]):
            steps_html += f"""
            <div id="sc{i}" class="glass step-card" style="padding:26px 32px;display:flex;align-items:center;gap:22px;font-size:36px;font-weight:600;">
                <div id="sb{i}" class="step-badge-circle" style="width:48px;height:48px;border-radius:50%;background:{theme['accent_soft']};border:2px solid {theme['accent']};color:#fff;display:flex;align-items:center;justify-content:center;font-size:26px;font-weight:700;flex-shrink:0;">{i+1}</div>
                <span>{st.replace('/', '')}</span>
            </div>"""

        p_rows_html = ""
        for i, r in enumerate(rows[:3]):
            is_t = (i == t_row)
            sw = f'<div id="sw_t" class="sw-track"><div class="sw-knob"></div></div>' if is_t else '<span style="color:#64748b;font-size:30px;">›</span>'
            tap = '<div id="tap_t" class="tap-dot"></div>' if is_t else ''
            p_rows_html += f'<div id="pr_{i}" class="p-row" style="margin-bottom:18px;"><span>{r.replace("/", "")}</span>{sw}{tap}</div>'

        body_html = f"""
        <div style="display:flex;flex-direction:column;gap:40px;height:100%;justify-content:center;z-index:2;">
            <div style="display:flex;align-items:center;gap:18px;">
                <span style="background:{theme['green']};color:#052e16;padding:10px 28px;border-radius:14px;font-size:32px;font-weight:700;">{scene.get('step_badge', '১ নম্বর').replace('/', '')}</span>
                <span class="glass" style="padding:10px 30px;font-size:34px;font-weight:700;">{scene.get('step_title', '').replace('/', '')}</span>
            </div>
            <div style="display:flex;align-items:center;justify-content:space-between;gap:80px;">
                <div style="flex:1.25;display:flex;flex-direction:column;gap:24px;">
                    {steps_html}
                    <div id="done_pill" class="reveal" style="padding:16px 32px;border-radius:18px;background:rgba(16,185,129,0.16);border:2px solid {theme['green']};color:#6ee7b7;font-size:32px;font-weight:700;width:fit-content;">
                        ✓ সেটিংস সফলভাবে চালু হয়েছে
                    </div>
                </div>
                <div class="phone-frame" style="height:710px;">
                    <div style="font-size:30px;font-weight:700;color:{theme['accent']};margin-bottom:26px;padding-bottom:14px;border-bottom:1px solid rgba(255,255,255,0.12);">← {scene.get('phone_title', 'Settings').replace('/', '')}</div>
                    <div>{p_rows_html}</div>
                </div>
            </div>
        </div>"""

        check_svg = get_icon("check").replace("'", "\\'")
        js_timeline = f"""
        setTimeout(() => {{
            document.getElementById('sc0').classList.add('active');
            document.getElementById('pr_0').classList.add('lit');
        }}, {max(30, b0)});
        setTimeout(() => {{
            document.getElementById('sc0').classList.remove('active');
            document.getElementById('sc0').classList.add('done');
            document.getElementById('sb0').innerHTML = '{check_svg}';
            document.getElementById('sc1').classList.add('active');
            document.getElementById('pr_0').classList.remove('lit');
            document.getElementById('pr_1').classList.add('lit');
        }}, {b1});
        setTimeout(() => {{
            document.getElementById('sc1').classList.remove('active');
            document.getElementById('sc1').classList.add('done');
            document.getElementById('sb1').innerHTML = '{check_svg}';
            document.getElementById('sc2').classList.add('active');
            document.getElementById('pr_1').classList.remove('lit');
            document.getElementById('pr_{t_row}').classList.add('lit');
            document.getElementById('tap_t').classList.add('tapping');
            setTimeout(() => {{
                document.getElementById('sw_t').classList.add('on');
                document.getElementById('tap_t').classList.remove('tapping');
            }}, 320);
        }}, {b2});
        setTimeout(() => {{
            document.getElementById('sc2').classList.remove('active');
            document.getElementById('sc2').classList.add('done');
            document.getElementById('sb2').innerHTML = '{check_svg}';
            document.getElementById('done_pill').classList.add('show');
        }}, {b3});
        """

    else:  # smart_outro
        spills = scene.get("summary_pills", ["১০০% অফিশিয়াল", "কোনো অ্যাপ ছাড়াই", "এখনই ট্রাই করুন"])
        while len(spills) < 3:
            spills.append("নিরাপদ")
        body_html = f"""
        <div style="display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;gap:42px;z-index:2;">
            <div style="display:flex;gap:22px;">
                <div id="sp0" class="glass reveal" style="padding:14px 32px;font-size:30px;font-weight:700;border-color:{theme['green']};color:#6ee7b7;">✓ {spills[0].replace('/', '')}</div>
                <div id="sp1" class="glass reveal" style="padding:14px 32px;font-size:30px;font-weight:700;border-color:{theme['accent']};color:#e2e8f0;">✓ {spills[1].replace('/', '')}</div>
                <div id="sp2" class="glass reveal" style="padding:14px 32px;font-size:30px;font-weight:700;border-color:{theme['hl_color']};color:{theme['hl_color']};">✓ {spills[2].replace('/', '')}</div>
            </div>
            <div id="oh" class="reveal" style="font-size:70px;font-weight:700;line-height:1.25;max-width:1380px;">
                {scene.get('heading', 'এই ৩টির মধ্যে কোনটি আপনার আগে জানা ছিল?').replace('/', '')}
            </div>
            <div id="octa" class="reveal" style="padding:22px 54px;border-radius:50px;background:{theme['hl_color']};color:#0f172a;font-size:38px;font-weight:700;">
                {scene.get('cta_pill', 'কমেন্টে জানান এবং ভিডিওটি শেয়ার করুন').replace('/', '')}
            </div>
        </div>"""

        js_timeline = f"""
        setTimeout(() => {{ document.getElementById('sp0').classList.add('show'); document.getElementById('sp1').classList.add('show'); document.getElementById('sp2').classList.add('show'); }}, {max(30, b0)});
        setTimeout(() => document.getElementById('oh').classList.add('show'), {b1});
        setTimeout(() => document.getElementById('octa').classList.add('show'), {b2});
        """

    return f"""<!DOCTYPE html><html><head><meta charset='UTF-8'><style>{base_css}</style></head>
    <body>
        <div class="ambient-orb"></div>
        {body_html}
        <script>{js_timeline}</script>
    </body></html>"""

# ================= CLEAN 16:9 THUMBNAIL COVER GENERATOR =================
def build_thumbnail_html(data, theme):
    icon_svg = get_icon(data.get("thumb_icon_name", "shield"))
    return f"""<!DOCTYPE html><html><head><meta charset='UTF-8'>
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Hind+Siliguri:wght@600;700&display=swap');
        *{{box-sizing:border-box;margin:0;padding:0;}}
        body{{width:1920px;height:1080px;background:{theme['bg']};font-family:'Hind Siliguri',sans-serif;color:#fff;padding:100px 130px;display:flex;align-items:center;justify-content:space-between;gap:80px;overflow:hidden;}}
    </style></head>
    <body>
        <div style="flex:1.35;display:flex;flex-direction:column;align-items:flex-start;gap:30px;">
            <div style="background:{theme['red']};padding:12px 34px;border-radius:14px;font-size:38px;font-weight:700;">{data.get('thumb_top_tag', '৩টি official settings').replace('/', '')}</div>
            <div style="font-size:112px;font-weight:700;line-height:1.12;">
                <div>{data.get('thumb_line_1', 'এখনই দেখুন').replace('/', '')}</div>
                <div style="color:{theme['hl_color']};">{data.get('thumb_line_2', 'গোপন সেটিংস!').replace('/', '')}</div>
            </div>
            <div style="background:{theme['green']};color:#052e16;padding:14px 38px;border-radius:16px;font-size:40px;font-weight:700;">✓ {data.get('thumb_sub_pill', 'কোনো অ্যাপ ছাড়াই').replace('/', '')}</div>
        </div>
        <div style="width:480px;height:680px;background:rgba(255,255,255,0.04);border:4px solid {theme['accent']};border-radius:50px;display:flex;align-items:center;justify-content:center;box-shadow:0 0 80px {theme['accent_soft']};">
            <div style="transform:scale(4.2);color:{theme['accent']};">{icon_svg}</div>
        </div>
    </body></html>"""

async def run_single_video(history, video_number):
    print(f"\n🎬 বিট-সিঙ্কড স্টোরিটেলিং ভিডিও #{video_number} তৈরি হচ্ছে...")
    data, used_idx = generate_story_script(history)
    scenes = data["scenes"]
    theme = COLOR_THEMES[used_idx % len(COLOR_THEMES)]

    rec_dir = f"rec_vid_{video_number}"
    os.makedirs(rec_dir, exist_ok=True)
    seg_files = []

    async with async_playwright() as p:
        browser = await p.chromium.launch()

        thumb_html = f"thumb_{video_number}.html"
        thumb_png = f"thumb_{video_number}.png"
        c_page = await browser.new_page(viewport={"width": 1920, "height": 1080})
        with open(thumb_html, "w", encoding="utf-8") as f:
            f.write(build_thumbnail_html(data, theme))
        await c_page.goto(f"file://{os.path.abspath(thumb_html)}", wait_until="networkidle")
        await c_page.screenshot(path=thumb_png)
        await c_page.close()

        for s_idx, sc in enumerate(scenes, 1):
            beats = sc.get("beats", [])
            if not beats:
                beats = ["দেখুন সহজ সমাধান।"]

            beat_wavs = []
            for b_idx, b_text in enumerate(beats):
                b_wav = f"v{video_number}_s{s_idx}_b{b_idx}.wav"
                await synthesize_beat_wav(b_text, b_wav)
                beat_wavs.append(b_wav)

            # দৃশ্য অনুযায়ী বিট-সিঙ্কড SFX নির্ধারণ
            layout = sc.get("layout", "")
            if layout == "step_demo":
                sfx_kinds = ["pop", "pop", "click", "ding"]
            elif layout == "visual_meter":
                sfx_kinds = ["", "pop", "ding"]
            else:
                sfx_kinds = ["", "pop", "pop", "ding"]

            scene_wav = f"v{video_number}_scene_{s_idx}.wav"
            beat_starts, total_dur = assemble_scene_audio_with_sfx(beat_wavs, sfx_kinds, scene_wav)

            html_content = build_beat_synced_scene_html(sc, beat_starts, total_dur, theme)
            html_f = f"v{video_number}_scene_{s_idx}.html"
            with open(html_f, "w", encoding="utf-8") as f:
                f.write(html_content)

            ctx = await browser.new_context(
                viewport={"width": 1920, "height": 1080},
                record_video_dir=rec_dir,
                record_video_size={"width": 1920, "height": 1080}
            )
            page = await ctx.new_page()
            await page.goto(f"file://{os.path.abspath(html_f)}", wait_until="networkidle")
            await page.wait_for_timeout(int((total_dur + 0.15) * 1000))
            rec_path = await page.video.path()
            await ctx.close()

            seg_out = f"v{video_number}_seg_{s_idx}.mp4"
            subprocess.run([
                "ffmpeg", "-y", "-i", rec_path, "-i", scene_wav,
                "-c:v", "libx264", "-r", "30", "-preset", "fast", "-crf", "20",
                "-c:a", "aac", "-b:a", "192k", "-pix_fmt", "yuv420p", "-shortest", seg_out
            ], check=True)
            seg_files.append(seg_out)
        await browser.close()

    seg_txt = f"v{video_number}_segments.txt"
    final_mp4 = f"final_video_{video_number}.mp4"
    with open(seg_txt, "w") as f:
        for s in seg_files:
            f.write(f"file '{s}'\n")
    subprocess.run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", seg_txt, "-c", "copy", final_mp4], check=True)

    requests.post(f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendVideo", data={"chat_id": TELEGRAM_CHAT_ID}, files={"video": open(final_mp4, "rb")})
    requests.post(f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendPhoto", data={"chat_id": TELEGRAM_CHAT_ID, "caption": f"🖼️ [ভিডিও #{video_number} থাম্বনেইল কভার]"}, files={"photo": open(thumb_png, "rb")})
    requests.post(f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage", data={"chat_id": TELEGRAM_CHAT_ID, "text": f"📌 [ভিডিও #{video_number} ক্যাপশন]\n\n{data['fb_caption']}"})

    history["used_topics"].append(data["topic_title"])
    if used_idx not in history["used_video_indices"]:
        history["used_video_indices"].append(used_idx)
    save_history(history)
    print(f"✅ ভিডিও #{video_number} সফলভাবে টেলিগ্রামে পাঠানো হয়েছে!")

async def main():
    history = load_history()

    await run_single_video(history, 1)
    print("⏳ ২য় ভিডিও তৈরির আগে ৫ সেকেন্ড বিরতি...")
    await asyncio.sleep(5)
    await run_single_video(history, 2)

    print("🎉 আজকের ২টি বিট-সিঙ্কড স্টোরিটেলিং ভিডিওই সম্পন্ন হয়েছে!")

if __name__ == "__main__":
    asyncio.run(main())
