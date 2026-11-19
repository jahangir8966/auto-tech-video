import os
import re
import json
import wave
import math
import struct
import random
import asyncio
import datetime
import requests
import subprocess
from google import genai
from google.genai import types
from playwright.async_api import async_playwright

GEMINI_API_KEY = "AQ.Ab8RN6IPEYrK9gvGVL18GI7P-H8DjQZcKDo1qSvwRHlaWA80Zg"
TELEGRAM_BOT_TOKEN = "9244326114:AAHkfrSYV8icxghUmiGmXK3bYWuNnAU1Ucc"
TELEGRAM_CHAT_ID = "5582076880"

HISTORY_FILE = "history.json"
SAMPLE_RATE = 24000

# ৬টি উজ্জ্বল কালার থিম
COLOR_THEMES = [
    {
        "name": "Cyber Cyan & Electric Blue",
        "bg": "radial-gradient(circle at 20% 20%, #0284c7 0%, #1e3a8a 45%, #070b19 95%)",
        "card_bg": "rgba(10, 18, 38, 0.92)",
        "card_border": "#38bdf8",
        "primary": "#00f2fe",
        "btn_bg": "linear-gradient(135deg, #0284c7, #2563eb)",
        "hl_color": "#fde047",
        "glow": "rgba(56, 189, 248, 0.65)"
    },
    {
        "name": "Royal Purple & Neon Magenta",
        "bg": "radial-gradient(circle at 20% 20%, #9333ea 0%, #4c1d95 45%, #0d051c 95%)",
        "card_bg": "rgba(24, 10, 48, 0.92)",
        "card_border": "#f0abfc",
        "primary": "#f472b6",
        "btn_bg": "linear-gradient(135deg, #9333ea, #db2777)",
        "hl_color": "#fde047",
        "glow": "rgba(240, 171, 252, 0.65)"
    },
    {
        "name": "Emerald Neon & Bright Teal",
        "bg": "radial-gradient(circle at 20% 20%, #059669 0%, #064e3b 45%, #03110f 95%)",
        "card_bg": "rgba(5, 30, 25, 0.92)",
        "card_border": "#6ee7b7",
        "primary": "#2dd4bf",
        "btn_bg": "linear-gradient(135deg, #059669, #0d9488)",
        "hl_color": "#fef08a",
        "glow": "rgba(110, 231, 183, 0.65)"
    },
    {
        "name": "Crimson Sunset & Gold",
        "bg": "radial-gradient(circle at 20% 20%, #e11d48 0%, #7f1d1d 45%, #140407 95%)",
        "card_bg": "rgba(40, 8, 16, 0.92)",
        "card_border": "#fdba74",
        "primary": "#fbbf24",
        "btn_bg": "linear-gradient(135deg, #ea580c, #e11d48)",
        "hl_color": "#7dd3fc",
        "glow": "rgba(253, 186, 116, 0.65)"
    },
    {
        "name": "Electric Indigo & Sky",
        "bg": "radial-gradient(circle at 20% 20%, #4f46e5 0%, #312e81 45%, #070714 95%)",
        "card_bg": "rgba(18, 16, 48, 0.92)",
        "card_border": "#a5b4fc",
        "primary": "#38bdf8",
        "btn_bg": "linear-gradient(135deg, #4f46e5, #0284c7)",
        "hl_color": "#fde047",
        "glow": "rgba(165, 180, 252, 0.65)"
    },
    {
        "name": "Deep Ocean & Neon Lime",
        "bg": "radial-gradient(circle at 20% 20%, #0369a1 0%, #0f172a 50%, #020617 95%)",
        "card_bg": "rgba(12, 24, 48, 0.92)",
        "card_border": "#67e8f9",
        "primary": "#bef264",
        "btn_bg": "linear-gradient(135deg, #0891b2, #16a34a)",
        "hl_color": "#bef264",
        "glow": "rgba(103, 232, 249, 0.65)"
    }
]

