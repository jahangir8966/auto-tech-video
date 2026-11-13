import os
import re
import json
import wave
import math
import struct
import asyncio
import requests
import subprocess
from google import genai
from google.genai import types
import edge_tts
from playwright.async_api import async_playwright

GEMINI_API_KEY = "AQ.Ab8RN6IPEYrK9gvGVL18GI7P-H8DjQZcKDo1qSvwRHlaWA80Zg"
TELEGRAM_BOT_TOKEN = "9244326114:AAHkfrSYV8icxghUmiGmXK3bYWuNnAU1Ucc"
TELEGRAM_CHAT_ID = "5582076880"

HISTORY_FILE = "history.json"

# ৬টি উজ্জ্বল ও প্রিমিয়াম কালার থিম (প্রতি ভিডিওতে অটোমেটিক নতুন কালার থিম আসবে)
COLOR_THEMES = [
    {
        "name": "Cyber Cyan & Blue",
        "bg": "radial-gradient(circle at 20% 20%, #0ea5e9 0%, #1e3a8a 42%, #090d1e 95%)",
        "card_bg": "rgba(15, 23, 42, 0.82)",
        "card_border": "#38bdf8",
        "primary": "#00f2fe",
        "btn_bg": "linear-gradient(135deg, #0284c7, #2563eb)",
        "hl_color": "#fde047",
        "danger": "#ff2a5f",
        "glow": "rgba(56, 189, 248, 0.55)"
    },
    {
        "name": "Royal Purple & Magenta",
        "bg": "radial-gradient(circle at 20% 20%, #a855f7 0%, #4c1d95 45%, #0f0720 95%)",
        "card_bg": "rgba(28, 12, 54, 0.82)",
        "card_border": "#e879f9",
        "primary": "#f472b6",
        "btn_bg": "linear-gradient(135deg, #9333ea, #db2777)",
        "hl_color": "#fde047",
        "danger": "#ff3366",
        "glow": "rgba(232, 121, 249, 0.55)"
    },
    {
        "name": "Emerald Neon & Teal",
        "bg": "radial-gradient(circle at 20% 20%, #10b981 0%, #064e3b 45%, #041311 95%)",
        "card_bg": "rgba(6, 36, 30, 0.84)",
        "card_border": "#34d399",
        "primary": "#2dd4bf",
        "btn_bg": "linear-gradient(135deg, #059669, #0d9488)",
        "hl_color": "#fef08a",
        "danger": "#fb7185",
        "glow": "rgba(52, 211, 153, 0.55)"
    },
    {
        "name": "Crimson Sunset & Gold",
        "bg": "radial-gradient(circle at 20% 20%, #f43f5e 0%, #7f1d1d 45%, #180609 95%)",
        "card_bg": "rgba(45, 10, 20, 0.84)",
        "card_border": "#fb923c",
        "primary": "#fbbf24",
        "btn_bg": "linear-gradient(135deg, #ea580c, #e11d48)",
        "hl_color": "#38bdf8",
        "danger": "#facc15",
        "glow": "rgba(251, 146, 60, 0.55)"
    },
    {
        "name": "Electric Indigo & Coral",
        "bg": "radial-gradient(circle at 20% 20%, #6366f1 0%, #312e81 45%, #090919 95%)",
        "card_bg": "rgba(23, 21, 58, 0.84)",
        "card_border": "#818cf8",
        "primary": "#38bdf8",
        "btn_bg": "linear-gradient(135deg, #4f46e5, #0284c7)",
        "hl_color": "#fbbf24",
        "danger": "#fb7185",
        "glow": "rgba(129, 140, 248, 0.55)"
    },
    {
        "name": "Deep Ocean & Neon Lime",
        "bg": "radial-gradient(circle at 20% 20%, #0284c7 0%, #0f172a 50%, #020617 95%)",
        "card_bg": "rgba(15, 29, 58, 0.85)",
        "card_border": "#22d3ee",
        "primary": "#a3e635",
        "btn_bg": "linear-gradient(135deg, #0891b2, #16a34a)",
        "hl_color": "#a3e635",
        "danger": "#f43f5e",
        "glow": "rgba(34, 211, 238, 0.55)"
    }
]

