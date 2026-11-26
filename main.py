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
        "bg": "radial-gradient(circle at 75% 50%, #3b0d18 0%, #14070b 55%, #090507 100%)",
        "outer_bar": "#e11d48",
        "card_bg": "rgba(28, 10, 16, 0.94)",
        "card_border": "#fb7185",
        "primary": "#f43f5e",
        "pill_bg": "#e11d48",
        "sub_pill_bg": "#15803d",
        "hl_color": "#fde047",
        "glow": "rgba(244, 63, 94, 0.55)"
    },
    {
        "name": "Midnight Teal & Neon Green",
        "bg": "radial-gradient(circle at 75% 50%, #06373a 0%, #06181c 55%, #040b0e 100%)",
        "outer_bar": "#0d9488",
        "card_bg": "rgba(8, 28, 32, 0.94)",
        "card_border": "#34d399",
        "primary": "#10b981",
        "pill_bg": "#dc2626",
        "sub_pill_bg": "#059669",
        "hl_color": "#4ade80",
        "glow": "rgba(16, 185, 129, 0.55)"
    },
    {
        "name": "Royal Navy & Electric Cyan",
        "bg": "radial-gradient(circle at 75% 50%, #0c2d57 0%, #071326 55%, #040914 100%)",
        "outer_bar": "#2563eb",
        "card_bg": "rgba(10, 22, 46, 0.94)",
        "card_border": "#38bdf8",
        "primary": "#0284c7",
        "pill_bg": "#e11d48",
        "sub_pill_bg": "#0284c7",
        "hl_color": "#fde047",
        "glow": "rgba(56, 189, 248, 0.55)"
    },
    {
        "name": "Deep Violet & Amber",
        "bg": "radial-gradient(circle at 75% 50%, #2e1065 0%, #110726 55%, #080412 100%)",
        "outer_bar": "#7c3aed",
        "card_bg": "rgba(22, 10, 48, 0.94)",
        "card_border": "#c084fc",
        "primary": "#9333ea",
        "pill_bg": "#e11d48",
        "sub_pill_bg": "#16a34a",
        "hl_color": "#fde047",
        "glow": "rgba(192, 132, 252, 0.55)"
    }
]

