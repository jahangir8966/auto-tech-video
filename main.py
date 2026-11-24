import os
import re
import time
import json
import wave
import math
import base64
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

# ডার্ক-গ্লো ও হাই-কনট্রাস্ট কালার থিম + রিলস গ্রিডের জন্য টপ-বটম ব্যানার কালার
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

VIDEO_TOPICS = [
    "দামি DSLR ক্যামেরা ছাড়াই সাধারণ ফোনের প্রো মোড দিয়ে ব্যাকগ্রাউন্ড ব্লার ও সিনেম্যাটিক ফটো তোলার গোপন সেটিংস",
    "এআই দিয়ে হুবহু কণ্ঠ ক্লোন করে পরিবারকে ফোন দিয়ে বিকাশ বা নগদে টাকা হাতিয়ে নেওয়ার নতুন ফাঁদ ও বাঁচার ৩টি সেটিংস",
    "এআই কাজে লাগিয়ে ঘরে বসে মাসে ভালো টাকা ইনকাম করার ৩টি পরীক্ষিত ও বাস্তব উপায়",
    "অফিসের ঘণ্টার পর ঘণ্টা সময় লাগা জটিল এক্সেল ডেটা ও রিপোর্ট এআই দিয়ে মাত্র ২ মিনিটে তৈরি করার কৌশল",
    "এআই দক্ষ ব্যক্তিদের জন্য বিদেশি কোম্পানিতে রিমোট চাকরির বিশাল সুযোগ ও প্রয়োজনীয় ৩টি স্কিল",
    "বাসার ওয়াইফাই রাউটার ঘরের ঠিক কোন জায়গায় রাখলে পুরো বাড়িতে দ্বিগুণ স্পিড পাওয়া যায়",
    "সাধারণ মোবাইল দিয়ে শুট করা ভিডিওকে এআই কালার গ্রেডিং দিয়ে হুবহু সিনেমার মতো লুক দেওয়ার কৌশল",
    "ফেসবুক ও ইউটিউবে চেহারা না দেখিয়ে শুধু ফ্রি এআই টুলস দিয়ে অ্যানিমেশন ভিডিও বানিয়ে আয় করার রোডম্যাপ",
    "ফোনের ক্যামেরার এক্সপোজার, আইএসও এবং শাটার স্পিড নিয়ন্ত্রণ করে রাতের অন্ধকারেও ঝকঝকে ছবি তোলার উপায়",
    "জটিল আইনি চুক্তিপত্র বা বড় পিডিএফ বইয়ের সারসংক্ষেপ ও ভুলত্রুটি এআই দিয়ে ৩০ সেকেন্ডে বের করার উপায়",
    "কোনো কোডিং ছাড়াই শুধু এআই দিয়ে ওয়েবসাইট ও অ্যাপ তৈরি করে ক্লায়েন্টদের কাছে বিক্রি করে ইনকামের উপায়",
    "পুরাতন স্লো হয়ে যাওয়া ল্যাপটপ কোনো টাকা খরচ না করে উইন্ডোজের ৩টি গোপন কমান্ড দিয়ে সুপার ফাস্ট করার উপায়",
    "প্রম্পট ইঞ্জিনিয়ারিং কী এবং শুধু সঠিক নির্দেশনা লেখা শিখে দেশি-বিদেশি কোম্পানিতে চাকরি পাওয়ার উপায়",
    "হোয়াটসঅ্যাপ ও মেসেঞ্জারে ছবি বা ভিডিও পাঠালে ঘোলা হয়ে যাওয়া বন্ধ করে অরিজিনাল এইচডি কোয়ালিটিতে পাঠানোর সেটিংস",
    "ফোন চুরি বা হারিয়ে গেলে চোর যাতে কিছুতেই ফোন সুইচ অফ করতে না পারে তার ৩টি জরুরি লক স্ক্রিন সেটিংস"
]