# সম্পূর্ণ ১০০টি ইউনিক হাই-ভোল্টেজ আইডিয়া (একটিও দ্বিতীয়বার আসবে না)
TOPICS_100 = [
    "এআই দিয়ে আপনার হুবহু কণ্ঠ ক্লোন করে পরিবারকে ফোন দিয়ে বিপদের কথা বলে বিকাশ, নগদ বা রকেটে টাকা হাতিয়ে নেওয়ার নতুন ফাঁদ ও বাঁচার ৩টি সেটিংস",
    "ফোন কেনার সময় কোম্পানির লুকিয়ে রাখা ৩টি ক্যামেরা সেটিংস যা অন করলে সাধারণ ফোনেই ডিএসএলআর ও সিনেম্যাটিক ভিডিও তোলা যায়",
    "অপরিচিত বা বিদেশি নম্বর থেকে কল এবং হোয়াটসঅ্যাপ ও মেসেজে লটারি বা বিকাশের ভুয়া লিংক পাঠিয়ে একাউন্ট ফাঁকা করার ফাঁদ ও তা বন্ধের ৩টি অফিসিয়াল সেটিংস",
    "ফোনের চার্জ দ্রুত শেষ হয়ে যাওয়ার আসল কারণ এবং ব্যাকগ্রাউন্ডে ব্যাটারি নষ্ট করা ৩টি গোপন সেটিংস বন্ধ করার নিয়ম",
    "ফেসবুকে আপলোড করা সাধারণ ছবি থেকে এআই ডিপফেক প্রযুক্তি দিয়ে ভুয়া ভিডিও বানিয়ে ব্ল্যাকমেইল করার ফাঁদ ও প্রোফাইল সুরক্ষার ৩টি সেটিংস",
    "ফোন হ্যাং বা স্লো হয়ে গেলে কোনো অ্যাপ বা ছবি ডিলিট না করে ডেভেলপার অপশনের ৩টি সেটিংস দিয়ে ফোন সুপার ফাস্ট করার উপায়",
    "হোয়াটসঅ্যাপ বা মেসেঞ্জারে অপরিচিত নাম্বার থেকে ৫ সেকেন্ড কথা বলে ভয়েস স্যাম্পল চুরি করে এআই দিয়ে ব্যাংক ও বিকাশ হ্যাক করার ফাঁদ",
    "আপনার ফোনের মাইক্রোফোন ও ক্যামেরা গোপনে চালু রেখে কোন কোন অ্যাপ আপনার সব কথা শুনছে তা বের করা ও পারমিশন বন্ধ করার ৩টি নিয়ম",
    "পরিচিত বন্ধু বা প্রবাসীর মুখ হুবহু নকল করে এআই লাইভ ভিডিও কলের মাধ্যমে জরুরি বিপদের কথা বলে টাকা হাতিয়ে নেওয়ার কৌশল ও বাঁচার উপায়",
    "মোবাইল ইন্টারনেট বা ওয়াইফাই থাকা সত্ত্বেও নেট স্লো চললে ফোনের ভেতরের গোপন ডিএনএস ও নেটওয়ার্ক বুস্ট করার ৩টি সেটিংস",
    "ফ্রি এআই ফটো এডিটর বা কার্টুন অ্যাভাটার বানানোর অ্যাপের আড়ালে আপনার ফোনের পুরো গ্যালারি ও ব্যক্তিগত ছবি চুরি হওয়ার ভয়াবহতা ও প্রতিকার",
    "ফোন চুরি বা হারিয়ে গেলে চোর যাতে কিছুতেই ফোন সুইচ অফ করতে বা সিম খুলতে না পারে তার ৩টি জরুরি লক স্ক্রিন সিকিউরিটি সেটিংস",
    "এআই পাসওয়ার্ড ক্র্যাকার দিয়ে কয়েক সেকেন্ডে আপনার ফেসবুক, জিমেইল ও বিকাশ পিন অনুমান করে একাউন্ট হ্যাক করার কৌশল ও টু-স্টেপ নিরাপত্তা",
    "আপনার অজান্তেই আপনার ফোনের সব কল ও মেসেজ অন্য কারো নাম্বারে ফরোয়ার্ড হচ্ছে কি না তা চেক করার ও বন্ধ করার ৩টি গোপন কোড",
    "এআই দিয়ে হুবহু ব্যাংক বা বিকাশ-নগদ কাস্টমার কেয়ারের কণ্ঠে রোবটিক কল করে ওটিপি ও পিন হাতিয়ে নেওয়ার নতুন জালিয়াতি ও সুরক্ষা সেটিংস",
    "হোয়াটসঅ্যাপ ও মেসেঞ্জারে ছবি বা ভিডিও পাঠালে ঘোলা হয়ে যাওয়া বন্ধ করে অরিজিনাল এইচডি কোয়ালিটিতে পাঠানোর ৩টি গোপন সেটিংস",
    "চাকরির ইন্টারভিউ বা কুরিয়ার সার্ভিসের নামে ভুয়া কল করে এআই ভয়েস ও ফেস ভেরিফিকেশন ডেটা চুরি করে আপনার নামে লোন নেওয়ার ফাঁদ",
    "ফোনের স্ক্রিনে হঠাৎ আসা বিরক্তিকর বিজ্ঞাপন ও পপ-আপ অ্যাডস চিরতরে বন্ধ করার প্রাইভেট ডিএনএস ও ব্রাউজার সেটিংস",
    "সোশ্যাল মিডিয়ায় প্রিয় মানুষের কণ্ঠ ও ছবি এআই দিয়ে নকল করে আবেগকে কাজে লাগিয়ে পরিবারের কাছ থেকে অর্থ হাতিয়ে নেওয়ার সাইবার ফাঁদ",
    "একটি ছবি বা ফাইল ডিলিট না করেও ফোনের ফুল হয়ে যাওয়া স্টোরেজ বা মেমোরি ১০ থেকে ১৫ জিবি পর্যন্ত খালি করার ৩টি গোপন ট্রিকস",
    "স্মার্টফোনের লক স্ক্রিনে এআই ভয়েস অ্যাসিস্ট্যান্ট চালু থাকলে কীভাবে চোর ফোন আনলক না করেই ওটিপি ও মেসেজ পড়ে ফেলতে পারে",
    "পুরাতন বা সেকেন্ড হ্যান্ড ফোন কেনার আগে ডিসপ্লে, ব্যাটারি ও সেন্সর আসল না নকল তা ১ মিনিটে চেক করার ৩টি সিক্রেট কোড",
    "এআই চ্যাটবট বা ওয়েবসাইটে নিজের অফিসের বা ব্যক্তিগত ডকুমেন্ট ও ছবি দিলে সেগুলো কীভাবে ডার্ক ওয়েবে ফাঁস হয়ে যায়",
    "আপনার জিমেইল বা ফেসবুক আইডি অন্য কোনো কম্পিউটার বা ফোনে গোপনে লগইন করা আছে কি না তা চেক করে লগআউট করার ৩টি ধাপ",
    "অনলাইনে এআই জেনারেটেড ভুয়া ডাক্তার বা সেলিব্রিটির ভিডিও দেখে প্রতারিত হয়ে ভুয়া বিনিয়োগ বা স্ক্যামে টাকা হারানোর ফাঁদ",
    "ফ্রি পাবলিক ওয়াইফাই বা শপিং মলের চার্জিং স্টেশনে ফোন চার্জে দিলেই কীভাবে ডেটা চুরি হয় এবং ইউএসবি ডেটা ব্লক করার সেটিংস",
    "আপনার ফোনের কীবোর্ড অ্যাপ ব্যবহার করে এআই স্পাইওয়্যারের মাধ্যমে আপনার প্রতিটি পাসওয়ার্ড ও টাইপিং রেকর্ড করে হ্যাকারদের কাছে পাঠানো",
    "গুগল এবং ফেসবুক আপনার প্রতি মুহূর্তের চলাফেরা ও লোকেশন হিস্টোরি রেকর্ড করছে, এটি চিরতরে বন্ধ করার ৩টি প্রাইভেসি সেটিংস",
    "এআই দিয়ে ভুয়া কণ্ঠ তৈরি করে কিডন্যাপ বা মিথ্যা পুলিশি গ্রেপ্তারের ভয় দেখিয়ে অভিভাবকদের কাছ থেকে তাৎক্ষণিক টাকা আদায়",
    "রাতে ফোন ব্যবহার করলে চোখের ক্ষতি ও ঘুমের সমস্যা রোধ করার জন্য ডিসপ্লের লুকানো এক্সট্রা ডিম ও আই শিল্ড সেটিংস",
    "হোয়াটসঅ্যাপে স্ক্রিন শেয়ারিং অপশন চালু করিয়ে এআই প্রতারকদের মাধ্যমে আপনার ব্যাংক অ্যাপ ও ওটিপি সরাসরি দেখে ফেলার নতুন ফাঁদ",
    "ফোনে কোনো গোপন স্পাই অ্যাপ বা ভাইরাস লুকিয়ে আছে কি না তা প্লে প্রোটেক্ট ও হিডেন অ্যাপ লিস্ট থেকে খুঁজে ডিলিট করার নিয়ম",
    "এআই দিয়ে আপনার সোশ্যাল মিডিয়ার অ্যাক্টিভিটি বিশ্লেষণ করে ঠিক কোন সময়ে আপনি দুর্বল থাকেন তা জেনে সাইবার অ্যাটাক করা",
    "মোবাইল ডেটা বা এমবি অস্বাভাবিক দ্রুত শেষ হয়ে গেলে ডেটা সেভার ও ব্যাকগ্রাউন্ড ডেটা লিমিট করার ৩টি জাদুকরী সেটিংস",
    "ভুয়া এআই ভয়েস নোট পাঠিয়ে মেসেঞ্জারে বন্ধুর বিপদের কথা বলে তাৎক্ষণিক বিকাশ বা নগদে টাকা ধার চাওয়ার নতুন প্রতারণা",
    "ফোনের স্পিকারে পানি বা ধুলো ঢুকে সাউন্ড কমে গেলে কোনো মেকানিক ছাড়াই ক্লিয়ার সাউন্ড ফিরিয়ে আনার ও অডিও বুস্ট করার সেটিংস",
    "এআই ফেস রিকগনিশন হ্যাক করে আপনার থ্রিডি ছবি দিয়ে ফোনের ফেস লক ও ব্যাংকিং অ্যাপ খুলে ফেলার ঝুঁকি ও বাঁচার উপায়",
    "অপরিচিত নাম্বার থেকে আসা স্প্যাম কল ও রোবটিক প্রমোশনাল কল অটোমেটিক ব্লক করার অ্যান্ড্রয়েড সেটিংস",
    "এআই দিয়ে ভুয়া চাকরির নিয়োগপত্র ও ওয়েবসাইট বানিয়ে রেজিস্ট্রেশন ফি এর নামে শিক্ষিত তরুণদের কাছ থেকে টাকা হাতিয়ে নেওয়া",
    "ফোনের পাওয়ার বাটন নষ্ট হয়ে গেলে বা কাজ না করলে স্ক্রিনে ডাবল ট্যাপ করে ফোন অন-অফ করার সহজ সেটিংস",
    "টেলিগ্রাম বা হোয়াটসঅ্যাপে এআই ট্রেডিং বটের লোভ দেখিয়ে প্রথমে অল্প লাভ দিয়ে পরে লাখ টাকা আত্মসাৎ করার ফাঁদ",
    "আপনার ফোনের ক্যামেরা দিয়ে তোলা প্রতিটি ছবির ভেতরে আপনার বাসার সঠিক জিপিএস লোকেশন লুকানো থাকে, তা বন্ধ করার নিয়ম",
    "এআই ভয়েস ক্লোনিং থেকে নিজের পরিবারকে বাঁচাতে পরিবারের সবার মধ্যে একটি গোপন ফ্যামিলি কোডওয়ার্ড সেট করার কৌশল",
    "একই ফোনে কোনো থার্ড পার্টি অ্যাপ ছাড়াই অফিসিয়াল সেটিংস দিয়ে দুটি হোয়াটসঅ্যাপ ও দুটি ফেসবুক চালানোর নিয়ম",
    "এআই দিয়ে তৈরি ভুয়া ই-কমার্স পেইজ ও ডিপফেক রিভিউ ভিডিও দেখে অর্ডার করে অগ্রিম ডেলিভারি চার্জ হারানোর ফাঁদ",
    "ফোন পানিতে পড়ে গেলে সাথে সাথে যা করা নিষেধ এবং শর্ট সার্কিট থেকে ফোন বাঁচানোর সঠিক বৈজ্ঞানিক উপায়",
    "আপনার ইমেইলে আসা এআই জেনারেটেড ভুয়া ব্যাংক স্টেটমেন্ট বা ট্যাক্স নোটিশের পিডিএফ ওপেন করলেই ফোন হ্যাক হওয়ার ঝুঁকি",
    "হোয়াটসঅ্যাপের ব্যক্তিগত চ্যাট অন্য কেউ যাতে ফোন হাতে পেলেও পড়তে না পারে সেজন্য ফিঙ্গারপ্রিন্ট চ্যাট লক করার নিয়ম",
    "এআই ভয়েস চেঞ্জার ব্যবহার করে মেয়েদের কণ্ঠে কথা বলে প্রেমের ফাঁদে ফেলে ভিডিও কল রেকর্ড করে ব্ল্যাকমেইল করার চক্র",
    "ফোনের ব্যাটারি হেলথ দীর্ঘদিন ১০০% ভালো রাখতে চার্জিং লিমিট ৮০ বা ৮৫ শতাংশে অটোমেটিক থামিয়ে দেওয়ার সেটিংস",
    "সোশ্যাল মিডিয়ায় বিভিন্ন মজার কুইজ বা এআই দিয়ে নিজের ভবিষ্যৎ চেহারা দেখার লিংকে ক্লিক করে নিজের বায়োমেট্রিক ডেটা চুরি হওয়া",
    "জরুরি মুহূর্তে বা বিপদে পড়লে পকেটে থাকা অবস্থাতেই পাওয়ার বাটনে ৩ বার চাপ দিয়ে পরিবারের কাছে লাইভ লোকেশন পাঠানোর এসওএস সেটিংস",
    "এআই দিয়ে আপনার পুরনো ভয়েস মেসেজগুলো জোড়া লাগিয়ে আপনার নামে মিথ্যা অডিও ক্লিপ তৈরি করে সামাজিকভাবে ফাঁসানোর চেষ্টা",
    "গুগল ক্রোম ব্রাউজারে সেভ করে রাখা আপনার সব গোপন পাসওয়ার্ড অন্য কেউ যাতে দেখতে না পারে তার বায়োমেট্রিক লক সেটিংস",
    "কুরিয়ার ডেলিভারি বয়ের ছদ্মবেশে কল করে পার্সেল ক্যানসেল করার ওটিপি চেয়ে আপনার এআই ভয়েস পারমিশন ও একাউন্ট হ্যাক করা",
    "ফোনের স্ক্রিন অন্য কারো টিভি বা ফোনে গোপনে কাস্ট বা শেয়ার হচ্ছে কি না তা চেক করা ও স্ক্রিন মিররিং বন্ধ করার সেটিংস",
    "এআই দিয়ে তৈরি ভুয়া লটারি বা সরকারি অনুদানের মেসেজ পাঠিয়ে লিংকে ক্লিক করিয়ে বিকাশ বা নগদ পিন চুরি করার কৌশল",
    "পুরাতন ফোন বিক্রি করার আগে সাধারণ ফ্যাক্টরি রিসেট করলেও কীভাবে ডেটা রিকভারি অ্যাপ দিয়ে আপনার ছবি ফিরিয়ে আনা যায় ও তার সমাধান",
    "এআই স্মার্ট গ্লাস বা গোপন পেন ক্যামেরার সাহায্যে জনসমাগমে আপনার ফোনের পিন ও পাসওয়ার্ড দূর থেকে রেকর্ড করে ফেলার ঝুঁকি",
    "ফোনের র‍্যাম কম থাকলে ইন্টারনাল স্টোরেজ ব্যবহার করে ভার্চুয়াল র‍্যাম বাড়িয়ে গেম ও অ্যাপ ফাস্ট করার সেটিংস",
    "এআই ভয়েস বট দিয়ে একসাথে হাজার হাজার নাম্বারে মিসড কল বা ওয়ান-রিং কল দিয়ে কলব্যাক করিয়ে ফোনের ব্যালেন্স কেটে নেওয়ার ফাঁদ",
    "আপনার নাম্বার দিয়ে খোলা হোয়াটসঅ্যাপ অন্য কেউ নিজের ফোনে লিংকড ডিভাইস হিসেবে লুকিয়ে চালাচ্ছে কি না তা চেক করার নিয়ম",
    "ফেসবুক রিলস বা টিকটকে এআই দিয়ে তৈরি ভুয়া ইসলামিক বা মানবিক সাহায্যের ভিডিও দেখিয়ে প্রতারক চক্রের টাকা সংগ্রহ",
    "ফোনের টাচ স্ক্রিন ঠিকমতো কাজ না করলে বা স্লো রেসপন্স করলে টাচ সেনসিটিভিটি ও পয়েন্টার স্পিড বাড়ানোর গোপন সেটিংস",
    "এআই দিয়ে ওয়েবসাইট ক্লোন করে আসল ব্যাংক বা পেমেন্ট গেটওয়ের মতো হুবহু নকল পেইজ বানিয়ে কার্ড ও পিন চুরি",
    "অ্যান্ড্রয়েড ফোনে ডিলিট হয়ে যাওয়া জরুরি ছবি বা নম্বর কোনো কম্পিউটার ছাড়াই ট্র্যাশ ফোল্ডার ও গুগল ব্যাকআপ থেকে ফিরিয়ে আনার নিয়ম",
    "আপনার বাচ্চার হাতে থাকা ফোনে ইউটিউব ও গেমের ভেতরে এআই অ্যালগরিদমের মাধ্যমে কীভাবে ক্ষতিকর কন্টেন্ট ও স্ক্যাম লিংক পাঠানো হয়",
    "বাচ্চাদের হাতে ফোন দেওয়ার আগে ফোনের অ্যাপ পিনিং ও প্যারেন্টাল কন্ট্রোল অন করে অন্য অ্যাপে যাওয়া লক করার সেটিংস",
    "এআই দিয়ে ভুয়া মেট্রোরেল পাস, বিমানের টিকিট বা হোটেল বুকিংয়ের ওয়েবসাইট বানিয়ে ভ্রমণকারীদের টাকা আত্মসাৎ করার ফাঁদ",
    "ফোনের ওয়াইফাই রাউটারে আপনার অজান্তে প্রতিবেশী বা অন্য কেউ কানেক্ট হয়ে স্পিড কমিয়ে দিচ্ছে কি না তা ফোন থেকেই চেক ও ব্লক করা",
    "আপনার ফোনের ক্লিপবোর্ডে কপি করা পাসওয়ার্ড বা ব্যাংক একাউন্ট নাম্বার থার্ড পার্টি অ্যাপ কীভাবে গোপনে পড়ে ফেলে ও তার প্রতিকার",
    "অপরিচিত জায়গায় বা রুমে লুকানো গোপন ক্যামেরা আপনার ফোনের ক্যামেরা ও ওয়াইফাই স্ক্যানার দিয়ে খুঁজে বের করার ট্রিকস",
    "এআই দিয়ে আপনার সই বা ডিজিটাল সিগনেচার ছবি থেকে কপি করে ভুয়া চুক্তিপত্র বা ব্যাংকের চেক জালিয়াতি করার নতুন ঝুঁকি",
    "ফেসবুক ও ইউটিউবে ভিডিও দেখার সময় অটো-প্লে বন্ধ করে এবং ডেটা সেভার অন করে মাসের অর্ধেক এমবি বাঁচানোর সেটিংস",
    "সোশ্যাল মিডিয়ায় আপনার লোকেশন ট্যাগ ও চেক-ইন দেখে এআই ট্র্যাকারদের মাধ্যমে আপনার বাসা খালি থাকার সময় চুরি বা ডাকাতির ঝুঁকি",
    "ফোনের নোটিফিকেশন বারে আসা মেসেজ কেউ ডিলিট করে দিলেও কোনো অ্যাপ ছাড়া নোটিফিকেশন হিস্টোরি অন করে সেই মেসেজ পড়ার নিয়ম",
    "এআই দিয়ে ভুয়া কাস্টমস অফিসার বা এয়ারপোর্ট পুলিশের কণ্ঠে কল করে বিদেশ থেকে পার্সেল আসার লোভ দেখিয়ে টাকা হাতিয়ে নেওয়া",
    "ফোনের ক্যামেরা লেন্সের ভেতরে ময়লা না থাকলেও ছবি ঘোলা আসার মূল কারণ এবং ক্যামেরা ক্যাশ ও সেটিংস রিসেট করার নিয়ম",
    "বিনামূল্যে প্রিমিয়াম অ্যাপ বা মুভি ডাউনলোডের নামে এআই জেনারেটেড ম্যালওয়্যার ও ক্রিপ্টো মাইনার আপনার ফোনে ইনস্টল হয়ে যাওয়া",
    "এক ফোন থেকে অন্য ফোনে ইন্টারনেট ছাড়াই কয়েক সেকেন্ডে বড় ভিডিও ও ফাইল পাঠানোর কুইক শেয়ার সেটিংস",
    "এআই দিয়ে ভুয়া খবরের পোর্টাল ও টিভি চ্যানেলের লোগো বসিয়ে ডিপফেক নিউজ তৈরি করে সাধারণ মানুষকে বিভ্রান্ত ও প্রতারিত করা",
    "আপনার জাতীয় পরিচয়পত্র দিয়ে কয়টি সিম তোলা হয়েছে এবং অপরিচিত কেউ আপনার নামে সিম চালালে তা বন্ধ করার সরকারি কোড",
    "অনলাইন শপিংয়ে ক্যাশ অন ডেলিভারির পরও কিউআর কোড স্ক্যান করার নামে এআই ফিশিং পেইজে নিয়ে বিকাশ একাউন্ট খালি করা",
    "ফোনের নেটওয়ার্ক সিগন্যাল বারবার চলে গেলে বা কথা কেটে গেলে প্রিফার্ড নেটওয়ার্ক টাইপ ও ভিওএলটিই চালু করার সেটিংস",
    "এআই রিজিউমি বা সিভি তৈরির অপরিচিত ওয়েবসাইটে নিজের ফোন নাম্বার, ঠিকানা ও এনআইডি দিলে কীভাবে আইডেন্টিটি থেফট ঘটে",
    "আপনার ফোনের গুগল একাউন্ট দিয়ে কোন কোন থার্ড পার্টি অ্যাপে লগইন করেছেন তা চেক করে অপ্রয়োজনীয় অ্যাপের অ্যাক্সেস বাতিল করা",
    "এআই ভয়েস মেসেজ ব্যবহার করে বস বা অফিসের ঊর্ধ্বতন কর্মকর্তার গলায় জরুরি ফান্ড ট্রান্সফারের নির্দেশ দিয়ে কর্পোরেট প্রতারণা",
    "ফোনের হোম স্ক্রিনে অ্যাপ আইকনগুলো লুকিয়ে রাখার এবং প্রাইভেট সেফ ফোল্ডারে ব্যক্তিগত ছবি ও ডকুমেন্ট লক করার অফিসিয়াল নিয়ম",
    "আপনার ফোনের ব্লুটুথ সবসময় অন থাকলে ভিড়ের মধ্যে হ্যাকাররা কীভাবে ব্লুবোর্ন অ্যাটাকের মাধ্যমে ফোনের ডেটা চুরি করতে পারে",
    "কল রেকর্ড করার সময় অপর পাশের মানুষকে রোবটিক কণ্ঠে জানিয়ে দেওয়া বন্ধ করে নীরবে জরুরি কল রেকর্ড করার সেটিংস",
    "এআই দিয়ে তৈরি ভুয়া ফ্রিল্যান্সিং ও ডাটা এন্ট্রির কাজের অফার দিয়ে সিকিউরিটি ডিপোজিটের নামে টাকা হাতিয়ে নেওয়ার নতুন কৌশল",
    "ফোনের ব্রাইটনেস কমানোর পরও ব্যাটারি ড্রেইন হলে ডার্ক মোড ও অ্যাডাপ্টিভ রিফ্রেশ রেট সেটিংস সঠিক নিয়মে চালু করা",
    "বিদ্যুৎ বিল বা গ্যাস বিল বকেয়া থাকার ভুয়া এআই অটোমেটেড কল করে সংযোগ বিচ্ছিন্ন করার ভয় দেখিয়ে তাৎক্ষণিক পেমেন্ট নেওয়া",
    "হোয়াটসঅ্যাপে অপরিচিত কেউ আপনাকে বিভিন্ন প্রতারক গ্রুপে বারবার অ্যাড করা চিরতরে বন্ধ করার প্রাইভেসি সেটিংস",
    "এআই ফটো এনহ্যান্সার বা ঝাপসা ছবি পরিষ্কার করার অ্যাপে পরিবারের ছবি দিলে সেগুলো কীভাবে অ্যাডাল্ট সাইটে বা বিজ্ঞাপনে ব্যবহৃত হয়",
    "ফোন চার্জে দিলে অস্বাভাবিক গরম হয়ে যাওয়া বন্ধ করতে ফাস্ট চার্জিং কন্ট্রোল ও ব্যাকগ্রাউন্ড প্রসেস লিমিট করার সেটিংস",
    "সোশ্যাল মিডিয়ায় ভুয়া বাসা ভাড়া বা কম দামে আইফোন বিক্রির এআই জেনারেটেড ছবি দেখিয়ে বুকিং মানি হাতিয়ে নেওয়ার ফাঁদ",
    "গুগল ফটোজে আপনার ব্যক্তিগত ছবিগুলো অটোমেটিক ক্লাউডে আপলোড হয়ে স্টোরেজ ফুল হওয়া ও ফাঁস হওয়ার ঝুঁকি বন্ধ করার সেটিংস",
    "এআই কণ্ঠস্বর ও ডিপফেক ভিডিওর যুগে কোনো অডিও বা ভিডিও আসল নাকি এআই দিয়ে বানানো তা খালি চোখে চেনার ৫টি লক্ষণ",
    "মাসে অন্তত একবার ফোনের যে ৩টি সিকিউরিটি চেকআপ ও রিস্টার্ট সেটিংস করলে আপনার ফোন কখনোই হ্যাক বা স্লো হবে না"
]

