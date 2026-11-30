import os
import re
import time
import json
import wave
import math
import base64
import struct
import asyncio
import requests
import subprocess
from google import genai
from google.genai import types
from playwright.async_api import async_playwright

# GitHub Secrets থেকে নিরাপদে API Key এবং Telegram তথ্য নেওয়া হচ্ছে
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "").strip()
TELEGRAM_BOT_TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN", "").strip()
TELEGRAM_CHAT_ID = os.environ.get("TELEGRAM_CHAT_ID", "").strip()

if not GEMINI_API_KEY or not TELEGRAM_BOT_TOKEN or not TELEGRAM_CHAT_ID:
    raise RuntimeError(
        "Error: GEMINI_API_KEY, TELEGRAM_BOT_TOKEN অথবা TELEGRAM_CHAT_ID পাওয়া যায়নি। "
        "দয়া করে GitHub Settings -> Secrets and variables -> Actions-এ ৩টি Secret সঠিকভাবে যুক্ত করুন।"
    )

HISTORY_FILE = "history.json"
SAMPLE_RATE = 24000
VOICE_NAME = "Iapetus"

# প্রিমিয়াম ডার্ক-নেভি ও চারকোল স্টুডিও গ্রেডিয়েন্ট থিম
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

# ৫০টি রিভিশন করা ভাইরাল টপিক (একটিও রিপিট হবে না)
VIRAL_REELS_TOPICS = [
    "ভিডিও কলে পরিচিত কারো মুখ নকল করা ডিপফেইক প্রতারণা মাত্র ১ সেকেন্ডে ধরার গোপন হ্যান্ড-ওয়েভ টেস্ট",
    "বাংলাদেশের চাকরির বাজারে আগামী ২ বছরে কেন এআই এক্সপার্ট ছাড়া ভালো চাকরি ও প্রমোশন পাওয়া অসম্ভব হয়ে যাবে",
    "হোটেল বা ট্রায়াল রুমে লুকানো গোপন ক্যামেরা আপনার সাধারণ ফোনের ক্যামেরা দিয়েই খুঁজে বের করার সহজ নিয়ম",
    "এআই দিয়ে বানানো ভুয়া ফটো চেনার ৪টি সূক্ষ্ম জায়গা যা খেয়াল করলে ১ সেকেন্ডেই আসল-নকল ধরা যায়",
    "সাধারণ স্মার্টফোনের ক্যামেরার প্রো মোডে এই ৩টি সেটিংস অন করলে দামি DSLR-এর মতো ব্যাকগ্রাউন্ড ব্লার ও ঝকঝকে ছবি উঠবে",
    "বাংলাদেশের প্রাইভেট, ব্যাংক ও কর্পোরেট চাকরিতে এখন কেন সাধারণ ডিগ্রির চেয়ে AI জানা প্রার্থীদের বেতন দ্বিগুণ",
    "আপনার অজান্তেই আপনার ফোনের সব কল ও মেসেজ অন্য নাম্বারে ফরোয়ার্ড হচ্ছে কি না তা *#21# কোড দিয়ে চেক ও বন্ধ করার নিয়ম",
    "ChatGPT-তে সাধারণ মানুষের মতো প্রশ্ন না করে এই ৩টি সিক্রেট প্রম্পট ব্যবহার করলে অফিসের ২ ঘণ্টার কাজ ৫ মিনিটে শেষ হবে",
    "ভবিষ্যতের ক্যারিয়ার কেন এআই ছাড়া কল্পনাও করা যাবে না এবং এখনই কোন ৩টি এআই স্কিল শিখলে চাকরির অভাব হবে না",
    "কোনো থার্ড-পার্টি অ্যাপ ছাড়াই ফোনের Notification History চালু করে হোয়াটসঅ্যাপের ডিলিট করা মেসেজ পড়ার গোপন নিয়ম",
    "Claude AI কেন ChatGPT-এর চেয়েও ভালো বাংলা লেখা, কোডিং এবং বড় পিডিএফ বিশ্লেষণ করতে পারে তার ৩টি দারুণ ব্যবহার",
    "ফোন পানিতে পড়ে গেলে চালের বস্তায় রাখা কেন মারাত্মক ভুল এবং সাউন্ড ফ্রিকোয়েন্সি দিয়ে পানি বের করার বৈজ্ঞানিক উপায়",
    "বাংলাদেশে বিশ্ববিদ্যালয়ের ছাত্রছাত্রীরা শুধু পাঠ্যবইয়ের পাশাপাশি কোন এআই টুলসগুলো শিখলে পাস করার আগেই চাকরি পাবে",
    "এআই ভয়েস ক্লোনিং কল চেনার ৩টি লক্ষণ এবং পরিবারকে প্রতারণা থেকে বাঁচাতে গোপন ফ্যামিলি কোডওয়ার্ড ব্যবহারের নিয়ম",
    "২ ঘণ্টার লম্বা ইউটিউব ভিডিও বা লেকচার না দেখে Gemini AI দিয়ে মাত্র ২ মিনিটে বাংলায় পুরো সারসংক্ষেপ বের করার ট্রিকস",
    "ফোনের ক্যামেরার Location Tags অন থাকলে আপনার তোলা প্রতিটি ছবির ভেতরে বাসার ঠিকানা সেভ থাকে, তা বন্ধ করার নিয়ম",
    "দেশের গার্মেন্টস, মার্কেটিং ও আইটি সেক্টরে এআই অটোমেশন জানা কর্মীদের চাহিদা কেন আকাশচুম্বী হচ্ছে",
    "ফোন চুরি হয়ে গেলে চোর যাতে কিছুতেই ফোন সুইচ অফ করতে বা সিম খুলতে না পারে তার ৩টি জরুরি লক স্ক্রিন সেটিংস",
    "খাতার পাতায় হাতে লেখা নোটের ছবি তুলে ChatGPT বা Gemini দিয়ে ১ ক্লিকে নির্ভুল কম্পিউটারে টাইপ করা টেক্সট বানানোর নিয়ম",
    "ফেসবুকে ভাইরাল হওয়া কোনো ছবি আসল নাকি এআই দিয়ে বানানো তা গুগলের About this image ও Reverse Search দিয়ে ধরার নিয়ম",
    "ফোনের ব্যাকগ্রাউন্ড থেকে রিসেন্ট অ্যাপ বারবার ক্লিয়ার করলে ব্যাটারি বাঁচে না বরং উল্টো চার্জ ও প্রসেসর নষ্ট হয়",
    "বাংলাদেশের চাকরির বাজারে ATS-ফ্রেন্ডলি প্রফেশনাল সিভি এবং কভার লেটার AI দিয়ে মাত্র ৩ মিনিটে বানানোর নিয়ম",
    "এয়ারপোর্ট বা শপিং মলের ফ্রি USB চার্জিং পোর্টে ফোন চার্জে দিলে কীভাবে ডেটা চুরি হয় ও বাঁচার সেটিংস",
    "রাস্তায় বা ফ্যানের নিচে মোবাইলে রেকর্ড করা অডিও ফ্রি Adobe Podcast AI দিয়ে দামি স্টুডিও মাইক্রোফোনের মতো পরিষ্কার করার উপায়",
    "ফোনের ক্যামেরা দিয়ে ইংরেজি বই, ওষুধের প্যাকেট বা সাইনবোর্ড Google Lens-এর মাধ্যমে লাইভ বাংলা অনুবাদ করার নিয়ম",
    "ডিপফেইক ভিডিওতে মানুষের চোখের পলক ও মুখের আলো খেয়াল করে কীভাবে নকল ভিডিও চিনবেন তার সহজ কৌশল",
    "অফিসের জটিল এক্সেল ফর্মুলা, ডাটা অ্যানালাইসিস ও প্রেজেন্টেশন স্লাইড Claude এবং ChatGPT দিয়ে ১ ক্লিকে তৈরির উপায়",
    "ফোনের ২০% থেকে ৮০% চার্জিং রুল মানলে কেন আপনার ফোনের ব্যাটারি হেলথ দ্বিগুণ সময় ভালো থাকে",
    "বাংলাদেশে ব্যাংক, মাল্টিন্যাশনাল ও কর্পোরেট চাকরির ইন্টারভিউয়ে ১০০% প্রস্তুতি নিতে AI মক ইন্টারভিউ ব্যবহারের কৌশল",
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
    "পুরনো সাদাকালো বা ফাটা পারিবারিক ছবি ফ্রি এআই টুলস দিয়ে ১ ক্লিকে ঝকঝকে রঙিন এইচডি ছবিতে রূপান্তর করার উপায়",
    "মোবাইল ইন্টারনেট বা ওয়াইফাই থাকা সত্ত্বেও নেট স্লো চললে ফোনের প্রাইভেট DNS ও নেটওয়ার্ক বুস্ট করার ৩টি গোপন সেটিংস",
    "বাংলাদেশের ফ্রি-ল্যান্সাররা ChatGPT, Gemini ও Claude একসাথে কাজে লাগিয়ে কীভাবে কম সময়ে দ্বিগুণ ক্লায়েন্টের কাজ করছেন",
    "ফোন হ্যাং বা স্লো হয়ে গেলে কোনো ছবি বা অ্যাপ ডিলিট না করে ডেভেলপার অপশনের ৩টি সেটিংস দিয়ে ফোন সুপার ফাস্ট করার উপায়",
    "ফোনের স্ক্রিনে হঠাৎ আসা বিরক্তিকর বিজ্ঞাপন ও পপ-আপ অ্যাডস কোনো অ্যাপ ছাড়াই চিরতরে বন্ধ করার অফিসিয়াল সেটিংস",
    "ইংরেজি দুর্বল হলেও ChatGPT-এর ভয়েস মোডকে ফ্রি ইংলিশ টিচার বানিয়ে প্রতিদিন ১০ মিনিটে ফ্লুয়েন্ট ইংরেজি শেখার উপায়",
    "আপনার অজান্তেই ফোনের মাইক্রোফোন ও ক্যামেরা চালু রেখে কোন অ্যাপ আপনার কথা শুনছে তা বের করে বন্ধ করার ৩টি নিয়ম",
    "আপনার জাতীয় পরিচয়পত্র দিয়ে অজান্তে কেউ সিম তুলেছে কি না তা চেক করার ও বন্ধ করার সরকারি কোড",
    "ফোনের স্টোরেজ ফুল হয়ে গেলে একটি ছবিও ডিলিট না করে ১০ থেকে ১৫ জিবি মেমোরি খালি করার ৩টি গোপন সেটিংস",
    "ছোট বা মাঝারি ব্যবসায় এআই টুলস কাজে লাগিয়ে কীভাবে কর্মী খরচ কমিয়ে ও কাস্টমার সার্ভিস উন্নত করে দ্বিগুণ লাভ করা যায়",
    "ফোনের গুগল কিবোর্ড বা জিবোর্ডের ৩টি গোপন ফিচার, বাংলায় লিখলে ইংরেজি হবে এবং টাইপিং স্পিড হবে দ্বিগুণ"
]