# বাংলাদেশের দর্শকদের জন্য রিসার্চ করা ভাইরাল রিলস টপিক ব্যাংক
# (মোবাইল সেটিংস, ক্যামেরা, বাংলাদেশের চাকরির বাজারে AI, এবং ChatGPT/Gemini/Claude-এর ব্যবহার)
VIRAL_REELS_TOPICS = [
    # মোবাইল ক্যামেরা ও সেটিংস + AI টুলস + বাংলাদেশের চাকরি (অল্টারনেট করে সাজানো)
    "সাধারণ স্মার্টফোনের ক্যামেরার প্রো মোডে এই ৩টি সেটিংস অন করলে দামি DSLR-এর মতো ব্যাকগ্রাউন্ড ব্লার ও ঝকঝকে ছবি উঠবে",
    "বাংলাদেশের প্রাইভেট ও কর্পোরেট চাকরির বাজারে এখন কেন সাধারণ ডিগ্রির চেয়ে AI জানা প্রার্থীদের বেতন ও চাহিদা দ্বিগুণ",
    "ChatGPT-তে সাধারণ মানুষের মতো প্রশ্ন না করে এই ৩টি সিক্রেট প্রম্পট ব্যবহার করলে অফিসের ২ ঘণ্টার কাজ ৫ মিনিটে শেষ হবে",
    "ফোন চুরি হয়ে গেলে চোর যাতে কিছুতেই ফোন সুইচ অফ করতে বা সিম খুলতে না পারে তার ৩টি জরুরি লক স্ক্রিন সেটিংস",
    "Claude AI কেন ChatGPT-এর চেয়েও ভালো লেখা, কোডিং এবং বড় পিডিএফ বিশ্লেষণ করতে পারে তার ৩টি দারুণ ব্যবহার",
    "ফোনের চার্জ দ্রুত শেষ হওয়া বন্ধ করতে ব্যাকগ্রাউন্ডে ব্যাটারি নষ্ট করা ৩টি গোপন সেটিংস আজই অফ করুন",
    "বাংলাদেশে ব্যাংক, মাল্টিন্যাশনাল ও কর্পোরেট চাকরির ইন্টারভিউয়ে ১০০% প্রস্তুতি নিতে Gemini এবং ChatGPT ব্যবহারের কৌশল",
    "মোবাইল দিয়ে ভিডিও করার সময় হাত কাঁপা বন্ধ করে এবং ফ্রেম রেট 60fps সেট করে সিনেমার মতো স্মুথ ভিডিও বানানোর উপায়",
    "গুগল Gemini AI সরাসরি আপনার জিমেইল, গুগল ডকস এবং ইউটিউবের সাথে যুক্ত হয়ে কীভাবে প্রতিদিনের কাজ অর্ধেক করে দেয়",
    "হোয়াটসঅ্যাপ ও মেসেঞ্জারে ছবি বা ভিডিও পাঠালে ঘোলা হয়ে যাওয়া বন্ধ করে অরিজিনাল এইচডি কোয়ালিটিতে পাঠানোর ৩টি সেটিংস",
    "বাংলাদেশের চাকরির বাজারে ATS-ফ্রেন্ডলি প্রফেশনাল সিভি (CV) এবং কভার লেটার AI দিয়ে মাত্র ৩ মিনিটে বানানোর নিয়ম",
    "মোবাইল ইন্টারনেট বা ওয়াইফাই থাকা সত্ত্বেও নেট স্লো চললে ফোনের প্রাইভেট DNS ও নেটওয়ার্ক বুস্ট করার ৩টি গোপন সেটিংস",
    "অফিসের জটিল এক্সেল ফর্মুলা, ডাটা অ্যানালাইসিস ও প্রেজেন্টেশন স্লাইড Claude এবং ChatGPT দিয়ে ১ ক্লিকে তৈরির উপায়",
    "ফোন হ্যাং বা স্লো হয়ে গেলে কোনো ছবি বা অ্যাপ ডিলিট না করে ডেভেলপার অপশনের ৩টি সেটিংস দিয়ে ফোন সুপার ফাস্ট করার উপায়",
    "এআই দিয়ে আপনার হুবহু কণ্ঠ ক্লোন করে পরিবারকে ফোন দিয়ে বিকাশ বা নগদে টাকা চাওয়ার ফাঁদ থেকে বাঁচার ৩টি সেটিংস",
    "ফোনের ক্যামেরার এক্সপোজার (EV) এবং গ্রিড লাইন ব্যবহার করে রাতের অন্ধকারেও ডিএসএলআর-এর মতো পরিষ্কার ছবি তোলার ট্রিকস",
    "বাংলাদেশে বিশ্ববিদ্যালয়ের ছাত্রছাত্রীরা Gemini ও Claude ব্যবহার করে কীভাবে অ্যাসাইনমেন্ট, রিসার্চ ও আইইএলটিএস (IELTS) প্রস্তুতি নেবে",
    "আপনার অজান্তেই ফোনের মাইক্রোফোন ও ক্যামেরা চালু রেখে কোন অ্যাপ আপনার কথা শুনছে তা বের করে বন্ধ করার ৩টি নিয়ম",
    "কোনো কোডিং না জেনেও Claude AI দিয়ে নিজের ব্যবসা বা ক্লায়েন্টের জন্য ওয়েবসাইট ও ছোট অ্যাপ বানিয়ে আয়ের কৌশল",
    "ফোনের স্ক্রিনে হঠাৎ আসা বিরক্তিকর বিজ্ঞাপন ও পপ-আপ অ্যাডস কোনো অ্যাপ ছাড়াই চিরতরে বন্ধ করার অফিসিয়াল সেটিংস",
    "বাংলাদেশের গার্মেন্টস, ব্যাংকিং ও মার্কেটিং সেক্টরে এআই (AI) জানা কর্মীরা কীভাবে দ্রুত প্রমোশন ও উচ্চ বেতন পাচ্ছেন",
    "বাসার ওয়াইফাই রাউটারের স্পিড দ্বিগুণ করতে এবং প্রতিবেশী গোপনে ওয়াইফাই চালাচ্ছে কি না তা ফোন থেকেই ধরে ব্লক করার নিয়ম",
    "ইংরেজি দুর্বল হলেও ChatGPT-এর ভয়েস মোডকে ফ্রি ইংলিশ টিচার বানিয়ে প্রতিদিন ১০ মিনিটে ফ্লুয়েন্ট ইংরেজি শেখার উপায়",
    "হোয়াটসঅ্যাপে ডিলিট করে দেওয়া মেসেজ কোনো থার্ড পার্টি অ্যাপ ছাড়াই ফোনের নোটিফিকেশন হিস্টোরি থেকে পড়ার গোপন সেটিংস",
    "মোবাইলের স্পিকারে ধুলো বা পানি ঢুকে সাউন্ড কমে গেলে কোনো মেকানিক ছাড়াই ক্লিয়ার সাউন্ড ফিরিয়ে আনার ও অডিও বুস্ট সেটিংস",
    "পুরাতন সাদাকালো বা ঝাপসা ছবি ফ্রি এআই টুলস দিয়ে ১ ক্লিকে একদম নতুন রঙিন এইচডি ছবিতে রূপান্তর করার উপায়",
    "ফোনের স্টোরেজ ফুল হয়ে গেলে একটি ছবিও ডিলিট না করে ১০ থেকে ১৫ জিবি মেমোরি খালি করার ৩টি গোপন সেটিংস",
    "বাংলাদেশের ফ্রি-ল্যান্সাররা ChatGPT, Gemini ও Claude একসাথে কাজে লাগিয়ে কীভাবে কম সময়ে দ্বিগুণ ক্লায়েন্টের কাজ করছেন",
    "আপনার জাতীয় পরিচয়পত্র (NID) দিয়ে অজান্তে কেউ সিম তুলেছে কি না তা চেক করার ও বন্ধ করার সরকারি কোড",
    "মোবাইলে তোলা সাধারণ ভিডিওকে ফ্রি এআই কালার গ্রেডিং দিয়ে হুবহু ডিএসএলআর ও সিনেম্যাটিক লুক দেওয়ার সহজ নিয়ম"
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
        dur = 0.22
        for i in range(int(sr * dur)):
            t = i / sr
            env = math.sin(math.pi * t / dur) ** 1.5
            freq = 160 + 540 * (t / dur)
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
        mixed[i] = voice_samples[i] + int(bgm_signal * env * 2000)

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
                    "Read the exact Bengali text provided by the user word-for-word at a fast, punchy, engaging Reels pace without unnecessary pauses. "
                    "Do NOT reply, do NOT greet, do NOT add or skip any words."
                )
            )]
        )
    )
    pcm_chunks = bytearray()
    async with client.aio.live.connect(model=live_model, config=config) as session:
        await session.send(input=f"Read this exact Bengali text fast in a deep, heavy male voice:\n{clean_text}", end_of_turn=True)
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

    # মোটা ভরাট কণ্ঠ (asetrate*0.925) + ১৫% ফাস্ট স্পিড (atempo=1.24)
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
    """
    ফেসবুক রিলসের নিরাপদ পজিশনে (নিচের বাটনগুলোর অনেক উপরে) বড় ও স্পষ্ট ৫৬px বাংলা সাবটাইটেল।
    """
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
    curr_ms = 30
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

