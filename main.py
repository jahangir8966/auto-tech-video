import os
import re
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

GEMINI_API_KEY = "AQ.Ab8RN6IPEYrK9gvGVL18GI7P-H8DjQZcKDo1qSvwRHlaWA80Zg"
TELEGRAM_BOT_TOKEN = "9244326114:AAHkfrSYV8icxghUmiGmXK3bYWuNnAU1Ucc"
TELEGRAM_CHAT_ID = "5582076880"

HISTORY_FILE = "history.json"
SAMPLE_RATE = 24000

# ডার্ক-গ্লো ও হাই-কনট্রাস্ট কালার থিম
COLOR_THEMES = [
    {
        "name": "Deep Crimson & Gold",
        "bg": "radial-gradient(circle at 50% 45%, #3b0d18 0%, #14070b 60%, #090507 100%)",
        "outer_bar": "#e11d48",
        "accent": "#f43f5e",
        "hl_color": "#fde047",
        "sub_pill_bg": "#15803d",
        "glow": "rgba(244, 63, 94, 0.55)"
    },
    {
        "name": "Midnight Teal & Neon Green",
        "bg": "radial-gradient(circle at 50% 45%, #06373a 0%, #06181c 60%, #040b0e 100%)",
        "outer_bar": "#0d9488",
        "accent": "#10b981",
        "hl_color": "#4ade80",
        "sub_pill_bg": "#059669",
        "glow": "rgba(16, 185, 129, 0.55)"
    },
    {
        "name": "Royal Navy & Electric Cyan",
        "bg": "radial-gradient(circle at 50% 45%, #0c2d57 0%, #071326 60%, #040914 100%)",
        "outer_bar": "#2563eb",
        "accent": "#38bdf8",
        "hl_color": "#fde047",
        "sub_pill_bg": "#0284c7",
        "glow": "rgba(56, 189, 248, 0.55)"
    },
    {
        "name": "Deep Violet & Amber",
        "bg": "radial-gradient(circle at 50% 45%, #2e1065 0%, #110726 60%, #080412 100%)",
        "outer_bar": "#7c3aed",
        "accent": "#a855f7",
        "hl_color": "#fde047",
        "sub_pill_bg": "#16a34a",
        "glow": "rgba(168, 85, 247, 0.55)"
    }
]