SVG_ICONS = {
    "pin": '<svg viewBox="0 0 24 24" width="46" height="46" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><line x1="12" y1="17" x2="12" y2="22"/><path d="M5 17h14v-1.76a2 2 0 0 0-1.11-1.79l-1.78-.9A2 2 0 0 1 15 10.76V6h1a2 2 0 0 0 0-4H8a2 2 0 0 0 0 4h1v4.76a2 2 0 0 1-1.11 1.79l-1.78.9A2 2 0 0 0 5 15.24Z"/></svg>',
    "lock": '<svg viewBox="0 0 24 24" width="46" height="46" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="11" width="18" height="11" rx="2" ry="2"/><path d="M7 11V7a5 5 0 0 1 10 0v4"/></svg>',
    "shield": '<svg viewBox="0 0 24 24" width="46" height="46" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/></svg>',
    "settings": '<svg viewBox="0 0 24 24" width="46" height="46" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="3"/><path d="M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 0 1-2.83 2.83l-.06-.06a1.65 1.65 0 0 0-1.82-.33 1.65 1.65 0 0 0-1 1.51V21a2 2 0 0 1-4 0v-.09A1.65 1.65 0 0 0 9 19.4a1.65 1.65 0 0 0-1.82.33l-.06.06a2 2 0 0 1-2.83-2.83l.06-.06a1.65 1.65 0 0 0 .33-1.82 1.65 1.65 0 0 0-1.51-1H3a2 2 0 0 1 0-4h.09A1.65 1.65 0 0 0 4.6 9a1.65 1.65 0 0 0-.33-1.82l-.06-.06a2 2 0 0 1 2.83-2.83l.06.06a1.65 1.65 0 0 0 1.82.33H9a1.65 1.65 0 0 0 1-1.51V3a2 2 0 0 1 4 0v.09a1.65 1.65 0 0 0 1 1.51 1.65 1.65 0 0 0 1.82-.33l.06-.06a2 2 0 0 1 2.83 2.83l-.06.06a1.65 1.65 0 0 0-.33 1.82V9a1.65 1.65 0 0 0 1.51 1H21a2 2 0 0 1 0 4h-.09a1.65 1.65 0 0 0-1.51 1z"/></svg>',
    "bolt": '<svg viewBox="0 0 24 24" width="46" height="46" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polygon points="13 2 3 14 12 14 11 22 21 10 12 10 13 2"/></svg>',
    "camera": '<svg viewBox="0 0 24 24" width="46" height="46" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M23 19a2 2 0 0 1-2 2H3a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h4l2-3h6l2 3h4a2 2 0 0 1 2 2z"/><circle cx="12" cy="13" r="4"/></svg>',
    "chat": '<svg viewBox="0 0 24 24" width="46" height="46" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/></svg>',
    "warning": '<svg viewBox="0 0 24 24" width="46" height="46" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M10.29 3.86L1.82 18a2 2 0 0 0 1.71 3h16.94a2 2 0 0 0 1.71-3L13.71 3.86a2 2 0 0 0-3.42 0z"/><line x1="12" y1="9" x2="12" y2="13"/><line x1="12" y1="17" x2="12.01" y2="17"/></svg>',
    "check": '<svg viewBox="0 0 24 24" width="30" height="30" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"><polyline points="20 6 9 17 4 12"/></svg>'
}

