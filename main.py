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

# হাই-কনট্রাস্ট ও ক্লিন রিলস কালার থিম
COLOR_THEMES = [
    {
        "name": "Deep Crimson & Gold",
        "bg": "radial-gradient(circle at 75% 50%, #3b0d18 0%, #14070b 60%, #090507 100%)",
        "outer_bar": "#e11d48",
        "accent": "#f43f5e",
        "hl_color": "#fde047",
        "sub_pill_bg": "#15803d",
        "glow": "rgba(244, 63, 94, 0.55)"
    },
    {
        "name": "Midnight Teal & Neon Green",
        "bg": "radial-gradient(circle at 75% 50%, #06373a 0%, #06181c 60%, #040b0e 100%)",
        "outer_bar": "#0d9488",
        "accent": "#10b981",
        "hl_color": "#4ade80",
        "sub_pill_bg": "#059669",
        "glow": "rgba(16, 185, 129, 0.55)"
    },
    {
        "name": "Royal Navy & Electric Cyan",
        "bg": "radial-gradient(circle at 75% 50%, #0c2d57 0%, #071326 60%, #040914 100%)",
        "outer_bar": "#2563eb",
        "accent": "#38bdf8",
        "hl_color": "#fde047",
        "sub_pill_bg": "#0284c7",
        "glow": "rgba(56, 189, 248, 0.55)"
    },
    {
        "name": "Deep Violet & Amber",
        "bg": "radial-gradient(circle at 75% 50%, #2e1065 0%, #110726 60%, #080412 100%)",
        "outer_bar": "#7c3aed",
        "accent": "#a855f7",
        "hl_color": "#fde047",
        "sub_pill_bg": "#16a34a",
        "glow": "rgba(168, 85, 247, 0.55)"
    }
]

# ১০০% মাস-অ্যাপিল ভাইরাল টপিক (কোনো অ্যাপ ছাড়াই + ৩টি Official Settings + AI/ডিপফেইক)
VIRAL_REELS_TOPICS = [
    "সাধারণ ফোনের ক্যামেরায় DSLR এর মতো ছবি তোলার ৩টি official settings, কোনো অ্যাপ ছাড়াই",
    "ফোনের স্ক্রিনে আসা বিরক্তিকর অ্যাডস চিরতরে বন্ধ করার ৩টি official settings, কোনো অ্যাপ ছাড়াই",
    "মোবাইল নেট স্লো হলে সুপার ফাস্ট করার ৩টি গোপন official settings, কোনো অ্যাপ ছাড়াই",
    "ফোন চুরি হলে চোর কিছুতেই ফোন বন্ধ করতে পারবে না, এই ৩টি official settings এখনই অন করুন",
    "হোয়াটসঅ্যাপে ডিলিট করা মেসেজ পড়ুন কোনো থার্ড-পার্টি অ্যাপ ছাড়াই ফোনের official settings থেকে",
    "ভিডিও কলে ডিপফেইক প্রতারণা মাত্র ১ সেকেন্ডে ধরার গোপন হ্যান্ড-ওয়েভ টেস্ট",
    "ফোনের চার্জ দ্রুত শেষ হওয়া বন্ধ করে ব্যাটারি ব্যাকআপ দ্বিগুণ করার ৩টি official settings",
    "হোয়াটসঅ্যাপ ও ফেসবুকে হ্যাকার আর ঢুকতেই পারবে না, ৩টি official security settings",
    "এআই দিয়ে বানানো ভুয়া ফটো চেনার ৪টি সূক্ষ্ম জায়গা যা খেয়াল করলে ১ সেকেন্ডেই ধরা যায়",
    "বাংলাদেশের চাকরির বাজারে আগামী ২ বছরে কেন AI জানা ছাড়া ভালো চাকরি ও প্রমোশন পাওয়া কঠিন হবে",
    "হোটেল বা ট্রায়াল রুমে লুকানো গোপন ক্যামেরা আপনার ফোনের ক্যামেরা দিয়েই ধরার সহজ উপায়",
    "আপনার কল অন্য কেউ শুনছে কি না *#21# কোড দিয়ে চেক করুন এবং ##002# দিয়ে চিরতরে বন্ধ করুন",
    "ফোনের স্পিকার পরিষ্কার করে সাউন্ড দ্বিগুণ করার ৩টি গোপন সেটিংস, কোনো অ্যাপ ছাড়াই",
    "ChatGPT-তে এই ৩টি সিক্রেট প্রম্পট ব্যবহার করলে অফিসের ২ ঘণ্টার কাজ ৫ মিনিটে শেষ হবে",
    "ফোন হ্যাং বা স্লো হলে কোনো ছবি ডিলিট না করে সুপার ফাস্ট করার ৩টি official settings",
    "হোয়াটসঅ্যাপ ও মেসেঞ্জারে ছবি পাঠালে ঘোলা হওয়া বন্ধ করে HD কোয়ালিটিতে পাঠানোর ৩টি সেটিংস",
    "বাচ্চা বা বন্ধুর হাতে ফোন দেওয়ার আগে App Pinning চালু রাখলে কেউ গ্যালারিতে ঢুকতে পারবে না",
    "ফোনে কানেক্ট থাকা ওয়াইফাইয়ের ভুলে যাওয়া পাসওয়ার্ড ১০ সেকেন্ডে দেখার official নিয়ম",
    "এআই ভয়েস ক্লোনিং কল চেনার ৩টি লক্ষণ এবং পরিবারকে প্রতারণা থেকে বাঁচানোর ফ্যামিলি কোডওয়ার্ড",
    "ফোনের স্টোরেজ ফুল হয়ে গেলে একটি ছবিও না মুছে ১০ জিবি খালি করার ৩টি official settings",
    "বাংলাদেশের ব্যাংক ও কর্পোরেট চাকরির ইন্টারভিউয়ে ১০০% প্রস্তুতির জন্য AI ব্যবহারের কৌশল",
    "ফোনের ক্যামেরার Location Tags বন্ধ না করলে আপনার ছবির সাথে বাসার ঠিকানা চলে যাচ্ছে",
    "ফোন পানিতে পড়লে চালের বস্তায় রাখা কেন ভুল এবং পানি বের করার সঠিক বৈজ্ঞানিক উপায়",
    "Claude AI দিয়ে অফিসের জটিল এক্সেল, ইমেইল ও বড় পিডিএফ ২ মিনিটে সমাধানের নিয়ম",
    "আপনার অজান্তেই ফোনের মাইক্রোফোন চালু রেখে কোন অ্যাপ কথা শুনছে তা ধরে বন্ধ করার নিয়ম"
]