VIDEO_TOPICS = [
    "এআই দিয়ে হুবহু কণ্ঠ ক্লোন করে পরিবারকে ফোন দিয়ে বিকাশ বা নগদে টাকা হাতিয়ে নেওয়ার নতুন ফাঁদ ও বাঁচার ৩টি সেটিংস",
    "দামি DSLR ক্যামেরা ছাড়াই সাধারণ ফোনের প্রো মোড দিয়ে ব্যাকগ্রাউন্ড ব্লার ও সিনেম্যাটিক ফটো তোলার গোপন সেটিংস",
    "এআই কাজে লাগিয়ে ঘরে বসে মাসে ভালো টাকা ইনকাম করার ৩টি পরীক্ষিত ও বাস্তব উপায়",
    "অফিসের ঘণ্টার পর ঘণ্টা সময় লাগা জটিল এক্সেল ডেটা ও রিপোর্ট এআই দিয়ে মাত্র ২ মিনিটে তৈরি করার কৌশল",
    "এআই দক্ষ ব্যক্তিদের জন্য বিদেশি কোম্পানিতে রিমোট চাকরির বিশাল সুযোগ ও প্রয়োজনীয় ৩টি স্কিল",
    "বাসার ওয়াইফাই রাউটার ঘরের ঠিক কোন জায়গায় রাখলে পুরো বাড়িতে দ্বিগুণ স্পিড পাওয়া যায়",
    "সাধারণ মোবাইল দিয়ে শুট করা ভিডিওকে এআই কালার গ্রেডিং দিয়ে হুবহু সিনেমার মতো লুক দেওয়ার কৌশল",
    "ফেসবুক ও ইউটিউবে চেহারা না দেখিয়ে শুধু ফ্রি এআই টুলস দিয়ে অ্যানিমেশন ভিডিও বানিয়ে আয় করার রোডম্যাপ",
    "ফোনের ক্যামেরার এক্সপোজার, আইএসও এবং শাটার স্পিড নিয়ন্ত্রণ করে রাতের অন্ধকারেও ঝকঝকে ছবি তোলার উপায়",
    "জটিল আইনি চুক্তিপত্র বা বড় পিডিএফ বইয়ের সারসংক্ষেপ ও ভুলত্রুটি এআই দিয়ে ৩০ সেকেন্ডে বের করার উপায়",
    "কোনো কোডিং ছাড়াই শুধু এআই দিয়ে ওয়েবসাইট ও অ্যাপ তৈরি করে ক্লায়েন্টদের কাছে বিক্রি করে ইনকামের উপায়",
    "এটিএম বুথ বা শপিং মলে কার্ড পাঞ্চ করার সময় কোন ছোট বিষয়টি খেয়াল না করলে কার্ডের তথ্য কপি হতে পারে",
    "সমুদ্রের তলদেশ দিয়ে সাবমেরিন কেবলের মাধ্যমে কীভাবে পুরো পৃথিবীর ইন্টারনেট আমাদের ফোনে আসে",
    "পুরাতন স্লো হয়ে যাওয়া ল্যাপটপ কোনো টাকা খরচ না করে উইন্ডোজের ৩টি গোপন কমান্ড দিয়ে সুপার ফাস্ট করার উপায়",
    "ইলন মাস্কের স্টারলিংক স্যাটেলাইট ইন্টারনেট কীভাবে কোনো টাওয়ার ছাড়াই দুর্গম গ্রামে হাই-স্পিড ইন্টারনেট দিচ্ছে",
    "ফোনের ব্যাকগ্রাউন্ড থেকে রিসেন্ট অ্যাপ বারবার ক্লিয়ার করলে ব্যাটারি বাঁচে নাকি উল্টো আরও বেশি চার্জ শেষ হয়",
    "প্রম্পট ইঞ্জিনিয়ারিং কী এবং শুধু সঠিক নির্দেশনা লেখা শিখে দেশি-বিদেশি কোম্পানিতে চাকরি পাওয়ার উপায়",
    "হোয়াটসঅ্যাপ ও মেসেঞ্জারে ছবি বা ভিডিও পাঠালে ঘোলা হয়ে যাওয়া বন্ধ করে অরিজিনাল এইচডি কোয়ালিটিতে পাঠানোর সেটিংস",
    "ফ্রি পাবলিক ওয়াইফাই ব্যবহার করে ব্যাংকিং অ্যাপ বা ফেসবুকে লগইন করলে হ্যাকাররা কীভাবে ডেটা চুরি করে",
    "রাতে সারারাত ফোন চার্জে লাগিয়ে রাখলে আসলেই কি ব্যাটারি নষ্ট হয় নাকি ফোনের চিপ চার্জ আটকে দেয়"
]

PHOTO_POST_CATEGORIES = [
    {
        "type": "latest_tech_news",
        "badge": "🔥 ব্রেকিং টেক ও AI আপডেট",
        "instruction": "গুগল সার্চ ব্যবহার করে সাম্প্রতিক Artificial Intelligence (AI), স্মার্টফোন, গুগল, ওপেনএআই বা প্রযুক্তির দুনিয়ার সবচেয়ে আলোচিত ও নতুন একটি খবর বের করো এবং সহজ বাংলায় আকর্ষণীয় ফটো কার্ড ও পোস্ট লেখো।"
    },
    {
        "type": "ai_career_income",
        "badge": "💼 AI ক্যারিয়ার ও ইনকাম",
        "instruction": "এআই কাজে লাগিয়ে ঘরে বসে টাকা ইনকাম, ফ্রিল্যান্সিং বা এআই দক্ষ ব্যক্তিদের দেশি-বিদেশি রিমোট চাকরির সুযোগ নিয়ে একটি প্র্যাকটিক্যাল এবং অনুপ্রেরণাদায়ক ফটো কার্ড ও বিস্তারিত গাইড পোস্ট লেখো।"
    },
    {
        "type": "ai_complex_hack",
        "badge": "🧠 AI সিক্রেট ও জটিল কাজ সমাধান",
        "instruction": "এআই দিয়ে মানুষের খুঁটিনাটি জটিল কাজ (যেমন: এক্সেল অটোমেশন, কোডিং, রিসার্চ, প্রেজেন্টেশন, ভাষা শিক্ষা বা ব্যবসার হিসাব) মাত্র কয়েক মিনিটে সমাধান করার ১টি দারুণ ফ্রি টুল ও প্রম্পটসহ ফটো কার্ড তৈরি করো।"
    },
    {
        "type": "mobile_dslr_tips",
        "badge": "📸 মোবাইল DSLR ফটোগ্রাফি",
        "instruction": "সাধারণ স্মার্টফোনের ক্যামেরা দিয়ে প্রফেশনাল DSLR-এর মতো ব্যাকগ্রাউন্ড ব্লার, নাইট ফটোগ্রাফি বা সিনেম্যাটিক ভিডিও করার গোপন সেটিংস ও টিপস নিয়ে ফটো কার্ড তৈরি করো।"
    },
    {
        "type": "engagement_debate",
        "badge": "💬 আজকের টেক আড্ডা ও মতামত",
        "instruction": "প্রযুক্তি, এআই বা স্মার্টফোন ব্যবহার নিয়ে দর্শকদের মধ্যে তুমুল আলোচনা ও কমেন্ট তৈরি করার মতো একটি বুদ্ধিদীপ্ত প্রশ্ন বা ডিবেট টপিক নিয়ে ফটো কার্ড ও পোস্ট তৈরি করো।"
    }
]