def load_history():
    if os.path.exists(HISTORY_FILE):
        with open(HISTORY_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
            if "used_indices" not in data:
                # আগে ব্যবহৃত ইনডেক্সগুলো রিকভার করা যাতে কখনো রিপিট না হয়
                last_idx = data.get("last_index", -1)
                data["used_indices"] = list(range(last_idx + 1)) if last_idx >= 0 else []
            return data
    return {"used_topics": [], "used_indices": [], "last_index": -1}

def save_history(history):
    history["used_topics"] = history["used_topics"][-300:]
    with open(HISTORY_FILE, "w", encoding="utf-8") as f:
        json.dump(history, f, ensure_ascii=False, indent=2)

# ================= 6 DISTINCT SOUND EFFECTS GENERATOR =================
def generate_sfx_files():
    sr = 44100
    
    # 1. WHOOSH SFX (স্লাইড ট্রানজিশন সাউন্ড)
    with wave.open("sfx_whoosh.wav", "w") as wf:
        wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(sr)
        frames = bytearray()
        dur = 0.28
        for i in range(int(sr * dur)):
            t = i / sr
            env = math.sin(math.pi * t / dur) ** 1.6
            freq = 160 + 520 * (t / dur)
            val = env * (0.4 * math.sin(2 * math.pi * freq * t) + 0.2 * math.sin(2 * math.pi * (freq * 1.6) * t))
            frames.extend(struct.pack('<h', int(max(-1, min(1, val)) * 11000)))
        wf.writeframes(frames)

    # 2. SOFT POP SFX (কার্ড ভেসে ওঠার সাউন্ড)
    with wave.open("sfx_pop.wav", "w") as wf:
        wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(sr)
        frames = bytearray()
        dur = 0.08
        for i in range(int(sr * dur)):
            t = i / sr
            env = math.exp(-38 * t)
            freq = 360 + 580 * (t / dur)
            val = env * math.sin(2 * math.pi * freq * t)
            frames.extend(struct.pack('<h', int(max(-1, min(1, val)) * 12000)))
        wf.writeframes(frames)

    # 3. CRISP CLICK SFX (বাটন চাপার সাউন্ড)
    with wave.open("sfx_click.wav", "w") as wf:
        wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(sr)
        frames = bytearray()
        dur = 0.06
        for i in range(int(sr * dur)):
            t = i / sr
            env = math.exp(-60 * t)
            val = env * (0.6 * math.sin(2 * math.pi * 1250 * t) + 0.4 * math.sin(2 * math.pi * 2600 * t))
            frames.extend(struct.pack('<h', int(max(-1, min(1, val)) * 13000)))
        wf.writeframes(frames)

    # 4. CHIME / DING SFX (সুইচ অন বা সাকসেস সাউন্ড)
    with wave.open("sfx_chime.wav", "w") as wf:
        wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(sr)
        frames = bytearray()
        dur = 0.35
        for i in range(int(sr * dur)):
            t = i / sr
            env = math.exp(-9 * t)
            val = env * (0.6 * math.sin(2 * math.pi * 1046.5 * t) + 0.4 * math.sin(2 * math.pi * 1567.98 * t))
            frames.extend(struct.pack('<h', int(max(-1, min(1, val)) * 11500)))
        wf.writeframes(frames)

    # 5. DIGITAL BLIP SFX (স্টেপ হাইলাইট সাউন্ড)
    with wave.open("sfx_blip.wav", "w") as wf:
        wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(sr)
        frames = bytearray()
        dur = 0.09
        for i in range(int(sr * dur)):
            t = i / sr
            env = math.exp(-30 * t)
            freq = 660 if t < 0.045 else 880
            val = env * math.sin(2 * math.pi * freq * t)
            frames.extend(struct.pack('<h', int(max(-1, min(1, val)) * 11000)))
        wf.writeframes(frames)

    # 6. ALERT / THUD SFX (স্ট্যাম্প বা ওয়ার্নিং সাউন্ড)
    with wave.open("sfx_alert.wav", "w") as wf:
        wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(sr)
        frames = bytearray()
        dur = 0.30
        for i in range(int(sr * dur)):
            t = i / sr
            env = math.exp(-12 * t)
            val = env * (0.65 * math.sin(2 * math.pi * 92 * t) + 0.35 * math.sin(2 * math.pi * 184 * t))
            frames.extend(struct.pack('<h', int(max(-1, min(1, val)) * 14000)))
        wf.writeframes(frames)

# ================= UNIVERSAL 10-SCENE DYNAMIC GENERATOR =================
def generate_content(history):
    client = genai.Client(api_key=GEMINI_API_KEY)
    
    used_indices = history.get("used_indices", [])
    if len(used_indices) >= len(TOPICS_100):
        used_indices = []

    # যে টপিক আগে কখনো পোস্ট হয়নি সেটি সিলেক্ট করা
    next_idx = 0
    for i in range(len(TOPICS_100)):
        if i not in used_indices:
            next_idx = i
            break

    selected_category = TOPICS_100[next_idx]
    used_topics = history.get("used_topics", [])
    past_topics_str = ", ".join(used_topics[-40:]) if used_topics else "কোনোটিই না"

    prompt = f"""
    আজকের মূল বিষয়: "{selected_category}"।
    আগের ব্যবহৃত পোস্ট (এগুলোর সাথে যেন একদমই না মেলে): [{past_topics_str}]

    তোমার কাজ হলো আজকের বিষয়ের ওপর প্রায় ২ মিনিটের একটি চরম তথ্যপূর্ণ, স্ট্যান্ডার্ড মোশন-ইনফোগ্রাফিক ভিডিওর জন্য ১০টি দৃশ্যের (10 scenes) ভিজ্যুয়াল ডেটা এবং প্রাণবন্ত ভয়েসওভার তৈরি করা।

    কঠোর নিয়মাবলি:
    ১. কোনো ভূমিকা ছাড়া সরাসরি দর্শকের সাথে কথা বলার মতো শক্তিশালী হুক দিয়ে শুরু করবে।
    ২. "এটা কি শুধুই... নাকি...?" ধরনের বাক্য বা এম-ড্যাশ (—) একদমই ব্যবহার করবে না।
    ৩. শুধুমাত্র `fb_caption` এ সংবেদনশীল শব্দে '/' ব্যবহার করবে (যেমন: প্র/তা/র/ণা, বি/কা/শ, ন/গ/দ, হ্যা/ক, ক্লো/ন, ফাঁ/দ)। কিন্তু `scenes` এর ভেতরে কোথাও কোনো '/' চিহ্ন দেবে না।
    ৪. `narration` লেখার সময় বানান শতভাগ শুদ্ধ রাখবে (যেমন: 'অপশন' লিখবে, কখনোই 'অপোশন' লিখবে না)।

    অবশ্যই নিচের ১০টি দৃশ্যের কাঠামো মেনে JSON আউটপুট দেবে:
    {{
      "topic_title": "টপিকের নাম",
      "fb_caption": "ফেসবুক পোস্টের ক্যাপশন (শক্তিশালী হুক + 1️⃣, 2️⃣, 3️⃣ সেটিংস → চিহ্নসহ + 📤 বোনাস + কমেন্ট করার আহ্বান + হ্যাশট্যাগ)।",
      "scenes": [
        {{
          "layout": "hook_problem",
          "heading": "প্রথম দৃশ্যের আকর্ষণীয় হেডলাইন (৪-৬ শব্দের মধ্যে)",
          "highlight_word": "হেডলাইনের যে শব্দটি হাইলাইট হবে",
          "theme_icon": "📞 বা 📸 বা 🔋 বা 🚀 বা 🔒 (টপিকের সাথে মানানসই ১টি ইমোজি)",
          "phone_top_label": "Incoming Call / Camera Mode / System Alert",
          "phone_main_title": "Unknown Caller / Low Quality / Battery Drain",
          "phone_sub_text": "+ *** *** **** বা ফোনের মূল সমস্যা সংক্ষেপে",
          "pop_cards": [
            {{"tag": "সমস্যা ১ / সতর্কতা", "title": "প্রথম পপ-আপ কার্ডের মূল লেখা", "sub": "নিচের লাল সতর্কবার্তা"}},
            {{"tag": "সমস্যা ২ / ঝুঁকি", "title": "দ্বিতীয় পপ-আপ কার্ডের মূল লেখা", "sub": "নিচের লাল সতর্কবার্তা"}}
          ],
          "pill_badge": "ভয়ংকর ফাঁদ! / আসল কারণ!",
          "narration": "প্রথম দৃশ্যের প্রাণবন্ত ভয়েসওভার (২৫-৩৫ শব্দ, সব শুদ্ধ বাংলা উচ্চারণে, কোনো স্ল্যাশ ছাড়া)।"
        }},
        {{
          "layout": "impact_meter",
          "heading": "ফলাফল বা ক্ষতির হেডলাইন",
          "highlight_word": "হাইলাইট শব্দ",
          "meters": [
            {{"label": "১ম মিটারের নাম (যেমন: বিকাশ / Video Quality)", "status": "ফাঁকা! / ঘোলা!"}},
            {{"label": "২য় মিটারের নাম (যেমন: নগদ / Frame Rate)", "status": "ঝুঁকিতে! / ডাউন!"}},
            {{"label": "৩য় মিটারের নাম (যেমন: Bank Account / Battery)", "status": "হ্যাকড! / ড্রেইন!"}}
          ],
          "stamp_text": "একদম ফাঁকা! / মারাত্মক ক্ষতি!",
          "right_box_icon": "🕵️‍♂️ বা ⚠️ বা 📱",
          "right_box_title": "ডান পাশের বক্সের নাম (যেমন: AI Hacker / Default Mode)",
          "narration": "দ্বিতীয় দৃশ্যের ভয়েসওভার (২৫-৩৫ শব্দ)।"
        }},
        {{
          "layout": "shield_intro",
          "heading": "ফোনের ভেতরেই ৩টি official settings",
          "highlight_word": "৩টি",
          "left_tag": "বাম পাশের সমস্যা যা ব্লক হবে",
          "right_tag": "ডান পাশের সমস্যা যা দূর হবে",
          "bottom_pill": "নিচের ব্যাজের লেখা (যেমন: প্রতারক আর ধোঁকা দিতেই পারবে না / ফোন হবে সুপার ফাস্ট)",
          "narration": "তৃতীয় দৃশ্যের ভয়েসওভার (২৫-৩৫ শব্দ)।"
        }},
        {{
          "layout": "step_guide",
          "step_badge": "১ নম্বর",
          "heading": "প্রথম সেটিংসের নাম",
          "steps_left": [
            "প্রথম ধাপ (কোথায় ঢুকবেন)",
            "দ্বিতীয় ধাপ (কোন মেনুতে যাবেন)",
            "তৃতীয় ধাপ (কোন অপশনে ক্লিক করবেন)"
          ],
          "phone_title": "Settings / অ্যাপের নাম",
          "phone_items": ["অপশন ১", "অপশন ২", "অপশন ৩ (যেখানে ক্লিক হবে)"],
          "target_index": 2,
          "action_type": "click",
          "narration": "চতুর্থ দৃশ্যের ভয়েসওভার: এক নম্বরে রয়েছে... কোত্থেকে কোথায় ক্লিক করতে হবে তা স্পষ্ট করে বলা।"
        }},
        {{
          "layout": "toggle_guide",
          "heading": "ভেতরের সুইচ অন করার হেডলাইন",
          "highlight_word": "হাইলাইট শব্দ",
          "phone_title": "সংশ্লিষ্ট মেনুর নাম",
          "toggles": ["প্রথম সুইচের নাম", "দ্বিতীয় সুইচের নাম"],
          "narration": "পঞ্চম দৃশ্যের ভয়েসওভার: ভেতরে ঢুকে কোন সুইচ দুটি অন বা সেট করে দিতে হবে এবং এর কাজ কী।"
        }},
        {{
          "layout": "step_guide",
          "step_badge": "২ নম্বর",
          "heading": "দ্বিতীয় সেটিংসের নাম",
          "steps_left": [
            "প্রথম ধাপ",
            "দ্বিতীয় ধাপ",
            "তৃতীয় ধাপ"
          ],
          "phone_title": "Settings Menu",
          "phone_items": ["অপশন ১", "অপশন ২ (যেখানে ক্লিক হবে)", "অপশন ৩"],
          "target_index": 1,
          "action_type": "click",
          "narration": "ষষ্ঠ দৃশ্যের ভয়েসওভার: দুই নম্বরে আছে... কীভাবে ফোনের সেটিংস থেকে এই অপশনে যেতে হবে তার বিবরণ।"
        }},
        {{
          "layout": "visual_proof",
          "heading": "সেটিংসটি চালু করার ফলে কী ঘটে তার হেডলাইন",
          "highlight_word": "হাইলাইট শব্দ",
          "window_url": "সুরক্ষা বা ফিচারের নাম (যেমন: Security Shield Active / 4K 60fps Enabled)",
          "alert_icon": "⚠️ বা ✅",
          "alert_title": "বড় মেসেজ (যেমন: Dangerous Action Blocked / Ultra HD Active)",
          "alert_sub": "নিচের সাবটাইটেল (যেমন: আপনার ফোন সাথে সাথেই আটকে দিয়েছে)",
          "narration": "সপ্তম দৃশ্যের ভয়েসওভার: এটি চালু করার পর কীভাবে আপনার ফোন সাথে সাথে কাজ করবে তার বিবরণ।"
        }},
        {{
          "layout": "step_guide",
          "step_badge": "৩ নম্বর",
          "heading": "তৃতীয় সেটিংসের নাম",
          "steps_left": [
            "প্রথম ধাপ",
            "দ্বিতীয় ধাপ",
            "তৃতীয় ধাপ (যেটি অন করবেন)"
          ],
          "phone_title": "Settings",
          "phone_items": ["অপশন ১", "অপশন ২", "টার্গেট সুইচ অপশন"],
          "target_index": 2,
          "action_type": "toggle",
          "narration": "অষ্টম দৃশ্যের ভয়েসওভার: তিন নম্বরে রয়েছে... কোথায় গিয়ে কোন সুইচটি অন করে দিতে হবে তার স্পষ্ট নির্দেশনা।"
        }},
        {{
          "layout": "result_safe",
          "heading": "চূড়ান্ত ফলাফলের হেডলাইন (যেমন: এখন থেকে আপনার ফোন...)",
          "highlight_word": "আপনার ফোন",
          "phone_status_title": "ফোনের স্ট্যাটাস (যেমন: Protected / Optimized)",
          "phone_badge": "🚫 Action Blocked / ✨ 100% Smooth",
          "status_pill_1": "ডান পাশের ব্যাজ ১",
          "status_pill_2": "ডান পাশের ব্যাজ ২",
          "narration": "নবম দৃশ্যের ভয়েসওভার: ব্যস! এই তিনটি সেটিংস করার পর আপনার ফোন কীভাবে সম্পূর্ণ নিরাপদ বা স্মুথ হয়ে যাবে।"
        }},
        {{
          "layout": "outro_cta",
          "cards": ["১ম সেটিংসের সংক্ষিপ্ত নাম", "২য় সেটিংসের সংক্ষিপ্ত নাম", "৩য় সেটিংসের সংক্ষিপ্ত নাম"],
          "question": "আপনার ফোনে এই settings চালু ছিল কি?",
          "highlight_word": "settings",
          "narration": "দশম দৃশ্যের ভয়েসওভার: আপনার ফোনে এই অপশনগুলো এতদিন চালু ছিল কি না তা এখনই চেক করে কমেন্টে জানান এবং ভিডিওটি শেয়ার করে সবাইকে জানিয়ে দিন। ধন্যবাদ।"
        }}
      ]
    }}
    """

    models_to_try = ['gemini-3.0-flash', 'gemini-3-flash-preview', 'gemini-flash-latest']
    try:
        for m in client.models.list():
            m_name = m.name.replace("models/", "")
            if "gemini" in m_name and "flash" in m_name and "tts" not in m_name and m_name not in models_to_try:
                models_to_try.append(m_name)
    except Exception:
        pass

    for model_name in models_to_try:
        try:
            response = client.models.generate_content(
                model=model_name,
                contents=prompt,
                config=types.GenerateContentConfig(
                    response_mime_type="application/json",
                    temperature=0.75
                ),
            )
            return json.loads(response.text), next_idx
        except Exception as e:
            print(f"Script model {model_name} failed: {e}")
            continue
    raise Exception("All Gemini models failed!")

# ================= NATURAL BANGLADESHI VOICE GENERATOR =================
async def create_human_voice(text, output_file):
    # ভুল বানান সংশোধন (যেমন: অপোশন -> অপশন)
    clean_text = text.replace("/", "").replace("*", "").replace("অপোশন", "অপশন").strip()
    raw_audio = f"raw_{output_file}"
    used_gemini_audio = False

    try:
        client = genai.Client(api_key=GEMINI_API_KEY)
        tts_models = []
        try:
            for m in client.models.list():
                m_name = m.name.replace("models/", "")
                if "tts" in m_name.lower():
                    tts_models.append(m_name)
        except Exception:
            pass
        for default_tts in ['gemini-2.5-flash-preview-tts', 'gemini-2.5-pro-preview-tts', 'gemini-3.0-flash-tts']:
            if default_tts not in tts_models:
                tts_models.append(default_tts)

        tts_prompt = (
            "Read the following Bengali script in a natural, engaging, warm Bangladeshi male voice, "
            "like a top-tier professional tech documentary narrator. Use natural pitch variation, "
            "clear articulation, and conversational pacing:\n\n"
            f"{clean_text}"
        )
        for tm in tts_models:
            try:
                res = client.models.generate_content(
                    model=tm,
                    contents=tts_prompt,
                    config=types.GenerateContentConfig(
                        response_modalities=["AUDIO"],
                        speech_config=types.SpeechConfig(
                            voice_config=types.VoiceConfig(
                                prebuilt_voice_config=types.PrebuiltVoiceConfig(
                                    voice_name="Charon"
                                )
                            )
                        )
                    )
                )
                audio_bytes = res.candidates[0].content.parts[0].inline_data.data
                wav_path = f"gem_{output_file}.wav"
                with wave.open(wav_path, "wb") as wf:
                    wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(24000)
                    wf.writeframes(audio_bytes)
                raw_audio = wav_path
                used_gemini_audio = True
                break
            except Exception:
                continue
    except Exception:
        pass

    if not used_gemini_audio:
        clauses = [c.strip() for c in re.split(r'(?<=[।?!,])\s+', clean_text) if c.strip()]
        if not clauses:
            clauses = [clean_text]

        part_files = []
        for i, cl in enumerate(clauses):
            if "?" in cl or "!" in cl:
                rate, pitch, vol = "+12%", "+1Hz", "+12%"
            elif i == 0:
                rate, pitch, vol = "+10%", "+0Hz", "+10%"
            elif i % 2 == 1:
                rate, pitch, vol = "+6%", "-1Hz", "+8%"
            else:
                rate, pitch, vol = "+9%", "+0Hz", "+10%"

            p_file = f"cl_{i}_{output_file}"
            comm = edge_tts.Communicate(cl, "bn-BD-PradeepNeural", pitch=pitch, rate=rate, volume=vol)
            await comm.save(p_file)
            part_files.append(p_file)

        list_file = f"cl_list_{output_file}.txt"
        with open(list_file, "w") as f:
            for p in part_files:
                f.write(f"file '{p}'\n")
        subprocess.run([
            "ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", list_file, "-c", "copy", raw_audio
        ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    # ভয়েসের লাউডনেস সবসময় ১০০% সমান ও স্পষ্ট রাখার স্টুডিও ফিল্টার
    subprocess.run([
        "ffmpeg", "-y", "-i", raw_audio,
        "-af", "highpass=f=80,equalizer=f=150:width_type=h:width=100:g=3,equalizer=f=3500:width_type=h:width=1000:g=2.5,acompressor=threshold=-14dB:ratio=2.5:makeup=4dB,volume=1.6",
        output_file
    ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

def get_audio_duration(audio_file):
    cmd = ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", audio_file]
    res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    try:
        return float(res.stdout.strip())
    except Exception:
        return 8.0

# ================= VIBRANT MULTI-THEME UI & 6-STAGE MOTION BUILDER =================
def format_heading(text, hl):
    text = text.replace("/", "")
    hl = hl.replace("/", "")
    if hl and hl in text:
        return text.replace(hl, f'<span class="hl-word">{hl}</span>')
    words = text.split()
    if len(words) >= 2:
        words[0] = f'<span class="hl-word">{words[0]}</span>'
    return " ".join(words)

def build_scene_frame_html(scene, step_stage, theme):
    """
    step_stage = 0, 1, 2, 3, 4, 5 (৬-ধাপের স্মুথ মোশন, ফ্লোটিং অ্যানিমেশন ও উজ্জ্বল কালার থিম)
    """
    layout = scene.get("layout", "step_guide")
    heading_html = format_heading(scene.get("heading", ""), scene.get("highlight_word", ""))

    # প্রতি ফ্রেমে ব্যাকগ্রাউন্ড অরব ও এলিমেন্টের পজিশন পরিবর্তন (যাতে ভিডিও সবসময় সচল দেখায়)
    orb_offset_x = step_stage * 28
    orb_offset_y = (step_stage % 3) * 18
    phone_float_y = -6 if (step_stage % 2 == 1) else 6
    scale_active = 1.04 if (step_stage in [2, 4]) else 1.0

    common_css = f"""
        @import url('https://fonts.googleapis.com/css2?family=Hind+Siliguri:wght@500;600;700&family=Inter:wght@500;600;700&display=swap');
        * {{ box-sizing: border-box; margin: 0; padding: 0; }}
        body {{
            width: 1920px; height: 1080px;
            background: {theme["bg"]};
            font-family: 'Hind Siliguri', 'Inter', 'Noto Sans Bengali', sans-serif;
            color: #ffffff; overflow: hidden; position: relative;
            padding: 70px 100px;
        }}
        .bg-orb-1 {{
            position: absolute; width: 650px; height: 650px; border-radius: 50%;
            background: {theme["glow"]}; filter: blur(130px); opacity: 0.45;
            top: {-120 + orb_offset_y}px; right: {-100 + orb_offset_x}px; z-index: 0;
        }}
        .bg-orb-2 {{
            position: absolute; width: 550px; height: 550px; border-radius: 50%;
            background: {theme["primary"]}; filter: blur(150px); opacity: 0.25;
            bottom: {-150 - orb_offset_y}px; left: {80 + orb_offset_x}px; z-index: 0;
        }}
        .content-wrap {{ position: relative; z-index: 2; height: 100%; display: flex; flex-direction: column; justify-content: space-between; }}
        .hl-word {{ color: {theme["hl_color"]}; text-shadow: 0 0 25px rgba(250, 204, 21, 0.45); }}
        .top-title {{ font-size: 58px; font-weight: 700; line-height: 1.25; margin-bottom: 30px; letter-spacing: -0.5px; text-shadow: 0 6px 20px rgba(0,0,0,0.5); }}
        .badge-header {{
            display: inline-flex; align-items: center; gap: 24px;
            background: {theme["card_bg"]}; border: 3px solid {theme["card_border"]};
            padding: 14px 38px 14px 18px; border-radius: 24px; margin-bottom: 35px;
            box-shadow: 0 15px 40px rgba(0,0,0,0.5), 0 0 25px {theme["glow"]};
            align-self: flex-start;
        }}
        .badge-pill {{
            background: {theme["btn_bg"]}; color: #fff; font-weight: 700; font-size: 32px;
            padding: 10px 28px; border-radius: 16px; box-shadow: 0 6px 18px rgba(0,0,0,0.35);
        }}
        .badge-text {{ font-size: 42px; font-weight: 700; color: #ffffff; }}
        .phone-frame {{
            width: 480px; height: 810px; background: rgba(8, 13, 26, 0.94);
            border: 6px solid {theme["card_border"]}; border-radius: 54px;
            padding: 40px 28px; display: flex; flex-direction: column; gap: 20px;
            box-shadow: 0 30px 70px rgba(0,0,0,0.8), 0 0 40px {theme["glow"]};
            position: relative; transform: translateY({phone_float_y}px);
        }}
        .glass-card {{
            background: {theme["card_bg"]}; border: 2.5px solid {theme["card_border"]};
            border-radius: 26px; padding: 26px 34px;
            box-shadow: 0 20px 45px rgba(0,0,0,0.5), 0 0 25px rgba(255,255,255,0.06);
        }}
        .hidden {{ opacity: 0; transform: translateY(30px) scale(0.92); }}
        .visible {{ opacity: 1; transform: translateY(0) scale(1.0); }}
        .pop-scale {{ opacity: 1; transform: scale({scale_active}); }}
        .cursor-ring {{
            width: 62px; height: 62px; border-radius: 50%;
            background: rgba(255, 255, 255, 0.4); border: 4px solid #ffffff;
            box-shadow: 0 0 30px #ffffff, 0 0 60px {theme["primary"]};
            display: inline-flex; align-items: center; justify-content: center;
        }}
        .toggle-switch {{
            width: 82px; height: 44px; background: #334155; border-radius: 30px;
            padding: 5px; display: flex; align-items: center; border: 2px solid rgba(255,255,255,0.2);
        }}
        .toggle-switch.on {{ background: {theme["btn_bg"]}; justify-content: flex-end; box-shadow: 0 0 20px {theme["glow"]}; }}
        .toggle-knob {{ width: 32px; height: 32px; background: #fff; border-radius: 50%; }}
    """

    body_html = ""

    if layout == "hook_problem":
        c1_vis = "pop-scale" if step_stage >= 1 else "hidden"
        c2_vis = "pop-scale" if step_stage >= 3 else "hidden"
        p_vis = "pop-scale" if step_stage >= 4 else "hidden"
        cards = scene.get("pop_cards", [{"tag": "Alert", "title": "জরুরি সতর্কতা", "sub": "এখনই চেক করুন"}] * 2)
        while len(cards) < 2:
            cards.append({"tag": "System", "title": "গোপন সেটিংস", "sub": "অফ করা আছে"})

        body_html = f"""
        <div class="top-title">{heading_html}</div>
        <div style="display:flex; align-items:center; gap:90px; flex:1;">
            <div class="phone-frame" style="height:760px; justify-content:space-between; align-items:center; text-align:center; padding:50px 30px;">
                <div style="color:#cbd5e1; font-size:26px; font-weight:600;">{scene.get("phone_top_label", "System Status").replace('/', '')}</div>
                <div style="width:160px; height:160px; border-radius:50%; background:rgba(255,255,255,0.08); border:4px solid {theme["primary"]}; display:flex; align-items:center; justify-content:center; font-size:78px; box-shadow:0 0 45px {theme["glow"]}; transform:scale({scale_active});">
                    {scene.get("theme_icon", "📱")}
                </div>
                <div>
                    <div style="font-size:38px; font-weight:700; margin-bottom:10px;">{scene.get("phone_main_title", "Alert").replace('/', '')}</div>
                    <div style="color:#94a3b8; font-size:26px;">{scene.get("phone_sub_text", "Check Settings").replace('/', '')}</div>
                </div>
                <div style="display:flex; justify-content:space-around; width:100%; padding:0 25px;">
                    <div style="width:86px; height:86px; border-radius:50%; background:#ef4444; display:flex; align-items:center; justify-content:center; font-size:36px; box-shadow:0 0 25px rgba(239,68,68,0.6);">✕</div>
                    <div style="width:86px; height:86px; border-radius:50%; background:{theme["btn_bg"]}; display:flex; align-items:center; justify-content:center; font-size:36px; box-shadow:0 0 25px {theme["glow"]};">✓</div>
                </div>
            </div>
            <div style="display:flex; flex-direction:column; gap:32px; flex:1;">
                <div class="glass-card {c1_vis}" style="max-width:740px;">
                    <div style="color:{theme["primary"]}; font-size:27px; font-weight:700; margin-bottom:8px;">⚡ {cards[0].get('tag','').replace('/', '')}</div>
                    <div style="font-size:37px; font-weight:700; margin-bottom:8px;">{cards[0].get('title','').replace('/', '')}</div>
                    <div style="color:{theme["hl_color"]}; font-size:30px; font-weight:600;">{cards[0].get('sub','').replace('/', '')}</div>
                </div>
                <div class="glass-card {c2_vis}" style="max-width:740px;">
                    <div style="color:{theme["primary"]}; font-size:27px; font-weight:700; margin-bottom:8px;">🔔 {cards[1].get('tag','').replace('/', '')}</div>
                    <div style="font-size:37px; font-weight:700; margin-bottom:8px;">{cards[1].get('title','').replace('/', '')}</div>
                    <div style="color:{theme["hl_color"]}; font-size:30px; font-weight:600;">{cards[1].get('sub','').replace('/', '')}</div>
                </div>
                <div class="{p_vis}" style="align-self:flex-end; margin-right:100px; background:linear-gradient(90deg, #e11d48, #f43f5e); padding:18px 46px; border-radius:45px; font-size:36px; font-weight:700; box-shadow:0 12px 35px rgba(244,63,94,0.65);">
                    ⚠️ {scene.get("pill_badge", "জরুরি সতর্কতা!").replace('/', '')}
                </div>
            </div>
        </div>
        """

    elif layout == "impact_meter":
        meters = scene.get("meters", [
            {"label": "Security / Quality", "status": "ঝুঁকিতে!"},
            {"label": "Performance", "status": "ডাউন!"},
            {"label": "Privacy / Battery", "status": "ফাঁকা!"}
        ])
        drained = step_stage >= 3
        stamp_vis = "pop-scale" if step_stage >= 4 else "hidden"
        m_html = ""
        for idx, m in enumerate(meters[:3]):
            if step_stage == 0 and idx > 0:
                continue
            if step_stage == 1 and idx > 1:
                continue
            bar_w = "14%" if drained else "88%"
            bar_col = "#ff2a5f" if drained else theme["primary"]
            st_txt = f'<span style="color:{theme["hl_color"]}; font-weight:700;">{m.get("status", "ডাউন!").replace("/", "")}</span>' if drained else '<span style="color:#cbd5e1;">Active</span>'
            m_html += f"""
            <div class="glass-card" style="width:560px; padding:22px 32px; transform:scale({scale_active if idx == step_stage else 1.0});">
                <div style="display:flex; justify-content:space-between; font-size:35px; font-weight:700; margin-bottom:14px;">
                    <span>{m.get("label", "Status").replace("/", "")}</span>{st_txt}
                </div>
                <div style="width:100%; height:16px; background:rgba(0,0,0,0.45); border-radius:10px; overflow:hidden;">
                    <div style="width:{bar_w}; height:100%; background:{bar_col}; border-radius:10px; box-shadow:0 0 15px {bar_col};"></div>
                </div>
            </div>
            """

        body_html = f"""
        <div class="top-title">{heading_html}</div>
        <div style="display:flex; justify-content:space-between; align-items:center; flex:1;">
            <div style="display:flex; flex-direction:column; gap:24px;">
                {m_html}
                <div class="{stamp_vis}" style="margin-top:16px; background:rgba(225,29,72,0.2); border:5px solid #ff2a5f; color:#ffffff; font-size:56px; font-weight:700; padding:12px 45px; border-radius:22px; display:inline-block; transform:rotate(-3deg); box-shadow:0 0 40px rgba(255,42,95,0.6); text-align:center;">
                    {scene.get("stamp_text", "মারাত্মক ঝুঁকি!").replace('/', '')}
                </div>
            </div>
            <svg width="380" height="200" style="position:absolute; left:640px; top:420px;">
                <line x1="0" y1="50" x2="350" y2="110" stroke="{theme["hl_color"]}" stroke-width="7" stroke-dasharray="18,12"/>
                <circle cx="350" cy="110" r="14" fill="{theme["hl_color"]}"/>
            </svg>
            <div class="glass-card" style="width:480px; height:430px; margin-right:50px; display:flex; flex-direction:column; align-items:center; justify-content:center; gap:25px; border-color:{theme["hl_color"]}; box-shadow:0 0 55px {theme["glow"]}; transform:scale({scale_active});">
                <div style="font-size:115px;">{scene.get("right_box_icon", "⚠️")}</div>
                <div style="font-size:40px; font-weight:700; color:#ffffff; text-align:center;">{scene.get("right_box_title", "System Risk").replace('/', '')}</div>
            </div>
        </div>
        """

    elif layout == "shield_intro":
        d_vis = "pop-scale" if step_stage >= 1 else "hidden"
        chk_vis = "pop-scale" if step_stage >= 3 else "hidden"
        b_vis = "pop-scale" if step_stage >= 4 else "hidden"
        body_html = f"""
        <div class="top-title" style="text-align:center;">{heading_html}</div>
        <div style="display:flex; flex-direction:column; align-items:center; justify-content:center; flex:1; position:relative;">
            <div class="{d_vis}" style="position:absolute; left:120px; top:220px; background:rgba(225,29,72,0.35); border:3px solid #fb7185; padding:18px 38px; border-radius:45px; font-size:33px; font-weight:700; color:#fff; box-shadow:0 10px 30px rgba(225,29,72,0.4);">
                ✕ {scene.get("left_tag", "Problem 1").replace('/', '')}
            </div>
            <div class="{d_vis}" style="position:absolute; right:120px; top:260px; background:rgba(225,29,72,0.35); border:3px solid #fb7185; padding:18px 38px; border-radius:45px; font-size:33px; font-weight:700; color:#fff; box-shadow:0 10px 30px rgba(225,29,72,0.4);">
                ✕ {scene.get("right_tag", "Problem 2").replace('/', '')}
            </div>
            <div style="width:300px; height:350px; background:{theme["btn_bg"]}; clip-path:polygon(50% 0%, 100% 20%, 100% 65%, 50% 100%, 0% 65%, 0% 20%); display:flex; align-items:center; justify-content:center; box-shadow:0 0 90px {theme["glow"]}; transform:scale({scale_active});">
                <span class="{chk_vis}" style="font-size:135px; color:#fff; font-weight:700;">✓</span>
            </div>
            <div class="{b_vis}" style="margin-top:55px; background:{theme["btn_bg"]}; border:3px solid #ffffff; padding:20px 60px; border-radius:50px; font-size:38px; font-weight:700; box-shadow:0 15px 45px {theme["glow"]};">
                ✨ {scene.get("bottom_pill", "১০০% কার্যকর সমাধান").replace('/', '')}
            </div>
        </div>
        """

    elif layout == "step_guide":
        steps = scene.get("steps_left", ["Settings এ যান", "মেনু ওপেন করুন", "অন করুন"])
        items = scene.get("phone_items", ["Option 1", "Option 2", "Option 3"])
        t_idx = min(scene.get("target_index", len(items) - 1), len(items) - 1)
        act_type = scene.get("action_type", "click")

        steps_html = ""
        for idx, st in enumerate(steps[:4]):
            if idx > step_stage:
                continue
            is_curr = (idx == min(step_stage, len(steps) - 1))
            box_style = f"background:{theme['btn_bg']}; border:3px solid #ffffff; color:#fff; font-weight:700; box-shadow:0 0 35px {theme['glow']}; transform:scale({scale_active});" if is_curr else f"background:{theme['card_bg']}; border:2px solid {theme['card_border']}; color:#e2e8f0;"
            icon = "👆" if is_curr else "✓"
            steps_html += f"""
            <div style="padding:24px 34px; border-radius:24px; font-size:35px; display:flex; align-items:center; gap:22px; {box_style}">
                <span style="background:rgba(0,0,0,0.35); color:#fff; width:48px; height:48px; border-radius:50%; display:inline-flex; align-items:center; justify-content:center; font-size:26px;">{icon}</span>
                <span>{st.replace('/', '')}</span>
            </div>
            """

        phone_items_html = ""
        for idx, it in enumerate(items[:4]):
            is_target = (idx == t_idx and step_stage >= 3)
            row_bg = f"background:{theme['btn_bg']}; border:3px solid #ffffff; box-shadow:0 0 25px {theme['glow']}; transform:scale({scale_active});" if is_target else "background:rgba(255,255,255,0.06); border:2px solid rgba(255,255,255,0.15);"
            right_el = ""
            if act_type == "toggle":
                on_cls = "on" if (idx == t_idx and step_stage >= 4) else ""
                right_el = f'<div class="toggle-switch {on_cls}"><div class="toggle-knob"></div></div>'
            elif is_target:
                right_el = '<div class="cursor-ring">👆</div>'

            phone_items_html += f"""
            <div style="padding:26px 28px; border-radius:22px; font-size:31px; font-weight:700; display:flex; justify-content:space-between; align-items:center; {row_bg}">
                <span>{it.replace('/', '')}</span>
                {right_el}
            </div>
            """

        body_html = f"""
        <div class="badge-header">
            <span class="badge-pill">{scene.get("step_badge", "১ নম্বর").replace('/', '')}</span>
            <span class="badge-text">{scene.get("heading", "").replace('/', '')}</span>
        </div>
        <div style="display:flex; justify-content:space-between; align-items:center; gap:80px; flex:1;">
            <div style="flex:1; display:flex; flex-direction:column; gap:24px;">
                {steps_html}
                <div style="color:#cbd5e1; font-size:27px; margin-top:12px;">💡 ফোনভেদে menu এর নাম একটু আলাদা হতে পারে</div>
            </div>
            <div class="phone-frame" style="width:520px; height:750px;">
                <div style="font-size:36px; font-weight:700; padding-bottom:20px; border-bottom:2px solid rgba(255,255,255,0.15); display:flex; justify-content:space-between; color:{theme['hl_color']};">
                    <span>📱 {scene.get("phone_title", "Settings").replace('/', '')}</span>
                    <span>⋮</span>
                </div>
                {phone_items_html}
            </div>
        </div>
        """

    elif layout == "toggle_guide":
        toggles = scene.get("toggles", ["Enable Option 1", "Enable Option 2"])
        while len(toggles) < 2:
            toggles.append("Enable Protection")
        t1_on = "on" if step_stage >= 2 else ""
        t2_on = "on" if step_stage >= 4 else ""
        t2_vis = "pop-scale" if step_stage >= 3 else "hidden"

        body_html = f"""
        <div style="display:flex; justify-content:space-between; align-items:center; height:100%; gap:80px;">
            <div class="phone-frame" style="width:520px; height:810px;">
                <div style="font-size:36px; font-weight:700; padding-bottom:20px; border-bottom:2px solid rgba(255,255,255,0.15); color:{theme['hl_color']};">
                    ⚙️ {scene.get("phone_title", "Settings").replace('/', '')}
                </div>
                <div style="background:rgba(255,255,255,0.08); border:2px solid {theme['card_border']}; padding:26px; border-radius:22px; display:flex; justify-content:space-between; align-items:center; font-size:30px; font-weight:700;">
                    <span>{toggles[0].replace('/', '')}</span>
                    <div class="toggle-switch {t1_on}"><div class="toggle-knob"></div></div>
                </div>
                <div style="background:rgba(255,255,255,0.08); border:2px solid {theme['card_border']}; padding:26px; border-radius:22px; display:flex; justify-content:space-between; align-items:center; font-size:30px; font-weight:700;">
                    <span>{toggles[1].replace('/', '')}</span>
                    <div class="toggle-switch {t2_on}"><div class="toggle-knob"></div></div>
                </div>
            </div>
            <div style="flex:1; display:flex; flex-direction:column; gap:35px;">
                <div class="top-title" style="margin-bottom:10px;">{heading_html}</div>
                <div class="glass-card" style="display:flex; justify-content:space-between; align-items:center; font-size:38px; font-weight:700; transform:scale({scale_active});">
                    <span>{toggles[0].replace('/', '')}</span>
                    <div class="toggle-switch {t1_on}" style="transform:scale(1.25);"><div class="toggle-knob"></div></div>
                </div>
                <div class="glass-card {t2_vis}" style="display:flex; justify-content:space-between; align-items:center; font-size:38px; font-weight:700;">
                    <span>{toggles[1].replace('/', '')}</span>
                    <div class="toggle-switch {t2_on}" style="transform:scale(1.25);"><div class="toggle-knob"></div></div>
                </div>
            </div>
        </div>
        """

    elif layout in ["visual_proof", "browser_warning"]:
        is_active = step_stage >= 2
        bg_col = theme["btn_bg"] if is_active else "rgba(15, 23, 42, 0.9)"
        if "⚠️" in scene.get("alert_icon", "⚠️") and is_active:
            bg_col = "linear-gradient(135deg, #e11d48 0%, #881337 100%)"
        content_inside = f"""
            <div style="display:flex; flex-direction:column; align-items:center; justify-content:center; height:430px; text-align:center; transform:scale({scale_active});">
                <div style="font-size:115px; margin-bottom:15px;">{scene.get("alert_icon", "🛡️")}</div>
                <div style="font-size:58px; font-weight:700; margin-bottom:12px;">{scene.get("alert_title", "Feature Active").replace('/', '')}</div>
                <div style="font-size:36px; color:#fef08a; font-weight:600;">{scene.get("alert_sub", "সফলভাবে চালু হয়েছে").replace('/', '')}</div>
            </div>
        """ if is_active else """
            <div style="padding:55px; display:flex; flex-direction:column; gap:28px;">
                <div style="width:50%; height:32px; background:rgba(255,255,255,0.12); border-radius:14px;"></div>
                <div style="width:80%; height:32px; background:rgba(255,255,255,0.12); border-radius:14px;"></div>
                <div style="width:65%; height:32px; background:rgba(255,255,255,0.12); border-radius:14px;"></div>
            </div>
        """
        body_html = f"""
        <div class="top-title">{heading_html}</div>
        <div style="width:1480px; height:640px; margin:0 auto; background:{bg_col}; border:4px solid #ffffff; border-radius:32px; overflow:hidden; box-shadow:0 30px 80px rgba(0,0,0,0.8), 0 0 50px {theme['glow']};">
            <div style="background:rgba(0,0,0,0.55); padding:22px 35px; display:flex; align-items:center; gap:30px; border-bottom:2px solid rgba(255,255,255,0.2);">
                <div style="display:flex; gap:12px;">
                    <div style="width:22px; height:22px; border-radius:50%; background:#ef4444;"></div>
                    <div style="width:22px; height:22px; border-radius:50%; background:#f59e0b;"></div>
                    <div style="width:22px; height:22px; border-radius:50%; background:#10b981;"></div>
                </div>
                <div style="background:rgba(255,255,255,0.1); padding:12px 30px; border-radius:14px; width:700px; font-size:28px; color:{theme['hl_color']}; font-weight:700;">
                    ⚡ {scene.get("window_url", "System Protection").replace('/', '')}
                </div>
            </div>
            {content_inside}
        </div>
        """

    elif layout == "result_safe":
        p1_vis = "pop-scale" if step_stage >= 2 else "hidden"
        p2_vis = "pop-scale" if step_stage >= 4 else "hidden"
        body_html = f"""
        <div style="display:flex; justify-content:space-between; align-items:center; height:100%;">
            <div class="top-title" style="max-width:520px;">{heading_html}</div>
            <div class="phone-frame" style="width:490px; height:810px; align-items:center; justify-content:space-between; text-align:center; padding:55px 30px;">
                <div style="font-size:28px; color:{theme['hl_color']}; font-weight:700;">System Protected</div>
                <div style="width:165px; height:165px; border-radius:50%; background:{theme['btn_bg']}; border:4px solid #ffffff; display:flex; align-items:center; justify-content:center; font-size:84px; box-shadow:0 0 50px {theme['glow']}; transform:scale({scale_active});">
                    🛡️
                </div>
                <div>
                    <div style="font-size:42px; font-weight:700; margin-bottom:14px;">{scene.get("phone_status_title", "100% Active").replace('/', '')}</div>
                </div>
                <div class="{p1_vis}" style="background:{theme['btn_bg']}; border:2px solid #fff; color:#ffffff; padding:18px 35px; border-radius:20px; font-size:31px; font-weight:700; width:94%;">
                    {scene.get("phone_badge", "✓ সম্পূর্ণ নিরাপদ").replace('/', '')}
                </div>
                <div style="display:flex; justify-content:space-around; width:100%;">
                    <div style="width:84px; height:84px; border-radius:50%; background:rgba(255,255,255,0.12); display:flex; align-items:center; justify-content:center; font-size:36px;">⚙️</div>
                    <div style="width:84px; height:84px; border-radius:50%; background:{theme['btn_bg']}; display:flex; align-items:center; justify-content:center; font-size:36px;">✓</div>
                </div>
            </div>
            <div style="display:flex; flex-direction:column; gap:32px; width:470px;">
                <div class="{p1_vis}" style="background:linear-gradient(90deg, #e11d48, #f43f5e); padding:22px 38px; border-radius:45px; font-size:33px; font-weight:700; text-align:center; box-shadow:0 12px 35px rgba(244,63,94,0.5);">
                    {scene.get("status_pill_1", "সমস্যা চিরতরে বন্ধ").replace('/', '')}
                </div>
                <div class="{p2_vis}" style="background:{theme['btn_bg']}; border:2px solid #fff; padding:22px 38px; border-radius:45px; font-size:33px; font-weight:700; text-align:center; box-shadow:0 12px 35px {theme['glow']};">
                    {scene.get("status_pill_2", "শতভাগ কার্যকর").replace('/', '')}
                </div>
            </div>
        </div>
        """

    else:
        cards = scene.get("cards", ["Setting 1", "Setting 2", "Setting 3"])
        while len(cards) < 3:
            cards.append("Smart Setting")
        c_html = ""
        icons = ["1️⃣", "2️⃣", "3️⃣"]
        for i in range(3):
            c_html += f"""
            <div class="glass-card" style="flex:1; text-align:center; padding:38px 25px; transform:scale({scale_active if step_stage == i else 1.0});">
                <div style="width:80px; height:80px; border-radius:50%; background:{theme['btn_bg']}; font-size:40px; display:flex; align-items:center; justify-content:center; margin:0 auto 20px; box-shadow:0 0 25px {theme['glow']};">{icons[i]}</div>
                <div style="font-size:33px; font-weight:700;">{cards[i].replace('/', '')}</div>
            </div>
            """
        q_html = format_heading(scene.get("question", "আপনার ফোনে এই settings চালু ছিল কি?"), scene.get("highlight_word", "settings"))
        btn1_vis = "pop-scale" if step_stage >= 2 else "hidden"
        btn2_vis = "pop-scale" if step_stage >= 3 else "hidden"
        thx_vis = "visible" if step_stage >= 4 else "hidden"

        body_html = f"""
        <div style="display:flex; flex-direction:column; align-items:center; justify-content:space-between; height:100%; padding:25px 0;">
            <div style="display:flex; gap:35px; width:100%;">{c_html}</div>
            <div style="font-size:60px; font-weight:700; text-align:center;">{q_html}</div>
            <div style="display:flex; gap:40px;">
                <div class="glass-card {btn1_vis}" style="padding:22px 55px; border-radius:50px; font-size:36px; font-weight:700;">
                    💬 Comment এ জানান
                </div>
                <div class="{btn2_vis}" style="background:{theme['btn_bg']}; border:3px solid #fff; padding:22px 60px; border-radius:50px; font-size:36px; font-weight:700; box-shadow:0 15px 40px {theme['glow']};">
                    🔗 Share করুন
                </div>
            </div>
            <div class="{thx_vis}" style="color:{theme['hl_color']}; font-size:36px; font-weight:700;">ধন্যবাদ</div>
        </div>
        """

    return f"""<!DOCTYPE html><html><head><meta charset='UTF-8'><style>{common_css}</style></head>
    <body><div class="bg-orb-1"></div><div class="bg-orb-2"></div><div class="content-wrap">{body_html}</div></body></html>"""

def add_soft_bgm(voice_sfx_video, final_output):
    total_dur = get_audio_duration(voice_sfx_video)
    bgm_file = "soft_bgm.mp3"
    subprocess.run([
        "ffmpeg", "-y", "-f", "lavfi",
        "-i", f"aevalsrc='0.08*sin(2*PI*110*t)*(0.6+0.4*sin(2*PI*0.2*t)) + 0.06*sin(2*PI*164.81*t) + 0.05*sin(2*PI*220*t)':s=44100:d={total_dur + 2}",
        "-af", "lowpass=f=650,afade=t=in:ss=0:d=2", bgm_file
    ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    # normalize=0 দেওয়া হয়েছে যাতে ব্যাকগ্রাউন্ড মিউজিকের কারণে ভয়েস কখনোই না কমে
    subprocess.run([
        "ffmpeg", "-y", "-i", voice_sfx_video, "-i", bgm_file,
        "-filter_complex", "[0:a]volume=1.0[main];[1:a]volume=0.05[bgm];[main][bgm]amix=inputs=2:duration=first:normalize=0[aout]",
        "-map", "0:v", "-map", "[aout]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", final_output
    ], check=True)

# ================= RENDER SCENES WITH ZERO-DUCKING SFX & 6-STAGE MOTION =================
async def render_video_scenes(scenes, theme_idx):
    generate_sfx_files()
    segment_files = []
    theme = COLOR_THEMES[theme_idx % len(COLOR_THEMES)]
    print(f"আজকের ভিডিওর কালার থিম: {theme['name']}")

    sfx_cycle = ["sfx_pop.wav", "sfx_blip.wav", "sfx_click.wav", "sfx_chime.wav", "sfx_alert.wav"]

    async with async_playwright() as p:
        browser = await p.chromium.launch()
        page = await browser.new_page(viewport={"width": 1920, "height": 1080})

        for idx, scene in enumerate(scenes, 1):
            print(f"রেন্ডার হচ্ছে ৬-ধাপের মোশন দৃশ্য {idx}/{len(scenes)} ({scene.get('layout')})...")
            voice_file = f"voice_{idx}.mp3"
            await create_human_voice(scene["narration"], voice_file)
            dur = get_audio_duration(voice_file)
            step_dur = max(dur / 6.0, 0.65)

            imgs = []
            for st in range(6):
                html_path = f"temp_{idx}_{st}.html"
                img_path = f"frame_{idx}_{st}.png"
                with open(html_path, "w", encoding="utf-8") as f:
                    f.write(build_scene_frame_html(scene, st, theme))
                await page.goto(f"file://{os.path.abspath(html_path)}", wait_until="networkidle")
                await page.screenshot(path=img_path)
                imgs.append(img_path)

            concat_txt = f"sub_{idx}.txt"
            with open(concat_txt, "w") as sf:
                for st in range(6):
                    sf.write(f"file '{imgs[st]}'\nduration {step_dur:.3f}\n")
                sf.write(f"file '{imgs[5]}'\n")

            raw_vid = f"raw_vid_{idx}.mp4"
            subprocess.run([
                "ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", concat_txt,
                "-c:v", "libx264", "-r", "30", "-preset", "fast", "-crf", "20", "-pix_fmt", "yuv420p", raw_vid
            ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

            # প্রতি দৃশ্যে ৪-৫ রকমের ভিন্ন ভিন্ন সাউন্ড ইফেক্ট নির্বাচন (একঘেয়েমি দূর করতে)
            layout = scene.get("layout", "step_guide")
            sfx_a = "sfx_whoosh.wav"
            sfx_b = sfx_cycle[(idx + 0) % len(sfx_cycle)]
            sfx_c = "sfx_click.wav" if layout in ["step_guide", "toggle_guide"] else sfx_cycle[(idx + 2) % len(sfx_cycle)]
            sfx_d = "sfx_alert.wav" if layout in ["impact_meter", "visual_proof"] else "sfx_chime.wav"

            d1_ms = int(step_dur * 1200)
            d2_ms = int(step_dur * 2800)
            d3_ms = int(step_dur * 4200)

            seg_video = f"seg_{idx}.mp4"
            # CRITICAL FIX: normalize=0 দেওয়া হয়েছে যাতে সাউন্ড ইফেক্ট বাজলে ভয়েসের ভলিউম একটুও না কমে!
            mix_cmd = [
                "ffmpeg", "-y",
                "-i", raw_vid,
                "-i", voice_file,
                "-i", sfx_a,
                "-i", sfx_b,
                "-i", sfx_c,
                "-i", sfx_d,
                "-filter_complex",
                f"[1:a]volume=1.0[v];"
                f"[2:a]adelay=30|30,volume=0.18[s0];"
                f"[3:a]adelay={d1_ms}|{d1_ms},volume=0.20[s1];"
                f"[4:a]adelay={d2_ms}|{d2_ms},volume=0.22[s2];"
                f"[5:a]adelay={d3_ms}|{d3_ms},volume=0.20[s3];"
                f"[v][s0][s1][s2][s3]amix=inputs=5:duration=first:dropout_transition=0:normalize=0,alimiter=limit=0.95[aout]",
                "-map", "0:v", "-map", "[aout]",
                "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", seg_video
            ]
            subprocess.run(mix_cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            segment_files.append(seg_video)

        await browser.close()

    with open("segments.txt", "w") as f:
        for seg in segment_files:
            f.write(f"file '{seg}'\n")

    merged_video = "merged_video.mp4"
    subprocess.run([
        "ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", "segments.txt",
        "-c", "copy", merged_video
    ], check=True)

    add_soft_bgm(merged_video, "final_video.mp4")

def send_to_telegram(video_path, caption):
    url_video = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendVideo"
    with open(video_path, "rb") as video:
        requests.post(url_video, data={"chat_id": TELEGRAM_CHAT_ID}, files={"video": video})

    url_msg = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
    requests.post(url_msg, data={"chat_id": TELEGRAM_CHAT_ID, "text": caption})

async def main():
    history = load_history()

    print("১. নতুন টপিক ও ১০-দৃশ্যের উজ্জ্বল ইনফোগ্রাফিক স্ক্রিপ্ট তৈরি হচ্ছে...")
    data, used_idx = generate_content(history)
    print(f"আজকের টপিক (#{used_idx + 1}):", data["topic_title"])

    print("২. উজ্জ্বল কালার থিম, ৬-ধাপের মোশন ও ভলিউম-ড্রপ ছাড়া সাউন্ড রেন্ডার হচ্ছে...")
    await render_video_scenes(data["scenes"], used_idx)

    print("৩. টেলিগ্রামে পাঠানো হচ্ছে...")
    send_to_telegram("final_video.mp4", data["fb_caption"])

    history["used_topics"].append(data["topic_title"])
    if used_idx not in history["used_indices"]:
        history["used_indices"].append(used_idx)
    history["last_index"] = used_idx
    save_history(history)
    print("সম্পন্ন!")

if __name__ == "__main__":
    asyncio.run(main())