EDITORIAL_CARD_TOPICS = [
    {
        "style": "magazine_light",
        "category": "প্রযুক্তি ও উদ্ভাবন",
        "prompt_hint": "পানি ভেঙে তৈরি হাইড্রোজেন জ্বালানি বা পরিবেশবান্ধব নতুন কোনো প্রযুক্তি উদ্ভাবন নিয়ে সংবাদ-ধাঁচের কার্ড।"
    },
    {
        "style": "magazine_dark",
        "category": "কোয়ান্টাম কম্পিউটিং ও AI",
        "prompt_hint": "কোয়ান্টাম কম্পিউটারের তথ্য সংরক্ষণ, সুপারকম্পিউটার বা লেটেস্ট AI চিপের যুগান্তকারী আবিষ্কার নিয়ে সংবাদ-ধাঁচের কার্ড।"
    },
    {
        "style": "quick_fact_light",
        "category": "মহাকাশ ও বিজ্ঞান",
        "prompt_hint": "মহাকাশে আগুন কীভাবে জ্বলে, ব্ল্যাক হোল বা মহাকাশ স্টেশনের অবাক করা কোনো বৈজ্ঞানিক তথ্য ৩-৪ লাইনের সহজ ব্যাখ্যাসহ।"
    },
    {
        "style": "magazine_dark",
        "category": "AI ক্যারিয়ার ও ভবিষ্যৎ",
        "prompt_hint": "এআই অটোমেশন ও রিমোট জবের নতুন বিপ্লব, কীভাবে সাধারণ মানুষ এআই দক্ষতা শিখে বিশ্ববাজারে চাকরি পাচ্ছে তা নিয়ে সংবাদ কার্ড।"
    },
    {
        "style": "quick_fact_light",
        "category": "প্রকৃতি ও জীববিজ্ঞান",
        "prompt_hint": "প্রকৃতির অদ্ভুত কোনো বৈজ্ঞানিক রহস্য (যেমন: প্রজাপতি পা দিয়ে স্বাদ নেয় বা অক্টোপাসের তিনটি হৃদপিণ্ড) নিয়ে সহজ ব্যাখ্যা ও ছবি।"
    },
    {
        "style": "magazine_light",
        "category": "মোবাইল ক্যামেরা প্রযুক্তি",
        "prompt_hint": "স্মার্টফোনের সেন্সর কীভাবে DSLR ক্যামেরার মতো আলো ও ব্যাকগ্রাউন্ড ব্লার তৈরি করে তার পেছনের অপটিক্যাল বিজ্ঞান।"
    }
]