# ৫০টি বাছাই করা ভাইরাল, কৌতূহল জাগানো ও উপকারী টপিক
VIRAL_REELS_TOPICS = [
    # ১-১০
    "ভিডিও কলে পরিচিত কারো মুখ নকল করা ডিপফেইক প্রতারণা মাত্র ১ সেকেন্ডে ধরার গোপন হ্যান্ড-ওয়েভ টেস্ট",
    "বাংলাদেশের চাকরির বাজারে আগামী ২ বছরে কেন এআই এক্সপার্ট ছাড়া ভালো চাকরি ও প্রমোশন পাওয়া অসম্ভব হয়ে যাবে",
    "হোটেল বা ট্রায়াল রুমে লুকানো গোপন ক্যামেরা আপনার সাধারণ ফোনের ক্যামেরা দিয়েই খুঁজে বের করার সহজ নিয়ম",
    "এআই দিয়ে বানানো ভুয়া ফটো চেনার ৪টি সূক্ষ্ম জায়গা যা খেয়াল করলে ১ সেকেন্ডেই আসল-নকল ধরা যায়",
    "সাধারণ স্মার্টফোনের ক্যামেরার প্রো মোডে এই ৩টি সেটিংস অন করলে দামি DSLR-এর মতো ব্যাকগ্রাউন্ড ব্লার ও ঝকঝকে ছবি উঠবে",
    "বাংলাদেশের প্রাইভেট, ব্যাংক ও কর্পোরেট চাকরিতে এখন কেন সাধারণ ডিগ্রির চেয়ে AI জানা প্রার্থীদের বেতন দ্বিগুণ",
    "আপনার অজান্তেই আপনার ফোনের সব কল ও মেসেজ অন্য নাম্বারে ফরোয়ার্ড হচ্ছে কি না তা *#21# কোড দিয়ে চেক ও বন্ধ করার নিয়ম",
    "ChatGPT-তে সাধারণ মানুষের মতো প্রশ্ন না করে এই ৩টি সিক্রেট প্রম্পট ব্যবহার করলে অফিসের ২ ঘণ্টার কাজ ৫ মিনিটে শেষ হবে",
    "ভবিষ্যতের ক্যারিয়ার কেন এআই ছাড়া কল্পনাও করা যাবে না এবং এখনই কোন ৩টি এআই স্কিল শিখলে চাকরির অভাব হবে না",
    "বাচ্চা বা বন্ধুর হাতে ফোন দেওয়ার আগে 'App Pinning' চালু করলে কেউ আপনার গ্যালারি বা মেসেজে ঢুকতে পারবে না",

    # ১১-২০
    "কোনো থার্ড-পার্টি অ্যাপ ছাড়াই ফোনের Notification History চালু করে হোয়াটসঅ্যাপের ডিলিট করা মেসেজ পড়ার গোপন নিয়ম",
    "Claude AI কেন ChatGPT-এর চেয়েও ভালো বাংলা লেখা, কোডিং এবং বড় পিডিএফ বিশ্লেষণ করতে পারে তার ৩টি দারুণ ব্যবহার",
    "ফোন পানিতে পড়ে গেলে চালের বস্তায় রাখা কেন মারাত্মক ভুল এবং সাউন্ড ফ্রিকোয়েন্সি দিয়ে পানি বের করার বৈজ্ঞানিক উপায়",
    "বাংলাদেশে বিশ্ববিদ্যালয়ের ছাত্রছাত্রীরা শুধু পাঠ্যবইয়ের পাশাপাশি কোন এআই টুলসগুলো শিখলে পাস করার আগেই চাকরি পাবে",
    "এআই ভয়েস ক্লোনিং কল চেনার ৩টি লক্ষণ এবং পরিবারকে প্রতারণা থেকে বাঁচাতে গোপন 'ফ্যামিলি কোডওয়ার্ড' ব্যবহারের নিয়ম",
    "২ ঘণ্টার লম্বা ইউটিউব ভিডিও বা লেকচার না দেখে Gemini AI দিয়ে মাত্র ২ মিনিটে বাংলায় পুরো সারসংক্ষেপ বের করার ট্রিকস",
    "ফোনের ক্যামেরার Location Tags অন থাকলে আপনার তোলা প্রতিটি ছবির ভেতরে বাসার ঠিকানা সেভ থাকে, তা বন্ধ করার নিয়ম",
    "দেশের গার্মেন্টস, মার্কেটিং ও আইটি সেক্টরে এআই অটোমেশন জানা কর্মীদের চাহিদা কেন আকাশচুম্বী হচ্ছে",
    "ফোন চুরি হয়ে গেলে চোর যাতে কিছুতেই ফোন সুইচ অফ করতে বা সিম খুলতে না পারে তার ৩টি জরুরি লক স্ক্রিন সেটিংস",
    "খাতার পাতায় হাতে লেখা নোটের ছবি তুলে ChatGPT বা Gemini দিয়ে ১ ক্লিকে নির্ভুল কম্পিউটারে টাইপ করা টেক্সট বানানোর নিয়ম",

    # ২১-৩০
    "ফেসবুকে ভাইরাল হওয়া কোনো ছবি আসল নাকি এআই দিয়ে বানানো তা গুগলের About this image ও Reverse Search দিয়ে ধরার নিয়ম",
    "ফোনের ব্যাকগ্রাউন্ড থেকে রিসেন্ট অ্যাপ বারবার ক্লিয়ার করলে ব্যাটারি বাঁচে না বরং উল্টো চার্জ ও প্রসেসর নষ্ট হয়",
    "বাংলাদেশের চাকরির বাজারে ATS-ফ্রেন্ডলি প্রফেশনাল সিভি (CV) এবং কভার লেটার AI দিয়ে মাত্র ৩ মিনিটে বানানোর নিয়ম",
    "এয়ারপোর্ট বা শপিং মলের ফ্রি USB চার্জিং পোর্টে ফোন চার্জে দিলে কীভাবে ডেটা চুরি হয় (Juice Jacking) ও বাঁচার সেটিংস",
    "রাস্তায় বা ফ্যানের নিচে মোবাইলে রেকর্ড করা অডিও ফ্রি Adobe Podcast AI দিয়ে দামি স্টুডিও মাইক্রোফোনের মতো পরিষ্কার করার উপায়",
    "ফোনের ক্যামেরা দিয়ে ইংরেজি বই, ওষুধের প্যাকেট বা সাইনবোর্ড Google Lens-এর মাধ্যমে লাইভ বাংলা অনুবাদ করার নিয়ম",
    "ডিপফেইক ভিডিওতে মানুষের চোখের পলক ও মুখের আলো খেয়াল করে কীভাবে নকল ভিডিও চিনবেন তার সহজ কৌশল",
    "অফিসের জটিল এক্সেল ফর্মুলা, ডাটা অ্যানালাইসিস ও প্রেজেন্টেশন স্লাইড Claude এবং ChatGPT দিয়ে ১ ক্লিকে তৈরির উপায়",
    "ফোনের ২০% থেকে ৮০% চার্জিং রুল মানলে কেন আপনার ফোনের ব্যাটারি হেলথ দ্বিগুণ সময় ভালো থাকে",
    "বাংলাদেশে ব্যাংক, মাল্টিন্যাশনাল ও কর্পোরেট চাকরির ইন্টারভিউয়ে ১০০% প্রস্তুতি নিতে AI মক ইন্টারভিউ ব্যবহারের কৌশল",

    # ৩১-৪০
    "ফোনে কানেক্ট থাকা ওয়াইফাইয়ের ভুলে যাওয়া পাসওয়ার্ড QR কোড শেয়ার অপশন থেকে মাত্র ১০ সেকেন্ডে বের করার নিয়ম",
    "যেসব সাধারণ চাকরি আগামী কয়েক বছরে এআই-এর কারণে হারিয়ে যাবে এবং নিজেকে বাঁচাতে এখনই যে দক্ষতাগুলো শিখতে হবে",
    "অচেনা ওয়েবসাইটে নিজের আসল জিমেইল না দিয়ে ফ্রি Temp Mail ব্যবহার করে স্প্যাম ও হ্যাকিং থেকে বাঁচার স্মার্ট ট্রিকস",
    "মোবাইল দিয়ে ভিডিও করার সময় হাত কাঁপা বন্ধ করে এবং ফ্রেম রেট 60fps সেট করে সিনেমার মতো স্মুথ ভিডিও বানানোর উপায়",
    "গুগল Gemini AI সরাসরি আপনার জিমেইল, গুগল ডকস এবং ইউটিউবের সাথে যুক্ত হয়ে কীভাবে প্রতিদিনের কাজ অর্ধেক করে দেয়",
    "ফোনের ক্লিপবোর্ডে কপি করা পাসওয়ার্ড বা বিকাশ নাম্বার থার্ড-পার্টি অ্যাপ কীভাবে পড়ে ফেলে এবং ক্লিপবোর্ড অ্যালার্ট অন করার নিয়ম",
    "ঘরের ভেতর সাইলেন্ট থাকা ফোন হারিয়ে গেলে অন্য ফোন থেকে Google Find My Device দিয়ে ফুল ভলিউমে রিং বাজানোর ট্রিকস",
    "কোনো কোডিং না জেনেও Claude AI দিয়ে নিজের ব্যবসা বা ক্লায়েন্টের জন্য ওয়েবসাইট ও ছোট অ্যাপ বানিয়ে ক্যারিয়ার গড়ার উপায়",
    "১০৮ মেগাপিক্সেল ফোনের চেয়ে ১২ মেগাপিক্সেল আইফোনের ছবি কেন ভালো আসে, ক্যামেরার সেন্সর ও লেন্সের আসল রহস্য",
    "হোয়াটসঅ্যাপ ও মেসেঞ্জারে ছবি বা ভিডিও পাঠালে ঘোলা হয়ে যাওয়া বন্ধ করে অরিজিনাল এইচডি কোয়ালিটিতে পাঠানোর ৩টি সেটিংস",

    # ৪১-৫০
    "পুরনো সাদাকালো বা ফাটা পারিবারিক ছবি ফ্রি এআই টুলস দিয়ে ১ ক্লিকে ঝকঝকে রঙিন এইচডি ছবিতে রূপান্তর করার উপায়",
    "মোবাইল ইন্টারনেট বা ওয়াইফাই থাকা সত্ত্বেও নেট স্লো চললে ফোনের প্রাইভেট DNS ও নেটওয়ার্ক বুস্ট করার ৩টি গোপন সেটিংস",
    "বাংলাদেশের ফ্রি-ল্যান্সাররা ChatGPT, Gemini ও Claude একসাথে কাজে লাগিয়ে কীভাবে কম সময়ে দ্বিগুণ ক্লায়েন্টের কাজ করছেন",
    "ফোন হ্যাং বা স্লো হয়ে গেলে কোনো ছবি বা অ্যাপ ডিলিট না করে ডেভেলপার অপশনের ৩টি সেটিংস দিয়ে ফোন সুপার ফাস্ট করার উপায়",
    "ফোনের স্ক্রিনে হঠাৎ আসা বিরক্তিকর বিজ্ঞাপন ও পপ-আপ অ্যাডস কোনো অ্যাপ ছাড়াই চিরতরে বন্ধ করার অফিসিয়াল সেটিংস",
    "ইংরেজি দুর্বল হলেও ChatGPT-এর ভয়েস মোডকে ফ্রি ইংলিশ টিচার বানিয়ে প্রতিদিন ১০ মিনিটে ফ্লুয়েন্ট ইংরেজি শেখার উপায়",
    "আপনার অজান্তেই ফোনের মাইক্রোফোন ও ক্যামেরা চালু রেখে কোন অ্যাপ আপনার কথা শুনছে তা বের করে বন্ধ করার ৩টি নিয়ম",
    "আপনার জাতীয় পরিচয়পত্র (NID) দিয়ে অজান্তে কেউ সিম তুলেছে কি না তা চেক করার ও বন্ধ করার সরকারি কোড",
    "ফোনের স্টোরেজ ফুল হয়ে গেলে একটি ছবিও ডিলিট না করে ১০ থেকে ১৫ জিবি মেমোরি খালি করার ৩টি গোপন সেটিংস",
    "ছোট বা মাঝারি ব্যবসায় এআই টুলস কাজে লাগিয়ে কীভাবে কর্মী খরচ কমিয়ে ও কাস্টমার সার্ভিস উন্নত করে দ্বিগুণ লাভ করা যায়"
]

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