# ================= REELS SCRIPT GENERATOR =================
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
    আজকের ভাইরাল রিলস ভিডিওর বিষয়: "{topic}"।
    আগের পোস্ট: [{past_str}]

    তোমার কাজ হলো: বাংলাদেশের দর্শকদের জন্য অত্যন্ত আকর্ষণীয়, দ্রুতগতির (৩০-৪০ সেকেন্ড) রিলস ভিডিওর জন্য থাম্বনেইল ডেটা এবং ৬টি দৃশ্যের স্ক্রিপ্ট তৈরি করা।

    কঠোর নিয়মাবলি:
    ১. থাম্বনেইল এবং প্রতিটি দৃশ্যের `line_1` ও `line_2` মিলিয়ে **মাত্র ৩ থেকে ৪ শব্দের** অতি সংক্ষিপ্ত ও বিশাল লেখা দেবে।
    ২. প্রতিটি দৃশ্যের `narration` হবে একদম সংক্ষিপ্ত, পাঞ্চি ও প্রাণবন্ত বাংলাদেশি কথ্য ভাষায় (**১৫ থেকে ১৮ শব্দের মধ্যে**)।
    ৩. "এটা কি শুধুই... নাকি...?" বা এম-ড্যাশ (—) একদমই ব্যবহার করবে না।
    ৪. শুধুমাত্র `fb_caption` এ সংবেদনশীল শব্দে '/' ব্যবহার করবে (যেমন: প্র/তা/র/ণা, বি/কা/শ, ন/গ/দ, হ্যা/ক, ক্লো/ন, ফাঁ/দ, আ/য়, টা/কা, ইন/কা/ম, চা/ক/রি)। থাম্বনেইল বা সিনে '/' দেবে না।

    JSON ফরম্যাট (ঠিক ৬টি সিন):
    {{
      "topic_title": "শিরোনাম",
      "thumb_top_tag": "গোপন ট্রিকস / AI মাস্টারি / ক্যারিয়ার টিপস",
      "thumb_line_1": "প্রথম লাইন (২ শব্দ, সাদা রঙের বিশাল লেখা)",
      "thumb_line_2": "দ্বিতীয় লাইন (২ শব্দ, হলুদ/সবুজ রঙের বিশাল লেখা)",
      "thumb_sub_pill": "৩টি সহজ উপায় / এখনই জানুন",
      "thumb_mini_tags": ["ট্যাগ ১", "ট্যাগ ২", "ট্যাগ ৩"],
      "thumb_icon": "📸 বা 🤖 বা 💼 বা ⚡",
      "fb_caption": "ফেসবুক রিলসের জন্য দারুণ ক্যাপশন (শক্তিশালী হুক + 1️⃣, 2️⃣, 3️⃣ সংক্ষিপ্ত পয়েন্ট + কমেন্ট প্রশ্ন + হ্যাশট্যাগ)।",
      "scenes": [
        {{
          "visual_type": "icon_spotlight",
          "top_tag": "জরুরি তথ্য / গোপন রহস্য",
          "line_1": "সাদা রঙের ২ শব্দ",
          "line_2": "হলুদ রঙের ২ শব্দ",
          "sub_pill": "নিচের ব্যাজের সংক্ষিপ্ত লেখা",
          "mini_tags": ["ট্যাগ ১", "ট্যাগ ২"],
          "right_icon": "⚡ বা 🤖 বা 📸",
          "right_label": "ডান পাশের লেবেল",
          "narration": "১৫-১৮ শব্দের পাঞ্চি হুক ভয়েসওভার।"
        }},
        {{
          "visual_type": "vs_split",
          "top_tag": "পার্থক্য দেখুন",
          "line_1": "আগে বনাম",
          "line_2": "এখনকার পার্থক্য!",
          "sub_pill": "১০০% প্রমাণিত",
          "mini_tags": ["সাধারণ উপায়", "স্মার্ট উপায়"],
          "bad_text": "আগের স্লো / ভুল পদ্ধতি",
          "good_text": "এখন স্মার্ট / প্রো সমাধান",
          "narration": "১৫-১৮ শব্দের দ্বিতীয় দৃশ্যের ভয়েসওভার।"
        }},
        {{
          "visual_type": "phone_menu",
          "top_tag": "১ নম্বর ধাপ",
          "line_1": "প্রথম করণীয়",
          "line_2": "সেটিংস / টুল!",
          "sub_pill": "সহজ নিয়ম",
          "mini_tags": ["Step 1", "Active"],
          "phone_title": "Settings / AI Tool",
          "phone_items": ["অপশন ১", "অপশন ২", "টার্গেট বাটন"],
          "narration": "১৫-১৮ শব্দের তৃতীয় দৃশ্যের ভয়েসওভার।"
        }},
        {{
          "visual_type": "phone_menu",
          "top_tag": "২ নম্বর ধাপ",
          "line_1": "দ্বিতীয় করণীয়",
          "line_2": "অপশন চালু!",
          "sub_pill": "খুবই কার্যকর",
          "mini_tags": ["Step 2", "Pro Tip"],
          "phone_title": "Pro Control",
          "phone_items": ["অপশন ১", "অপশন ২", "টার্গেট সুইচ"],
          "narration": "১৫-১৮ শব্দের চতুর্থ দৃশ্যের ভয়েসওভার।"
        }},
        {{
          "visual_type": "icon_spotlight",
          "top_tag": "চূড়ান্ত ফলাফল",
          "line_1": "এখনই ট্রাই",
          "line_2": "করে দেখুন!",
          "sub_pill": "১০০% কার্যকর",
          "mini_tags": ["স্মার্ট", "প্রো-লেভেল"],
          "right_icon": "🚀",
          "right_label": "100% Active",
          "narration": "১৫-১৮ শব্দের পঞ্চম দৃশ্যের ভয়েসওভার।"
        }},
        {{
          "visual_type": "outro_cta",
          "top_tag": "মতামত দিন",
          "line_1": "তথ্যটি আপনার",
          "line_2": "জানা ছিল কি?",
          "sub_pill": "কমেন্টে জানান এবং শেয়ার করুন",
          "mini_tags": ["Comment", "Share"],
          "right_icon": "💬",
          "right_label": "ধন্যবাদ",
          "narration": "তথ্যটি আগে জানা ছিল কি না কমেন্টে জানান এবং শেয়ার করে সবাইকে জানিয়ে দিন।"
        }}
      ]
    }}
    """

    config = types.GenerateContentConfig(response_mime_type="application/json", temperature=0.8)
    data = generate_with_retry(client, prompt, config)
    return data, next_idx

def build_full_vertical_reels_html(top_tag, line_1, line_2, sub_pill, mini_tags, right_html, theme, dur=1.0, is_cover=False, narration=""):
    while len(mini_tags) < 2:
        mini_tags.append("স্মার্ট টেক")

    t1 = round(dur * 0.08, 2)
    t2 = round(dur * 0.30, 2)

    sub_html, sub_js = ("", "")
    if not is_cover and narration:
        sub_html, sub_js = build_subtitle_js_and_html(narration, dur)
    else:
        sub_html = '<div style="font-size:38px; font-weight:700; opacity:0.95; margin-top:20px;">👆 শেষ পর্যন্ত দেখুন • শেয়ার করুন</div>'

    anim_css = "" if is_cover else f"""
        @keyframes slideInLeft {{
            0% {{ opacity: 0; transform: translateX(-35px); }}
            100% {{ opacity: 1; transform: translateX(0); }}
        }}
        @keyframes popScale {{
            0% {{ opacity: 0; transform: scale(0.88) translateY(25px); }}
            100% {{ opacity: 1; transform: scale(1) translateY(0); }}
        }}
        @keyframes floatRight {{
            0%, 100% {{ transform: translateY(0px); }}
            50% {{ transform: translateY(-12px); }}
        }}
        @keyframes subPop {{
            0% {{ transform: scale(0.86) translateY(12px); opacity: 0.5; }}
            100% {{ transform: scale(1) translateY(0); opacity: 1; }}
        }}
        .left-anim-1 {{ opacity: 0; animation: slideInLeft 0.4s ease-out forwards; }}
        .left-anim-2 {{ opacity: 0; animation: popScale 0.45s ease-out {t1}s forwards; }}
        .left-anim-3 {{ opacity: 0; animation: popScale 0.45s ease-out {t2}s forwards; }}
        .right-anim {{ animation: floatRight 2.2s ease-in-out infinite; }}
        .sub-pop {{ animation: subPop 0.18s cubic-bezier(0.22, 1, 0.36, 1) forwards; }}
    """

    return f"""<!DOCTYPE html><html><head><meta charset='UTF-8'>
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Hind+Siliguri:wght@600;700&display=swap');
        * {{ box-sizing: border-box; margin: 0; padding: 0; }}
        body {{
            width: 1080px; height: 1920px;
            background: {theme['outer_bar']};
            font-family: 'Hind Siliguri', 'Noto Sans Bengali', sans-serif;
            color: #ffffff; overflow: hidden;
            display: flex; flex-direction: column; justify-content: space-between;
        }}
        {anim_css}
        .top-banner {{
            height: 330px; display: flex; flex-direction: column; align-items: center; justify-content: flex-end;
            padding-bottom: 30px; text-align: center;
        }}
        .center-stage {{
            width: 1080px; height: 1010px;
            background: {theme['bg']};
            border-top: 6px solid rgba(255,255,255,0.25);
            border-bottom: 6px solid rgba(255,255,255,0.25);
            padding: 45px 46px;
            display: flex; align-items: center; justify-content: space-between; gap: 28px;
            box-shadow: 0 0 80px rgba(0,0,0,0.85);
        }}
        .bottom-banner {{
            height: 580px; display: flex; flex-direction: column; align-items: center; justify-content: flex-start;
            padding-top: 32px; padding-left: 35px; padding-right: 35px; text-align: center;
        }}
        .sub-box {{
            opacity: 0;
            background: rgba(5, 8, 18, 0.92);
            border: 4px solid {theme['hl_color']};
            color: #ffffff;
            padding: 24px 48px;
            border-radius: 28px;
            font-size: 56px;
            font-weight: 700;
            line-height: 1.28;
            max-width: 990px;
            box-shadow: 0 18px 45px rgba(0,0,0,0.75);
            text-shadow: 0 4px 12px rgba(0,0,0,0.95);
        }}
        .left-col {{
            flex: 1.25; display: flex; flex-direction: column; align-items: flex-start; justify-content: center; gap: 20px;
        }}
        .top-pill {{
            background: {theme['pill_bg']}; color: #ffffff;
            padding: 10px 26px; border-radius: 12px;
            font-size: 32px; font-weight: 700;
            border: 2px solid rgba(255,255,255,0.3);
        }}
        .big-title {{
            display: flex; flex-direction: column; gap: 6px;
            font-size: 74px; font-weight: 700; line-height: 1.15;
            text-shadow: 0 6px 24px rgba(0,0,0,0.9);
        }}
        .line-1 {{ color: #ffffff; }}
        .line-2 {{ color: {theme['hl_color']}; }}
        .sub-pill {{
            background: {theme['sub_pill_bg']}; color: #ffffff;
            padding: 12px 28px; border-radius: 14px;
            font-size: 32px; font-weight: 700;
            border: 2px solid rgba(255,255,255,0.25);
        }}
        .mini-row {{
            display: flex; gap: 12px; margin-top: 8px; flex-wrap: wrap;
        }}
        .mini-chip {{
            background: rgba(255, 255, 255, 0.12);
            border: 1.5px solid rgba(255, 255, 255, 0.25);
            padding: 8px 18px; border-radius: 10px;
            font-size: 24px; font-weight: 600; color: #e2e8f0;
        }}
        .right-col {{
            flex: 0.95; display: flex; align-items: center; justify-content: center;
        }}
        .visual-card {{
            width: 410px; height: 640px;
            background: {theme['card_bg']};
            border: 5px solid {theme['card_border']};
            border-radius: 40px; padding: 30px 24px;
            display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 24px;
            box-shadow: 0 25px 70px rgba(0,0,0,0.85), 0 0 50px {theme['glow']};
        }}
    </style></head>
    <body>
        <div class="top-banner">
            <div style="font-size:38px; font-weight:700; letter-spacing:1px; opacity:0.95;">⚡ TECH & AI SMART GUIDE</div>
        </div>
        <div class="center-stage">
            <div class="left-col">
                <div class="top-pill left-anim-1">⚡ {top_tag.replace('/', '')}</div>
                <div class="big-title left-anim-2">
                    <span class="line-1">{line_1.replace('/', '')}</span>
                    <span class="line-2">{line_2.replace('/', '')}</span>
                </div>
                <div class="sub-pill left-anim-3">✓ {sub_pill.replace('/', '')}</div>
                <div class="mini-row left-anim-3">
                    {''.join([f'<div class="mini-chip">🔹 {t.replace("/", "")}</div>' for t in mini_tags[:3]])}
                </div>
            </div>
            <div class="right-col right-anim">
                {right_html}
            </div>
        </div>
        <div class="bottom-banner">
            {sub_html}
        </div>
        {sub_js}
    </body></html>"""

def build_viral_reels_thumbnail_html(data, theme):
    right_html = f"""
    <div class="visual-card">
        <div style="width:190px; height:190px; border-radius:50%; background:rgba(255,255,255,0.08); border:5px solid {theme['hl_color']}; display:flex; align-items:center; justify-content:center; font-size:98px; box-shadow:0 0 45px {theme['glow']};">
            {data.get('thumb_icon', '📱')}
        </div>
        <div style="background:{theme['pill_bg']}; padding:14px 32px; border-radius:35px; font-size:32px; font-weight:700; border:2.5px solid #fff;">
            100% কার্যকর
        </div>
    </div>
    """
    return build_full_vertical_reels_html(
        data.get("thumb_top_tag", "গোপন ট্রিকস"),
        data.get("thumb_line_1", "এখনই দেখুন"),
        data.get("thumb_line_2", "গুরুত্বপূর্ণ টিপস!"),
        data.get("thumb_sub_pill", "৩টি সহজ উপায়"),
        data.get("thumb_mini_tags", ["সহজ নিয়ম", "১০০% কার্যকর", "এখনই দেখুন"]),
        right_html,
        theme,
        is_cover=True
    )

def build_scene_html(scene, dur, theme):
    vtype = scene.get("visual_type", "icon_spotlight")

    if vtype == "phone_menu":
        items = scene.get("phone_items", ["অপশন ১", "অপশন ২", "টার্গেট বাটন"])
        items_html = ""
        for idx, it in enumerate(items[:3]):
            is_last = (idx == len(items[:3]) - 1)
            bg = f"background:{theme['pill_bg']}; border:3px solid #fff;" if is_last else "background:rgba(255,255,255,0.08); border:2px solid rgba(255,255,255,0.2);"
            badge = '<span style="background:#fde047; color:#000; padding:4px 12px; border-radius:10px; font-size:24px;">👆</span>' if is_last else ''
            items_html += f'<div style="width:100%; padding:22px 20px; border-radius:18px; font-size:28px; font-weight:700; display:flex; justify-content:space-between; align-items:center; {bg}"><span>{it.replace("/", "")}</span>{badge}</div>'
        right_html = f"""
        <div class="visual-card" style="justify-content:flex-start; align-items:stretch;">
            <div style="font-size:30px; font-weight:700; color:{theme['hl_color']}; border-bottom:2px solid rgba(255,255,255,0.2); padding-bottom:14px;">📱 {scene.get('phone_title', 'Settings').replace('/', '')}</div>
            {items_html}
        </div>
        """
    elif vtype == "vs_split":
        right_html = f"""
        <div class="visual-card" style="gap:24px;">
            <div style="width:100%; background:rgba(225,29,72,0.35); border:3px solid #fb7185; padding:24px; border-radius:20px; text-align:center;">
                <div style="font-size:26px; color:#fda4af; font-weight:700; margin-bottom:6px;">❌ আগে</div>
                <div style="font-size:34px; font-weight:700;">{scene.get('bad_text', 'স্লো ও ঝুঁকিপূর্ণ').replace('/', '')}</div>
            </div>
            <div style="width:100%; background:rgba(16,185,129,0.35); border:3px solid #34d399; padding:24px; border-radius:20px; text-align:center;">
                <div style="font-size:26px; color:#6ee7b7; font-weight:700; margin-bottom:6px;">✅ এখন</div>
                <div style="font-size:34px; font-weight:700; color:{theme['hl_color']};">{scene.get('good_text', '১০০% প্রো ও নিরাপদ').replace('/', '')}</div>
            </div>
        </div>
        """
    else:
        right_html = f"""
        <div class="visual-card">
            <div style="width:190px; height:190px; border-radius:50%; background:rgba(255,255,255,0.08); border:5px solid {theme['hl_color']}; display:flex; align-items:center; justify-content:center; font-size:98px; box-shadow:0 0 45px {theme['glow']};">
                {scene.get('right_icon', '⚡')}
            </div>
            <div style="background:{theme['sub_pill_bg']}; padding:14px 32px; border-radius:35px; font-size:30px; font-weight:700; border:2.5px solid #fff; text-align:center;">
                {scene.get('right_label', '100% Active').replace('/', '')}
            </div>
        </div>
        """

    return build_full_vertical_reels_html(
        scene.get("top_tag", "গুরুত্বপূর্ণ"),
        scene.get("line_1", ""),
        scene.get("line_2", ""),
        scene.get("sub_pill", "সহজ সমাধান"),
        scene.get("mini_tags", ["স্মার্ট টেক", "এখনই দেখুন"]),
        right_html,
        theme,
        dur=dur,
        is_cover=False,
        narration=scene.get("narration", "")
    )

async def run_single_reel(history, reel_number):
    print(f"\n🎬 রিলস ভিডিও #{reel_number} তৈরি হচ্ছে...")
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
            f.write(build_viral_reels_thumbnail_html(data, theme))
        await c_page.goto(f"file://{os.path.abspath(thumb_html)}", wait_until="networkidle")
        await c_page.screenshot(path=thumb_png)
        await c_page.close()

        cover_wav = f"cover_audio_{reel_number}.wav"
        cover_samples = int(SAMPLE_RATE * 1.4)
        whoosh_s = make_sfx_samples("whoosh")
        c_buf = [0] * cover_samples
        for j, sv in enumerate(whoosh_s):
            if j < cover_samples:
                c_buf[j] = sv
        with wave.open(cover_wav, "wb") as wf:
            wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(SAMPLE_RATE)
            wf.writeframes(b"".join(struct.pack("<h", max(-32700, min(32700, x))) for x in c_buf))

        seg0 = f"r{reel_number}_seg_0.mp4"
        subprocess.run([
            "ffmpeg", "-y", "-loop", "1", "-i", thumb_png, "-i", cover_wav,
            "-c:v", "libx264", "-r", "30", "-preset", "fast", "-crf", "20",
            "-c:a", "aac", "-b:a", "192k", "-pix_fmt", "yuv420p", "-shortest", seg0
        ], check=True)
        seg_files.append(seg0)

        for idx, sc in enumerate(scenes, 1):
            dur = get_wav_duration(voice_files[idx - 1])
            html_f = f"r{reel_number}_scene_{idx}.html"
            with open(html_f, "w", encoding="utf-8") as f:
                f.write(build_scene_html(sc, dur, theme))

            ctx = await browser.new_context(
                viewport={"width": 1080, "height": 1920},
                record_video_dir=rec_dir,
                record_video_size={"width": 1080, "height": 1920}
            )
            page = await ctx.new_page()
            await page.goto(f"file://{os.path.abspath(html_f)}", wait_until="networkidle")
            await page.wait_for_timeout(int((dur + 0.25) * 1000))
            rec_path = await page.video.path()
            await ctx.close()

            sfx_events = [(0.04, "whoosh"), (dur * 0.15, "pop"), (dur * 0.45, "click")]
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

    # টেলিগ্রামে ভিডিও + আলাদা থাম্বনেইল + ক্যাপশন পাঠানো
    requests.post(f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendVideo", data={"chat_id": TELEGRAM_CHAT_ID}, files={"video": open(final_mp4, "rb")})
    requests.post(f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendPhoto", data={"chat_id": TELEGRAM_CHAT_ID, "caption": f"🖼️ [রিলস #{reel_number} থাম্বনেইল কভার]"}, files={"photo": open(thumb_png, "rb")})
    requests.post(f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage", data={"chat_id": TELEGRAM_CHAT_ID, "text": f"📌 [রিলস #{reel_number} ক্যাপশন]\n\n{data['fb_caption']}"})

    history["used_topics"].append(data["topic_title"])
    if used_idx not in history["used_video_indices"]:
        history["used_video_indices"].append(used_idx)
    save_history(history)
    print(f"✅ রিলস #{reel_number} সফলভাবে টেলিগ্রামে পাঠানো হয়েছে!")

# ================= MAIN CONTROLLER: প্রতিদিন সকালে একসাথে ২টি রিলস =================
async def main():
    history = load_history()

    await run_single_reel(history, 1)
    print("⏳ ২য় রিলস তৈরির আগে ৫ সেকেন্ড বিরতি...")
    await asyncio.sleep(5)
    await run_single_reel(history, 2)

    print("🎉 আজকের ২টি রিলস ভিডিওই সফলভাবে সম্পন্ন হয়েছে!")

if __name__ == "__main__":
    asyncio.run(main())
