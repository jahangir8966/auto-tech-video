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

# ৩টি ভিডিওর মতোই প্রিমিয়াম ডার্ক-নেভি ও চারকোল গ্রেডিয়েন্ট থিম
COLOR_THEMES = [
    {
        "name": "Deep Indigo Studio",
        "bg": "radial-gradient(circle at 22% 22%, #241748 0%, #0d0b1a 55%, #07060f 100%)",
        "accent": "#a78bfa",
        "accent_soft": "rgba(167, 139, 250, 0.16)",
        "hl_color": "#f59e0b",
        "green": "#10b981",
        "red": "#f43f5e",
        "outer_bar": "#4f46e5"
    },
    {
        "name": "Midnight Slate & Amber",
        "bg": "radial-gradient(circle at 22% 22%, #182338 0%, #0b101b 55%, #06090f 100%)",
        "accent": "#38bdf8",
        "accent_soft": "rgba(56, 189, 248, 0.15)",
        "hl_color": "#fb923c",
        "green": "#10b981",
        "red": "#f43f5e",
        "outer_bar": "#0284c7"
    },
    {
        "name": "Obsidian Teal Studio",
        "bg": "radial-gradient(circle at 22% 22%, #0d2b30 0%, #071418 55%, #040a0c 100%)",
        "accent": "#2dd4bf",
        "accent_soft": "rgba(45, 212, 191, 0.15)",
        "hl_color": "#fde047",
        "green": "#22c55e",
        "red": "#fb7185",
        "outer_bar": "#0d9488"
    }
]

# মাস-অ্যাপিল ভাইরাল টপিক ব্যাংক (মোবাইল সেটিংস, প্রাইভেসি, ডিপফেইক, AI টুলস ও বাংলাদেশের চাকরি)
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
    "check": '<svg viewBox="0 0 24 24" width="26" height="26" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"><polyline points="20 6 9 17 4 12"/></svg>'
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

# ================= CRISP UI SFX ONLY (NO BGM — 100% LIKE REFERENCE VIDEOS) =================
def make_sfx_samples(kind):
    sr = SAMPLE_RATE
    out = []
    if kind == "whoosh":
        dur = 0.22
        for i in range(int(sr * dur)):
            t = i / sr
            env = math.sin(math.pi * t / dur) ** 1.6
            freq = 140 + 420 * (t / dur)
            val = env * (0.45 * math.sin(2 * math.pi * freq * t) + 0.25 * math.sin(2 * math.pi * (freq * 1.5) * t))
            out.append(int(max(-1, min(1, val)) * 12000))
    elif kind == "pop":
        dur = 0.07
        for i in range(int(sr * dur)):
            t = i / sr
            env = math.exp(-38 * t)
            freq = 420 + 520 * (t / dur)
            val = env * math.sin(2 * math.pi * freq * t)
            out.append(int(max(-1, min(1, val)) * 14500))
    elif kind == "ding":
        dur = 0.16
        for i in range(int(sr * dur)):
            t = i / sr
            env = math.exp(-18 * t)
            val = env * (0.6 * math.sin(2 * math.pi * 880 * t) + 0.4 * math.sin(2 * math.pi * 1320 * t))
            out.append(int(max(-1, min(1, val)) * 13500))
    return out

def mix_voice_and_sfx_clean(voice_wav_path, sfx_events, output_wav_path):
    """
    কোনো ব্যাকগ্রাউন্ড মিউজিক (BGM) নেই! একদম পরিষ্কার স্টুডিও ভয়েস + ঠিক সময়ে হালকা SFX।
    """
    with wave.open(voice_wav_path, "rb") as wf:
        n_frames = wf.getnframes()
        raw_bytes = wf.readframes(n_frames)
        mixed = list(struct.unpack(f"<{n_frames}h", raw_bytes))

    total_samples = len(mixed)
    sr = SAMPLE_RATE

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

# ================= 100% NATURAL STUDIO MALE VOICE (CALM, CLEAR, NORMAL PACE) =================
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