# ================= PURE PYTHON PCM AUDIO MIXER & SFX ENGINE =================
def make_sfx_samples(kind):
    sr = SAMPLE_RATE
    out = []
    if kind == "whoosh":
        dur = 0.20
        for i in range(int(sr * dur)):
            t = i / sr
            env = math.sin(math.pi * t / dur) ** 1.5
            freq = 160 + 540 * (t / dur)
            val = env * (0.5 * math.sin(2 * math.pi * freq * t) + 0.3 * math.sin(2 * math.pi * (freq * 1.6) * t))
            out.append(int(max(-1, min(1, val)) * 16000))
    elif kind == "tap":
        dur = 0.055
        for i in range(int(sr * dur)):
            t = i / sr
            env = math.exp(-60 * t)
            val = env * (0.7 * math.sin(2 * math.pi * 1200 * t) + 0.3 * math.sin(2 * math.pi * 2400 * t))
            out.append(int(max(-1, min(1, val)) * 22000))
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
        c_idx = int(t / 2.0) % len(chords)
        f1, f2, f3 = chords[c_idx]
        env = 0.65 + 0.35 * math.sin(2 * math.pi * 1.5 * t)
        bgm_signal = 0.35 * math.sin(2 * math.pi * f1 * t) + 0.25 * math.sin(2 * math.pi * f2 * t) + 0.20 * math.sin(2 * math.pi * f3 * t)
        mixed[i] = voice_samples[i] + int(bgm_signal * env * 1900)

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

# ================= FAST & DEEP MALE VOICE (GOOGLE VIDS ORUS) =================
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
                    "You are an energetic, heavy-voiced Bangladeshi narrator with a deep chest baritone voice. "
                    "Read the exact Bengali text provided by the user word-for-word at a brisk, clear, engaging Reels pace. "
                    "Do NOT reply, do NOT greet, do NOT add or skip any words."
                )
            )]
        )
    )
    pcm_chunks = bytearray()
    async with client.aio.live.connect(model=live_model, config=config) as session:
        await session.send(input=f"Read this exact Bengali text clearly and briskly in a deep, heavy male voice:\n{clean_text}", end_of_turn=True)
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
            "asetrate=24000*0.925,aresample=24000,atempo=1.24,"
            "highpass=f=50,equalizer=f=85:width_type=h:width=70:g=6.0,"
            "equalizer=f=160:width_type=h:width=100:g=4.5,acompressor=threshold=-16dB:ratio=2.5:makeup=4.5dB"
        ),
        "-ar", str(SAMPLE_RATE), "-ac", "1", "-c:a", "pcm_s16le", out_wav
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

def get_wav_duration(wav_path):
    with wave.open(wav_path, "rb") as wf:
        return wf.getnframes() / float(wf.getframerate())

# ================= LARGE SAFE-ZONE BANGLA SUBTITLE ENGINE =================
def build_subtitle_js_and_html(narration, dur):
    clean_text = narration.replace("/", "").replace("*", "").strip()
    words = clean_text.split()
    if not words:
        return "", ""

    chunks = []
    chunk_size = 3
    for i in range(0, len(words), chunk_size):
        chunks.append(" ".join(words[i:i + chunk_size]))

    total_chars = sum(max(len(c), 1) for c in chunks)
    schedule = []
    curr_ms = 20
    total_ms = max(int((dur - 0.10) * 1000), 400)
    for c in chunks:
        c_ms = int((max(len(c), 1) / total_chars) * total_ms)
        schedule.append({"text": c, "start": curr_ms})
        curr_ms += c_ms

    sub_html = '<div id="sub-box" class="sub-box"></div>'
    sub_js = f"""
    <script>
        const subs = {json.dumps(schedule, ensure_ascii=False)};
        const box = document.getElementById('sub-box');
        subs.forEach(item => {{
            setTimeout(() => {{
                box.innerText = item.text;
                box.style.opacity = '1';
                box.classList.remove('sub-pop');
                void box.offsetWidth;
                box.classList.add('sub-pop');
            }}, item.start);
        }});
    </script>
    """
    return sub_html, sub_js