LONG_TEXT_TOPICS = [
    "পৃথিবীতে পরিচিত সব জীবের গঠন নির্দিষ্ট আণবিক বিন্যাসের ওপর নির্ভরশীল, বিজ্ঞানীদের আলোচিত 'মিরর লাইফ' (Mirror Life) এবং অণুর কাইরালিটি (Chirality) রহস্য",
    "মানবসভ্যতা যদি কোনোদিন ধ্বংসের মুখে পড়ে, তবে ভবিষ্যতের পৃথিবীর মানুষ কীভাবে জানবে আমাদের সাথে কী ঘটেছিল? অস্ট্রেলিয়ার তাসমানিয়ায় তৈরি 'আর্থস ব্ল্যাক বক্স' (Earth's Black Box) প্রকল্পের বিস্তারিত গল্প",
    "কাচ সাধারণত তাপের কুপরিবাহী হলেও বিজ্ঞানীরা যখন কাচকে টেনে মাত্র একটি পরমাণুর সমান সরু সংযোগে পরিণত করলেন, তখন কোয়ান্টাম পদার্থবিদ্যার নিয়মে কী অদ্ভুত ঘটনা ঘটল",
    "বড় কোনো গবেষণাগার বা দামি সুপারকম্পিউটার ছাড়াই সাধারণ স্মার্টফোন ও মেধা কাজে লাগিয়ে কীভাবে তরুণ গবেষক ও ফ্রিল্যান্সাররা আন্তর্জাতিক স্বীকৃতি ও ক্যারিয়ার গড়ছেন",
    "এআই (AI) যুগে সাধারণ কেরানি বা কপি-পেস্ট কাজগুলো হারিয়ে গেলেও কেন 'ক্রিটিক্যাল থিংকিং' এবং 'AI টুলস পরিচালনায় দক্ষ' ব্যক্তিদের চাহিদা ও বেতন দ্বিগুণ হচ্ছে",
    "সমুদ্রের তলদেশ দিয়ে বিছানো অপটিক্যাল ফাইবার কেবল কীভাবে আলোর গতিতে মহাদেশ থেকে মহাদেশে ইন্টারনেট পৌঁছে দেয় এবং হাঙর বা জাহাজের নোঙরে তা ছিঁড়ে গেলে কীভাবে মেরামত করা হয়"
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

# ================= AI REALISTIC IMAGE GENERATOR (IMAGEN 3) =================
def generate_ai_illustration(client, image_prompt, out_path):
    imagen_models = ['imagen-3.0-generate-002', 'imagen-3.0-fast-generate-001']
    try:
        for m in client.models.list():
            m_name = m.name.replace("models/", "")
            if "imagen" in m_name.lower() and m_name not in imagen_models:
                imagen_models.insert(0, m_name)
    except Exception:
        pass

    for im_model in imagen_models:
        try:
            result = client.models.generate_images(
                model=im_model,
                prompt=f"{image_prompt}, photorealistic editorial science magazine photography, ultra detailed, dramatic studio lighting, 4k, no text, no watermark",
                config=types.GenerateImagesConfig(
                    number_of_images=1,
                    output_mime_type="image/jpeg",
                    aspect_ratio="16:9"
                )
            )
            if result.generated_images:
                img_bytes = result.generated_images[0].image.image_bytes
                with open(out_path, "wb") as f:
                    f.write(img_bytes)
                return True
        except Exception:
            continue
    return False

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

# ================= SYNCED DYNAMIC BANGLA SUBTITLE ENGINE =================
def build_subtitle_js_and_html(narration, dur):
    """
    ভয়েসের দৈর্ঘ্য (dur) অনুযায়ী বাংলা ন্যারেশনকে ৩-৪ শব্দের ছোট ছোট অংশে ভাগ করে
    রিয়েল-টাইম পপ-আপ সাবটাইটেল তৈরি করে।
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
    curr_ms = 50
    total_ms = max(int((dur - 0.15) * 1000), 500)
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

# ================= MODE 1: FULL-SCREEN 1080x1920 REELS WITH SUBTITLES =================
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
    আজকের ভাইরাল রিলস ভিডিওর বিষয়: "{topic}"।
    আগের পোস্ট: [{past_str}]

    তোমার কাজ হলো: থাম্বনেইল এবং ভিডিওর ভেতরের প্রতিটি দৃশ্যের টেক্সট যাতে হুবহু একরকম **বিশাল, বোল্ড, ২-লাইনের দুই রঙের (সাদা + হলুদ/সবুজ) এবং সহজে পড়ার মতো** হয়, সেজন্য থাম্বনেইল ও ৬টি দৃশ্যের স্ক্রিপ্ট তৈরি করা।

    কঠোর নিয়মাবলি:
    ১. থাম্বনেইল এবং প্রতিটি দৃশ্যের `line_1` ও `line_2` মিলিয়ে **মাত্র ৩ থেকে ৪ শব্দের** অতি সংক্ষিপ্ত ও বিশাল লেখা দেবে।
    ২. প্রতিটি দৃশ্যের `narration` হবে সংক্ষিপ্ত ও পাঞ্চি (**১৫ থেকে ২০ শব্দের মধ্যে**), যাতে সাবটাইটেল সুন্দরভাবে পড়া যায়।
    ৩. "এটা কি শুধুই... নাকি...?" বা এম-ড্যাশ (—) ব্যবহার করবে না।
    ৪. শুধুমাত্র `fb_caption` এ সংবেদনশীল শব্দে '/' ব্যবহার করবে (যেমন: প্র/তা/র/ণা, বি/কা/শ, ন/গ/দ, হ্যা/ক, ক্লো/ন, ফাঁ/দ, আ/য়, টা/কা, ইন/কা/ম, ড/লা/র)। থাম্বনেইল বা সিনে '/' দেবে না।

    JSON ফরম্যাট (ঠিক ৬টি সিন):
    {{
      "topic_title": "শিরোনাম",
      "thumb_top_tag": "গোপন ট্রিকস / চরম সতর্কতা / AI ইনকাম",
      "thumb_line_1": "প্রথম লাইন (২ শব্দ, সাদা রঙের বিশাল লেখা)",
      "thumb_line_2": "দ্বিতীয় লাইন (২ শব্দ, হলুদ/সবুজ রঙের বিশাল লেখা)",
      "thumb_sub_pill": "৩টি official settings / কোন অ্যাপ ছাড়াই",
      "thumb_mini_tags": ["ট্যাগ ১", "ট্যাগ ২", "ট্যাগ ৩"],
      "thumb_icon": "📸 বা 🛡️ বা 💰 বা ⚡",
      "fb_caption": "ফেসবুক রিলসের ক্যাপশন (হুক + 1️⃣, 2️⃣, 3️⃣ সংক্ষিপ্ত পয়েন্ট + কমেন্ট প্রশ্ন + হ্যাশট্যাগ)।",
      "scenes": [
        {{
          "visual_type": "icon_spotlight",
          "top_tag": "সতর্কতা / গোপন রহস্য",
          "line_1": "সাদা রঙের ২ শব্দ",
          "line_2": "হলুদ রঙের ২ শব্দ",
          "sub_pill": "নিচের সবুজ ব্যাজের সংক্ষিপ্ত লেখা",
          "mini_tags": ["ট্যাগ ১", "ট্যাগ ২"],
          "right_icon": "⚠️ বা ⚡ বা 💰",
          "right_label": "ডান পাশের কার্ডের ১-২ শব্দের লেবেল",
          "narration": "১৫-২০ শব্দের পাঞ্চি হুক ভয়েসওভার।"
        }},
        {{
          "visual_type": "vs_split",
          "top_tag": "পার্থক্য দেখুন",
          "line_1": "আগে বনাম",
          "line_2": "এখনকার পার্থক্য!",
          "sub_pill": "১০০% প্রমাণিত",
          "mini_tags": ["আগে স্লো", "এখন সুপার ফাস্ট"],
          "bad_text": "আগের ভুল / স্লো",
          "good_text": "এখন স্মার্ট / প্রো",
          "narration": "১৫-২০ শব্দের দ্বিতীয় দৃশ্যের ভয়েসওভার।"
        }},
        {{
          "visual_type": "phone_menu",
          "top_tag": "১ নম্বর ধাপ",
          "line_1": "প্রথম করণীয়",
          "line_2": "সেটিংস চালু!",
          "sub_pill": "সহজ নিয়ম",
          "mini_tags": ["Settings", "Active"],
          "phone_title": "Settings / Pro Mode",
          "phone_items": ["অপশন ১", "অপশন ২", "টার্গেট বাটন"],
          "narration": "১৫-২০ শব্দের তৃতীয় দৃশ্যের ভয়েসওভার।"
        }},
        {{
          "visual_type": "phone_menu",
          "top_tag": "২ নম্বর ধাপ",
          "line_1": "দ্বিতীয় করণীয়",
          "line_2": "অপশন অন!",
          "sub_pill": "খুবই গুরুত্বপূর্ণ",
          "mini_tags": ["Pro Control", "100% Safe"],
          "phone_title": "Advanced Menu",
          "phone_items": ["অপশন ১", "অপশন ২", "টার্গেট সুইচ"],
          "narration": "১৫-২০ শব্দের চতুর্থ দৃশ্যের ভয়েসওভার।"
        }},
        {{
          "visual_type": "icon_spotlight",
          "top_tag": "চূড়ান্ত ফলাফল",
          "line_1": "এখন আপনার",
          "line_2": "কাজ শেষ!",
          "sub_pill": "১০০% কার্যকর",
          "mini_tags": ["নিরাপদ", "প্রো-লেভেল"],
          "right_icon": "🚀",
          "right_label": "100% Active",
          "narration": "১৫-২০ শব্দের পঞ্চম দৃশ্যের ভয়েসওভার।"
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
          "narration": "১৫ শব্দের শেষ ভয়েসওভার: তথ্যটি আগে জানা ছিল কি না কমেন্টে জানান এবং শেয়ার করে সবাইকে জানিয়ে দিন।"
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

    t1 = round(dur * 0.10, 2)
    t2 = round(dur * 0.35, 2)

    sub_html, sub_js = ("", "")
    if not is_cover and narration:
        sub_html, sub_js = build_subtitle_js_and_html(narration, dur)
    else:
        sub_html = '<div style="font-size:34px; font-weight:700; opacity:0.95;">👆 শেষ পর্যন্ত দেখুন • শেয়ার করুন</div>'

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
            0% {{ transform: scale(0.88) translateY(10px); opacity: 0.6; }}
            100% {{ transform: scale(1) translateY(0); opacity: 1; }}
        }}
        .left-anim-1 {{ opacity: 0; animation: slideInLeft 0.45s ease-out forwards; }}
        .left-anim-2 {{ opacity: 0; animation: popScale 0.5s ease-out {t1}s forwards; }}
        .left-anim-3 {{ opacity: 0; animation: popScale 0.5s ease-out {t2}s forwards; }}
        .right-anim {{ animation: floatRight 2.5s ease-in-out infinite; }}
        .sub-pop {{ animation: subPop 0.22s cubic-bezier(0.22, 1, 0.36, 1) forwards; }}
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
            height: 410px; display: flex; flex-direction: column; align-items: center; justify-content: flex-end;
            padding-bottom: 35px; text-align: center;
        }}
        .center-stage {{
            width: 1080px; height: 1100px;
            background: {theme['bg']};
            border-top: 6px solid rgba(255,255,255,0.25);
            border-bottom: 6px solid rgba(255,255,255,0.25);
            padding: 55px 48px;
            display: flex; align-items: center; justify-content: space-between; gap: 30px;
            box-shadow: 0 0 80px rgba(0,0,0,0.85);
        }}
        .bottom-banner {{
            height: 410px; display: flex; flex-direction: column; align-items: center; justify-content: flex-start;
            padding-top: 42px; padding-left: 40px; padding-right: 40px; text-align: center;
        }}
        .sub-box {{
            opacity: 0;
            background: rgba(5, 10, 20, 0.88);
            border: 3.5px solid {theme['hl_color']};
            color: #ffffff;
            padding: 20px 44px;
            border-radius: 26px;
            font-size: 46px;
            font-weight: 700;
            line-height: 1.3;
            max-width: 960px;
            box-shadow: 0 15px 40px rgba(0,0,0,0.65);
            text-shadow: 0 3px 10px rgba(0,0,0,0.9);
        }}
        .left-col {{
            flex: 1.25; display: flex; flex-direction: column; align-items: flex-start; justify-content: center; gap: 22px;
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
            display: flex; gap: 12px; margin-top: 10px; flex-wrap: wrap;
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
            width: 410px; height: 660px;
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

def build_16_9_scene_html(scene, dur, theme):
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

async def run_reels_pipeline(history):
    print("🎬 ফুল-স্ক্রিন 1080x1920 রিলস ভিডিও (সিঙ্কড সাবটাইটেল + থাম্বনেইলসহ) তৈরি হচ্ছে...")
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

        c_page = await browser.new_page(viewport={"width": 1080, "height": 1920})
        with open("viral_thumb.html", "w", encoding="utf-8") as f:
            f.write(build_viral_reels_thumbnail_html(data, theme))
        await c_page.goto(f"file://{os.path.abspath('viral_thumb.html')}", wait_until="networkidle")
        await c_page.screenshot(path="viral_thumb.png")
        await c_page.close()

        cover_wav = "cover_audio.wav"
        cover_samples = int(SAMPLE_RATE * 1.5)
        whoosh_s = make_sfx_samples("whoosh")
        c_buf = [0] * cover_samples
        for j, sv in enumerate(whoosh_s):
            if j < cover_samples:
                c_buf[j] = sv
        with wave.open(cover_wav, "wb") as wf:
            wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(SAMPLE_RATE)
            wf.writeframes(b"".join(struct.pack("<h", max(-32700, min(32700, x))) for x in c_buf))

        subprocess.run([
            "ffmpeg", "-y", "-loop", "1", "-i", "viral_thumb.png", "-i", cover_wav,
            "-c:v", "libx264", "-r", "30", "-preset", "fast", "-crf", "20",
            "-c:a", "aac", "-b:a", "192k", "-pix_fmt", "yuv420p", "-shortest", "r_seg_0.mp4"
        ], check=True)
        seg_files.append("r_seg_0.mp4")

        for idx, sc in enumerate(scenes, 1):
            dur = get_wav_duration(voice_files[idx - 1])
            html_f = f"reel_{idx}.html"
            with open(html_f, "w", encoding="utf-8") as f:
                f.write(build_16_9_scene_html(sc, dur, theme))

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
    requests.post(f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendPhoto", data={"chat_id": TELEGRAM_CHAT_ID, "caption": "🖼️ [Reels এর Edit Cover -> Add from gallery থেকে এই থাম্বনেইলটি বসাতে পারেন]"}, files={"photo": open("viral_thumb.png", "rb")})
    requests.post(f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage", data={"chat_id": TELEGRAM_CHAT_ID, "text": data["fb_caption"]})

    history["used_topics"].append(data["topic_title"])
    if used_idx not in history["used_video_indices"]:
        history["used_video_indices"].append(used_idx)
    save_history(history)

# ================= MODE 2: EDITORIAL MAGAZINE & QUICK FACT PHOTO CARDS =================
def generate_editorial_card_content(history):
    client = genai.Client(api_key=GEMINI_API_KEY)
    cat = EDITORIAL_CARD_TOPICS[history.get("post_counter", 0) % len(EDITORIAL_CARD_TOPICS)]
    past_str = ", ".join(history.get("used_topics", [])[-35:])

    prompt = f"""
    ক্যাটাগরি: "{cat['category']}"
    কার্ড স্টাইল: "{cat['style']}"
    নির্দেশনা: {cat['prompt_hint']}
    আগের ব্যবহৃত বিষয় (এগুলো বাদ দেবে): [{past_str}]

    জনপ্রিয় সায়েন্স ও টেক ম্যাগাজিন পেইজের মতো একটি চমৎকার ফটো কার্ডের লেখা, ছবির প্রম্পট এবং ফেসবুক পোস্টের বিস্তারিত বর্ণনা তৈরি করো।

    কঠোর নিয়মাবলি:
    ১. ফটো কার্ডের লেখায় কোনো '/' চিহ্ন দেবে না।
    ২. `fb_post_text` লেখার সময় সংবেদনশীল শব্দে '/' ব্যবহার করবে (যেমন: প্র/তা/র/ণা, বি/কা/শ, ন/গ/দ, হ্যা/ক, আ/য়, টা/কা, ইন/কা/ম, ড/লা/র)।
    ৩. "এটা কি শুধুই... নাকি...?" বা এম-ড্যাশ (—) ব্যবহার করবে না।
    ৪. `image_prompt_en` ইংরেজিতে লিখবে যাতে AI Image Generator একটি চমৎকার রিয়েলিস্টিক ছবি তৈরি করতে পারে।

    শুধুমাত্র নিচের JSON ফরম্যাটে আউটপুট দাও:
    {{
      "topic_title": "পোস্টের মূল বিষয়",
      "category_label": "{cat['category']}",
      "headline": "কার্ডের বড় ও আকর্ষণীয় শিরোনাম (৮-১২ শব্দ)",
      "short_desc": "যদি quick_fact_light স্টাইল হয় তবে ৩-৪ লাইনের সহজ বৈজ্ঞানিক ব্যাখ্যা, আর magazine স্টাইল হলে সংবাদটির মূল সারাংশ (২৫-৩৫ শব্দ)",
      "source_credit": "তথ্যসূত্র: Nature / MIT Tech Review / ETH Zurich / Science Daily",
      "image_prompt_en": "Detailed English visual description of the scientific discovery or technology object for photorealistic illustration",
      "fb_post_text": "ফেসবুক পোস্টের জন্য বিস্তারিত ও তথ্যবহুল বর্ণনা (হুক + সহজ ব্যাখ্যা + ভবিষ্যৎ প্রভাব + কমেন্ট করার প্রশ্ন ও হ্যাশট্যাগ)।"
    }}
    """

    config = types.GenerateContentConfig(response_mime_type="application/json", temperature=0.78)
    data = generate_with_retry(client, prompt, config)
    return data, cat["style"]

def build_editorial_card_html(data, style, img_base64):
    img_tag = f'<img src="data:image/jpeg;base64,{img_base64}" style="width:100%; height:100%; object-fit:cover; display:block;" />' if img_base64 else '<div style="width:100%; height:100%; background:linear-gradient(135deg, #0f172a, #1e3a8a); display:flex; align-items:center; justify-content:center; font-size:110px;">🔬</div>'

    if style == "magazine_dark":
        return f"""<!DOCTYPE html><html><head><meta charset='UTF-8'>
        <style>
            @import url('https://fonts.googleapis.com/css2?family=Hind+Siliguri:wght@600;700&display=swap');
            * {{ box-sizing: border-box; margin: 0; padding: 0; }}
            body {{
                width: 1080px; height: 1350px; background: #050505;
                font-family: 'Hind Siliguri', 'Noto Sans Bengali', sans-serif;
                color: #ffffff; display: flex; flex-direction: column; justify-content: space-between;
                overflow: hidden;
            }}
            .top-sec {{
                padding: 55px 60px 35px 60px; text-align: center;
                display: flex; flex-direction: column; align-items: center; gap: 22px;
            }}
            .cat-tag {{
                font-size: 38px; font-weight: 700; color: #ffffff;
                border-bottom: 3px solid #facc15; padding-bottom: 6px;
            }}
            .headline {{
                font-size: 56px; font-weight: 700; line-height: 1.28; color: #facc15;
            }}
            .source {{
                font-size: 26px; color: #fde047; font-weight: 600; opacity: 0.9;
            }}
            .img-wrap {{
                width: 100%; height: 740px; position: relative; overflow: hidden;
                border-top: 4px solid #27272a;
            }}
            .bottom-bar {{
                background: #0e7490; color: #ffffff; text-align: center;
                padding: 16px; font-size: 30px; font-weight: 700; letter-spacing: 0.5px;
            }}
        </style></head>
        <body>
            <div class="top-sec">
                <div class="cat-tag">{data.get('category_label', 'বিজ্ঞান ও প্রযুক্তি').replace('/', '')}</div>
                <div class="headline">{data.get('headline', '').replace('/', '')}</div>
                <div class="source">Via • {data.get('source_credit', 'Science Daily').replace('তথ্যসূত্র:', '').replace('/', '')}</div>
            </div>
            <div class="img-wrap">{img_tag}</div>
            <div class="bottom-bar">Tech & Science Daily • বাংলা</div>
        </body></html>"""

    elif style == "quick_fact_light":
        return f"""<!DOCTYPE html><html><head><meta charset='UTF-8'>
        <style>
            @import url('https://fonts.googleapis.com/css2?family=Hind+Siliguri:wght@500;600;700&display=swap');
            * {{ box-sizing: border-box; margin: 0; padding: 0; }}
            body {{
                width: 1080px; height: 1350px; background: #f8fafc;
                font-family: 'Hind Siliguri', 'Noto Sans Bengali', sans-serif;
                color: #0f172a; display: flex; flex-direction: column; justify-content: space-between;
                overflow: hidden;
            }}
            .top-sec {{
                padding: 55px 65px 35px 65px;
                display: flex; flex-direction: column; gap: 22px;
            }}
            .title-pill {{
                background: #0f172a; color: #ffffff; padding: 16px 32px;
                border-radius: 14px; font-size: 46px; font-weight: 700; text-align: center;
            }}
            .desc {{
                font-size: 35px; font-weight: 500; line-height: 1.48; color: #1e293b; text-align: justify;
            }}
            .img-wrap {{
                width: 100%; height: 730px; position: relative; overflow: hidden;
                border-top: 4px solid #e2e8f0;
            }}
        </style></head>
        <body>
            <div class="top-sec">
                <div class="title-pill">{data.get('headline', '').replace('/', '')} ⚡</div>
                <div class="desc">{data.get('short_desc', '').replace('/', '')}</div>
            </div>
            <div class="img-wrap">{img_tag}</div>
        </body></html>"""

    else:
        return f"""<!DOCTYPE html><html><head><meta charset='UTF-8'>
        <style>
            @import url('https://fonts.googleapis.com/css2?family=Hind+Siliguri:wght@500;600;700&display=swap');
            * {{ box-sizing: border-box; margin: 0; padding: 0; }}
            body {{
                width: 1080px; height: 1350px; background: #f4f4f5;
                font-family: 'Hind Siliguri', 'Noto Sans Bengali', sans-serif;
                color: #18181b; display: flex; flex-direction: column; justify-content: space-between;
                overflow: hidden;
            }}
            .red-banner {{
                background: #ef233c; color: #ffffff; text-align: center;
                padding: 18px; font-size: 42px; font-weight: 700;
            }}
            .mid-sec {{
                padding: 45px 65px 30px 65px; text-align: center;
                display: flex; flex-direction: column; align-items: center; gap: 22px;
            }}
            .headline {{
                font-size: 54px; font-weight: 700; line-height: 1.28; color: #111827;
            }}
            .divider {{
                width: 65%; height: 3px; background: #ef233c; border-radius: 4px;
            }}
            .source {{
                font-size: 26px; color: #4b5563; font-weight: 600;
            }}
            .img-wrap {{
                width: 100%; height: 730px; position: relative; overflow: hidden;
            }}
            .bottom-red {{
                background: #ef233c; color: #ffffff; text-align: center;
                padding: 14px; font-size: 28px; font-weight: 700;
            }}
        </style></head>
        <body>
            <div>
                <div class="red-banner">{data.get('category_label', 'প্রযুক্তি').replace('/', '')}</div>
                <div class="mid-sec">
                    <div class="headline">{data.get('headline', '').replace('/', '')}</div>
                    <div class="divider"></div>
                    <div class="source">{data.get('source_credit', '').replace('/', '')}</div>
                </div>
            </div>
            <div class="img-wrap">{img_tag}</div>
            <div class="bottom-red">Tech & Science Daily • বাংলা</div>
        </body></html>"""

async def run_editorial_card_pipeline(history):
    print("📰 ম্যাগাজিন ও সায়েন্স নিউজ ফটো কার্ড তৈরি হচ্ছে...")
    client = genai.Client(api_key=GEMINI_API_KEY)
    data, style = generate_editorial_card_content(history)

    img_file = "ai_illustration.jpg"
    has_img = generate_ai_illustration(client, data.get("image_prompt_en", "futuristic science laboratory"), img_file)
    img_b64 = ""
    if has_img and os.path.exists(img_file):
        with open(img_file, "rb") as f:
            img_b64 = base64.b64encode(f.read()).decode("utf-8")

    with open("editorial_card.html", "w", encoding="utf-8") as f:
        f.write(build_editorial_card_html(data, style, img_b64))

    async with async_playwright() as p:
        browser = await p.chromium.launch()
        page = await browser.new_page(viewport={"width": 1080, "height": 1350})
        await page.goto(f"file://{os.path.abspath('editorial_card.html')}", wait_until="networkidle")
        await page.screenshot(path="editorial_post.png")
        await browser.close()

    requests.post(
        f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendPhoto",
        data={"chat_id": TELEGRAM_CHAT_ID, "caption": data["fb_post_text"][:1000]},
        files={"photo": open("editorial_post.png", "rb")}
    )
    if len(data["fb_post_text"]) > 1000:
        requests.post(
            f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage",
            data={"chat_id": TELEGRAM_CHAT_ID, "text": data["fb_post_text"]}
        )

    history["used_topics"].append(data["topic_title"])
    save_history(history)

# ================= MODE 3: LONG-FORM STORYTELLING TEXT POSTS (NO IMAGE) =================
async def run_long_text_post_pipeline(history):
    print("✍️ বিস্তারিত স্টোরিটেলিং টেক্সট পোস্ট তৈরি হচ্ছে...")
    client = genai.Client(api_key=GEMINI_API_KEY)
    idx = history.get("post_counter", 0) % len(LONG_TEXT_TOPICS)
    topic = LONG_TEXT_TOPICS[idx]
    past_str = ", ".join(history.get("used_topics", [])[-30:])

    prompt = f"""
    আজকের দীর্ঘ স্টোরিটেলিং ফেসবুক পোস্টের বিষয়: "{topic}"।
    আগের ব্যবহৃত পোস্ট: [{past_str}]

    জনপ্রিয় বিজ্ঞান ও প্রযুক্তি পেইজের মতো কোনো ছবি ছাড়াই সরাসরি ফেসবুকে পোস্ট করার জন্য একটি অত্যন্ত আকর্ষণীয়, তথ্যবহুল এবং সহজবোধ্য **দীর্ঘ স্টোরিটেলিং পোস্ট (২২০ থেকে ৩০০ শব্দের মধ্যে)** লেখো।

    কঠোর নিয়মাবলি:
    ১. কোনো ভূমিকা বা শিরোনাম না দিয়ে সরাসরি চমকপ্রদ একটি তথ্য বা কৌতূহল জাগানো লাইন দিয়ে শুরু করবে।
    ২. ৩ থেকে ৪টি ছোট প্যারাগ্রাফে ভাগ করে লিখবে।
    ৩. গবেষক, প্রতিষ্ঠান বা বৈজ্ঞানিক পরিভাষার নাম প্রাসঙ্গিকভাবে উল্লেখ করবে।
    ৪. "এটা কি শুধুই... নাকি...?" ধরনের বাক্য বা এম-ড্যাশ (—) ব্যবহার করবে না।
    ৫. সংবেদনশীল শব্দে '/' ব্যবহার করবে (যেমন: প্র/তা/র/ণা, হ্যা/ক, আ/য়, টা/কা, ড/লা/র, মৃ/ত্যু, বি/ষ)।
    ৬. শেষে পাঠকদের মতামত জানতে চেয়ে একটি প্রশ্ন এবং ৩-৪টি হ্যাশট্যাগ দেবে।

    শুধুমাত্র নিচের JSON ফরম্যাটে আউটপুট দাও:
    {{
      "topic_title": "পোস্টের সংক্ষিপ্ত নাম",
      "fb_long_post": "সম্পূর্ণ ফেসবুক টেক্সট পোস্টটি"
    }}
    """

    config = types.GenerateContentConfig(response_mime_type="application/json", temperature=0.78)
    data = generate_with_retry(client, prompt, config)
    requests.post(
        f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage",
        data={"chat_id": TELEGRAM_CHAT_ID, "text": f"📝 [কপি করে সরাসরি ফেসবুকে পোস্ট করুন]\n\n{data['fb_long_post']}"}
    )
    history["used_topics"].append(data["topic_title"])
    save_history(history)

# ================= MAIN CONTROLLER (7 DAILY POSTS) =================
async def main():
    history = load_history()
    force_type = os.environ.get("FORCE_TYPE", "auto").strip()
    counter = history.get("post_counter", 0)

    if force_type == "reels_video":
        mode = "reels"
    elif force_type == "photo_post":
        mode = "editorial_card"
    elif force_type == "text_post":
        mode = "long_text"
    else:
        slot = counter % 7
        if slot in [1, 4]:
            mode = "reels"
        elif slot in [0, 2, 5]:
            mode = "editorial_card"
        else:
            mode = "long_text"

    if mode == "reels":
        await run_reels_pipeline(history)
    elif mode == "editorial_card":
        await run_editorial_card_pipeline(history)
    else:
        await run_long_text_post_pipeline(history)

    history["post_counter"] = counter + 1
    save_history(history)
    print(f"✅ সম্পন্ন! আজকের পোস্ট কাউন্টার: {history['post_counter']} (মোড: {mode})")

if __name__ == "__main__":
    asyncio.run(main())