async def generate_studio_voice(client, live_model, text, out_wav):
    """
    কোনো কৃত্রিম পিচ-ড্রপ বা অতিরিক্ত স্পিড ছাড়াই একদম স্বাভাবিক, স্পষ্ট, শান্ত ও
    স্টুডিও-মানের বাংলাদেশি পুরুষ কণ্ঠ (হুবহু রেফারেন্স ভিডিওগুলোর মতো)।
    """
    clean_text = text.replace("/", "").replace("*", "").strip()
    config = types.LiveConnectConfig(
        response_modalities=["AUDIO"],
        speech_config=types.SpeechConfig(
            voice_config=types.VoiceConfig(prebuilt_voice_config=types.PrebuiltVoiceConfig(voice_name="Orus"))
        ),
        system_instruction=types.Content(
            parts=[types.Part.from_text(
                text=(
                    "You are a calm, articulate, friendly Bangladeshi tech presenter speaking in standard Bengali. "
                    "Read the exact Bengali text provided by the user word-for-word at a natural, clear, conversational pace. "
                    "Use natural pauses at commas and full stops. Do NOT shout, do NOT rush, do NOT reply or greet."
                )
            )]
        )
    )
    pcm_chunks = bytearray()
    async with client.aio.live.connect(model=live_model, config=config) as session:
        await session.send(input=f"Read this exact Bengali script naturally and clearly:\n{clean_text}", end_of_turn=True)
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

    # ন্যাচারাল পিচ (কোনো asetrate বিকৃতি নেই), সামান্য ক্লিন স্টুডিও EQ ও ১.০৫x নরমাল স্পিড
    subprocess.run([
        "ffmpeg", "-y", "-i", raw_live_wav,
        "-af", (
            "atempo=1.05,highpass=f=70,"
            "equalizer=f=140:width_type=h:width=100:g=2.5,"
            "equalizer=f=3200:width_type=h:width=600:g=2.0,"
            "acompressor=threshold=-18dB:ratio=2.2:makeup=3.0dB"
        ),
        "-ar", str(SAMPLE_RATE), "-ac", "1", "-c:a", "pcm_s16le", out_wav
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

def get_wav_duration(wav_path):
    with wave.open(wav_path, "rb") as wf:
        return wf.getnframes() / float(wf.getframerate())

# ================= FULL 2-MINUTE PROGRESSIVE SCRIPT GENERATOR =================
def generate_video_script(history):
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
    আজকের ফুল এইচডি (16:9) টেক ভিডিওর বিষয়: "{topic}"।
    আগের পোস্ট: [{past_str}]

    তোমার কাজ হলো: প্রায় ২ মিনিটের (৮টি বিস্তারিত দৃশ্য) একটি অত্যন্ত পরিষ্কার, শান্ত, বন্ধুত্বপূর্ণ ও ভয়েস-সিঙ্কড মোশন গ্রাফিক্স ভিডিওর স্ক্রিপ্ট তৈরি করা।

    কঠোর নিয়মাবলি:
    ১. প্রতিটি দৃশ্যের `narration` হবে একদম স্বাভাবিক, স্পষ্ট ও বিস্তারিত বাংলায় (**৩০ থেকে ৪০ শব্দের মধ্যে**), যাতে দর্শক কোনো তাড়াহুড়ো ছাড়াই পুরো বিষয়টি পরিষ্কার বুঝতে পারে।
    ২. "এটা কি শুধুই... নাকি...?" বা এম-ড্যাশ (—) একদমই ব্যবহার করবে না।
    ৩. শুধুমাত্র `fb_caption` এ সংবেদনশীল শব্দে '/' ব্যবহার করবে (যেমন: প্র/তা/র/ণা, বি/কা/শ, ন/গ/দ, হ্যা/ক, ক্লো/ন, ফাঁ/দ, আ/য়, টা/কা, চা/ক/রি)। ভিডিওর ভেতরের টেক্সটে '/' দেবে না।
    ৪. ঠিক নিচের ৮টি দৃশ্যের স্ট্রাকচার অনুসরণ করবে যাতে ভিডিওতে চমৎকার বৈচিত্র্য ও ভয়েস-সিঙ্ক থাকে:
       - সিন ১ (`hook_phone`): পরিচিত সমস্যা দিয়ে শুরু (বাম পাশে ৩টি পিল একে একে আসবে, ডান পাশে ফোনের মকআপ)।
       - সিন ২ (`warning_stamp`): সমস্যাটি কেন গুরুত্বপূর্ণ (মাঝখানে হেডলাইন + ওয়ার্নিং কার্ড + লাল স্ট্যাম্প "৯৯% মানুষই জানেন না!")।
       - সিন ৩ (`three_cards`): ৩টি অফিশিয়াল সমাধানের ওভারভিউ (৩টি গ্লাস কার্ড একে একে পপ-ইন হবে + নিচে গ্রিন/অরেঞ্জ পিল)।
       - সিন ৪ (`step_demo`): ১ নম্বর ধাপ (বাম পাশে ৩টি স্টেপ চেকলিস্ট একে একে টিকমার্ক হবে, ডান পাশে লাইভ ফোন সেটিংস)।
       - সিন ৫ (`step_demo`): ২ নম্বর ধাপ (বাম পাশে ৩টি স্টেপ চেকলিস্ট, ডান পাশে লাইভ ফোন সেটিংস)।
       - সিন ৬ (`step_demo`): ৩ নম্বর ধাপ (বাম পাশে ৩টি স্টেপ চেকলিস্ট, ডান পাশে লাইভ ফোন সেটিংস)।
       - সিন ৭ (`warning_stamp`): চূড়ান্ত ফলাফল ও সতর্কতা।
       - সিন ৮ (`outro_cta`): দর্শকদের জন্য একটি নির্দিষ্ট প্রশ্ন ও কমেন্ট করার আহ্বান।

    JSON ফরম্যাট:
    {{
      "topic_title": "শিরোনাম",
      "thumb_top_tag": "৩টি official settings",
      "thumb_line_1": "প্রথম লাইন (২-৩ শব্দ)",
      "thumb_line_2": "দ্বিতীয় লাইন (২-৩ শব্দ)",
      "thumb_sub_pill": "কোনো অ্যাপ ছাড়াই",
      "thumb_icon_name": "pin বা lock বা shield বা settings বা bolt বা camera বা chat",
      "fb_caption": "ফেসবুকের জন্য বিস্তারিত ক্যাপশন (হুক + 1️⃣, 2️⃣, 3️⃣ সংক্ষিপ্ত পয়েন্ট + কমেন্ট প্রশ্ন + হ্যাশট্যাগ)।",
      "scenes": [
        {{
          "layout": "hook_phone",
          "heading": "বাম পাশের হেডলাইন (৪-৫ শব্দ)",
          "highlight_word": "হাইলাইট শব্দ",
          "pills": ["পিল ১ (৩-৪ শব্দ)", "পিল ২ (৩-৪ শব্দ)", "পিল ৩ (লাল সতর্কতা, ৩-৪ শব্দ)"],
          "phone_mode": "apps বা call বা chat",
          "phone_header": "Phone / Incoming Call / Chats",
          "narration": "৩০-৪০ শব্দের স্বাভাবিক ও স্পষ্ট বাংলা ভয়েসওভার।"
        }},
        {{
          "layout": "warning_stamp",
          "heading": "মাঝখানের মূল কথা (৪-৬ শব্দ)",
          "warning_pill": "লাল/কমলা ওয়ার্নিং বক্সের লেখা",
          "stamp_text": "৯৯% মানুষই জানেন না!",
          "narration": "২৫-৩৫ শব্দের স্পষ্ট ভয়েসওভার।"
        }},
        {{
          "layout": "three_cards",
          "heading": "আপনার ফোনেই আছে ৩টি অফিশিয়াল সেটিংস",
          "highlight_word": "৩টি",
          "cards": [
            {{"icon": "pin", "title": "ফিচার ১"}},
            {{"icon": "lock", "title": "ফিচার ২"}},
            {{"icon": "shield", "title": "ফিচার ৩"}}
          ],
          "bottom_pill": "শতভাগ অফিশিয়াল ও নিরাপদ",
          "narration": "৩০-৩৮ শব্দের স্পষ্ট ভয়েসওভার।"
        }},
        {{
          "layout": "step_demo",
          "step_badge": "১ নম্বর",
          "step_title": "১ম সেটিংস বা ফিচারের নাম",
          "checklist": ["প্রথম ধাপ (৪-৫ শব্দ)", "দ্বিতীয় ধাপ (৪-৫ শব্দ)", "তৃতীয় ধাপ (৪-৫ শব্দ)"],
          "phone_title": "Settings",
          "phone_rows": ["অপশন ১", "টার্গেট অপশন (অন হবে)", "অপশন ৩"],
          "target_row": 1,
          "narration": "৩৫-৪২ শব্দের বিস্তারিত ভয়েসওভার।"
        }},
        {{
          "layout": "step_demo",
          "step_badge": "২ নম্বর",
          "step_title": "২য় সেটিংস বা ফিচারের নাম",
          "checklist": ["প্রথম ধাপ", "দ্বিতীয় ধাপ", "তৃতীয় ধাপ"],
          "phone_title": "Security / Privacy",
          "phone_rows": ["অপশন ১", "অপশন ২", "টার্গেট অপশন (অন হবে)"],
          "target_row": 2,
          "narration": "৩৫-৪২ শব্দের বিস্তারিত ভয়েসওভার।"
        }},
        {{
          "layout": "step_demo",
          "step_badge": "৩ নম্বর",
          "step_title": "৩য় সেটিংস বা ফিচারের নাম",
          "checklist": ["প্রথম ধাপ", "দ্বিতীয় ধাপ", "তৃতীয় ধাপ"],
          "phone_title": "Advanced Control",
          "phone_rows": ["টার্গেট অপশন (অন হবে)", "অপশন ২", "অপশন ৩"],
          "target_row": 0,
          "narration": "৩৫-৪২ শব্দের বিস্তারিত ভয়েসওভার।"
        }},
        {{
          "layout": "warning_stamp",
          "heading": "এখন থেকে থাকুন শতভাগ নিশ্চিন্ত",
          "warning_pill": "কোনো থার্ড-পার্টি অ্যাপের প্রয়োজন নেই",
          "stamp_text": "১০০% কার্যকর!",
          "narration": "২৫-৩০ শব্দের স্পষ্ট ভয়েসওভার।"
        }},
        {{
          "layout": "outro_cta",
          "heading": "এই ৩টির মধ্যে কোনটি আপনার আগে জানা ছিল?",
          "cta_pill": "কমেন্টে জানান এবং ভিডিওটি শেয়ার করুন",
          "narration": "এই তিনটি সেটিংসের মধ্যে কোনটি আপনার আগে জানা ছিল, কমেন্টে জানাতে ভুলবেন না। আর উপকারী মনে হলে ভিডিওটি শেয়ার করে সবাইকে জানিয়ে দিন।"
        }}
      ]
    }}
    """

    config = types.GenerateContentConfig(response_mime_type="application/json", temperature=0.75)
    data = generate_with_retry(client, prompt, config)
    return data, next_idx

def format_hl(text, hl, color):
    text = text.replace("/", "")
    hl = (hl or "").replace("/", "")
    if hl and hl in text:
        return text.replace(hl, f'<span style="color:{color};">{hl}</span>')
    return text

# ================= 1920x1080 PROGRESSIVE MOTION GRAPHICS RENDERER =================
def build_motion_scene_html(scene, dur, theme):
    layout = scene.get("layout", "hook_phone")
    t1 = round(dur * 0.14, 2)
    t2 = round(dur * 0.38, 2)
    t3 = round(dur * 0.64, 2)
    t4 = round(dur * 0.80, 2)

    base_css = f"""
        @import url('https://fonts.googleapis.com/css2?family=Hind+Siliguri:wght@500;600;700&display=swap');
        * {{ box-sizing: border-box; margin: 0; padding: 0; }}
        body {{
            width: 1920px; height: 1080px;
            background: {theme['bg']};
            font-family: 'Hind Siliguri', 'Noto Sans Bengali', sans-serif;
            color: #f8fafc; overflow: hidden;
            padding: 85px 120px;
            display: flex; flex-direction: column; justify-content: center;
        }}
        @keyframes fadeSlideUp {{
            0% {{ opacity: 0; transform: translateY(34px); }}
            100% {{ opacity: 1; transform: translateY(0); }}
        }}
        @keyframes popIn {{
            0% {{ opacity: 0; transform: scale(0.86); }}
            100% {{ opacity: 1; transform: scale(1); }}
        }}
        @keyframes stampSlam {{
            0% {{ opacity: 0; transform: scale(2.2) rotate(-8deg); }}
            100% {{ opacity: 1; transform: scale(1) rotate(-4deg); }}
        }}
        @keyframes switchOn {{
            0% {{ background: #334155; }}
            100% {{ background: {theme['green']}; }}
        }}
        @keyframes knobSlide {{
            0% {{ transform: translateX(0); }}
            100% {{ transform: translateX(30px); }}
        }}
        @keyframes stepActive {{
            0% {{ opacity: 0; transform: translateX(-28px); border-color: rgba(255,255,255,0.12); }}
            100% {{ opacity: 1; transform: translateX(0); border-color: {theme['accent']}; }}
        }}
        @keyframes waveBar {{
            0%, 100% {{ transform: scaleY(0.4); }}
            50% {{ transform: scaleY(1.2); }}
        }}
        .glass {{
            background: rgba(255, 255, 255, 0.045);
            border: 2px solid rgba(255, 255, 255, 0.12);
            backdrop-filter: blur(12px);
            border-radius: 24px;
        }}
        .phone-frame {{
            width: 470px; height: 830px;
            background: #0c0e18;
            border: 8px solid rgba(255, 255, 255, 0.14);
            border-radius: 54px;
            padding: 28px 24px;
            display: flex; flex-direction: column;
            box-shadow: 0 35px 90px rgba(0,0,0,0.75), 0 0 60px {theme['accent_soft']};
        }}
    """

    sfx_events = [(0.05, "whoosh")]

    if layout == "hook_phone":
        pills = scene.get("pills", ["পিল ১", "পিল ২", "পিল ৩"])
        while len(pills) < 3:
            pills.append("গুরুত্বপূর্ণ তথ্য")
        sfx_events.extend([(t1, "pop"), (t2, "pop"), (t3, "ding")])

        phone_mode = scene.get("phone_mode", "apps")
        if phone_mode == "call":
            bars = "".join([f'<div style="width:8px;height:{h}px;background:{theme["red"]};border-radius:6px;animation:waveBar {0.5+i*0.1}s infinite;"></div>' for i, h in enumerate([26, 48, 34, 62, 40, 56, 30, 44])])
            phone_body = f"""
            <div style="flex:1;display:flex;flex-direction:column;align-items:center;justify-content:space-between;padding:70px 10px 40px 10px;">
                <div style="text-align:center;">
                    <div style="width:130px;height:130px;border-radius:50%;border:3px solid {theme['accent']};background:rgba(255,255,255,0.06);display:flex;align-items:center;justify-content:center;margin:0 auto 24px auto;color:{theme['accent']};">{get_icon('shield')}</div>
                    <div style="font-size:36px;font-weight:700;">{scene.get('phone_header', 'Incoming Call')}</div>
                    <div style="font-size:24px;color:#94a3b8;margin-top:8px;">অপরিচিত নম্বর</div>
                </div>
                <div style="display:flex;align-items:center;gap:10px;height:70px;">{bars}</div>
                <div style="display:flex;gap:75px;">
                    <div style="width:82px;height:82px;border-radius:50%;background:{theme['red']};"></div>
                    <div style="width:82px;height:82px;border-radius:50%;background:{theme['green']};"></div>
                </div>
            </div>"""
        else:
            rows = "".join([f'<div style="display:flex;align-items:center;gap:16px;padding:18px;background:rgba(255,255,255,0.05);border-radius:16px;"><div style="width:42px;height:42px;border-radius:50%;background:{c};"></div><div style="flex:1;"><div style="height:12px;width:70%;background:rgba(255,255,255,0.35);border-radius:6px;"></div><div style="height:9px;width:45%;background:rgba(255,255,255,0.16);border-radius:6px;margin-top:10px;"></div></div></div>' for c in ["#f43f5e", "#38bdf8", "#f59e0b", "#10b981", "#a78bfa"]])
            phone_body = f"""
            <div style="font-size:30px;font-weight:700;margin-bottom:24px;padding-bottom:14px;border-bottom:1px solid rgba(255,255,255,0.12);">{scene.get('phone_header', 'Phone Apps')}</div>
            <div style="display:flex;flex-direction:column;gap:16px;flex:1;">{rows}</div>"""

        body_html = f"""
        <div style="display:flex;align-items:center;justify-content:space-between;gap:90px;">
            <div style="flex:1.25;display:flex;flex-direction:column;gap:28px;">
                <div style="font-size:66px;font-weight:700;line-height:1.22;animation:fadeSlideUp 0.55s ease forwards;">
                    {format_hl(scene.get('heading', ''), scene.get('highlight_word', ''), theme['hl_color'])}
                </div>
                <div class="glass" style="padding:22px 34px;font-size:36px;font-weight:600;width:fit-content;opacity:0;animation:fadeSlideUp 0.5s ease {t1}s forwards;">
                    {pills[0].replace('/', '')}
                </div>
                <div class="glass" style="padding:22px 34px;font-size:36px;font-weight:600;width:fit-content;opacity:0;animation:fadeSlideUp 0.5s ease {t2}s forwards;">
                    {pills[1].replace('/', '')}
                </div>
                <div style="padding:22px 36px;font-size:36px;font-weight:700;width:fit-content;border-radius:24px;background:rgba(244,63,94,0.18);border:2px solid {theme['red']};color:#fda4af;opacity:0;animation:popIn 0.45s ease {t3}s forwards;">
                    {pills[2].replace('/', '')}
                </div>
            </div>
            <div class="phone-frame" style="animation:popIn 0.6s ease forwards;">
                <div style="width:120px;height:22px;background:#000;border-radius:14px;margin:0 auto 24px auto;"></div>
                {phone_body}
            </div>
        </div>"""

    elif layout == "warning_stamp":
        sfx_events.extend([(t1, "pop"), (t3, "ding")])
        body_html = f"""
        <div style="display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;gap:46px;">
            <div style="font-size:74px;font-weight:700;line-height:1.25;max-width:1400px;animation:fadeSlideUp 0.5s ease forwards;">
                {scene.get('heading', '').replace('/', '')}
            </div>
            <div style="display:flex;align-items:center;gap:20px;padding:24px 48px;border-radius:22px;background:rgba(244,63,94,0.15);border:2px solid {theme['red']};font-size:40px;font-weight:700;color:#fda4af;opacity:0;animation:popIn 0.5s ease {t1}s forwards;">
                <span style="color:{theme['red']};">{get_icon('warning')}</span>
                <span>{scene.get('warning_pill', '').replace('/', '')}</span>
            </div>
            <div style="margin-top:16px;padding:18px 46px;border:4px solid {theme['red']};border-radius:16px;font-size:46px;font-weight:700;color:{theme['red']};opacity:0;animation:stampSlam 0.45s cubic-bezier(0.22,1,0.36,1) {t3}s forwards;">
                {scene.get('stamp_text', '৯৯% মানুষই জানেন না!').replace('/', '')}
            </div>
        </div>"""

    elif layout == "three_cards":
        cards = scene.get("cards", [{"icon": "pin", "title": "ধাপ ১"}, {"icon": "lock", "title": "ধাপ ২"}, {"icon": "shield", "title": "ধাপ ৩"}])
        while len(cards) < 3:
            cards.append({"icon": "settings", "title": "স্মার্ট সেটিংস"})
        sfx_events.extend([(t1, "pop"), (t2, "pop"), (t3, "pop"), (t4, "ding")])

        cards_html = ""
        delays = [t1, t2, t3]
        for i, c in enumerate(cards[:3]):
            cards_html += f"""
            <div class="glass" style="flex:1;padding:54px 36px;display:flex;flex-direction:column;align-items:center;text-align:center;gap:28px;border-color:rgba(167,139,250,0.3);opacity:0;animation:popIn 0.5s ease {delays[i]}s forwards;">
                <div style="width:96px;height:96px;border-radius:50%;background:{theme['accent_soft']};border:2px solid {theme['accent']};display:flex;align-items:center;justify-content:center;color:{theme['accent']};">
                    {get_icon(c.get('icon', 'settings'))}
                </div>
                <div style="font-size:38px;font-weight:700;line-height:1.3;">{c.get('title', '').replace('/', '')}</div>
            </div>"""

        body_html = f"""
        <div style="display:flex;flex-direction:column;align-items:center;gap:54px;">
            <div style="font-size:64px;font-weight:700;text-align:center;animation:fadeSlideUp 0.5s ease forwards;">
                {format_hl(scene.get('heading', ''), scene.get('highlight_word', ''), theme['accent'])}
            </div>
            <div style="display:flex;gap:36px;width:100%;">{cards_html}</div>
            <div style="padding:18px 48px;border-radius:50px;background:{theme['green']};color:#052e16;font-size:36px;font-weight:700;opacity:0;animation:popIn 0.45s ease {t4}s forwards;">
                ✓ {scene.get('bottom_pill', 'শতভাগ অফিশিয়াল').replace('/', '')}
            </div>
        </div>"""

    elif layout == "step_demo":
        checklist = scene.get("checklist", ["ধাপ ১", "ধাপ ২", "ধাপ ৩"])
        while len(checklist) < 3:
            checklist.append("সেটিংস চালু করুন")
        rows = scene.get("phone_rows", ["অপশন ১", "টার্গেট অপশন", "অপশন ৩"])
        t_row = min(scene.get("target_row", 1), len(rows) - 1)
        sfx_events.extend([(t1, "pop"), (t2, "pop"), (t3, "ding")])

        delays = [t1, t2, t3]
        steps_html = ""
        for i, st in enumerate(checklist[:3]):
            steps_html += f"""
            <div class="glass" style="padding:26px 32px;display:flex;align-items:center;gap:22px;font-size:36px;font-weight:600;opacity:0;animation:stepActive 0.5s ease {delays[i]}s forwards;">
                <div style="width:46px;height:46px;border-radius:50%;background:{theme['green']};color:#052e16;display:flex;align-items:center;justify-content:center;flex-shrink:0;">{get_icon('check')}</div>
                <span>{st.replace('/', '')}</span>
            </div>"""

        p_rows_html = ""
        for i, r in enumerate(rows[:3]):
            is_t = (i == t_row)
            sw = f'<div style="width:68px;height:38px;border-radius:24px;padding:4px;background:#334155;animation:switchOn 0.35s ease {t3}s forwards;"><div style="width:30px;height:30px;border-radius:50%;background:#fff;animation:knobSlide 0.35s ease {t3}s forwards;"></div></div>' if is_t else '<span style="color:#64748b;font-size:30px;">›</span>'
            bg_st = f"background:rgba(16,185,129,0.16);border:2px solid {theme['green']};" if is_t else "background:rgba(255,255,255,0.05);border:1px solid rgba(255,255,255,0.1);"
            p_rows_html += f'<div style="padding:24px 22px;border-radius:18px;display:flex;justify-content:space-between;align-items:center;font-size:28px;font-weight:600;{bg_st}"><span>{r.replace("/", "")}</span>{sw}</div>'

        body_html = f"""
        <div style="display:flex;flex-direction:column;gap:42px;height:100%;justify-content:center;">
            <div style="display:flex;align-items:center;gap:18px;animation:fadeSlideUp 0.45s ease forwards;">
                <span style="background:{theme['green']};color:#052e16;padding:10px 28px;border-radius:14px;font-size:32px;font-weight:700;">{scene.get('step_badge', '১ নম্বর').replace('/', '')}</span>
                <span class="glass" style="padding:10px 30px;font-size:34px;font-weight:700;">{scene.get('step_title', '').replace('/', '')}</span>
            </div>
            <div style="display:flex;align-items:center;justify-content:space-between;gap:80px;">
                <div style="flex:1.25;display:flex;flex-direction:column;gap:26px;">
                    {steps_html}
                </div>
                <div class="phone-frame" style="height:720px;animation:popIn 0.55s ease forwards;">
                    <div style="font-size:30px;font-weight:700;color:{theme['accent']};margin-bottom:26px;padding-bottom:14px;border-bottom:1px solid rgba(255,255,255,0.12);">← {scene.get('phone_title', 'Settings').replace('/', '')}</div>
                    <div style="display:flex;flex-direction:column;gap:20px;">{p_rows_html}</div>
                </div>
            </div>
        </div>"""

    else:  # outro_cta
        sfx_events.append((t1, "ding"))
        body_html = f"""
        <div style="display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;gap:48px;">
            <div style="width:120px;height:120px;border-radius:50%;background:{theme['accent_soft']};border:3px solid {theme['accent']};display:flex;align-items:center;justify-content:center;color:{theme['accent']};animation:popIn 0.5s ease forwards;">
                {get_icon('chat')}
            </div>
            <div style="font-size:70px;font-weight:700;line-height:1.25;max-width:1350px;animation:fadeSlideUp 0.55s ease forwards;">
                {scene.get('heading', 'আপনার মতামত কমেন্টে জানান').replace('/', '')}
            </div>
            <div style="padding:22px 54px;border-radius:50px;background:{theme['hl_color']};color:#0f172a;font-size:38px;font-weight:700;opacity:0;animation:popIn 0.45s ease {t1}s forwards;">
                {scene.get('cta_pill', 'কমেন্টে জানান এবং শেয়ার করুন').replace('/', '')}
            </div>
        </div>"""

    html = f"<!DOCTYPE html><html><head><meta charset='UTF-8'><style>{base_css}</style></head><body>{body_html}</body></html>"
    return html, sfx_events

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
    print(f"\n🎬 প্রিমিয়াম 16:9 মোশন গ্রাফিক্স ভিডিও #{video_number} তৈরি হচ্ছে...")
    data, used_idx = generate_video_script(history)
    scenes = data["scenes"]
    theme = COLOR_THEMES[used_idx % len(COLOR_THEMES)]

    client = genai.Client(api_key=GEMINI_API_KEY, http_options={"api_version": "v1alpha"})
    live_model = await discover_live_audio_model(client)

    voice_files = []
    for i, sc in enumerate(scenes):
        out_wav = f"v{video_number}_voice_{i+1}.wav"
        await generate_studio_voice(client, live_model, sc["narration"], out_wav)
        voice_files.append(out_wav)
        await asyncio.sleep(0.5)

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

        for idx, sc in enumerate(scenes, 1):
            dur = get_wav_duration(voice_files[idx - 1])
            html_content, sfx_events = build_motion_scene_html(sc, dur, theme)
            html_f = f"v{video_number}_scene_{idx}.html"
            with open(html_f, "w", encoding="utf-8") as f:
                f.write(html_content)

            ctx = await browser.new_context(
                viewport={"width": 1920, "height": 1080},
                record_video_dir=rec_dir,
                record_video_size={"width": 1920, "height": 1080}
            )
            page = await ctx.new_page()
            await page.goto(f"file://{os.path.abspath(html_f)}", wait_until="networkidle")
            await page.wait_for_timeout(int((dur + 0.30) * 1000))
            rec_path = await page.video.path()
            await ctx.close()

            mixed_wav = f"v{video_number}_mixed_{idx}.wav"
            mix_voice_and_sfx_clean(voice_files[idx - 1], sfx_events, mixed_wav)

            seg_out = f"v{video_number}_seg_{idx}.mp4"
            subprocess.run([
                "ffmpeg", "-y", "-i", rec_path, "-i", mixed_wav,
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

    print("🎉 আজকের ২টি প্রিমিয়াম মোশন গ্রাফিক্স ভিডিওই সম্পন্ন হয়েছে!")

if __name__ == "__main__":
    asyncio.run(main())