# ================= DYNAMIC LENGTH & CLEAR INFO REELS GENERATOR =================
def generate_reels_content(history):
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
    আজকের ভাইরাল স্ক্রিন-রেকর্ডিং রিলস ভিডিওর বিষয়: "{topic}"।
    আগের পোস্ট: [{past_str}]

    তোমার কাজ হলো: দর্শক যেন কোনো অস্পষ্টতা ছাড়া পুরো বিষয়টি একদম **ক্লিয়ার ও বিস্তারিতভাবে** বুঝতে পারে, সেজন্য টপিকের গভীরতা অনুযায়ী **৭ থেকে ৯টি দৃশ্যের (7 to 9 scenes)** একটি পূর্ণাঙ্গ স্ক্রিন-রেকর্ড ভিডিও স্ক্রিপ্ট তৈরি করা (সময় ৫০ থেকে ৮৫ সেকেন্ড হতে পারে, অল্প কথায় তাড়াহুড়ো করে শেষ করবে না)।

    কঠোর নিয়মাবলি:
    ১. প্রতিটি দৃশ্যের `narration` হবে একদম স্পষ্ট, প্র্যাকটিক্যাল ও সহজবোধ্য বাংলায় (**২০ থেকে ২৮ শব্দের মধ্যে**), যাতে দর্শক ঠিক কোন অপশনে গিয়ে কী চাপতে হবে বা কোন প্রম্পট লিখতে হবে তা পরিষ্কার বুঝতে পারে।
    ২. "এটা কি শুধুই... নাকি...?" বা এম-ড্যাশ (—) ব্যবহার করবে না।
    ৩. শুধুমাত্র `fb_caption` এ সংবেদনশীল শব্দে '/' ব্যবহার করবে (যেমন: প্র/তা/র/ণা, বি/কা/শ, ন/গ/দ, হ্যা/ক, ক্লো/ন, ফাঁ/দ, আ/য়, টা/কা, ইন/কা/ম, চা/ক/রি)। থাম্বনেইল বা সিনে '/' দেবে না।
    ৪. টপিক অনুযায়ী দৃশ্যগুলোতে `android_settings`, `camera_pro`, `ai_chat_app` UI ব্যবহার করবে এবং শেষ দৃশ্যটি অবশ্যই `outro_screen` হবে।

    JSON ফরম্যাট (টপিক অনুযায়ী ৭ থেকে ৯টি সিন দাও):
    {{
      "topic_title": "শিরোনাম",
      "thumb_top_tag": "গোপন ট্রিকস / ডিপফেইক সতর্কতা / AI ক্যারিয়ার",
      "thumb_line_1": "প্রথম লাইন (২ শব্দ, বড় লেখা)",
      "thumb_line_2": "দ্বিতীয় লাইন (২ শব্দ, হাইলাইট লেখা)",
      "thumb_sub_pill": "৩টি সহজ উপায় / বিস্তারিত দেখুন",
      "thumb_bad_text": "আগে: স্লো / সাধারণ",
      "thumb_good_text": "এখন: ১০০% প্রো",
      "thumb_icon": "📸 বা 🤖 বা 💼 বা 🛡️",
      "fb_caption": "ফেসবুক রিলসের বিস্তারিত ক্যাপশন (হুক + 1️⃣, 2️⃣, 3️⃣ পরিষ্কার ধাপ + কমেন্ট প্রশ্ন + হ্যাশট্যাগ)।",
      "scenes": [
        {{
          "ui_type": "android_settings বা camera_pro বা ai_chat_app",
          "step_header": "দৃশ্যের শর্ট হেডার (৩-৪ শব্দ)",
          "app_title": "Settings / Camera Pro / ChatGPT",
          "menu_items": [
            {{"icon": "⚙️", "title": "অপশন ১", "sub": "সংক্ষিপ্ত তথ্য", "has_toggle": false}},
            {{"icon": "🔒", "title": "অপশন ২", "sub": "সংক্ষিপ্ত তথ্য", "has_toggle": false}},
            {{"icon": "⚡", "title": "টার্গেট অপশন", "sub": "এখানে ক্লিক করুন", "has_toggle": true}},
            {{"icon": "📱", "title": "অপশন ৪", "sub": "সংক্ষিপ্ত তথ্য", "has_toggle": false}}
          ],
          "target_index": 2,
          "cam_iso": "ISO 100",
          "cam_shutter": "1/125s",
          "cam_ev": "+0.5 EV",
          "ai_prompt": "ইউজার যা টাইপ করবে (সংক্ষিপ্ত)",
          "ai_reply": "AI যা উত্তর দেবে (পরিষ্কার ২ লাইন)",
          "narration": "২০-২৮ শব্দের একদম পরিষ্কার ও বিস্তারিত ভয়েসওভার।"
        }}
      ]
    }}
    """

    config = types.GenerateContentConfig(response_mime_type="application/json", temperature=0.8)
    data = generate_with_retry(client, prompt, config)
    return data, next_idx

# ================= REALISTIC SCREEN RECORDING HTML RENDERER =================
def build_screen_record_scene_html(scene, dur, theme):
    ui_type = scene.get("ui_type", "android_settings")
    narration = scene.get("narration", "")
    sub_html, sub_js = build_subtitle_js_and_html(narration, dur)
    tap_time = round(dur * 0.38, 2)

    status_bar = """
    <div style="display:flex; justify-content:space-between; align-items:center; padding:18px 34px 10px 34px; font-size:24px; font-weight:700; color:#e2e8f0;">
        <span>10:45</span>
        <div style="width:140px; height:28px; background:#000; border-radius:20px;"></div>
        <span>5G 📶 86% 🔋</span>
    </div>
    """

    phone_inner = ""
    if ui_type == "camera_pro":
        phone_inner = f"""
        <div style="flex:1; display:flex; flex-direction:column; justify-content:space-between; background:#050505; position:relative; overflow:hidden;">
            <div style="padding:18px 28px; display:flex; justify-content:space-between; font-size:26px; font-weight:700; color:#fde047; background:rgba(0,0,0,0.6);">
                <span>PRO MODE</span><span>RAW • 4K 60fps</span><span>⚡ AUTO</span>
            </div>
            <div style="flex:1; position:relative; background:radial-gradient(circle at 50% 45%, #1e293b 0%, #090d16 80%); display:flex; align-items:center; justify-content:center;">
                <div style="position:absolute; inset:0; display:grid; grid-template-columns:1fr 1fr 1fr; grid-template-rows:1fr 1fr 1fr; pointer-events:none;">
                    <div style="border:1px solid rgba(255,255,255,0.18);"></div><div style="border:1px solid rgba(255,255,255,0.18);"></div><div style="border:1px solid rgba(255,255,255,0.18);"></div>
                    <div style="border:1px solid rgba(255,255,255,0.18);"></div><div style="border:1px solid rgba(255,255,255,0.18);"></div><div style="border:1px solid rgba(255,255,255,0.18);"></div>
                    <div style="border:1px solid rgba(255,255,255,0.18);"></div><div style="border:1px solid rgba(255,255,255,0.18);"></div><div style="border:1px solid rgba(255,255,255,0.18);"></div>
                </div>
                <div style="width:160px; height:160px; border:3px solid #fde047; border-radius:16px; display:flex; align-items:center; justify-content:center; font-size:74px; animation:focusPulse 1.5s infinite;">📸</div>
            </div>
            <div style="padding:24px 26px; background:#0f172a; border-top:2px solid rgba(255,255,255,0.15); display:flex; flex-direction:column; gap:18px;">
                <div style="display:flex; justify-content:space-around; text-align:center;">
                    <div style="background:rgba(253,224,71,0.2); border:2px solid #fde047; padding:12px 22px; border-radius:14px;">
                        <div style="font-size:20px; color:#94a3b8;">ISO</div>
                        <div style="font-size:28px; font-weight:700; color:#fde047;">{scene.get('cam_iso', 'ISO 100').replace('/', '')}</div>
                    </div>
                    <div style="background:rgba(255,255,255,0.08); border:2px solid rgba(255,255,255,0.2); padding:12px 22px; border-radius:14px;">
                        <div style="font-size:20px; color:#94a3b8;">SHUTTER</div>
                        <div style="font-size:28px; font-weight:700;">{scene.get('cam_shutter', '1/125s')}</div>
                    </div>
                    <div style="background:rgba(255,255,255,0.08); border:2px solid rgba(255,255,255,0.2); padding:12px 22px; border-radius:14px;">
                        <div style="font-size:20px; color:#94a3b8;">EV</div>
                        <div style="font-size:28px; font-weight:700;">{scene.get('cam_ev', '+0.5 EV')}</div>
                    </div>
                </div>
                <div style="display:flex; justify-content:center; padding-top:8px;">
                    <div style="width:90px; height:90px; border-radius:50%; border:6px solid #fff; background:rgba(255,255,255,0.25); position:relative;">
                        <div class="finger-tap" style="top:15px; left:15px;"></div>
                    </div>
                </div>
            </div>
        </div>
        """

    elif ui_type == "ai_chat_app":
        phone_inner = f"""
        <div style="flex:1; display:flex; flex-direction:column; justify-content:space-between; background:#0d1117; padding:20px 26px;">
            <div style="display:flex; align-items:center; justify-content:space-between; border-bottom:2px solid rgba(255,255,255,0.12); padding-bottom:16px;">
                <span style="font-size:34px; font-weight:700; color:{theme['hl_color']};">🤖 {scene.get('app_title', 'AI Assistant').replace('/', '')}</span>
                <span style="font-size:24px; background:#10b981; color:#000; padding:4px 14px; border-radius:12px; font-weight:700;">PRO</span>
            </div>
            <div style="flex:1; display:flex; flex-direction:column; gap:24px; padding-top:26px;">
                <div class="chat-user" style="align-self:flex-end; background:#2563eb; color:#fff; padding:22px 26px; border-radius:24px 24px 4px 24px; font-size:30px; font-weight:600; max-width:85%; line-height:1.35;">
                    {scene.get('ai_prompt', 'আমার কাজটি সহজ করে দাও').replace('/', '')}
                </div>
                <div class="chat-ai" style="align-self:flex-start; background:#1e293b; border:2px solid {theme['accent']}; color:#f8fafc; padding:24px 26px; border-radius:24px 24px 24px 4px; font-size:30px; font-weight:600; max-width:92%; line-height:1.4;">
                    ✨ {scene.get('ai_reply', 'মাত্র কয়েক সেকেন্ডেই আপনার রিপোর্ট ও উত্তর তৈরি হয়ে গেছে!').replace('/', '')}
                </div>
            </div>
            <div style="background:#161b22; border:2px solid rgba(255,255,255,0.2); border-radius:30px; padding:16px 24px; display:flex; justify-content:space-between; align-items:center; font-size:26px; color:#94a3b8;">
                <span>Ask AI anything...</span>
                <span style="background:{theme['accent']}; color:#fff; width:48px; height:48px; border-radius:50%; display:flex; align-items:center; justify-content:center; font-size:26px;">↑</span>
            </div>
        </div>
        """

    elif ui_type == "outro_screen":
        phone_inner = f"""
        <div style="flex:1; display:flex; flex-direction:column; align-items:center; justify-content:center; text-align:center; padding:40px; gap:30px; background:#0b1120;">
            <div style="font-size:115px;">💬</div>
            <div style="font-size:46px; font-weight:700; color:{theme['hl_color']}; line-height:1.25;">তথ্যটি আপনার কাজে লেগেছে কি?</div>
            <div style="background:{theme['sub_pill_bg']}; border:3px solid #fff; padding:20px 44px; border-radius:40px; font-size:34px; font-weight:700;">
                🔗 কমেন্ট ও শেয়ার করুন
            </div>
        </div>
        """

    else:
        items = scene.get("menu_items", [
            {"icon": "⚙️", "title": "General Settings", "sub": "System options", "has_toggle": False},
            {"icon": "🔒", "title": "Privacy & Security", "sub": "Permissions", "has_toggle": False},
            {"icon": "⚡", "title": "Pro Feature", "sub": "Tap to enable", "has_toggle": True},
            {"icon": "📱", "title": "About Phone", "sub": "Device info", "has_toggle": False}
        ])
        t_idx = min(scene.get("target_index", 2), len(items) - 1)
        rows_html = ""
        for idx, it in enumerate(items[:4]):
            is_target = (idx == t_idx)
            row_cls = "target-row" if is_target else ""
            if it.get("has_toggle", False) or is_target:
                sw_cls = "toggle-anim" if is_target else ""
                toggle_html = f'<div class="ios-switch {sw_cls}"><div class="ios-knob"></div></div>'
            else:
                toggle_html = '<span style="font-size:32px; color:#64748b;">›</span>'

            finger_html = '<div class="finger-tap"></div>' if is_target else ''
            rows_html += f"""
            <div class="set-row {row_cls}" style="position:relative;">
                <div style="display:flex; align-items:center; gap:20px;">
                    <div style="width:62px; height:62px; border-radius:16px; background:rgba(255,255,255,0.1); display:flex; align-items:center; justify-content:center; font-size:34px; flex-shrink:0;">
                        {it.get('icon', '⚙️')}
                    </div>
                    <div>
                        <div style="font-size:32px; font-weight:700; color:#f8fafc;">{it.get('title', '').replace('/', '')}</div>
                        <div style="font-size:23px; color:#94a3b8; margin-top:2px;">{it.get('sub', '').replace('/', '')}</div>
                    </div>
                </div>
                {toggle_html}
                {finger_html}
            </div>
            """

        phone_inner = f"""
        <div style="flex:1; display:flex; flex-direction:column; background:#0f172a; padding:18px 24px; gap:18px;">
            <div style="display:flex; align-items:center; gap:16px; padding:8px 6px;">
                <span style="font-size:34px; color:#94a3b8;">←</span>
                <span style="font-size:38px; font-weight:700; color:#ffffff;">{scene.get('app_title', 'Settings').replace('/', '')}</span>
            </div>
            <div style="background:#1e293b; border-radius:20px; padding:14px 22px; font-size:25px; color:#94a3b8; display:flex; align-items:center; gap:12px;">
                <span>🔍</span> <span>Search settings...</span>
            </div>
            <div style="display:flex; flex-direction:column; gap:16px; margin-top:6px;">
                {rows_html}
            </div>
        </div>
        """

    return f"""<!DOCTYPE html><html><head><meta charset='UTF-8'>
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Hind+Siliguri:wght@600;700&display=swap');
        * {{ box-sizing: border-box; margin: 0; padding: 0; }}
        body {{
            width: 1080px; height: 1920px;
            background: {theme['bg']};
            font-family: 'Hind Siliguri', 'Noto Sans Bengali', sans-serif;
            color: #ffffff; overflow: hidden;
            display: flex; flex-direction: column; align-items: center; justify-content: space-between;
            padding: 95px 40px 260px 40px;
        }}
        @keyframes phoneZoom {{
            0% {{ transform: scale(0.96); }}
            45% {{ transform: scale(1.0); }}
            100% {{ transform: scale(1.03); }}
        }}
        @keyframes tapMove {{
            0% {{ opacity: 0; transform: translate(120px, 140px) scale(1.4); }}
            65% {{ opacity: 1; transform: translate(0px, 0px) scale(1.0); }}
            80% {{ opacity: 1; transform: translate(0px, 0px) scale(0.75); box-shadow: 0 0 0 28px rgba(253, 224, 71, 0.45); }}
            100% {{ opacity: 0; transform: translate(0px, 0px) scale(1.2); }}
        }}
        @keyframes switchOnBg {{
            0% {{ background: #334155; }}
            100% {{ background: #22c55e; }}
        }}
        @keyframes knobMove {{
            0% {{ transform: translateX(0px); }}
            100% {{ transform: translateX(36px); }}
        }}
        @keyframes rowHighlight {{
            0% {{ background: #1e293b; border-color: rgba(255,255,255,0.1); }}
            100% {{ background: rgba(34, 197, 94, 0.22); border-color: #4ade80; }}
        }}
        @keyframes focusPulse {{
            0%, 100% {{ transform: scale(1); }}
            50% {{ transform: scale(1.08); }}
        }}
        @keyframes chatPop {{
            0% {{ opacity: 0; transform: translateY(25px); }}
            100% {{ opacity: 1; transform: translateY(0); }}
        }}
        @keyframes subPop {{
            0% {{ transform: scale(0.86) translateY(10px); opacity: 0.5; }}
            100% {{ transform: scale(1) translateY(0); opacity: 1; }}
        }}
        .top-step-badge {{
            background: {theme['outer_bar']};
            border: 3px solid #ffffff;
            padding: 12px 42px;
            border-radius: 50px;
            font-size: 40px;
            font-weight: 700;
            box-shadow: 0 12px 35px rgba(0,0,0,0.6);
        }}
        .phone-device {{
            width: 790px; height: 1020px;
            background: #090d16;
            border: 12px solid #334155;
            border-radius: 64px;
            overflow: hidden;
            display: flex; flex-direction: column;
            box-shadow: 0 35px 90px rgba(0,0,0,0.9), 0 0 60px {theme['glow']};
            animation: phoneZoom {dur}s ease-out forwards;
        }}
        .set-row {{
            background: #1e293b;
            border: 2.5px solid rgba(255,255,255,0.1);
            border-radius: 22px;
            padding: 20px 22px;
            display: flex; justify-content: space-between; align-items: center;
        }}
        .target-row {{
            animation: rowHighlight 0.4s ease {tap_time}s forwards;
        }}
        .ios-switch {{
            width: 82px; height: 46px; background: #334155;
            border-radius: 30px; padding: 5px; display: flex; align-items: center; flex-shrink: 0;
        }}
        .ios-knob {{
            width: 36px; height: 36px; background: #ffffff; border-radius: 50%;
        }}
        .toggle-anim {{ animation: switchOnBg 0.35s ease {tap_time}s forwards; }}
        .toggle-anim .ios-knob {{ animation: knobMove 0.35s cubic-bezier(0.34, 1.56, 0.64, 1) {tap_time}s forwards; }}
        .finger-tap {{
            position: absolute; right: 32px; top: 24px;
            width: 58px; height: 58px; border-radius: 50%;
            background: rgba(253, 224, 71, 0.85);
            border: 4px solid #ffffff;
            opacity: 0;
            pointer-events: none;
            animation: tapMove 0.9s ease-out {max(0.1, tap_time - 0.55)}s forwards;
        }}
        .chat-user {{ opacity: 0; animation: chatPop 0.4s ease 0.15s forwards; }}
        .chat-ai {{ opacity: 0; animation: chatPop 0.5s ease {tap_time}s forwards; }}
        .sub-wrap {{
            width: 100%; display: flex; justify-content: center; align-items: center; min-height: 150px;
        }}
        .sub-box {{
            opacity: 0;
            background: rgba(5, 8, 18, 0.94);
            border: 4px solid {theme['hl_color']};
            color: #ffffff;
            padding: 22px 44px;
            border-radius: 28px;
            font-size: 56px;
            font-weight: 700;
            line-height: 1.25;
            max-width: 990px;
            text-align: center;
            box-shadow: 0 18px 45px rgba(0,0,0,0.8);
        }}
        .sub-pop {{ animation: subPop 0.18s cubic-bezier(0.22, 1, 0.36, 1) forwards; }}
    </style></head>
    <body>
        <div class="top-step-badge">📱 {scene.get('step_header', 'লাইভ ডেমো').replace('/', '')}</div>
        <div class="phone-device">
            {status_bar}
            {phone_inner}
        </div>
        <div class="sub-wrap">{sub_html}</div>
        {sub_js}
    </body></html>"""

# ================= 5 DISTINCT THUMBNAIL STYLES (NO REPETITION) =================
def build_viral_reels_thumbnail_html(data, theme, style_idx):
    style = style_idx % 5
    top_tag = data.get("thumb_top_tag", "গোপন ট্রিকস").replace("/", "")
    l1 = data.get("thumb_line_1", "এখনই দেখুন").replace("/", "")
    l2 = data.get("thumb_line_2", "গুরুত্বপূর্ণ টিপস!").replace("/", "")
    sub_pill = data.get("thumb_sub_pill", "বিস্তারিত দেখুন").replace("/", "")
    icon = data.get("thumb_icon", "📱")
    bad_t = data.get("thumb_bad_text", "আগে: সাধারণ").replace("/", "")
    good_t = data.get("thumb_good_text", "এখন: ১০০% প্রো").replace("/", "")
    sub_pill_bg = theme.get("sub_pill_bg", "#16a34a")

    if style == 0:
        return f"""<!DOCTYPE html><html><head><meta charset='UTF-8'>
        <style>@import url('https://fonts.googleapis.com/css2?family=Hind+Siliguri:wght@600;700&display=swap'); *{{box-sizing:border-box;margin:0;padding:0;}} body{{width:1080px;height:1920px;background:{theme['outer_bar']};font-family:'Hind Siliguri',sans-serif;color:#fff;display:flex;flex-direction:column;justify-content:space-between;overflow:hidden;}}</style></head>
        <body>
            <div style="height:420px;display:flex;align-items:flex-end;justify-content:center;padding-bottom:35px;font-size:40px;font-weight:700;">⚡ TECH & AI SMART GUIDE</div>
            <div style="height:1080px;background:{theme['bg']};padding:55px 48px;border-top:6px solid rgba(255,255,255,0.25);border-bottom:6px solid rgba(255,255,255,0.25);display:flex;align-items:center;justify-content:space-between;gap:28px;">
                <div style="flex:1.25;display:flex;flex-direction:column;align-items:flex-start;gap:22px;">
                    <div style="background:{theme['outer_bar']};padding:10px 28px;border-radius:12px;font-size:32px;font-weight:700;">⚡ {top_tag}</div>
                    <div style="font-size:78px;font-weight:700;line-height:1.15;"><div>{l1}</div><div style="color:{theme['hl_color']};">{l2}</div></div>
                    <div style="background:{sub_pill_bg};padding:12px 30px;border-radius:14px;font-size:32px;font-weight:700;">✓ {sub_pill}</div>
                </div>
                <div style="flex:0.85;height:620px;background:#0f172a;border:6px solid {theme['accent']};border-radius:42px;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:24px;">
                    <div style="font-size:115px;">{icon}</div>
                    <div style="background:{theme['outer_bar']};padding:12px 32px;border-radius:30px;font-size:30px;font-weight:700;">LIVE DEMO</div>
                </div>
            </div>
            <div style="height:420px;display:flex;align-items:flex-start;justify-content:center;padding-top:35px;font-size:38px;font-weight:700;">👆 শেষ পর্যন্ত দেখুন • শেয়ার করুন</div>
        </body></html>"""

    elif style == 1:
        return f"""<!DOCTYPE html><html><head><meta charset='UTF-8'>
        <style>@import url('https://fonts.googleapis.com/css2?family=Hind+Siliguri:wght@600;700&display=swap'); *{{box-sizing:border-box;margin:0;padding:0;}} body{{width:1080px;height:1920px;background:{theme['bg']};font-family:'Hind Siliguri',sans-serif;color:#fff;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:55px;padding:80px;text-align:center;overflow:hidden;}}</style></head>
        <body>
            <div style="background:{theme['outer_bar']};border:4px solid #fff;padding:16px 48px;border-radius:60px;font-size:40px;font-weight:700;box-shadow:0 15px 40px rgba(0,0,0,0.6);">🔥 {top_tag}</div>
            <div style="width:260px;height:260px;border-radius:50%;background:rgba(255,255,255,0.08);border:7px solid {theme['hl_color']};display:flex;align-items:center;justify-content:center;font-size:135px;box-shadow:0 0 80px {theme['glow']};">{icon}</div>
            <div style="font-size:102px;font-weight:700;line-height:1.14;text-shadow:0 10px 30px rgba(0,0,0,0.9);">
                <div>{l1}</div>
                <div style="color:{theme['hl_color']};">{l2}</div>
            </div>
            <div style="background:{sub_pill_bg};border:3px solid #fff;padding:20px 56px;border-radius:50px;font-size:42px;font-weight:700;">👉 {sub_pill}</div>
        </body></html>"""

    elif style == 2:
        return f"""<!DOCTYPE html><html><head><meta charset='UTF-8'>
        <style>@import url('https://fonts.googleapis.com/css2?family=Hind+Siliguri:wght@600;700&display=swap'); *{{box-sizing:border-box;margin:0;padding:0;}} body{{width:1080px;height:1920px;background:radial-gradient(circle at 50% 40%, #ffffff 0%, #f1f5f9 65%, #e2e8f0 100%);font-family:'Hind Siliguri',sans-serif;color:#0f172a;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:48px;padding:90px 70px;text-align:center;overflow:hidden;}}</style></head>
        <body>
            <div style="background:#0f172a;color:#fde047;padding:14px 44px;border-radius:16px;font-size:38px;font-weight:700;">⚡ {top_tag}</div>
            <div style="font-size:104px;font-weight:700;line-height:1.15;">
                <div style="color:#0f172a;">{l1}</div>
                <div style="color:#dc2626;">{l2}</div>
            </div>
            <div style="width:720px;height:6px;background:#dc2626;border-radius:6px;"></div>
            <div style="width:240px;height:240px;border-radius:46px;background:#0f172a;display:flex;align-items:center;justify-content:center;font-size:125px;box-shadow:0 25px 60px rgba(15,23,42,0.35);">{icon}</div>
            <div style="background:#16a34a;color:#fff;padding:18px 52px;border-radius:50px;font-size:40px;font-weight:700;">✓ {sub_pill}</div>
        </body></html>"""

    elif style == 3:
        return f"""<!DOCTYPE html><html><head><meta charset='UTF-8'>
        <style>@import url('https://fonts.googleapis.com/css2?family=Hind+Siliguri:wght@600;700&display=swap'); *{{box-sizing:border-box;margin:0;padding:0;}} body{{width:1080px;height:1920px;background:{theme['bg']};font-family:'Hind Siliguri',sans-serif;color:#fff;display:flex;flex-direction:column;align-items:center;justify-content:space-between;padding:160px 60px 140px 60px;text-align:center;overflow:hidden;}}</style></head>
        <body>
            <div style="display:flex;flex-direction:column;align-items:center;gap:24px;">
                <div style="background:{theme['outer_bar']};padding:12px 38px;border-radius:14px;font-size:36px;font-weight:700;">📌 {top_tag}</div>
                <div style="font-size:94px;font-weight:700;line-height:1.14;"><div>{l1}</div><div style="color:{theme['hl_color']};">{l2}</div></div>
            </div>
            <div style="width:720px;height:780px;background:#0f172a;border:12px solid {theme['accent']};border-radius:64px;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:34px;box-shadow:0 35px 90px rgba(0,0,0,0.85),0 0 65px {theme['glow']};">
                <div style="font-size:150px;">{icon}</div>
                <div style="background:{sub_pill_bg};border:3px solid #fff;padding:18px 46px;border-radius:40px;font-size:38px;font-weight:700;">{sub_pill}</div>
            </div>
        </body></html>"""

    else:
        return f"""<!DOCTYPE html><html><head><meta charset='UTF-8'>
        <style>@import url('https://fonts.googleapis.com/css2?family=Hind+Siliguri:wght@600;700&display=swap'); *{{box-sizing:border-box;margin:0;padding:0;}} body{{width:1080px;height:1920px;background:#090d16;font-family:'Hind Siliguri',sans-serif;color:#fff;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:46px;padding:80px 55px;text-align:center;overflow:hidden;}}</style></head>
        <body>
            <div style="background:{theme['outer_bar']};padding:12px 40px;border-radius:50px;font-size:36px;font-weight:700;">⚡ {top_tag}</div>
            <div style="font-size:92px;font-weight:700;line-height:1.15;"><div>{l1}</div><div style="color:{theme['hl_color']};">{l2}</div></div>
            <div style="display:flex;width:100%;gap:26px;margin-top:10px;">
                <div style="flex:1;background:rgba(225,29,72,0.28);border:5px solid #fb7185;border-radius:36px;padding:55px 24px;display:flex;flex-direction:column;align-items:center;gap:20px;">
                    <div style="font-size:80px;">❌</div>
                    <div style="font-size:44px;font-weight:700;color:#fecdd3;">{bad_t}</div>
                </div>
                <div style="flex:1;background:rgba(16,185,129,0.28);border:5px solid #34d399;border-radius:36px;padding:55px 24px;display:flex;flex-direction:column;align-items:center;gap:20px;">
                    <div style="font-size:80px;">✅</div>
                    <div style="font-size:44px;font-weight:700;color:#fde047;">{good_t}</div>
                </div>
            </div>
            <div style="background:{sub_pill_bg};padding:18px 50px;border-radius:40px;font-size:38px;font-weight:700;">👉 {sub_pill}</div>
        </body></html>"""

async def run_single_reel(history, reel_number):
    print(f"\n🎬 স্ক্রিন-রেকর্ডিং রিলস #{reel_number} তৈরি হচ্ছে...")
    data, used_idx = generate_reels_content(history)
    scenes = data["scenes"]
    theme = COLOR_THEMES[used_idx % len(COLOR_THEMES)]

    client = genai.Client(api_key=GEMINI_API_KEY, http_options={"api_version": "v1alpha"})
    live_model = await discover_live_audio_model(client)

    voice_files = []
    for i, sc in enumerate(scenes):
        out_wav = f"r{reel_number}_voice_{i+1}.wav"
        await generate_google_vids_voice(client, live_model, sc["narration"], out_wav)
        voice_files.append(out_wav)
        await asyncio.sleep(0.5)

    rec_dir = f"rec_reels_{reel_number}"
    os.makedirs(rec_dir, exist_ok=True)
    seg_files = []

    async with async_playwright() as p:
        browser = await p.chromium.launch()

        thumb_html = f"viral_thumb_{reel_number}.html"
        thumb_png = f"viral_thumb_{reel_number}.png"
        c_page = await browser.new_page(viewport={"width": 1080, "height": 1920})
        with open(thumb_html, "w", encoding="utf-8") as f:
            f.write(build_viral_reels_thumbnail_html(data, theme, used_idx))
        await c_page.goto(f"file://{os.path.abspath(thumb_html)}", wait_until="networkidle")
        await c_page.screenshot(path=thumb_png)
        await c_page.close()

        for idx, sc in enumerate(scenes, 1):
            dur = get_wav_duration(voice_files[idx - 1])
            html_f = f"r{reel_number}_scene_{idx}.html"
            with open(html_f, "w", encoding="utf-8") as f:
                f.write(build_screen_record_scene_html(sc, dur, theme))

            ctx = await browser.new_context(
                viewport={"width": 1080, "height": 1920},
                record_video_dir=rec_dir,
                record_video_size={"width": 1080, "height": 1920}
            )
            page = await ctx.new_page()
            await page.goto(f"file://{os.path.abspath(html_f)}", wait_until="networkidle")
            await page.wait_for_timeout(int((dur + 0.20) * 1000))
            rec_path = await page.video.path()
            await ctx.close()

            sfx_events = [(0.03, "whoosh"), (dur * 0.38, "tap")]
            mixed_wav = f"r{reel_number}_mixed_{idx}.wav"
            mix_voice_sfx_and_bgm(voice_files[idx - 1], sfx_events, mixed_wav)

            seg_out = f"r{reel_number}_seg_{idx}.mp4"
            subprocess.run([
                "ffmpeg", "-y", "-i", rec_path, "-i", mixed_wav,
                "-c:v", "libx264", "-r", "30", "-preset", "fast", "-crf", "20",
                "-c:a", "aac", "-b:a", "192k", "-pix_fmt", "yuv420p", "-shortest", seg_out
            ], check=True)
            seg_files.append(seg_out)
        await browser.close()

    seg_txt = f"r{reel_number}_segments.txt"
    final_mp4 = f"final_reel_{reel_number}.mp4"
    with open(seg_txt, "w") as f:
        for s in seg_files:
            f.write(f"file '{s}'\n")
    subprocess.run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", seg_txt, "-c", "copy", final_mp4], check=True)

    requests.post(f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendVideo", data={"chat_id": TELEGRAM_CHAT_ID}, files={"video": open(final_mp4, "rb")})
    requests.post(f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendPhoto", data={"chat_id": TELEGRAM_CHAT_ID, "caption": f"🖼️ [রিলস #{reel_number} ইউনিক থাম্বনেইল -> Edit cover থেকে বসান]"}, files={"photo": open(thumb_png, "rb")})
    requests.post(f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage", data={"chat_id": TELEGRAM_CHAT_ID, "text": f"📌 [রিলস #{reel_number} ক্যাপশন]\n\n{data['fb_caption']}"})

    history["used_topics"].append(data["topic_title"])
    if used_idx not in history["used_video_indices"]:
        history["used_video_indices"].append(used_idx)
    save_history(history)
    print(f"✅ রিলস #{reel_number} সফলভাবে টেলিগ্রামে পাঠানো হয়েছে!")

async def main():
    history = load_history()

    await run_single_reel(history, 1)
    print("⏳ ২য় রিলস তৈরির আগে ৫ সেকেন্ড বিরতি...")
    await asyncio.sleep(5)
    await run_single_reel(history, 2)

    print("🎉 আজকের ২টি স্ক্রিন-রেকর্ডিং রিলস ভিডিওই সফলভাবে সম্পন্ন হয়েছে!")

if __name__ == "__main__":
    asyncio.run(main())