def get_icon(name):
    return SVG_ICONS.get(name, SVG_ICONS["settings"])

def load_history():
    if os.path.exists(HISTORY_FILE):
        with open(HISTORY_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
            if "used_full_topics" not in data:
                data["used_full_topics"] = []
            if "used_topics" not in data:
                data["used_topics"] = []
            return data
    return {"used_topics": [], "used_full_topics": []}

def save_history(history):
    history["used_topics"] = history["used_topics"][-300:]
    history["used_full_topics"] = history["used_full_topics"][-300:]
    with open(HISTORY_FILE, "w", encoding="utf-8") as f:
        json.dump(history, f, ensure_ascii=False, indent=2)

def pick_next_unique_topic(history):
    used = set(history.get("used_full_topics", []))
    for idx, t in enumerate(VIRAL_REELS_TOPICS):
        if t not in used:
            return t, idx
    history["used_full_topics"] = []
    return VIRAL_REELS_TOPICS[0], 0

def get_available_text_models(client):
    models_to_try = ['gemini-3.8-flash', 'gemini-3.6-flash', 'gemini-3.5-flash-lite']
    try:
        for m in client.models.list():
            m_name = m.name.replace("models/", "")
            if "gemini-3" in m_name and "flash" in m_name and "tts" not in m_name and "live" not in m_name and "image" not in m_name and "transcribe" not in m_name and m_name not in models_to_try:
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

def clean_spoken_text(text):
    t = text.replace("/", "").replace("*", "").strip()
    t = re.sub(r'^(?:বিট|Beat|সিন|Scene|ধাপ|Step)\s*[০-৯0-9]+\s*[:\-\.\)]\s*', '', t, flags=re.IGNORECASE)
    t = re.sub(r'^[০-৯0-9]+[\.\)]\s*', '', t)
    return t.strip()

def generate_with_retry(client, prompt, config, retries_per_round=3):
    models = get_available_text_models(client)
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
                print(f"Text model {model_name} failed (round {attempt+1}): {e}")
                continue
        wait_sec = 10 * (attempt + 1)
        print(f"⏳ সার্ভার ব্যস্ত আছে, {wait_sec} সেকেন্ড পর আবার চেষ্টা করা হচ্ছে...")
        time.sleep(wait_sec)
    raise Exception("All text models failed after retries")

# ================= ONLY 1 TTS CALL PER ENTIRE VIDEO (FREE TIER SAFE) =================
async def synthesize_full_video_audio(tts_client, scenes, video_number):
    scene_cleaned_beats = []
    scene_texts = []

    for sc in scenes:
        beats = sc.get("beats", [])
        cleaned = [clean_spoken_text(b) for b in beats if clean_spoken_text(b)]
        if not cleaned:
            cleaned = ["দেখুন সহজ সমাধান।"]
        scene_cleaned_beats.append(cleaned)
        scene_texts.append(" ".join(cleaned))

    full_script = "\n\n".join(scene_texts)
    raw_full_wav = f"v{video_number}_raw_full.wav"
    clean_full_wav = f"v{video_number}_clean_full.wav"

    style_direction = (
        "warm, grounded, steady medium-low pitch male voice, "
        "natural Bangladeshi conversational storytelling, clear and unhurried delivery"
    )
    tts_models = ["gemini-3.8-flash-tts", "gemini-3.8-flash-lite-tts"]
    tts_success = False

    for attempt in range(4):
        for tts_model in tts_models:
            try:
                response = tts_client.models.generate_content(
                    model=tts_model,
                    contents=[{
                        "role": "user",
                        "parts": [{
                            "text": full_script,
                            "speech_metadata": {"style": style_direction}
                        }]
                    }],
                    config={
                        "response_modalities": ["AUDIO"],
                        "speech_config": {
                            "voice_config": {"voice": VOICE_NAME}
                        }
                    }
                )
                part = response.candidates[0].content.parts[0]
                audio_data = part.inline_data.data
                if isinstance(audio_data, str):
                    audio_data = base64.b64decode(audio_data)

                if audio_data and len(audio_data) > 500:
                    if audio_data[:4] == b"RIFF":
                        with open(raw_full_wav, "wb") as f:
                            f.write(audio_data)
                    else:
                        with wave.open(raw_full_wav, "wb") as wf:
                            wf.setnchannels(1)
                            wf.setsampwidth(2)
                            wf.setframerate(SAMPLE_RATE)
                            wf.writeframes(audio_data)
                    tts_success = True
                    break
            except Exception as e:
                print(f"TTS {tts_model} failed (attempt {attempt+1}): {e}")
                continue
        if tts_success:
            break
        wait_sec = 15 * (attempt + 1)
        print(f"⏳ TTS লিমিট/সার্ভার ব্যস্ত, {wait_sec} সেকেন্ড অপেক্ষা করা হচ্ছে...")
        await asyncio.sleep(wait_sec)

    if not tts_success:
        raise RuntimeError("Gemini 3.8 TTS failed after retries.")

    subprocess.run([
        "ffmpeg", "-y", "-i", raw_full_wav,
        "-af", (
            "silenceremove=start_periods=1:start_silence=0.04:start_threshold=-45dB,"
            "highpass=f=65,equalizer=f=130:width_type=h:width=80:g=2.5,"
            "acompressor=threshold=-20dB:ratio=1.8:makeup=1.5dB"
        ),
        "-ar", str(SAMPLE_RATE), "-ac", "1", "-c:a", "pcm_s16le", clean_full_wav
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    with wave.open(clean_full_wav, "rb") as wf:
        total_frames = wf.getnframes()
        all_samples = list(struct.unpack(f"<{total_frames}h", wf.readframes(total_frames)))

    total_chars = sum(max(len(t), 1) for t in scene_texts)
    scene_audio_info = []
    acc_chars = 0

    for idx, (s_text, beats) in enumerate(zip(scene_texts, scene_cleaned_beats), 1):
        s_len = max(len(s_text), 1)
        start_sample = int((acc_chars / total_chars) * total_frames)
        acc_chars += s_len
        end_sample = total_frames if idx == len(scene_texts) else int((acc_chars / total_chars) * total_frames)

        slice_samples = all_samples[start_sample:end_sample]
        if len(slice_samples) < SAMPLE_RATE:
            slice_samples.extend([0] * (SAMPLE_RATE - len(slice_samples)))

        slice_wav = f"v{video_number}_voice_{idx}.wav"
        out_bytes = bytearray()
        for val in slice_samples:
            out_bytes.extend(struct.pack("<h", max(-32700, min(32700, val))))
        with wave.open(slice_wav, "wb") as wf:
            wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(SAMPLE_RATE)
            wf.writeframes(out_bytes)

        s_dur = len(slice_samples) / float(SAMPLE_RATE)
        b_total_chars = sum(max(len(b), 1) for b in beats)
        beat_starts = []
        b_acc = 0
        for b in beats:
            beat_starts.append(round((b_acc / b_total_chars) * s_dur, 3))
            b_acc += max(len(b), 1)

        scene_audio_info.append((slice_wav, beat_starts, s_dur))

    return scene_audio_info

def make_sfx_samples(kind):
    sr = SAMPLE_RATE
    out = []
    if kind == "whoosh":
        dur = 0.18
        for i in range(int(sr * dur)):
            t = i / sr
            env = math.sin(math.pi * t / dur) ** 1.6
            freq = 140 + 420 * (t / dur)
            val = env * (0.40 * math.sin(2 * math.pi * freq * t) + 0.22 * math.sin(2 * math.pi * (freq * 1.5) * t))
            out.append(int(max(-1, min(1, val)) * 9000))
    elif kind == "pop":
        dur = 0.06
        for i in range(int(sr * dur)):
            t = i / sr
            env = math.exp(-40 * t)
            freq = 440 + 520 * (t / dur)
            val = env * math.sin(2 * math.pi * freq * t)
            out.append(int(max(-1, min(1, val)) * 11000))
    elif kind == "click":
        dur = 0.045
        for i in range(int(sr * dur)):
            t = i / sr
            env = math.exp(-62 * t)
            val = env * (0.65 * math.sin(2 * math.pi * 1300 * t) + 0.35 * math.sin(2 * math.pi * 2600 * t))
            out.append(int(max(-1, min(1, val)) * 12000))
    elif kind == "ding":
        dur = 0.15
        for i in range(int(sr * dur)):
            t = i / sr
            env = math.exp(-18 * t)
            val = env * (0.55 * math.sin(2 * math.pi * 880 * t) + 0.35 * math.sin(2 * math.pi * 1320 * t))
            out.append(int(max(-1, min(1, val)) * 10000))
    return out

def mix_scene_sfx(voice_wav, beat_starts, sfx_kinds, out_wav):
    with wave.open(voice_wav, "rb") as wf:
        n_frames = wf.getnframes()
        combined = list(struct.unpack(f"<{n_frames}h", wf.readframes(n_frames)))

    sfx_events = [(0.02, "whoosh")]
    for idx, start_sec in enumerate(beat_starts):
        if idx < len(sfx_kinds) and sfx_kinds[idx]:
            sfx_events.append((start_sec + 0.02, sfx_kinds[idx]))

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

# ================= 1-TO-1 SYNCED STORYTELLING SCRIPT GENERATOR =================
def generate_story_script(client, history):
    topic, topic_idx = pick_next_unique_topic(history)
    past_str = ", ".join(history.get("used_topics", [])[-25:])

    prompt = f"""
    আজকের ফুল এইচডি (16:9) ভিডিওর বিষয়: "{topic}"।
    আগের পোস্ট: [{past_str}]

    তোমার কাজ হলো: একজন বন্ধুর মতো সহজ, আন্তরিক ও গল্প বলার ভঙ্গিতে একটি বিট-সিঙ্কড ভিডিও স্ক্রিপ্ট তৈরি করা।

    কঠোর নিয়মাবলি:
    ১. `beats` অ্যারের ভেতরে কখনোই "বিট ১:", "বিট ২:" বা কোনো নম্বর/লেবেল লিখবে না! সরাসরি প্রাকৃতিক বাংলা বাক্য লিখবে।
    ২. ১-টু-১ সিঙ্ক নিয়ম:
       - সিন ১ (`story_hook`) এ `beats[1]`-এ যে কথা বলবে, `pills[0]`-এ হুবহু সেই মূল কথাটা থাকবে। `beats[2]`-এ যা বলবে, `pills[1]`-এ হুবহু সেটাই থাকবে। `beats[3]`-এ সমাধানের আশ্বাস দেবে এবং `pills[2]`-এ সেই সমাধানের কথা (সবুজ রঙে) থাকবে।
       - `step_demo` সিনগুলোতে `beats[0]` = `checklist[0]`, `beats[1]` = `checklist[1]`, `beats[2]` = `checklist[2]` (সুইচ অন করা), এবং `beats[3]` = ফলাফল!
    ৩. কোনো বইয়ের ভাষা চলবে না। বন্ধুর মতো সহজ কথ্য বাংলায় গল্প বলো। প্রতিটি বিট ৯ থেকে ১৪ শব্দের মধ্যে রাখবে।
    ৪. `phone_header` এ কেবল একটি বাস্তব অ্যাপের নাম লিখবে।
    ৫. "এটা কি শুধুই... নাকি...?" ধরনের বাক্য বা এম-ড্যাশ ব্যবহার করবে না। শুধুমাত্র `fb_caption`-এ সংবেদনশীল শব্দে '/' দেবে। ভিডিওর ভেতরের টেক্সটে '/' দেবে না।

    JSON ফরম্যাট (ঠিক ৭টি দৃশ্য):
    {{
      "topic_title": "সংক্ষিপ্ত শিরোনাম",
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
          "phone_header": "Settings",
          "phone_items": ["আইটেম ১", "আইটেম ২", "আইটেম ৩", "আইটেম ৪"],
          "pills": ["beats[1]-এর মূল কথা (৩-৪ শব্দ)", "beats[2]-এর মূল কথা (৩-৪ শব্দ)", "beats[3]-এর সমাধান (৩-৪ শব্দ)"],
          "beats": [
            "প্রথম হুক বাক্য...",
            "দ্বিতীয় বাক্য (pills[0] এর সাথে হুবহু মিল)...",
            "তৃতীয় বাক্য (pills[1] এর সাথে হুবহু মিল)...",
            "চতুর্থ সমাধানের আশ্বাস (pills[2] এর সাথে হুবহু মিল)..."
          ]
        }},
        {{
          "layout": "visual_meter",
          "heading": "কেন এটি এত জরুরি?",
          "meter_label_1": "সাধারণ অবস্থা",
          "meter_pct_1": 85,
          "meter_label_2": "সঠিক নিয়মের পর",
          "meter_pct_2": 100,
          "stamp_text": "৯৯% মানুষই জানেন না!",
          "beats": ["প্রথম বাক্য...", "দ্বিতীয় বাক্য...", "তৃতীয় বাক্য..."]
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
          "beats": ["প্রথম বাক্য...", "দ্বিতীয় বাক্য (কার্ড ১)...", "তৃতীয় বাক্য (কার্ড ২)...", "চতুর্থ বাক্য (কার্ড ৩)..."]
        }},
        {{
          "layout": "step_demo",
          "step_badge": "১ নম্বর",
          "step_title": "১ম সেটিংসের নাম",
          "phone_title": "Settings",
          "checklist": ["ধাপ ১", "ধাপ ২", "ধাপ ৩"],
          "phone_rows": ["প্রথম মেনু", "দ্বিতীয় মেনু", "টার্গেট সুইচ"],
          "target_row": 2,
          "beats": ["ধাপ ১ এর কথা...", "ধাপ ২ এর কথা...", "ধাপ ৩ সুইচ অন করার কথা...", "ফলাফলের কথা..."]
        }},
        {{
          "layout": "step_demo",
          "step_badge": "২ নম্বর",
          "step_title": "২য় সেটিংসের নাম",
          "phone_title": "Privacy",
          "checklist": ["ধাপ ১", "ধাপ ২", "ধাপ ৩"],
          "phone_rows": ["অপশন ১", "টার্গেট সুইচ", "অপশন ৩"],
          "target_row": 1,
          "beats": ["ধাপ ১ এর কথা...", "ধাপ ২ এর কথা...", "ধাপ ৩ সুইচ অন করার কথা...", "ফলাফলের কথা..."]
        }},
        {{
          "layout": "step_demo",
          "step_badge": "৩ নম্বর",
          "step_title": "৩য় সেটিংসের নাম",
          "phone_title": "Advanced",
          "checklist": ["ধাপ ১", "ধাপ ২", "ধাপ ৩"],
          "phone_rows": ["টার্গেট সুইচ", "অপশন ২", "অপশন ৩"],
          "target_row": 0,
          "beats": ["ধাপ ১ এর কথা...", "ধাপ ২ এর কথা...", "ধাপ ৩ সুইচ অন করার কথা...", "ফলাফলের কথা..."]
        }},
        {{
          "layout": "smart_outro",
          "heading": "এই ৩টির মধ্যে কোনটা আপনার আগে জানা ছিল?",
          "summary_pills": ["১০০% অফিশিয়াল", "কোনো অ্যাপ ছাড়াই", "এখনই ট্রাই করুন"],
          "cta_pill": "কমেন্টে জানান এবং ভিডিওটি শেয়ার করুন",
          "beats": [
            "দেখলেন তো, কোনো বাড়তি অ্যাপ ছাড়াই কাজটা কত সহজ!",
            "এই তিনটার মধ্যে কোনটা আপনার আগে থেকেই জানা ছিল, কমেন্টে অবশ্যই জানাবেন।",
            "আর ভিডিওটা কাজের মনে হলে শেয়ার করে বন্ধুদেরও জানার সুযোগ করে দিন।"
          ]
        }}
      ]
    }}
    """

    config = types.GenerateContentConfig(response_mime_type="application/json", temperature=0.75)
    data = generate_with_retry(client, prompt, config)
    return data, topic, topic_idx

def format_hl(text, hl, color):
    text = text.replace("/", "")
    hl = (hl or "").replace("/", "")
    if hl and hl in text:
        return text.replace(hl, f'<span style="color:{color};">{hl}</span>')
    return text

# ================= LARGE MOBILE-READABLE & SNAPPY BEAT-SYNCED RENDERER =================
def build_beat_synced_scene_html(scene, beat_starts, total_dur, theme):
    layout = scene.get("layout", "story_hook")
    bs = list(beat_starts)
    while len(bs) < 4:
        bs.append(round(bs[-1] + 2.0, 2) if bs else 0.2)

    b0 = max(0, int(bs[0] * 1000) - 100)
    b1 = max(100, int(bs[1] * 1000) - 200)
    b2 = max(200, int(bs[2] * 1000) - 200)
    b3 = max(300, int(bs[3] * 1000) - 200)

    base_css = f"""
        @import url('https://fonts.googleapis.com/css2?family=Hind+Siliguri:wght@500;600;700&display=swap');
        * {{ box-sizing: border-box; margin: 0; padding: 0; }}
        body {{
            width: 1920px; height: 1080px;
            background: {theme['bg']};
            font-family: 'Hind Siliguri', 'Noto Sans Bengali', sans-serif;
            color: #f8fafc; overflow: hidden;
            padding: 55px 75px;
            display: flex; flex-direction: column; justify-content: center;
            position: relative;
        }}
        .ambient-orb {{
            position: absolute; width: 780px; height: 780px; border-radius: 50%;
            background: radial-gradient(circle, {theme['accent_soft']} 0%, transparent 70%);
            top: -120px; left: -100px; pointer-events: none;
        }}
        .glass {{
            background: rgba(255, 255, 255, 0.06);
            border: 2.5px solid rgba(255, 255, 255, 0.16);
            backdrop-filter: blur(12px);
            border-radius: 26px;
            transition: all 0.28s cubic-bezier(0.22, 1, 0.36, 1);
        }}
        .reveal {{
            opacity: 0; transform: translateY(22px) scale(0.97);
            transition: all 0.28s cubic-bezier(0.22, 1, 0.36, 1);
        }}
        .reveal.show {{ opacity: 1; transform: translateY(0) scale(1); }}

        .step-card {{
            opacity: 0; transform: translateX(-24px);
            transition: all 0.28s cubic-bezier(0.22, 1, 0.36, 1);
        }}
        .step-card.active {{
            opacity: 1; transform: translateX(0) scale(1.02);
            border-color: {theme['hl_color']} !important;
            background: rgba(255, 255, 255, 0.12) !important;
            box-shadow: 0 14px 38px rgba(0,0,0,0.5);
        }}
        .step-card.done {{
            opacity: 0.65; transform: translateX(0) scale(0.99);
            border-color: rgba(16, 185, 129, 0.5) !important;
        }}
        .step-card.done .step-badge-circle {{
            background: {theme['green']} !important; color: #052e16 !important;
        }}

        .phone-frame {{
            width: 580px; height: 910px;
            background: #0c0e18;
            border: 10px solid rgba(255, 255, 255, 0.18);
            border-radius: 58px; padding: 32px 28px;
            display: flex; flex-direction: column;
            box-shadow: 0 35px 90px rgba(0,0,0,0.8), 0 0 70px {theme['accent_soft']};
            position: relative;
        }}
        .p-row {{
            padding: 28px 26px; border-radius: 22px;
            display: flex; justify-content: space-between; align-items: center;
            font-size: 36px; font-weight: 700;
            background: rgba(255,255,255,0.06); border: 2.5px solid rgba(255,255,255,0.1);
            transition: all 0.25s ease;
            position: relative;
        }}
        .p-row.lit {{
            background: rgba(16,185,129,0.22); border-color: {theme['green']};
            transform: scale(1.03);
        }}
        .sw-track {{
            width: 82px; height: 46px; border-radius: 26px; padding: 5px;
            background: #334155; transition: background 0.25s ease; flex-shrink: 0;
        }}
        .sw-knob {{
            width: 36px; height: 36px; border-radius: 50%; background: #fff;
            transition: transform 0.25s cubic-bezier(0.34, 1.56, 0.64, 1);
        }}
        .sw-track.on {{ background: {theme['green']}; }}
        .sw-track.on .sw-knob {{ transform: translateX(36px); }}

        .tap-dot {{
            position: absolute; right: 28px; top: 20px;
            width: 56px; height: 56px; border-radius: 50%;
            background: rgba(253, 224, 71, 0.88); border: 4px solid #fff;
            opacity: 0; transform: scale(1.5);
            transition: all 0.25s ease; pointer-events: none;
        }}
        .tap-dot.tapping {{
            opacity: 1; transform: scale(0.85);
            box-shadow: 0 0 0 24px rgba(253, 224, 71, 0.35);
        }}

        .bar-fill {{
            height: 100%; width: 0%; border-radius: 16px;
            transition: width 0.85s cubic-bezier(0.22, 1, 0.36, 1);
        }}
        .stamp {{
            opacity: 0; transform: scale(2.0) rotate(-8deg);
            transition: all 0.3s cubic-bezier(0.22, 1, 0.36, 1);
        }}
        .stamp.slam {{ opacity: 1; transform: scale(1) rotate(-4deg); }}
    """

    js_timeline = ""

    if layout == "story_hook":
        pills = scene.get("pills", ["পিল ১", "পিল ২", "পিল ৩"])
        while len(pills) < 3:
            pills.append("গুরুত্বপূর্ণ সমাধান")
        p_items = scene.get("phone_items", ["পার্সোনাল ছবি", "হোয়াটসঅ্যাপ চ্যাট", "ব্যাংকিং অ্যাপ", "গোপন ফাইল"])
        while len(p_items) < 4:
            p_items.append("সিস্টেম ফাইল")

        colors = ["#f43f5e", "#38bdf8", "#f59e0b", "#10b981"]
        rows = "".join([
            f'<div id="pr{i}" class="p-row" style="margin-bottom:20px;"><div style="display:flex;align-items:center;gap:18px;"><div style="width:20px;height:20px;border-radius:50%;background:{colors[i]};flex-shrink:0;"></div><span>{p_items[i].replace("/", "")}</span></div><span style="color:#64748b;">›</span></div>'
            for i in range(4)
        ])

        body_html = f"""
        <div style="display:flex;align-items:center;justify-content:space-between;gap:65px;z-index:2;">
            <div style="flex:1.25;display:flex;flex-direction:column;gap:30px;">
                <div id="h0" class="reveal" style="font-size:82px;font-weight:700;line-height:1.18;">
                    {format_hl(scene.get('heading', ''), scene.get('highlight_word', ''), theme['hl_color'])}
                </div>
                <div id="p1" class="glass reveal" style="padding:26px 40px;font-size:48px;font-weight:700;width:fit-content;">{pills[0].replace('/', '')}</div>
                <div id="p2" class="glass reveal" style="padding:26px 40px;font-size:48px;font-weight:700;width:fit-content;">{pills[1].replace('/', '')}</div>
                <div id="p3" class="reveal" style="padding:26px 42px;font-size:48px;font-weight:700;width:fit-content;border-radius:26px;background:rgba(16,185,129,0.22);border:3px solid {theme['green']};color:#6ee7b7;">✓ {pills[2].replace('/', '')}</div>
            </div>
            <div class="phone-frame">
                <div style="width:140px;height:24px;background:#000;border-radius:14px;margin:0 auto 26px auto;"></div>
                <div style="font-size:38px;font-weight:700;color:{theme['accent']};margin-bottom:28px;padding-bottom:14px;border-bottom:2px solid rgba(255,255,255,0.14);">{scene.get('phone_header', 'Settings').replace('/', '')}</div>
                {rows}
            </div>
        </div>"""

        js_timeline = f"""
        setTimeout(() => document.getElementById('h0').classList.add('show'), {b0});
        setTimeout(() => {{ document.getElementById('p1').classList.add('show'); document.getElementById('pr0').classList.add('lit'); }}, {b1});
        setTimeout(() => {{ document.getElementById('p2').classList.add('show'); document.getElementById('pr0').classList.remove('lit'); document.getElementById('pr1').classList.add('lit'); }}, {b2});
        setTimeout(() => {{ document.getElementById('p3').classList.add('show'); document.getElementById('pr1').classList.remove('lit'); document.getElementById('pr2').classList.add('lit'); }}, {b3});
        """

    elif layout == "visual_meter":
        p1 = min(max(int(scene.get("meter_pct_1", 85)), 20), 100)
        p2 = min(max(int(scene.get("meter_pct_2", 100)), 20), 100)
        body_html = f"""
        <div style="display:flex;flex-direction:column;align-items:center;justify-content:center;gap:48px;z-index:2;width:100%;">
            <div id="mh" class="reveal" style="font-size:84px;font-weight:700;text-align:center;">{scene.get('heading', '').replace('/', '')}</div>
            <div class="glass" style="width:1480px;padding:54px 64px;display:flex;flex-direction:column;gap:42px;">
                <div>
                    <div style="display:flex;justify-content:space-between;font-size:44px;font-weight:700;margin-bottom:16px;">
                        <span>{scene.get('meter_label_1', 'সাধারণ অবস্থা').replace('/', '')}</span><span style="color:{theme['red']};">{p1}%</span>
                    </div>
                    <div style="height:44px;background:rgba(255,255,255,0.1);border-radius:16px;overflow:hidden;">
                        <div id="bf1" class="bar-fill" style="background:linear-gradient(90deg, #e11d48, #fb7185);"></div>
                    </div>
                </div>
                <div>
                    <div style="display:flex;justify-content:space-between;font-size:44px;font-weight:700;margin-bottom:16px;">
                        <span>{scene.get('meter_label_2', 'সঠিক সেটিংসের পর').replace('/', '')}</span><span style="color:{theme['green']};">{p2}%</span>
                    </div>
                    <div style="height:44px;background:rgba(255,255,255,0.1);border-radius:16px;overflow:hidden;">
                        <div id="bf2" class="bar-fill" style="background:linear-gradient(90deg, #059669, #34d399);"></div>
                    </div>
                </div>
            </div>
            <div id="mst" class="stamp" style="padding:22px 58px;border:5px solid {theme['red']};border-radius:20px;font-size:56px;font-weight:700;color:{theme['red']};">
                {scene.get('stamp_text', '৯৯% মানুষই জানেন না!').replace('/', '')}
            </div>
        </div>"""

        js_timeline = f"""
        setTimeout(() => document.getElementById('mh').classList.add('show'), {b0});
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
            <div id="tc{i}" class="glass reveal" style="flex:1;padding:60px 38px;display:flex;flex-direction:column;align-items:center;text-align:center;gap:32px;border-color:rgba(167,139,250,0.35);">
                <div style="width:116px;height:116px;border-radius:50%;background:{theme['accent_soft']};border:3px solid {theme['accent']};display:flex;align-items:center;justify-content:center;color:{theme['accent']};">
                    {get_icon(c.get('icon', 'settings'))}
                </div>
                <div style="font-size:48px;font-weight:700;line-height:1.25;">{c.get('title', '').replace('/', '')}</div>
            </div>"""

        body_html = f"""
        <div style="display:flex;flex-direction:column;align-items:center;gap:52px;z-index:2;">
            <div id="th" class="reveal" style="font-size:78px;font-weight:700;text-align:center;">
                {format_hl(scene.get('heading', ''), scene.get('highlight_word', ''), theme['accent'])}
            </div>
            <div style="display:flex;gap:38px;width:100%;">{cards_html}</div>
            <div id="tbot" class="reveal" style="padding:22px 56px;border-radius:50px;background:{theme['green']};color:#052e16;font-size:44px;font-weight:700;">
                ✓ {scene.get('bottom_pill', 'শতভাগ অফিশিয়াল ও নিরাপদ').replace('/', '')}
            </div>
        </div>"""

        js_timeline = f"""
        setTimeout(() => document.getElementById('th').classList.add('show'), {b0});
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
            <div id="sc{i}" class="glass step-card" style="padding:30px 36px;display:flex;align-items:center;gap:26px;font-size:46px;font-weight:700;">
                <div id="sb{i}" class="step-badge-circle" style="width:60px;height:60px;border-radius:50%;background:{theme['accent_soft']};border:3px solid {theme['accent']};color:#fff;display:flex;align-items:center;justify-content:center;font-size:32px;font-weight:700;flex-shrink:0;">{i+1}</div>
                <span>{st.replace('/', '')}</span>
            </div>"""

        p_rows_html = ""
        for i, r in enumerate(rows[:3]):
            is_t = (i == t_row)
            sw = f'<div id="sw_t" class="sw-track"><div class="sw-knob"></div></div>' if is_t else '<span style="color:#64748b;font-size:38px;">›</span>'
            tap = '<div id="tap_t" class="tap-dot"></div>' if is_t else ''
            p_rows_html += f'<div id="pr_{i}" class="p-row" style="margin-bottom:22px;"><span>{r.replace("/", "")}</span>{sw}{tap}</div>'

        body_html = f"""
        <div style="display:flex;flex-direction:column;gap:36px;height:100%;justify-content:center;z-index:2;">
            <div style="display:flex;align-items:center;gap:22px;">
                <span style="background:{theme['green']};color:#052e16;padding:12px 34px;border-radius:16px;font-size:40px;font-weight:700;">{scene.get('step_badge', '১ নম্বর').replace('/', '')}</span>
                <span class="glass" style="padding:12px 36px;font-size:42px;font-weight:700;">{scene.get('step_title', '').replace('/', '')}</span>
            </div>
            <div style="display:flex;align-items:center;justify-content:space-between;gap:65px;">
                <div style="flex:1.25;display:flex;flex-direction:column;gap:26px;">
                    {steps_html}
                    <div id="done_pill" class="reveal" style="padding:20px 38px;border-radius:20px;background:rgba(16,185,129,0.2);border:3px solid {theme['green']};color:#6ee7b7;font-size:40px;font-weight:700;width:fit-content;">
                        ✓ সেটিংস সফলভাবে চালু হয়েছে
                    </div>
                </div>
                <div class="phone-frame" style="height:770px;">
                    <div style="font-size:38px;font-weight:700;color:{theme['accent']};margin-bottom:28px;padding-bottom:14px;border-bottom:2px solid rgba(255,255,255,0.14);">← {scene.get('phone_title', 'Settings').replace('/', '')}</div>
                    <div>{p_rows_html}</div>
                </div>
            </div>
        </div>"""

        check_svg = get_icon("check").replace("'", "\\'")
        js_timeline = f"""
        setTimeout(() => {{
            document.getElementById('sc0').classList.add('active');
            document.getElementById('pr_0').classList.add('lit');
        }}, {b0});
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
            }}, 260);
        }}, {b2});
        setTimeout(() => {{
            document.getElementById('sc2').classList.remove('active');
            document.getElementById('sc2').classList.add('done');
            document.getElementById('sb2').innerHTML = '{check_svg}';
            document.getElementById('done_pill').classList.add('show');
        }}, {b3});
        """

    else:
        spills = scene.get("summary_pills", ["১০০% অফিশিয়াল", "কোনো অ্যাপ ছাড়াই", "এখনই ট্রাই করুন"])
        while len(spills) < 3:
            spills.append("নিরাপদ")
        body_html = f"""
        <div style="display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;gap:48px;z-index:2;">
            <div style="display:flex;gap:26px;">
                <div id="sp0" class="glass reveal" style="padding:18px 38px;font-size:38px;font-weight:700;border-color:{theme['green']};color:#6ee7b7;">✓ {spills[0].replace('/', '')}</div>
                <div id="sp1" class="glass reveal" style="padding:18px 38px;font-size:38px;font-weight:700;border-color:{theme['accent']};color:#e2e8f0;">✓ {spills[1].replace('/', '')}</div>
                <div id="sp2" class="glass reveal" style="padding:18px 38px;font-size:38px;font-weight:700;border-color:{theme['hl_color']};color:{theme['hl_color']};">✓ {spills[2].replace('/', '')}</div>
            </div>
            <div id="oh" class="reveal" style="font-size:84px;font-weight:700;line-height:1.22;max-width:1520px;">
                {scene.get('heading', 'এই ৩টির মধ্যে কোনটা আপনার আগে জানা ছিল?').replace('/', '')}
            </div>
            <div id="octa" class="reveal" style="padding:26px 64px;border-radius:50px;background:{theme['hl_color']};color:#0f172a;font-size:46px;font-weight:700;">
                {scene.get('cta_pill', 'কমেন্টে জানান এবং ভিডিওটি শেয়ার করুন').replace('/', '')}
            </div>
        </div>"""

        js_timeline = f"""
        setTimeout(() => {{ document.getElementById('sp0').classList.add('show'); document.getElementById('sp1').classList.add('show'); document.getElementById('sp2').classList.add('show'); }}, {b0});
        setTimeout(() => document.getElementById('oh').classList.add('show'), {b1});
        setTimeout(() => document.getElementById('octa').classList.add('show'), {b2});
        """

    return f"""<!DOCTYPE html><html><head><meta charset='UTF-8'><style>{base_css}</style></head>
    <body>
        <div class="ambient-orb"></div>
        {body_html}
        <script>{js_timeline}</script>
    </body></html>"""

def build_thumbnail_html(data, theme):
    icon_svg = get_icon(data.get("thumb_icon_name", "shield"))
    return f"""<!DOCTYPE html><html><head><meta charset='UTF-8'>
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Hind+Siliguri:wght@600;700&display=swap');
        *{{box-sizing:border-box;margin:0;padding:0;}}
        body{{width:1920px;height:1080px;background:{theme['bg']};font-family:'Hind Siliguri',sans-serif;color:#fff;padding:100px 120px;display:flex;align-items:center;justify-content:space-between;gap:80px;overflow:hidden;}}
    </style></head>
    <body>
        <div style="flex:1.35;display:flex;flex-direction:column;align-items:flex-start;gap:32px;">
            <div style="background:{theme['red']};padding:14px 38px;border-radius:16px;font-size:42px;font-weight:700;">{data.get('thumb_top_tag', '৩টি official settings').replace('/', '')}</div>
            <div style="font-size:118px;font-weight:700;line-height:1.12;">
                <div>{data.get('thumb_line_1', 'এখনই দেখুন').replace('/', '')}</div>
                <div style="color:{theme['hl_color']};">{data.get('thumb_line_2', 'গোপন সেটিংস!').replace('/', '')}</div>
            </div>
            <div style="background:{theme['green']};color:#052e16;padding:16px 42px;border-radius:18px;font-size:44px;font-weight:700;">✓ {data.get('thumb_sub_pill', 'কোনো অ্যাপ ছাড়াই').replace('/', '')}</div>
        </div>
        <div style="width:500px;height:700px;background:rgba(255,255,255,0.04);border:4px solid {theme['accent']};border-radius:50px;display:flex;align-items:center;justify-content:center;box-shadow:0 0 80px {theme['accent_soft']};">
            <div style="transform:scale(4.2);color:{theme['accent']};">{icon_svg}</div>
        </div>
    </body></html>"""

async def run_single_video(history, video_number):
    print(f"\n🎬 মাত্র ১টি TTS কলে সম্পূর্ণ ভিডিও #{video_number} তৈরি হচ্ছে...")
    text_client = genai.Client(api_key=GEMINI_API_KEY)
    tts_client = genai.Client(api_key=GEMINI_API_KEY, http_options={"api_version": "v1beta"})

    data, used_topic_str, topic_idx = generate_story_script(text_client, history)
    scenes = data["scenes"]
    theme = COLOR_THEMES[topic_idx % len(COLOR_THEMES)]

    # পুরো ভিডিওর জন্য মাত্র ১ বার TTS API কল
    scene_audio_info = await synthesize_full_video_audio(tts_client, scenes, video_number)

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

        for s_idx, (sc, (raw_scene_wav, beat_starts, total_dur)) in enumerate(zip(scenes, scene_audio_info), 1):
            layout = sc.get("layout", "story_hook")
            if layout == "step_demo":
                sfx_kinds = ["pop", "pop", "click", "ding"]
            elif layout == "visual_meter":
                sfx_kinds = ["", "pop", "ding"]
            else:
                sfx_kinds = ["", "pop", "pop", "ding"]

            scene_wav = f"v{video_number}_scene_{s_idx}.wav"
            mix_scene_sfx(raw_scene_wav, beat_starts, sfx_kinds, scene_wav)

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
    history["used_full_topics"].append(used_topic_str)
    save_history(history)
    print(f"✅ ভিডিও #{video_number} সফলভাবে টেলিগ্রামে পাঠানো হয়েছে!")

async def main():
    history = load_history()

    await run_single_video(history, 1)
    print("⏳ ২য় ভিডিও তৈরির আগে ১০ সেকেন্ড বিরতি...")
    await asyncio.sleep(10)
    await run_single_video(history, 2)

    print("🎉 আজকের ২টি ভিডিওই সম্পন্ন হয়েছে!")

if __name__ == "__main__":
    asyncio.run(main())