DEFAULT_FALLBACK_SVG = """<svg viewBox="0 0 200 200" width="210" height="210" xmlns="http://www.w3.org/2000/svg">
  <circle cx="100" cy="100" r="82" fill="none" stroke="#38bdf8" stroke-width="6" stroke-dasharray="14 10"/>
  <circle cx="100" cy="100" r="56" fill="rgba(56,189,248,0.18)" stroke="#fde047" stroke-width="5"/>
  <path d="M108 58 L78 106 H102 L92 142 L126 94 H102 Z" fill="#fde047"/>
</svg>"""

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

def sanitize_svg(svg_str):
    if not svg_str or "<svg" not in svg_str.lower() or "</svg>" not in svg_str.lower():
        return DEFAULT_FALLBACK_SVG
    return svg_str.strip()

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

# ================= CUSTOM SVG + SCREEN-RECORDING REELS GENERATOR =================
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

    তোমার কাজ হলো: দর্শক যেন কোনো অস্পষ্টতা ছাড়া পুরো বিষয়টি একদম ক্লিয়ারভাবে বুঝতে পারে, সেজন্য টপিক অনুযায়ী **৭ থেকে ৯টি দৃশ্যের (7 to 9 scenes)** একটি পূর্ণাঙ্গ স্ক্রিন-রেকর্ড ভিডিও স্ক্রিপ্ট এবং টপিক অনুযায়ী **কাস্টম নিওন ভেক্টর SVG গ্রাফিক্স** তৈরি করা।

    কঠোর নিয়মাবলি:
    ১. `thumb_svg` ফিল্ডে সাধারণ ইমোজি নয়, বরং টপিকের সাথে মানানসই একটি সুন্দর, আধুনিক, উজ্জ্বল ভেক্টর `<svg viewBox="0 0 200 200" width="220" height="220" xmlns="http://www.w3.org/2000/svg">...</svg>` কোড দেবে (যেমন নেট স্লো হলে স্পিডোমিটার, ব্যাটারি হলে গ্লোয়িং ব্যাটারি, ক্যামেরা হলে লেন্স, চুরি হলে তালা ও শিল্ড)।
    ২. প্রতিটি দৃশ্যের `narration` হবে একদম স্পষ্ট, প্র্যাকটিক্যাল ও সহজবোধ্য বাংলায় (**২০ থেকে ২৮ শব্দের মধ্যে**)।
    ৩. "এটা কি শুধুই... নাকি...?" বা এম-ড্যাশ (—) ব্যবহার করবে না।
    ৪. শুধুমাত্র `fb_caption` এ সংবেদনশীল শব্দে '/' ব্যবহার করবে (যেমন: প্র/তা/র/ণা, বি/কা/শ, ন/গ/দ, হ্যা/ক, ক্লো/ন, ফাঁ/দ, আ/য়, টা/কা, ইন/কা/ম, চা/ক/রি)। থাম্বনেইল বা সিনে '/' দেবে না।
    ৫. টপিক অনুযায়ী দৃশ্যগুলোতে `android_settings`, `camera_pro`, `ai_chat_app` UI ব্যবহার করবে এবং শেষ দৃশ্যটি অবশ্যই `outro_screen` হবে।

    JSON ফরম্যাট (টপিক অনুযায়ী ৭ থেকে ৯টি সিন দাও):
    {{
      "topic_title": "শিরোনাম",
      "thumb_top_tag": "৩টি official settings / কোনো অ্যাপ ছাড়াই",
      "thumb_line_1": "প্রথম লাইন (২ শব্দ, সাদা বড় লেখা)",
      "thumb_line_2": "দ্বিতীয় লাইন (২ শব্দ, হলুদ/সবুজ বড় লেখা)",
      "thumb_sub_pill": "কোনো অ্যাপ ছাড়াই / এখনই অন করুন",
      "thumb_bad_text": "আগে: স্লো / সাধারণ",
      "thumb_good_text": "এখন: ১০০% প্রো",
      "thumb_svg": "<svg viewBox='0 0 200 200' width='220' height='220' xmlns='http://www.w3.org/2000/svg'>...</svg>",
      "fb_caption": "ফেসবুক রিলসের বিস্তারিত ক্যাপশন (হুক + 1️⃣, 2️⃣, 3️⃣ পরিষ্কার ধাপ + কমেন্ট প্রশ্ন + হ্যাশট্যাগ)।",
      "scenes": [
        {{
          "ui_type": "android_settings বা camera_pro বা ai_chat_app",
          "step_header": "দৃশ্যের শর্ট হেডার (৩-৪ শব্দ)",
          "app_title": "Settings / Camera Pro / ChatGPT",
          "menu_items": [
            {{"title": "অপশন ১", "sub": "সংক্ষিপ্ত তথ্য", "has_toggle": false}},
            {{"title": "অপশন ২", "sub": "সংক্ষিপ্ত তথ্য", "has_toggle": false}},
            {{"title": "টার্গেট অপশন", "sub": "এখানে ক্লিক করুন", "has_toggle": true}},
            {{"title": "অপশন ৪", "sub": "সংক্ষিপ্ত তথ্য", "has_toggle": false}}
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
def build_screen_record_scene_html(scene, dur, theme, thumb_svg):
    ui_type = scene.get("ui_type", "android_settings")
    narration = scene.get("narration", "")
    sub_html, sub_js = build_subtitle_js_and_html(narration, dur)
    tap_time = round(dur * 0.38, 2)

    status_bar = """
    <div style="display:flex; justify-content:space-between; align-items:center; padding:18px 34px 10px 34px; font-size:24px; font-weight:700; color:#e2e8f0;">
        <span>10:45</span>
        <div style="width:140px; height:28px; background:#000; border-radius:20px;"></div>
        <span>5G • 86%</span>
    </div>
    """

    phone_inner = ""
    if ui_type == "camera_pro":
        phone_inner = f"""
        <div style="flex:1; display:flex; flex-direction:column; justify-content:space-between; background:#050505; position:relative; overflow:hidden;">
            <div style="padding:18px 28px; display:flex; justify-content:space-between; font-size:26px; font-weight:700; color:#fde047; background:rgba(0,0,0,0.6);">
                <span>PRO MODE</span><span>RAW • 4K 60fps</span><span>AUTO</span>
            </div>
            <div style="flex:1; position:relative; background:radial-gradient(circle at 50% 45%, #1e293b 0%, #090d16 80%); display:flex; align-items:center; justify-content:center;">
                <div style="position:absolute; inset:0; display:grid; grid-template-columns:1fr 1fr 1fr; grid-template-rows:1fr 1fr 1fr; pointer-events:none;">
                    <div style="border:1px solid rgba(255,255,255,0.18);"></div><div style="border:1px solid rgba(255,255,255,0.18);"></div><div style="border:1px solid rgba(255,255,255,0.18);"></div>
                    <div style="border:1px solid rgba(255,255,255,0.18);"></div><div style="border:1px solid rgba(255,255,255,0.18);"></div><div style="border:1px solid rgba(255,255,255,0.18);"></div>
                    <div style="border:1px solid rgba(255,255,255,0.18);"></div><div style="border:1px solid rgba(255,255,255,0.18);"></div><div style="border:1px solid rgba(255,255,255,0.18);"></div>
                </div>
                <div style="width:170px; height:170px; border:3px solid #fde047; border-radius:20px; display:flex; align-items:center; justify-content:center; animation:focusPulse 1.5s infinite;">
                    <svg viewBox="0 0 100 100" width="90" height="90"><circle cx="50" cy="50" r="36" fill="none" stroke="#fde047" stroke-width="5"/><circle cx="50" cy="50" r="16" fill="#38bdf8"/></svg>
                </div>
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
                <span style="font-size:34px; font-weight:700; color:{theme['hl_color']};">{scene.get('app_title', 'AI Assistant').replace('/', '')}</span>
                <span style="font-size:24px; background:#10b981; color:#000; padding:4px 14px; border-radius:12px; font-weight:700;">PRO</span>
            </div>
            <div style="flex:1; display:flex; flex-direction:column; gap:24px; padding-top:26px;">
                <div class="chat-user" style="align-self:flex-end; background:#2563eb; color:#fff; padding:22px 26px; border-radius:24px 24px 4px 24px; font-size:30px; font-weight:600; max-width:85%; line-height:1.35;">
                    {scene.get('ai_prompt', 'আমার কাজটি সহজ করে দাও').replace('/', '')}
                </div>
                <div class="chat-ai" style="align-self:flex-start; background:#1e293b; border:2px solid {theme['accent']}; color:#f8fafc; padding:24px 26px; border-radius:24px 24px 24px 4px; font-size:30px; font-weight:600; max-width:92%; line-height:1.4;">
                    {scene.get('ai_reply', 'মাত্র কয়েক সেকেন্ডেই আপনার রিপোর্ট ও উত্তর তৈরি হয়ে গেছে!').replace('/', '')}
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
            <div style="animation:focusPulse 1.8s infinite;">{thumb_svg}</div>
            <div style="font-size:46px; font-weight:700; color:{theme['hl_color']}; line-height:1.25;">তথ্যটি আপনার কাজে লেগেছে কি?</div>
            <div style="background:{theme['sub_pill_bg']}; border:3px solid #fff; padding:20px 44px; border-radius:40px; font-size:34px; font-weight:700;">
                কমেন্ট ও শেয়ার করুন
            </div>
        </div>
        """

    else:
        items = scene.get("menu_items", [
            {"title": "General Settings", "sub": "System options", "has_toggle": False},
            {"title": "Privacy & Security", "sub": "Permissions", "has_toggle": False},
            {"title": "Pro Feature", "sub": "Tap to enable", "has_toggle": True},
            {"title": "About Phone", "sub": "Device info", "has_toggle": False}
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

            dot_color = theme['hl_color'] if is_target else theme['accent']
            finger_html = '<div class="finger-tap"></div>' if is_target else ''
            rows_html += f"""
            <div class="set-row {row_cls}" style="position:relative;">
                <div style="display:flex; align-items:center; gap:20px;">
                    <div style="width:54px; height:54px; border-radius:16px; background:rgba(255,255,255,0.08); border:2px solid {dot_color}; display:flex; align-items:center; justify-content:center; flex-shrink:0;">
                        <div style="width:18px; height:18px; border-radius:50%; background:{dot_color};"></div>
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
            <div style="background:#1e293b; border-radius:20px; padding:14px 22px; font-size:25px; color:#94a3b8;">
                Search settings...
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
            50% {{ transform: scale(1.06); }}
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
        <div class="top-step-badge">{scene.get('step_header', 'লাইভ ডেমো').replace('/', '')}</div>
        <div class="phone-device">
            {status_bar}
            {phone_inner}
        </div>
        <div class="sub-wrap">{sub_html}</div>
        {sub_js}
    </body></html>"""

# ================= CLEAN CUSTOM-SVG THUMBNAILS (NO CLUTTER TEXT ON BARS) =================
def build_viral_reels_thumbnail_html(data, theme, style_idx, thumb_svg):
    style = style_idx % 4
    top_tag = data.get("thumb_top_tag", "৩টি official settings").replace("/", "")
    l1 = data.get("thumb_line_1", "এখনই দেখুন").replace("/", "")
    l2 = data.get("thumb_line_2", "গুরুত্বপূর্ণ টিপস!").replace("/", "")
    sub_pill = data.get("thumb_sub_pill", "কোনো অ্যাপ ছাড়াই").replace("/", "")
    bad_t = data.get("thumb_bad_text", "আগে: স্লো").replace("/", "")
    good_t = data.get("thumb_good_text", "এখন: সুপার ফাস্ট").replace("/", "")
    sub_pill_bg = theme.get("sub_pill_bg", "#16a34a")

    # স্টাইল ০: Astafar ক্লিন স্প্লিট স্টাইল (উপরে-নিচে ক্লিন সলিড বার, মাঝখানে বাম-টেক্সট + ডান-SVG)
    if style == 0:
        return f"""<!DOCTYPE html><html><head><meta charset='UTF-8'>
        <style>@import url('https://fonts.googleapis.com/css2?family=Hind+Siliguri:wght@600;700&display=swap'); *{{box-sizing:border-box;margin:0;padding:0;}} body{{width:1080px;height:1920px;background:{theme['outer_bar']};font-family:'Hind Siliguri',sans-serif;color:#fff;display:flex;flex-direction:column;justify-content:center;overflow:hidden;}}</style></head>
        <body>
            <div style="height:660px;background:{theme['bg']};padding:55px 52px;display:flex;align-items:center;justify-content:space-between;gap:30px;box-shadow:0 0 80px rgba(0,0,0,0.6);">
                <div style="flex:1.25;display:flex;flex-direction:column;align-items:flex-start;gap:22px;">
                    <div style="background:{theme['outer_bar']};padding:10px 26px;border-radius:12px;font-size:32px;font-weight:700;">{top_tag}</div>
                    <div style="font-size:80px;font-weight:700;line-height:1.12;"><div>{l1}</div><div style="color:{theme['hl_color']};">{l2}</div></div>
                    <div style="background:{sub_pill_bg};padding:12px 28px;border-radius:14px;font-size:32px;font-weight:700;">✓ {sub_pill}</div>
                </div>
                <div style="flex:0.8;display:flex;align-items:center;justify-content:center;filter:drop-shadow(0 0 35px {theme['glow']});">
                    {thumb_svg}
                </div>
            </div>
        </body></html>"""

    # স্টাইল ১: Center Neon SVG Spotlight
    elif style == 1:
        return f"""<!DOCTYPE html><html><head><meta charset='UTF-8'>
        <style>@import url('https://fonts.googleapis.com/css2?family=Hind+Siliguri:wght@600;700&display=swap'); *{{box-sizing:border-box;margin:0;padding:0;}} body{{width:1080px;height:1920px;background:{theme['bg']};font-family:'Hind Siliguri',sans-serif;color:#fff;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:50px;padding:80px;text-align:center;overflow:hidden;}}</style></head>
        <body>
            <div style="background:{theme['outer_bar']};padding:14px 44px;border-radius:50px;font-size:38px;font-weight:700;">{top_tag}</div>
            <div style="transform:scale(1.3);filter:drop-shadow(0 0 45px {theme['glow']});">{thumb_svg}</div>
            <div style="font-size:102px;font-weight:700;line-height:1.14;text-shadow:0 10px 30px rgba(0,0,0,0.9);">
                <div>{l1}</div>
                <div style="color:{theme['hl_color']};">{l2}</div>
            </div>
            <div style="background:{sub_pill_bg};padding:18px 52px;border-radius:50px;font-size:40px;font-weight:700;">✓ {sub_pill}</div>
        </body></html>"""

    # স্টাইল ২: Light Clean Editorial (সাদা/ক্রিম ব্যাকগ্রাউন্ডে গাঢ় কালো ও লাল টেক্সট + SVG)
    elif style == 2:
        return f"""<!DOCTYPE html><html><head><meta charset='UTF-8'>
        <style>@import url('https://fonts.googleapis.com/css2?family=Hind+Siliguri:wght@600;700&display=swap'); *{{box-sizing:border-box;margin:0;padding:0;}} body{{width:1080px;height:1920px;background:#f8fafc;font-family:'Hind Siliguri',sans-serif;color:#0f172a;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:48px;padding:90px 70px;text-align:center;overflow:hidden;}}</style></head>
        <body>
            <div style="background:#0f172a;color:#fde047;padding:14px 42px;border-radius:14px;font-size:36px;font-weight:700;">{top_tag}</div>
            <div style="font-size:104px;font-weight:700;line-height:1.14;">
                <div style="color:#0f172a;">{l1}</div>
                <div style="color:#dc2626;">{l2}</div>
            </div>
            <div style="width:280px;height:280px;border-radius:48px;background:#0f172a;display:flex;align-items:center;justify-content:center;box-shadow:0 25px 60px rgba(15,23,42,0.3);">{thumb_svg}</div>
            <div style="background:#16a34a;color:#fff;padding:18px 50px;border-radius:50px;font-size:40px;font-weight:700;">✓ {sub_pill}</div>
        </body></html>"""

    # স্টাইল ৩: VS Comparison + SVG
    else:
        return f"""<!DOCTYPE html><html><head><meta charset='UTF-8'>
        <style>@import url('https://fonts.googleapis.com/css2?family=Hind+Siliguri:wght@600;700&display=swap'); *{{box-sizing:border-box;margin:0;padding:0;}} body{{width:1080px;height:1920px;background:#090d16;font-family:'Hind Siliguri',sans-serif;color:#fff;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:44px;padding:80px 55px;text-align:center;overflow:hidden;}}</style></head>
        <body>
            <div style="background:{theme['outer_bar']};padding:12px 40px;border-radius:50px;font-size:36px;font-weight:700;">{top_tag}</div>
            <div style="font-size:94px;font-weight:700;line-height:1.15;"><div>{l1}</div><div style="color:{theme['hl_color']};">{l2}</div></div>
            <div style="display:flex;width:100%;gap:26px;">
                <div style="flex:1;background:rgba(225,29,72,0.28);border:5px solid #fb7185;border-radius:34px;padding:48px 24px;font-size:44px;font-weight:700;color:#fecdd3;">✕ {bad_t}</div>
                <div style="flex:1;background:rgba(16,185,129,0.28);border:5px solid #34d399;border-radius:34px;padding:48px 24px;font-size:44px;font-weight:700;color:#fde047;">✓ {good_t}</div>
            </div>
            <div style="background:{sub_pill_bg};padding:18px 50px;border-radius:40px;font-size:38px;font-weight:700;">✓ {sub_pill}</div>
        </body></html>"""

async def run_single_reel(history, reel_number):
    print(f"\n🎬 কাস্টম SVG স্ক্রিন-রেকর্ডিং রিলস #{reel_number} তৈরি হচ্ছে...")
    data, used_idx = generate_reels_content(history)
    scenes = data["scenes"]
    theme = COLOR_THEMES[used_idx % len(COLOR_THEMES)]
    thumb_svg = sanitize_svg(data.get("thumb_svg", ""))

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
            f.write(build_viral_reels_thumbnail_html(data, theme, used_idx, thumb_svg))
        await c_page.goto(f"file://{os.path.abspath(thumb_html)}", wait_until="networkidle")
        await c_page.screenshot(path=thumb_png)
        await c_page.close()

        for idx, sc in enumerate(scenes, 1):
            dur = get_wav_duration(voice_files[idx - 1])
            html_f = f"r{reel_number}_scene_{idx}.html"
            with open(html_f, "w", encoding="utf-8") as f:
                f.write(build_screen_record_scene_html(sc, dur, theme, thumb_svg))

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
    requests.post(f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendPhoto", data={"chat_id": TELEGRAM_CHAT_ID, "caption": f"🖼️ [রিলস #{reel_number} কাস্টম SVG থাম্বনেইল -> Edit cover থেকে বসান]"}, files={"photo": open(thumb_png, "rb")})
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

    print("🎉 আজকের ২টি কাস্টম SVG রিলস ভিডিওই সফলভাবে সম্পন্ন হয়েছে!")

if __name__ == "__main__":
    asyncio.run(main())