def load_history():
    if os.path.exists(HISTORY_FILE):
        with open(HISTORY_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
            if "used_video_indices" not in data:
                data["used_video_indices"] = []
            if "post_counter" not in data:
                data["post_counter"] = 0
            return data
    return {"used_topics": [], "used_video_indices": [], "post_counter": 0}

def save_history(history):
    history["used_topics"] = history["used_topics"][-300:]
    with open(HISTORY_FILE, "w", encoding="utf-8") as f:
        json.dump(history, f, ensure_ascii=False, indent=2)

def get_available_flash_models(client):
    models_to_try = ['gemini-2.5-flash', 'gemini-3-flash-preview', 'gemini-flash-latest']
    try:
        for m in client.models.list():
            m_name = m.name.replace("models/", "")
            if "gemini" in m_name and "flash" in m_name and "tts" not in m_name and "native" not in m_name and "live" not in m_name and m_name not in models_to_try:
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

# ================= PURE PYTHON PCM AUDIO MIXER & SFX ENGINE =================
def make_sfx_samples(kind):
    sr = SAMPLE_RATE
    out = []
    if kind == "whoosh":
        dur = 0.25
        for i in range(int(sr * dur)):
            t = i / sr
            env = math.sin(math.pi * t / dur) ** 1.5
            freq = 160 + 520 * (t / dur)
            val = env * (0.5 * math.sin(2 * math.pi * freq * t) + 0.3 * math.sin(2 * math.pi * (freq * 1.6) * t))
            out.append(int(max(-1, min(1, val)) * 16500))
    elif kind == "pop":
        dur = 0.08
        for i in range(int(sr * dur)):
            t = i / sr
            env = math.exp(-34 * t)
            freq = 380 + 600 * (t / dur)
            val = env * math.sin(2 * math.pi * freq * t)
            out.append(int(max(-1, min(1, val)) * 19500))
    elif kind == "click":
        dur = 0.06
        for i in range(int(sr * dur)):
            t = i / sr
            env = math.exp(-52 * t)
            val = env * (0.65 * math.sin(2 * math.pi * 1350 * t) + 0.35 * math.sin(2 * math.pi * 2700 * t))
            out.append(int(max(-1, min(1, val)) * 20500))
    elif kind == "chime":
        dur = 0.32
        for i in range(int(sr * dur)):
            t = i / sr
            env = math.exp(-8.5 * t)
            val = env * (0.6 * math.sin(2 * math.pi * 1046.5 * t) + 0.4 * math.sin(2 * math.pi * 1567.98 * t))
            out.append(int(max(-1, min(1, val)) * 17500))
    return out

def mix_voice_sfx_and_bgm(voice_wav_path, sfx_events, output_wav_path):
    with wave.open(voice_wav_path, "rb") as wf:
        n_frames = wf.getnframes()
        raw_bytes = wf.readframes(n_frames)
        voice_samples = list(struct.unpack(f"<{n_frames}h", raw_bytes))

    total_samples = len(voice_samples)
    sr = SAMPLE_RATE

    mixed = [0] * total_samples
    chords = [(220.0, 261.63, 329.63), (174.61, 220.0, 261.63), (130.81, 196.0, 261.63), (196.0, 246.94, 293.66)]
    for i in range(total_samples):
        t = i / sr
        c_idx = int(t / 2.2) % len(chords)
        f1, f2, f3 = chords[c_idx]
        env = 0.65 + 0.35 * math.sin(2 * math.pi * 1.4 * t)
        bgm_signal = 0.35 * math.sin(2 * math.pi * f1 * t) + 0.25 * math.sin(2 * math.pi * f2 * t) + 0.20 * math.sin(2 * math.pi * f3 * t)
        mixed[i] = voice_samples[i] + int(bgm_signal * env * 2100)

    for delay_sec, sfx_kind in sfx_events:
        sfx_data = make_sfx_samples(sfx_kind)
        start_idx = int(delay_sec * sr)
        for j, s_val in enumerate(sfx_data):
            idx = start_idx + j
            if 0 <= idx < total_samples:
                mixed[idx] += s_val

    out_bytes = bytearray()
    for val in mixed:
        out_bytes.extend(struct.pack("<h", max(-32700, min(32700, val))))

    with wave.open(output_wav_path, "wb") as wf:
        wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(sr)
        wf.writeframes(out_bytes)

# ================= DEEP MALE VOICE (GOOGLE VIDS ORUS) =================
async def discover_live_audio_model(client):
    candidates = [
        "gemini-2.5-flash-native-audio-preview-12-2025",
        "gemini-2.5-flash-native-audio-preview-09-2025",
        "gemini-2.0-flash-live-001",
        "gemini-live-2.5-flash-preview"
    ]
    try:
        for m in client.models.list():
            m_name = m.name.replace("models/", "")
            methods = getattr(m, "supported_generation_methods", []) or []
            if "translate" in m_name.lower():
                continue
            if ("bidiGenerateContent" in methods or "native-audio" in m_name or "live" in m_name) and m_name not in candidates:
                candidates.insert(0, m_name)
    except Exception:
        pass

    config = types.LiveConnectConfig(
        response_modalities=["AUDIO"],
        speech_config=types.SpeechConfig(
            voice_config=types.VoiceConfig(prebuilt_voice_config=types.PrebuiltVoiceConfig(voice_name="Orus"))
        )
    )
    for mod in candidates:
        try:
            async with client.aio.live.connect(model=mod, config=config) as session:
                await session.send(input="হ্যালো", end_of_turn=True)
                async for resp in session.receive():
                    if resp.server_content:
                        return mod
        except Exception:
            continue
    raise RuntimeError("No working Gemini Live Native Audio model found!")

async def generate_google_vids_voice(client, live_model, text, out_wav):
    clean_text = text.replace("/", "").replace("*", "").strip()
    config = types.LiveConnectConfig(
        response_modalities=["AUDIO"],
        speech_config=types.SpeechConfig(
            voice_config=types.VoiceConfig(prebuilt_voice_config=types.PrebuiltVoiceConfig(voice_name="Orus"))
        ),
        system_instruction=types.Content(
            parts=[types.Part.from_text(
                text=(
                    "You are a mature, heavy-voiced Bangladeshi narrator with a deep chest baritone voice. "
                    "Read the exact Bengali text provided by the user word-for-word at a brisk, engaging Reels pace. "
                    "Do NOT reply, do NOT greet, do NOT add or skip any words."
                )
            )]
        )
    )
    pcm_chunks = bytearray()
    async with client.aio.live.connect(model=live_model, config=config) as session:
        await session.send(input=f"Read this exact Bengali text in a deep, heavy male voice:\n{clean_text}", end_of_turn=True)
        async for response in session.receive():
            server_content = response.server_content
            if server_content is not None:
                if server_content.model_turn is not None:
                    for part in server_content.model_turn.parts:
                        if part.inline_data and part.inline_data.data:
                            pcm_chunks.extend(part.inline_data.data)
                if server_content.turn_complete:
                    break

    if len(pcm_chunks) < 2000:
        raise RuntimeError("Empty audio returned")

    raw_live_wav = f"raw_{out_wav}"
    with wave.open(raw_live_wav, "wb") as wf:
        wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(SAMPLE_RATE)
        wf.writeframes(pcm_chunks)

    subprocess.run([
        "ffmpeg", "-y", "-i", raw_live_wav,
        "-af", (
            "asetrate=24000*0.925,aresample=24000,atempo=1.081,"
            "highpass=f=50,equalizer=f=85:width_type=h:width=70:g=6.0,"
            "equalizer=f=160:width_type=h:width=100:g=4.5,acompressor=threshold=-16dB:ratio=2.5:makeup=4.5dB"
        ),
        "-ar", str(SAMPLE_RATE), "-ac", "1", "-c:a", "pcm_s16le", out_wav
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

def get_wav_duration(wav_path):
    with wave.open(wav_path, "rb") as wf:
        return wf.getnframes() / float(wf.getframerate())

def format_heading(text, hl):
    text = text.replace("/", "")
    hl = hl.replace("/", "")
    if hl and hl in text:
        return text.replace(hl, f'<span class="hl-word">{hl}</span>')
    words = text.split()
    if len(words) >= 2:
        words[0] = f'<span class="hl-word">{words[0]}</span>'
    return " ".join(words)

# ================= PART 1: VERTICAL MOBILE REELS (1080x1920, 35-45 SECONDS) =================
def generate_reels_content(history):
    client = genai.Client(api_key=GEMINI_API_KEY)
    used_indices = history.get("used_video_indices", [])
    if len(used_indices) >= len(VIDEO_TOPICS):
        used_indices = []

    next_idx = 0
    for i in range(len(VIDEO_TOPICS)):
        if i not in used_indices:
            next_idx = i
            break

    topic = VIDEO_TOPICS[next_idx]
    past_str = ", ".join(history.get("used_topics", [])[-30:])

    prompt = f"""
    আজকের মোবাইল রিলস (9:16 Vertical Reels) বিষয়: "{topic}"।
    আগের পোস্ট: [{past_str}]

    তোমার কাজ হলো: ৩৫ থেকে ৪৫ সেকেন্ডের একটি সুপার ফাস্ট-পেসড, ভাইরাল মোবাইল ভার্সন রিলস ভিডিওর জন্য **মাত্র ৬টি দৃশ্যের (6 scenes)** ডেটা ও ক্যাপশন তৈরি করা।

    কঠোর নিয়মাবলি:
    ১. মোট ভিডিও যেন ৩৫ থেকে ৪৫ সেকেন্ডের মধ্যে শেষ হয়, তাই প্রতিটি দৃশ্যের `narration` হবে একদম সংক্ষিপ্ত, পাঞ্চি ও জোরালো (**মাত্র ১৫ থেকে ২০ শব্দের মধ্যে**)।
    ২. প্রথম লাইনেই দর্শককে আটকে ফেলার মতো কৌতূহলপূর্ণ হুক দেবে।
    ৩. "এটা কি শুধুই... নাকি...?" বা এম-ড্যাশ (—) ব্যবহার করবে না।
    ৪. শুধুমাত্র `fb_caption` এ সংবেদনশীল শব্দে '/' ব্যবহার করবে (যেমন: প্র/তা/র/ণা, বি/কা/শ, ন/গ/দ, হ্যা/ক, ক্লো/ন, ফাঁ/দ, আ/য়, টা/কা, ইন/কা/ম, ড/লা/র)। কিন্তু `scenes` এর ভেতরে কোথাও '/' দেবে না।

    অবশ্যই নিচের JSON ফরম্যাটে আউটপুট দাও (ঠিক ৬টি সিন):
    {{
      "topic_title": "শিরোনাম",
      "fb_caption": "ফেসবুক রিলসের জন্য আকর্ষণীয় ক্যাপশন (শক্তিশালী হুক + 1️⃣, 2️⃣, 3️⃣ সংক্ষিপ্ত পয়েন্ট + কমেন্ট প্রশ্ন + হ্যাশট্যাগ)।",
      "scenes": [
        {{
          "layout": "hook_card",
          "badge": "চরম সতর্কতা / গোপন ট্রিকস / AI ইনকাম",
          "heading": "প্রথম দৃশ্যের বড় হেডলাইন (৪-৫ শব্দ)",
          "highlight_word": "হাইলাইট শব্দ",
          "icon": "⚡ বা 💰 বা 📸 বা 🛡️",
          "card_1_title": "মূল পয়েন্ট ১",
          "card_1_sub": "সংক্ষিপ্ত তথ্য",
          "card_2_title": "মূল পয়েন্ট ২",
          "card_2_sub": "সংক্ষিপ্ত তথ্য",
          "narration": "১৫-২০ শব্দের পাঞ্চি হুক ভয়েসওভার।"
        }},
        {{
          "layout": "vs_vertical",
          "heading": "আগে বনাম এখন",
          "highlight_word": "এখন",
          "bad_text": "সাধারণ পদ্ধতি / ঝুঁকি",
          "good_text": "স্মার্ট সমাধান / প্রো লুক",
          "narration": "১৫-২০ শব্দের দ্বিতীয় দৃশ্যের ভয়েসওভার।"
        }},
        {{
          "layout": "phone_action",
          "step_num": "ধাপ ১",
          "heading": "প্রথম করণীয় বা সেটিংস",
          "phone_title": "Settings / AI Tool",
          "items": ["অপশন ১", "অপশন ২", "টার্গেট বাটন"],
          "narration": "১৫-২০ শব্দের তৃতীয় দৃশ্যের ভয়েসওভার।"
        }},
        {{
          "layout": "phone_action",
          "step_num": "ধাপ ২",
          "heading": "দ্বিতীয় করণীয় বা সেটিংস",
          "phone_title": "Pro Control",
          "items": ["অপশন ১", "টার্গেট সুইচ", "অপশন ৩"],
          "narration": "১৫-২০ শব্দের চতুর্থ দৃশ্যের ভয়েসওভার।"
        }},
        {{
          "layout": "big_cards",
          "heading": "ফলাফল বা বোনাস টিপস",
          "highlight_word": "বোনাস",
          "icon": "🚀",
          "card_1_title": "১০০% কার্যকর ফলাফল",
          "card_1_sub": "এখনই ট্রাই করে দেখুন",
          "narration": "১৫-২০ শব্দের পঞ্চম দৃশ্যের ভয়েসওভার।"
        }},
        {{
          "layout": "reels_outro",
          "heading": "তথ্যটি আপনার জানা ছিল কি?",
          "highlight_word": "জানা ছিল",
          "cta_text": "কমেন্টে জানান এবং শেয়ার করুন",
          "narration": "১৫ শব্দের শেষ ভয়েসওভার: তথ্যটি আগে জানা ছিল কি না কমেন্টে জানান এবং শেয়ার করে সবাইকে জানিয়ে দিন।"
        }}
      ]
    }}
    """

    for model_name in get_available_flash_models(client):
        try:
            res = client.models.generate_content(
                model=model_name,
                contents=prompt,
                config=types.GenerateContentConfig(response_mime_type="application/json", temperature=0.8)
            )
            return extract_json_safely(res.text), next_idx
        except Exception as e:
            print(f"Reels model {model_name} failed: {e}")
            continue
    raise Exception("Failed to generate Reels content")

def build_vertical_reels_html(scene, dur, theme):
    layout = scene.get("layout", "hook_card")
    heading_html = format_heading(scene.get("heading", ""), scene.get("highlight_word", ""))
    t1 = round(dur * 0.12, 2)
    t2 = round(dur * 0.42, 2)

    css = f"""
        @import url('https://fonts.googleapis.com/css2?family=Hind+Siliguri:wght@600;700&display=swap');
        * {{ box-sizing: border-box; margin: 0; padding: 0; }}
        body {{
            width: 1080px; height: 1920px;
            background: {theme['bg']};
            font-family: 'Hind Siliguri', 'Noto Sans Bengali', sans-serif;
            color: #ffffff; overflow: hidden; position: relative;
            padding: 130px 65px 180px 65px;
            display: flex; flex-direction: column; justify-content: space-between;
        }}
        @keyframes popIn {{
            0% {{ opacity: 0; transform: translateY(50px) scale(0.9); }}
            100% {{ opacity: 1; transform: translateY(0) scale(1); }}
        }}
        @keyframes floatPhone {{
            0%, 100% {{ transform: translateY(0); }}
            50% {{ transform: translateY(-16px); }}
        }}
        .hl-word {{ color: {theme['hl_color']}; text-shadow: 0 0 30px rgba(253, 224, 71, 0.7); }}
        .top-badge {{
            align-self: center; background: linear-gradient(90deg, #e11d48, #f43f5e);
            border: 3px solid #fff; padding: 14px 44px; border-radius: 50px;
            font-size: 38px; font-weight: 700; box-shadow: 0 12px 35px rgba(244,63,94,0.6);
        }}
        .reels-title {{
            font-size: 76px; font-weight: 700; line-height: 1.24; text-align: center;
            text-shadow: 0 6px 25px rgba(0,0,0,0.8);
            animation: popIn 0.5s ease-out forwards;
        }}
        .card {{
            background: {theme['card_bg']}; border: 4px solid {theme['card_border']};
            border-radius: 34px; padding: 40px 36px;
            box-shadow: 0 25px 60px rgba(0,0,0,0.7), 0 0 35px {theme['glow']};
        }}
        .a1 {{ opacity: 0; animation: popIn 0.55s ease-out {t1}s forwards; }}
        .a2 {{ opacity: 0; animation: popIn 0.55s ease-out {t2}s forwards; }}
        .phone-box {{
            width: 820px; margin: 0 auto; background: rgba(8,13,26,0.96);
            border: 7px solid {theme['card_border']}; border-radius: 56px;
            padding: 45px 38px; display: flex; flex-direction: column; gap: 26px;
            animation: floatPhone 2.8s ease-in-out infinite;
        }}
    """

    if layout == "vs_vertical":
        inner = f"""
        <div class="top-badge">⚡ তুলনা দেখুন</div>
        <div class="reels-title">{heading_html}</div>
        <div style="display:flex; flex-direction:column; gap:36px;">
            <div class="card a1" style="background:rgba(136,19,55,0.55); border-color:#fb7185; text-align:center;">
                <div style="font-size:40px; color:#fda4af; font-weight:700; margin-bottom:12px;">❌ আগের / ভুল পদ্ধতি</div>
                <div style="font-size:54px; font-weight:700;">{scene.get('bad_text', '').replace('/', '')}</div>
            </div>
            <div class="card a2" style="background:rgba(6,78,59,0.55); border-color:#34d399; text-align:center;">
                <div style="font-size:40px; color:#6ee7b7; font-weight:700; margin-bottom:12px;">✅ স্মার্ট / সঠিক উপায়</div>
                <div style="font-size:54px; font-weight:700; color:{theme['hl_color']};">{scene.get('good_text', '').replace('/', '')}</div>
            </div>
        </div>
        """
    elif layout == "phone_action":
        items = scene.get("items", ["অপশন ১", "অপশন ২", "টার্গেট বাটন"])
        items_html = ""
        for idx, it in enumerate(items[:3]):
            is_last = (idx == len(items[:3]) - 1)
            bg = f"background:{theme['btn_bg']}; border:4px solid #fff;" if is_last else "background:rgba(255,255,255,0.08); border:2px solid rgba(255,255,255,0.2);"
            badge = '<span style="background:#fde047; color:#000; padding:8px 22px; border-radius:16px; font-size:32px;">👆 চাপ দিন</span>' if is_last else ''
            items_html += f'<div style="padding:32px; border-radius:26px; font-size:42px; font-weight:700; display:flex; justify-content:space-between; align-items:center; {bg}"><span>{it.replace("/", "")}</span>{badge}</div>'
        inner = f"""
        <div class="top-badge">{scene.get('step_num', 'ধাপ ১').replace('/', '')}</div>
        <div class="reels-title">{heading_html}</div>
        <div class="phone-box a1">
            <div style="font-size:44px; font-weight:700; color:{theme['hl_color']}; border-bottom:2px solid rgba(255,255,255,0.2); padding-bottom:20px;">📱 {scene.get('phone_title', 'Settings').replace('/', '')}</div>
            {items_html}
        </div>
        """
    elif layout == "reels_outro":
        inner = f"""
        <div class="top-badge">💡 আপনার মতামত দিন</div>
        <div style="font-size:130px; text-align:center;">💬</div>
        <div class="reels-title" style="font-size:84px;">{heading_html}</div>
        <div class="card a1" style="background:{theme['btn_bg']}; border-color:#fff; text-align:center; font-size:50px; font-weight:700;">
            🔗 {scene.get('cta_text', 'কমেন্টে জানান ও শেয়ার করুন').replace('/', '')}
        </div>
        """
    else:
        inner = f"""
        <div class="top-badge">{scene.get('badge', '🔥 ভাইরাল টিপস').replace('/', '')}</div>
        <div class="reels-title">{heading_html}</div>
        <div style="font-size:120px; text-align:center;">{scene.get('icon', '⚡')}</div>
        <div style="display:flex; flex-direction:column; gap:30px;">
            <div class="card a1">
                <div style="font-size:48px; font-weight:700; color:{theme['hl_color']}; margin-bottom:10px;">{scene.get('card_1_title', '').replace('/', '')}</div>
                <div style="font-size:38px; color:#e2e8f0;">{scene.get('card_1_sub', '').replace('/', '')}</div>
            </div>
            <div class="card a2">
                <div style="font-size:48px; font-weight:700; color:{theme['hl_color']}; margin-bottom:10px;">{scene.get('card_2_title', '').replace('/', '')}</div>
                <div style="font-size:38px; color:#e2e8f0;">{scene.get('card_2_sub', '').replace('/', '')}</div>
            </div>
        </div>
        """

    return f"<!DOCTYPE html><html><head><meta charset='UTF-8'><style>{css}</style></head><body>{inner}</body></html>"

async def run_reels_pipeline(history):
    print("🎬 মোবাইল ভার্সন রিলস ভিডিও (1080x1920, ৩৫-৪৫ সেকেন্ড) তৈরি হচ্ছে...")
    data, used_idx = generate_reels_content(history)
    scenes = data["scenes"]
    theme = COLOR_THEMES[used_idx % len(COLOR_THEMES)]

    client = genai.Client(api_key=GEMINI_API_KEY, http_options={"api_version": "v1alpha"})
    live_model = await discover_live_audio_model(client)

    voice_files = []
    for i, sc in enumerate(scenes):
        out_wav = f"r_voice_{i+1}.wav"
        await generate_google_vids_voice(client, live_model, sc["narration"], out_wav)
        voice_files.append(out_wav)
        await asyncio.sleep(0.6)

    os.makedirs("rec_reels", exist_ok=True)
    seg_files = []
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        for idx, sc in enumerate(scenes, 1):
            dur = get_wav_duration(voice_files[idx - 1])
            html_f = f"reel_{idx}.html"
            with open(html_f, "w", encoding="utf-8") as f:
                f.write(build_vertical_reels_html(sc, dur, theme))

            ctx = await browser.new_context(
                viewport={"width": 1080, "height": 1920},
                record_video_dir="rec_reels",
                record_video_size={"width": 1080, "height": 1920}
            )
            page = await ctx.new_page()
            await page.goto(f"file://{os.path.abspath(html_f)}", wait_until="networkidle")
            await page.wait_for_timeout(int((dur + 0.3) * 1000))
            rec_path = await page.video.path()
            await ctx.close()

            sfx_events = [(0.04, "whoosh"), (dur * 0.15, "pop"), (dur * 0.45, "click")]
            mixed_wav = f"r_mixed_{idx}.wav"
            mix_voice_sfx_and_bgm(voice_files[idx - 1], sfx_events, mixed_wav)

            seg_out = f"r_seg_{idx}.mp4"
            subprocess.run([
                "ffmpeg", "-y", "-i", rec_path, "-i", mixed_wav,
                "-c:v", "libx264", "-r", "30", "-preset", "fast", "-crf", "20",
                "-c:a", "aac", "-b:a", "192k", "-pix_fmt", "yuv420p", "-shortest", seg_out
            ], check=True)
            seg_files.append(seg_out)
        await browser.close()

    with open("r_segments.txt", "w") as f:
        for s in seg_files:
            f.write(f"file '{s}'\n")
    subprocess.run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", "r_segments.txt", "-c", "copy", "final_reel.mp4"], check=True)

    requests.post(f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendVideo", data={"chat_id": TELEGRAM_CHAT_ID}, files={"video": open("final_reel.mp4", "rb")})
    requests.post(f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage", data={"chat_id": TELEGRAM_CHAT_ID, "text": data["fb_caption"]})

    history["used_topics"].append(data["topic_title"])
    if used_idx not in history["used_video_indices"]:
        history["used_video_indices"].append(used_idx)
    save_history(history)

# ================= PART 2: DAILY PHOTO CARD POSTS (LATEST TECH NEWS + AI CAREER) =================
def generate_photo_post_content(history):
    client = genai.Client(api_key=GEMINI_API_KEY)
    cat = PHOTO_POST_CATEGORIES[history.get("post_counter", 0) % len(PHOTO_POST_CATEGORIES)]
    past_str = ", ".join(history.get("used_topics", [])[-35:])

    prompt = f"""
    ক্যাটাগরি: "{cat['type']}"
    নির্দেশনা: {cat['instruction']}
    আগের ব্যবহৃত বিষয় (এগুলো বাদ দেবে): [{past_str}]

    তোমার কাজ হলো: ফেসবুক পেইজে পোস্ট করার জন্য একটি চমৎকার ইনফোগ্রাফিক ফটো কার্ডের লেখা এবং বিস্তারিত, আকর্ষণীয় ফেসবুক পোস্ট ক্যাপশন তৈরি করা।

    কঠোর নিয়মাবলি:
    ১. ফটো কার্ডের লেখা (`card_headline`, `bullet_1`, `bullet_2`, `bullet_3`) একদম স্পষ্ট ও সংক্ষিপ্ত রাখবে এবং সেখানে কোনো '/' চিহ্ন দেবে না।
    ২. `fb_post_text` লেখার সময় সংবেদনশীল শব্দে '/' ব্যবহার করবে (যেমন: প্র/তা/র/ণা, বি/কা/শ, ন/গ/দ, হ্যা/ক, আ/য়, টা/কা, ইন/কা/ম, ড/লা/র)।
    ৩. "এটা কি শুধুই... নাকি...?" বা এম-ড্যাশ (—) ব্যবহার করবে না।
    ৪. কোনো বাড়তি কথা না লিখে শুধুমাত্র নিচের বিশুদ্ধ JSON ফরম্যাটে আউটপুট দাও:
    {{
      "topic_title": "পোস্টের মূল বিষয়",
      "badge_text": "{cat['badge']}",
      "main_icon": "🚀 বা 🤖 বা 💼 বা 📸 বা 🔥",
      "card_headline": "ফটো কার্ডের বড় শিরোনাম (৫-৭ শব্দ, কোনো '/' ছাড়া)",
      "highlight_word": "শিরোনামের যে ১-২টি শব্দ হলুদ রঙে হাইলাইট হবে",
      "bullet_1": "১ নম্বর মূল পয়েন্ট (৮-১২ শব্দ)",
      "bullet_2": "২ নম্বর মূল পয়েন্ট (৮-১২ শব্দ)",
      "bullet_3": "৩ নম্বর মূল পয়েন্ট (৮-১২ শব্দ)",
      "bottom_tag": "বিস্তারিত জানতে ক্যাপশন পড়ুন 👇",
      "fb_post_text": "ফেসবুক পোস্টের জন্য দারুণ আকর্ষণীয় ও বিস্তারিত লেখা। শুরুতে শক্তিশালী হুক + মূল খবর বা গাইডের বিস্তারিত ব্যাখ্যা + 1️⃣, 2️⃣, 3️⃣ পয়েন্ট + 📤 বোনাস টিপস + শেষে কমেন্ট ও শেয়ার করার আহ্বান এবং হ্যাশট্যাগ।"
    }}
    """

    use_search = (cat["type"] == "latest_tech_news")
    if use_search:
        config = types.GenerateContentConfig(temperature=0.75, tools=[{"google_search": {}}])
    else:
        config = types.GenerateContentConfig(response_mime_type="application/json", temperature=0.75)

    for model_name in get_available_flash_models(client):
        try:
            res = client.models.generate_content(model=model_name, contents=prompt, config=config)
            return extract_json_safely(res.text)
        except Exception as e:
            print(f"Photo post model {model_name} failed: {e}")
            continue

    # যদি সার্চ টুলসহ কোনো মডেলে সমস্যা হয়, তবে সার্চ ছাড়াই ফলব্যাক হিসেবে জেনারেট করবে
    fallback_config = types.GenerateContentConfig(response_mime_type="application/json", temperature=0.75)
    for model_name in get_available_flash_models(client):
        try:
            res = client.models.generate_content(model=model_name, contents=prompt, config=fallback_config)
            return extract_json_safely(res.text)
        except Exception as e:
            print(f"Fallback photo post model {model_name} failed: {e}")
            continue

    raise Exception("Failed to generate Photo Post content")

def build_photo_card_html(data, theme):
    hl_title = format_heading(data.get("card_headline", ""), data.get("highlight_word", ""))
    return f"""<!DOCTYPE html><html><head><meta charset='UTF-8'>
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Hind+Siliguri:wght@600;700&display=swap');
        * {{ box-sizing: border-box; margin: 0; padding: 0; }}
        body {{
            width: 1080px; height: 1350px;
            background: {theme['bg']};
            font-family: 'Hind Siliguri', 'Noto Sans Bengali', sans-serif;
            color: #ffffff; padding: 65px;
            display: flex; flex-direction: column; justify-content: space-between;
            position: relative; overflow: hidden;
        }}
        .card-container {{
            width: 100%; height: 100%;
            background: rgba(8, 13, 28, 0.86);
            border: 6px solid {theme['card_border']};
            border-radius: 44px; padding: 55px 50px;
            display: flex; flex-direction: column; justify-content: space-between;
            box-shadow: 0 30px 80px rgba(0,0,0,0.85), 0 0 55px {theme['glow']};
        }}
        .badge {{
            align-self: flex-start;
            background: linear-gradient(90deg, #e11d48, #f43f5e);
            border: 3px solid #fff; padding: 14px 36px; border-radius: 50px;
            font-size: 34px; font-weight: 700;
        }}
        .headline {{
            font-size: 66px; font-weight: 700; line-height: 1.25;
            margin: 25px 0; text-shadow: 0 6px 20px rgba(0,0,0,0.8);
        }}
        .hl-word {{ color: {theme['hl_color']}; }}
        .points {{ display: flex; flex-direction: column; gap: 24px; }}
        .pt-box {{
            background: rgba(255,255,255,0.08);
            border-left: 8px solid {theme['primary']};
            padding: 24px 28px; border-radius: 20px;
            font-size: 36px; font-weight: 600; line-height: 1.35;
        }}
        .footer {{
            background: {theme['btn_bg']}; border: 3px solid #fff;
            padding: 20px; border-radius: 30px; text-align: center;
            font-size: 36px; font-weight: 700;
        }}
    </style></head>
    <body>
        <div class="card-container">
            <div style="display:flex; justify-content:space-between; align-items:center;">
                <div class="badge">{data.get('badge_text', '🔥 টেক আপডেট').replace('/', '')}</div>
                <div style="font-size:64px;">{data.get('main_icon', '🚀')}</div>
            </div>
            <div class="headline">{hl_title}</div>
            <div class="points">
                <div class="pt-box">✅ {data.get('bullet_1', '').replace('/', '')}</div>
                <div class="pt-box">⚡ {data.get('bullet_2', '').replace('/', '')}</div>
                <div class="pt-box">💡 {data.get('bullet_3', '').replace('/', '')}</div>
            </div>
            <div class="footer">{data.get('bottom_tag', 'বিস্তারিত ক্যাপশনে পড়ুন 👇').replace('/', '')}</div>
        </div>
    </body></html>"""

async def run_photo_post_pipeline(history):
    print("🖼️ ব্র্যান্ডেড ফটো কার্ড পোস্ট (সর্বশেষ টেক আপডেট / AI ক্যারিয়ার) তৈরি হচ্ছে...")
    data = generate_photo_post_content(history)
    theme = COLOR_THEMES[history.get("post_counter", 0) % len(COLOR_THEMES)]

    with open("photo_card.html", "w", encoding="utf-8") as f:
        f.write(build_photo_card_html(data, theme))

    async with async_playwright() as p:
        browser = await p.chromium.launch()
        page = await browser.new_page(viewport={"width": 1080, "height": 1350})
        await page.goto(f"file://{os.path.abspath('photo_card.html')}", wait_until="networkidle")
        await page.screenshot(path="post_card.png")
        await browser.close()

    requests.post(
        f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendPhoto",
        data={"chat_id": TELEGRAM_CHAT_ID, "caption": data["fb_post_text"][:1000]},
        files={"photo": open("post_card.png", "rb")}
    )
    if len(data["fb_post_text"]) > 1000:
        requests.post(
            f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage",
            data={"chat_id": TELEGRAM_CHAT_ID, "text": data["fb_post_text"]}
        )

    history["used_topics"].append(data["topic_title"])
    save_history(history)

# ================= MAIN CONTROLLER (2 REELS + 5 PHOTO POSTS = 7 DAILY POSTS) =================
async def main():
    history = load_history()
    force_type = os.environ.get("FORCE_TYPE", "auto").strip()
    counter = history.get("post_counter", 0)

    if force_type == "reels_video":
        mode = "reels"
    elif force_type == "photo_post":
        mode = "photo"
    else:
        mode = "reels" if (counter % 7 in [1, 4]) else "photo"

    if mode == "reels":
        await run_reels_pipeline(history)
    else:
        await run_photo_post_pipeline(history)

    history["post_counter"] = counter + 1
    save_history(history)
    print(f"✅ সম্পন্ন! আজকের পোস্ট কাউন্টার: {history['post_counter']} (মোড: {mode})")

if __name__ == "__main__":
    asyncio.run(main())
