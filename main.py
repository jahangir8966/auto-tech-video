import os
import re
import json
import wave
import math
import struct
import random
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

# ৬টি উজ্জ্বল ও প্রিমিয়াম কালার থিম
COLOR_THEMES = [
    {
        "name": "Cyber Cyan & Electric Blue",
        "bg": "radial-gradient(circle at 20% 20%, #0284c7 0%, #1e3a8a 45%, #070b19 95%)",
        "card_bg": "rgba(10, 18, 38, 0.90)",
        "card_border": "#38bdf8",
        "primary": "#00f2fe",
        "btn_bg": "linear-gradient(135deg, #0284c7, #2563eb)",
        "hl_color": "#fde047",
        "glow": "rgba(56, 189, 248, 0.65)"
    },
    {
        "name": "Royal Purple & Neon Magenta",
        "bg": "radial-gradient(circle at 20% 20%, #9333ea 0%, #4c1d95 45%, #0d051c 95%)",
        "card_bg": "rgba(24, 10, 48, 0.90)",
        "card_border": "#f0abfc",
        "primary": "#f472b6",
        "btn_bg": "linear-gradient(135deg, #9333ea, #db2777)",
        "hl_color": "#fde047",
        "glow": "rgba(240, 171, 252, 0.65)"
    },
    {
        "name": "Emerald Neon & Bright Teal",
        "bg": "radial-gradient(circle at 20% 20%, #059669 0%, #064e3b 45%, #03110f 95%)",
        "card_bg": "rgba(5, 30, 25, 0.90)",
        "card_border": "#6ee7b7",
        "primary": "#2dd4bf",
        "btn_bg": "linear-gradient(135deg, #059669, #0d9488)",
        "hl_color": "#fef08a",
        "glow": "rgba(110, 231, 183, 0.65)"
    },
    {
        "name": "Crimson Sunset & Gold",
        "bg": "radial-gradient(circle at 20% 20%, #e11d48 0%, #7f1d1d 45%, #140407 95%)",
        "card_bg": "rgba(40, 8, 16, 0.90)",
        "card_border": "#fdba74",
        "primary": "#fbbf24",
        "btn_bg": "linear-gradient(135deg, #ea580c, #e11d48)",
        "hl_color": "#7dd3fc",
        "glow": "rgba(253, 186, 116, 0.65)"
    },
    {
        "name": "Electric Indigo & Sky",
        "bg": "radial-gradient(circle at 20% 20%, #4f46e5 0%, #312e81 45%, #070714 95%)",
        "card_bg": "rgba(18, 16, 48, 0.90)",
        "card_border": "#a5b4fc",
        "primary": "#38bdf8",
        "btn_bg": "linear-gradient(135deg, #4f46e5, #0284c7)",
        "hl_color": "#fde047",
        "glow": "rgba(165, 180, 252, 0.65)"
    },
    {
        "name": "Deep Ocean & Neon Lime",
        "bg": "radial-gradient(circle at 20% 20%, #0369a1 0%, #0f172a 50%, #020617 95%)",
        "card_bg": "rgba(12, 24, 48, 0.90)",
        "card_border": "#67e8f9",
        "primary": "#bef264",
        "btn_bg": "linear-gradient(135deg, #0891b2, #16a34a)",
        "hl_color": "#bef264",
        "glow": "rgba(103, 232, 249, 0.65)"
    }
]

# ৫টি সম্পূর্ণ আলাদা ভিজ্যুয়াল আর্কিটেকচার
VIDEO_ARCHITECTURES = [
    {
        "id": "ARCH_CENTER_SPOTLIGHT",
        "name": "Center Spotlight & Floating Orbit Cards",
        "desc": "মাঝখানে মূল ডিভাইস বা আইকনের বড় অ্যানিমেশন থাকবে এবং চারপাশে তথ্যগুলো ভেসে উঠবে।"
    },
    {
        "id": "ARCH_KINETIC_GRID",
        "name": "Full-Screen Kinetic Cards & Big Typography",
        "desc": "বড় বড় গ্রিড কার্ড, আইকন ও মোশন টাইপোগ্রাফি দিয়ে পুরো স্ক্রিন সাজানো থাকবে।"
    },
    {
        "id": "ARCH_SPLIT_BATTLE",
        "name": "Split-Screen VS Comparison",
        "desc": "স্ক্রিন দুই ভাগে বিভক্ত হয়ে বাম পাশে ভুল ধারণা/আগের অবস্থা এবং ডান পাশে আসল সত্য/নতুন প্রযুক্তি দেখাবে।"
    },
    {
        "id": "ARCH_TIMELINE_FLOW",
        "name": "Horizontal Step-by-Step Timeline",
        "desc": "উপরে হেডলাইন এবং নিচে পাশাপাশি ৩টি কানেক্টেড কার্ড অ্যানিমেশন হয়ে জ্বলে উঠবে।"
    },
    {
        "id": "ARCH_INVESTIGATIVE_HUD",
        "name": "Cyber HUD Radar & Alert Matrix",
        "desc": "মাঝখানে লাইভ স্ক্যানার এবং পাশে তথ্য ম্যাট্রিক্স কার্ড দেখাবে।"
    }
]

# ১৩০টি ভাইরাল ও বৈচিত্র্যময় টেক টপিক (AI ইনকাম, AI জটিল কাজ, AI চাকরি, DSLR মোবাইল ফটো-ভিডিও, সাইন্স ও সাইবার সিকিউরিটি)
DIVERSE_TOPICS_130 = [
    # ১-৩০: AI Income, Complex AI Tasks, AI Jobs & Mobile DSLR (অল্টারনেট করে সাজানো)
    "এআই কাজে লাগিয়ে ঘরে বসে মাসে ভালো টাকা ইনকাম করার ৫টি পরীক্ষিত ও বাস্তব উপায় যা এখনই শুরু করা যায়",
    "দামি ডিএসএলআর (DSLR) ক্যামেরা ছাড়াই সাধারণ স্মার্টফোনের প্রো মোড (Pro Mode) দিয়ে ব্যাকগ্রাউন্ড ব্লার ও সিনেম্যাটিক ফটো তোলার গোপন সেটিংস",
    "অফিসের ঘণ্টার পর ঘণ্টা সময় লাগা জটিল এক্সেল ডেটা, হিসাব-নিকাশ ও প্রেজেন্টেশন রিপোর্ট এআই দিয়ে মাত্র ২ মিনিটে তৈরি করার কৌশল",
    "এআই দক্ষ ব্যক্তিদের জন্য দেশি ও বিদেশি কোম্পানিতে রিমোট চাকরির বিশাল সুযোগ এবং কোন ৩টি এআই স্কিল থাকলে চাকরি নিশ্চিত",
    "এআই দিয়ে আপনার হুবহু কণ্ঠ ক্লোন করে পরিবারকে ফোন দিয়ে বিপদের কথা বলে বিকাশ বা নগদে টাকা হাতিয়ে নেওয়ার নতুন ফাঁদ ও বাঁচার উপায়",
    "সাধারণ মোবাইল দিয়ে শুট করা ভিডিওকে এআই কালার গ্রেডিং ও স্টেবিলাইজেশন দিয়ে হুবহু ডিএসএলআর ও সিনেমার মতো লুক দেওয়ার কৌশল",
    "কোনো কোডিং বা টেকনিক্যাল ডিগ্রি ছাড়াই শুধু এআই দিয়ে ওয়েবসাইট ও মোবাইল অ্যাপ তৈরি করে ক্লায়েন্টদের কাছে বিক্রি করে ইনকামের উপায়",
    "জটিল আইনি চুক্তিপত্র, বড় পিডিএফ বই বা গবেষণাপত্রের সারসংক্ষেপ ও ভুলত্রুটি এআই দিয়ে মাত্র ৩০ সেকেন্ডে বের করার জাদুকরী উপায়",
    "বিদেশি টেক কোম্পানিগুলোতে এআই ট্রেনার (AI Trainer) এবং ডেটা অ্যানোটেটর হিসেবে পার্ট-টাইম ও ফুল-টাইম রিমোট চাকরি পাওয়ার গাইডলাইন",
    "ফোনের ক্যামেরায় থাকা এক্সপোজার (EV), আইএসও (ISO) এবং শাটার স্পিড নিয়ন্ত্রণ করে রাতের অন্ধকারেও ডিএসএলআর-এর মতো ঝকঝকে ছবি তোলার উপায়",

    # ১১-৩০
    "ফেসবুক ও ইউটিউবে চেহারা না দেখিয়ে শুধু ফ্রি এআই টুলস দিয়ে অ্যানিমেশন ভিডিও বানিয়ে মনিটাইজেশন থেকে টাকা ইনকামের সম্পূর্ণ রোডম্যাপ",
    "কঠিন ইংরেজি ইমেইল, প্রজেক্ট প্রপোজাল ও ব্যবসার মার্কেটিং প্ল্যান এআই দিয়ে একজন এক্সপার্টের মতো নির্ভুলভাবে লেখার কৌশল",
    "এআই এজেন্ট অটোমেশন (AI Agents) শিখে কীভাবে আপনি ছোট ব্যবসা ও ই-কমার্স কোম্পানির কাস্টমার সাপোর্ট ও সেলস অটোমেটিক করে আয় করবেন",
    "মোবাইলে তোলা সাধারণ ছবিতে ফ্রি এআই লেন্স ব্লার ও লাইটিং এডিট ব্যবহার করে ১ ক্লিকে স্টুডিও পোর্ট্রেট ও ডিএসএলআর বোকেহ ইফেক্ট দেওয়ার উপায়",
    "ফ্রিল্যান্সিং মার্কেটপ্লেসে (Fiverr ও Upwork) এআই কনটেন্ট ক্রিয়েশন, ভিডিও এডিটিং ও গ্রাফিক্স সার্ভিস দিয়ে দ্রুত অর্ডার পাওয়ার গোপন কৌশল",
    "বাসার ওয়াইফাই রাউটার ঘরের ঠিক কোন জায়গায় ও কোন উচ্চতায় রাখলে পুরো বাড়িতে দ্বিগুণ স্পিড পাওয়া যায় তার বৈজ্ঞানিক নিয়ম",
    "যেকোনো জটিল প্রোগ্রামিং কোড লেখা, পুরনো ওয়েবসাইটের বাগ বা এরর খুঁজে ঠিক করা এআই দিয়ে একজন সিনিয়র ডেভেলপারের মতো করার উপায়",
    "প্রম্পট ইঞ্জিনিয়ারিং (Prompt Engineering) কী এবং শুধু সঠিক নির্দেশনা লেখা শিখে দেশি-বিদেশি কোম্পানিতে উচ্চ বেতনের চাকরি পাওয়ার উপায়",
    "স্মার্টফোনের ভিডিও রেকর্ডিংয়ে ফ্রেম রেট (60fps) ও বিটরেট সেটিংস পরিবর্তন করে স্মুথ স্লো-মোশন ও ডিএসএলআর মানের ভিডিও করার উপায়",
    "এআই দিয়ে ডিজিটাল প্রোডাক্ট যেমন ই-বুক, প্ল্যানার ও ডিজাইন টেমপ্লেট তৈরি করে অনলাইনে প্যাসিভ ইনকাম করার সেরা প্ল্যাটফর্মগুলো",

    # ২১-৪০
    "সমুদ্রের তলদেশ দিয়ে সাবমেরিন কেবলের মাধ্যমে কীভাবে পুরো পৃথিবীর ইন্টারনেট আমাদের ফোনে এসে পৌঁছায় তার অবাক করা প্রযুক্তি",
    "গুগল, মাইক্রোসফট ও আন্তর্জাতিক সংস্থাগুলোর ফ্রি এআই কোর্স ও সার্টিফিকেট অর্জন করে চাকরির বাজারে নিজেকে সবার চেয়ে এগিয়ে রাখার উপায়",
    "পুরাতন স্লো হয়ে যাওয়া ল্যাপটপ বা কম্পিউটার কোনো টাকা খরচ না করে উইন্ডোজের ৩টি গোপন কমান্ড দিয়ে সুপার ফাস্ট করার উপায়",
    "এআই ভয়েসওভার ও ডাবিং আর্টিস্ট হিসেবে ইউটিউবার ও কোম্পানিগুলোর ভিডিও বিভিন্ন ভাষায় অনুবাদ করে অনলাইনে টাকা ইনকামের উপায়",
    "ফোনের ক্যামেরা লেন্স পরিষ্কার থাকার পরও কেন ছবি ঘোলা বা ফ্যাকাসে আসে—লেন্স কোটিং ও গুগল ক্যামেরা (GCam) ব্যবহারের আসল রহস্য",
    "বড় বড় হিসাব-নিকাশ, ট্যাক্স ক্যালকুলেশন ও ব্যবসার লাভ-ক্ষতির জটিল চার্ট এআই টুলসের মাধ্যমে চোখের পলকে সমাধান করার কৌশল",
    "ইলন মাস্কের স্টারলিংক স্যাটেলাইট ইন্টারনেট কীভাবে কোনো টাওয়ার ছাড়াই পাহাড়, সমুদ্র ও দুর্গম গ্রামে হাই-স্পিড ইন্টারনেট দিচ্ছে",
    "এআই দিয়ে প্রফেশনাল সিভি, পোর্টফোলিও তৈরি এবং এআই মক ইন্টারভিউয়ের মাধ্যমে দেশি-বিদেশি চাকরির ইন্টারভিউতে সফল হওয়ার উপায়",
    "মোবাইল দিয়ে চলন্ত গাড়ি বা হাঁটার সময় ভিডিও করলে হাত কাঁপা বন্ধ করে গিম্বল ও ডিএসএলআর-এর মতো স্থির ভিডিও করার গোপন সেটিংস",
    "এটিএম বুথ বা শপিং মলে কার্ড পাঞ্চ করার সময় কোন ছোট বিষয়টি খেয়াল না করলে আপনার কার্ডের সব তথ্য কপি হয়ে যেতে পারে",

    # ৩১-৫০
    "ই-কমার্স ও এফ-কমার্স ব্যবসায়ীদের জন্য এআই দিয়ে পণ্যের প্রফেশনাল বিজ্ঞাপন, ছবি ও ক্যাপশন বানিয়ে এজেন্সি ব্যবসা শুরু করার উপায়",
    "পোর্ট্রেট ফটোগ্রাফিতে গোল্ডেন আওয়ার এবং ফোনের গ্রিড লাইন (Rule of Thirds) ব্যবহার করে ডিএসএলআর লেভেলের কম্পোজিশন তৈরির নিয়ম",
    "রাতে সারারাত ফোন চার্জে লাগিয়ে রাখলে আসলেই কি ব্যাটারি নষ্ট হয় নাকি ফোনের চিপ চার্জ আটকে দেয়—প্রযুক্তির আসল সত্য জানুন",
    "ভবিষ্যতের এআই যুগে কোন ১০টি সাধারণ চাকরি হারিয়ে যাবে এবং কোন নতুন ১০টি এআই স্কিল শিখলে চাকরির অভাব হবে না",
    "মোবাইলের র (RAW) ফরম্যাটে ছবি তুলে লাইটরুম মোবাইলে কালার গ্রেডিং করলে কীভাবে দামি ক্যামেরার মতো ডাইনামিক রেঞ্জ পাওয়া যায়",
    "চুম্বকের ওপর ভেসে চলা ম্যাগলেভ বুলেট ট্রেন কীভাবে ঘণ্টায় ৬০০ কিলোমিটার গতিতে চলে এবং সাধারণ ট্রেনের চেয়ে কেন নিরাপদ",
    "ছাত্রছাত্রীদের জন্য এমন ৩টি ফ্রি এআই টুলস যা গণিত, বিজ্ঞান ও কোডিংয়ের সবচেয়ে জটিল সমস্যাগুলো ধাপে ধাপে বুঝিয়ে সমাধান করে দেয়",
    "ফোন দিয়ে প্রোডাক্ট ফটোগ্রাফি ও ফুড ফটোগ্রাফি করে অনলাইন শপের জন্য ডিএসএলআর মানের বিজ্ঞাপন ছবি তোলার ঘরোয়া টেকনিক",
    "ফেসবুক পেইজ বা রিলসে ভিডিও ভাইরাল না হওয়ার আসল কারণ এবং অ্যালগরিদমকে কাজে লাগিয়ে অর্গানিক রিচ বাড়ানোর গোপন টেকনিক",
    "এআই কপিরাইটিং ও এসইও (SEO) ব্লগিং শিখে গুগল অ্যাডসেন্স ও অ্যাফিলিয়েট মার্কেটিংয়ের মাধ্যমে ডলার ইনকাম করার বাস্তব গাইডলাইন",

    # ৪১-৬০
    "ফোনের ক্যামেরায় ১০৮ মেগাপিক্সেল লেখা থাকলেও কেন আইফোনের ১২ মেগাপিক্সেল ক্যামেরায় ছবি অনেক বেশি সুন্দর ও ন্যাচারাল আসে",
    "বিমানের ব্ল্যাক বক্স আসলে কী এবং ভয়াবহ বিমান দুর্ঘটনা বা আগুনে পুড়ে যাওয়ার পরও এটি কীভাবে অক্ষত থাকে",
    "এআই ভিডিও এডিটর হিসেবে রিলস ও শর্টস ভিডিওতে অটো-ক্যাপশন, বি-রোল ও সাউন্ড ইফেক্ট বসিয়ে কনটেন্ট ক্রিয়েটরদের সাথে কাজ করে আয়",
    "মোবাইল দিয়ে রাতের আকাশের চাঁদ ও তারা (Astrophotography) পরিষ্কারভাবে তোলার জন্য ফোনের লং এক্সপোজার সেটিংস",
    "ফোনের ব্যাকগ্রাউন্ড থেকে রিসেন্ট অ্যাপ বারবার ক্লিয়ার করলে ব্যাটারি বাঁচে নাকি উল্টো আরও বেশি চার্জ শেষ হয়—আসল সত্য জানুন",
    "যেকোনো বিদেশি ভাষা শেখা বা বিদেশি ক্লায়েন্টদের সাথে লাইভ মিটিংয়ে এআই রিয়েল-টাইম ট্রান্সলেটর ব্যবহার করে জটিল কাজ সহজ করার উপায়",
    "সিসিটিভি ক্যামেরা অন্ধকার রাতেও কীভাবে মানুষের চেহারা ও গাড়ির নাম্বার প্লেট একদম পরিষ্কার দেখতে পায় তার ইনফ্রারেড প্রযুক্তি",
    "কর্পোরেট অফিসে এআই টুলস ব্যবহার করে যারা সাধারণ কর্মীদের চেয়ে ৩ গুণ দ্রুত কাজ করেন, কোম্পানিগুলো কেন তাদের বেশি বেতন ও প্রমোশন দেয়",
    "ফোনের জুম লেন্স ব্যবহার না করে কেন ২এক্স বা ৫এক্স অপটিক্যাল লেন্সে ছবি তুললে ডিএসএলআর-এর মতো ন্যাচারাল ডেপথ পাওয়া যায়",
    "লিফটের তার ছিঁড়ে গেলেও কেন লিফট কখনো নিচে আছড়ে পড়ে না—লিফটের ভেতরে লুকানো সেই সেফটি ব্রেক প্রযুক্তি জানুন",

    # ৫১-৭০
    "ফ্রি এআই টুলস দিয়ে ছোটদের শিক্ষামূলক গল্পের বই ও কার্টুন তৈরি করে অ্যামাজন ও ইউটিউব থেকে টাকা ইনকামের সম্পূর্ণ পদ্ধতি",
    "মোবাইলে ভিডিও করার সময় অডিওতে বাতাস ও বাইরের নয়েজ দূর করে এআই অডিও এনহ্যান্সার দিয়ে স্টুডিও মাইক্রোফোনের মতো সাউন্ড করার উপায়",
    "ব্লুটুথ ইয়ারবাড বা এয়ারপডস সবসময় কানে লাগিয়ে রাখলে কানের পর্দা ও মস্তিষ্কের ওপর কী প্রভাব পড়ে এবং নিরাপদ ব্যবহারের নিয়ম",
    "এআই দিয়ে লোগো, ব্র্যান্ডিং কিট ও সোশ্যাল মিডিয়া পোস্ট ডিজাইন করে স্থানীয় ও আন্তর্জাতিক ব্যবসায়ীদের সার্ভিস দিয়ে ইনকামের উপায়",
    "স্মার্টওয়াচ ও ফিটনেস ব্যান্ড কীভাবে আমাদের হাতের কব্জি থেকে হার্টবিট ও রক্তের অক্সিজেন মেপে ফেলে তার ভেতরের সেন্সর রহস্য",
    "হোয়াটসঅ্যাপ ও মেসেঞ্জারে ছবি বা ভিডিও পাঠালে ঘোলা হয়ে যাওয়া বন্ধ করে অরিজিনাল এইচডি কোয়ালিটিতে পাঠানোর গোপন সেটিংস",
    "কোয়ান্টাম কম্পিউটার কী এবং এটি তৈরি হলে কেন বর্তমানের সব পাসওয়ার্ড ও ব্যাংকিং সিকিউরিটি কয়েক সেকেন্ডে ভেঙে যেতে পারে",
    "মার্কেটিং, সেলস ও কাস্টমার সার্ভিস সেক্টরে এআই দক্ষ ব্যক্তিদের চাহিদা কেন আকাশচুম্বী এবং কীভাবে নিজেকে এই চাকরির জন্য তৈরি করবেন",
    "পাওয়ার ব্যাংক কেনার সময় ১০০০০ বা ২০০০০ এমএএইচ লেখা থাকলেও কেন ফোন মাত্র ২ বার চার্জ হয়—ব্যাটারি ক্যাপাসিটির আসল হিসাব",
    "সোলার প্যানেল কীভাবে সূর্যের আলো থেকে সরাসরি বিদ্যুৎ তৈরি করে এবং মেঘলা দিনে বা রাতে এটি কীভাবে কাজ করে",

    # ৬১-৮০
    "মোবাইল ফটোগ্রাফিতে ম্যাক্রো মোড (Macro Mode) ব্যবহার করে ফুল, পোকামাকড় ও ক্ষুদ্র বস্তুর ডিএসএলআর মানের ক্লোজ-আপ ছবি তোলার নিয়ম",
    "নকল বা কপি ইয়ারফোন ও চার্জার চেনার ৩টি সহজ উপায় যা প্যাকেট না খুলেই খালি চোখে দেখে ধরা যায়",
    "এআই চ্যাটবট ডেভেলপমেন্ট শিখে বিভিন্ন ফেসবুক পেইজ ও ওয়েবসাইটের জন্য অটোমেটিক কাস্টমার সাপোর্ট বট বানিয়ে আয় করার কৌশল",
    "ইলেকট্রিক গাড়ি ও বাইকের ব্যাটারি কীভাবে কাজ করে এবং পেট্রোল গাড়ির তুলনায় এর খরচ ও ভবিষ্যৎ কেমন হতে যাচ্ছে",
    "ফেসবুকে আপলোড করা সাধারণ ছবি থেকে এআই ডিপফেক প্রযুক্তি দিয়ে ভুয়া ভিডিও বানিয়ে ব্ল্যাকমেইল করার ফাঁদ ও প্রোফাইল সুরক্ষা",
    "থ্রিডি প্রিন্টার দিয়ে এখন কীভাবে শুধু প্লাস্টিক নয় বরং আস্ত বসবাসের বাড়ি ও মানুষের কৃত্রিম অঙ্গ তৈরি করা হচ্ছে",
    "ফোনের ক্যামেরায় এইচডিআর (HDR) এবং এআই সিন অপ্টিমাইজার কখন অন রাখবেন আর কখন অফ রাখলে ছবি আরও বাস্তবসম্মত আসবে",
    "ফ্রি সফটওয়্যার বা ক্র্যাক ফাইল ডাউনলোড করলে কীভাবে গোপনে র‍্যানসমওয়্যার ভাইরাস ঢুকে আপনার সব ফাইল লক করে দিতে পারে",
    "ওয়্যারলেস চার্জিং কীভাবে কোনো তার ছাড়াই বাতাসের মধ্য দিয়ে ফোনের ব্যাটারিতে বিদ্যুৎ পাঠায় এবং এর সুবিধা ও অসুবিধা",
    "এআই দিয়ে প্রফেশনাল প্রেজেন্টেশন স্লাইড ও পিচ ডেক তৈরি করে কর্পোরেট ক্লায়েন্ট ও শিক্ষার্থীদের জন্য কাজ করার নতুন ক্যারিয়ার",

    # ৭১-৯০
    "আকাশে ওড়া বিমান কীভাবে ঘন মেঘ ও অন্ধকার রাতের মধ্যেও পথ না হারিয়ে নির্দিষ্ট রানওয়েতে নিখুঁতভাবে অবতরণ করে",
    "গুগল সার্চে যেকোনো তথ্য সাধারণ মানুষের চেয়ে ১০ গুণ দ্রুত ও নিখুঁতভাবে খুঁজে বের করার ৫টি গোপন সার্চ ট্রিকস",
    "ফ্রি পাবলিক ওয়াইফাই ব্যবহার করে ব্যাংকিং অ্যাপ বা ফেসবুকে লগইন করলে হ্যাকাররা কীভাবে ডেটা চুরি করে (Man-in-the-Middle Attack)",
    "পুরাতন সাদাকালো বা ঝাপসা পারিবারিক ছবি ফ্রি এআই টুল দিয়ে এক ক্লিকে একদম নতুন রঙিন এইচডি ছবিতে রূপান্তর করার উপায়",
    "উইন্ডোজ কম্পিউটার বা ল্যাপটপের কিবোর্ডের এমন ৫টি জাদুকরী শর্টকাট যা জানলে মাউস ছাড়াই অফিসের কাজ অর্ধেক সময়ে শেষ হবে",
    "কুরিয়ার ডেলিভারি বা ব্যাংক অফিসারের ছদ্মবেশে কল করে ওটিপি ও পিন হাতিয়ে নেওয়ার নতুন মনস্তাত্ত্বিক কৌশল ও বাঁচার উপায়",
    "পেনড্রাইভ বা মেমোরি কার্ডে ভাইরাস ঢুকে সব ফাইল শর্টকাট বা গায়েব হয়ে গেলে কোনো সফটওয়্যার ছাড়াই ফাইল ফিরিয়ে আনার নিয়ম",
    "স্মার্ট ইনভার্টার এসি ও ফ্রিজ কীভাবে সাধারণ এসি ও ফ্রিজের তুলনায় প্রতি মাসে অর্ধেক বিদ্যুৎ বিল বাঁচায়",
    "আপনার অজান্তেই আপনার জাতীয় পরিচয়পত্র দিয়ে কয়টি সিম তোলা হয়েছে তা চেক করার ও অপ্রয়োজনীয় সিম বন্ধ করার নিয়ম",
    "রোবট ভ্যাকুয়াম ক্লিনার কীভাবে ঘরের ম্যাপ তৈরি করে নিজে থেকেই পুরো ঘরের ধুলোবালি পরিষ্কার করে আবার চার্জে বসে যায়",

    # ৮১-১১০
    "অনলাইন ব্যাংকিং ও মোবাইল ব্যাংকিং পিন সেট করার সময় কোন ৬টি ভুল পিন দিলে হ্যাকাররা ১ মিনিটেই অনুমান করে ফেলে",
    "ইনডাকশন চুলা কীভাবে আগুন ছাড়াই শুধু ম্যাগনেটিক ফিল্ড তৈরি করে কয়েক মিনিটে রান্না করে এবং গ্যাসের চেয়ে কতটা সাশ্রয়ী",
    "অপরিচিত কিউআর কোড স্ক্যান করলে কীভাবে আপনার ফোনে ক্ষতিকর অ্যাপ ইনস্টল হয়ে ব্যাংক একাউন্ট খালি হতে পারে",
    "নয়েজ ক্যানসেলিং হেডফোন কীভাবে বাইরের গাড়ির হর্ন ও কোলাহলকে উল্টো শব্দতরঙ্গ তৈরি করে পুরোপুরি নিস্তব্ধ করে দেয়",
    "হোয়াটসঅ্যাপে স্ক্রিন শেয়ারিং অপশন চালু করিয়ে প্রতারকরা কীভাবে আপনার মোবাইলের ওটিপি সরাসরি দেখে টাকা সরিয়ে নেয়",
    "অপটিক্যাল ফাইবার কেবল কীভাবে কাঁচের সরু তন্তুর ভেতর দিয়ে আলোর গতিতে আমাদের বাসায় ইন্টারনেট পৌঁছে দেয়",
    "পুরাতন ফোন বিক্রি করার আগে সাধারণ ফ্যাক্টরি রিসেট করলেও কীভাবে ডেটা রিকভারি অ্যাপ দিয়ে ডিলিট করা ছবি ফিরিয়ে আনা যায়",
    "স্মার্টফোনের ওলেড (OLED) ও অ্যামোলেড ডিসপ্লে কীভাবে সাধারণ এলসিডি ডিসপ্লের চেয়ে অনেক বেশি রঙিন ও ব্যাটারি সাশ্রয়ী হয়",
    "ফোনের ক্লিপবোর্ডে কপি করা পাসওয়ার্ড বা বিকাশ নাম্বার থার্ড পার্টি অ্যাপ কীভাবে গোপনে পড়ে ফেলে ও তার প্রতিকার",
    "আধুনিক গাড়িতে থাকা এয়ারব্যাগ কীভাবে দুর্ঘটনার মাত্র ০.০৩ সেকেন্ডের মধ্যে খুলে গিয়ে চালক ও যাত্রীর জীবন বাঁচায়",

    # ৯১-১৩০
    "গুগল ড্রাইভের ফ্রি ১৫ জিবি স্টোরেজ ভরে গেলে কোনো ফাইল না মুছেই কীভাবে আরও ফ্রি ক্লাউড স্টোরেজ ব্যবহার করবেন",
    "মাইক্রোওয়েভ ওভেন কীভাবে কোনো আগুন ছাড়াই খাবারের ভেতরের পানির অণুকে কাঁপিয়ে মাত্র ১ মিনিটে খাবার গরম করে",
    "ওয়াইফাই পাসওয়ার্ড ভুলে গেলে কানেক্ট থাকা ল্যাপটপ বা ফোন থেকে ১ মিনিটেই সেই পাসওয়ার্ড বের করার নিয়ম",
    "থার্মাল ক্যামেরা কীভাবে অন্ধকারের মধ্যেও মানুষের শরীরের তাপমাত্রা দেখে দেয়ালের আড়াল বা জঙ্গলে মানুষ খুঁজে বের করে",
    "ফোন পানিতে পড়ে গেলে চালের বস্তায় রাখা কেন ভুল এবং স্পিকার থেকে পানি বের করার সঠিক বৈজ্ঞানিক উপায়",
    "ব্লকচেইন প্রযুক্তি কীভাবে ব্যাংকিং ও তথ্য সংরক্ষণের ব্যবস্থাকে এমনভাবে নিরাপদ করে যেখানে কোনো তথ্য বদলানো অসম্ভব",
    "বিপদে পড়লে বা রাস্তায় আক্রান্ত হলে পকেটে থাকা অবস্থাতেই পাওয়ার বাটনে ৩ বার চাপ দিয়ে পরিবারকে লাইভ লোকেশন পাঠানোর নিয়ম",
    "ড্রোন প্রযুক্তি এখন শুধু ভিডিও করার জন্য নয় বরং কৃষিকাজ, জরুরি ওষুধ ডেলিভারি ও উদ্ধারকাজে কীভাবে ব্যবহৃত হচ্ছে",
    "ই-সিম (eSIM) কী এবং প্লাস্টিকের সিম কার্ড ছাড়াই ফোনের ভেতরে থাকা চিপ কীভাবে মোবাইল নেটওয়ার্কের সাথে যুক্ত হয়",
    "ইন্টারনেট অফ থিংস (IoT) কীভাবে আমাদের ঘরের সব যন্ত্রপাতিকে একে অপরের সাথে কথা বলার ও নিজে থেকে কাজ করার ক্ষমতা দিচ্ছে",
    "গুগল ম্যাপস কীভাবে ট্রাফিক জ্যাম আসার আগেই বলে দেয় কোন রাস্তায় জ্যাম লেগে আছে এবং কত মিনিট সময় লাগবে",
    "মহাকাশে থাকা আন্তর্জাতিক স্পেস স্টেশনে নভোচারীরা কীভাবে পানি পান করেন, ঘুমান এবং শূন্য মাধ্যাকর্ষণে কাজ করেন",
    "ব্লুটুথ ট্র্যাকার বা এয়ারট্যাগ কীভাবে চাবি, মানিব্যাগ বা লাগেজ হারিয়ে গেলে ম্যাপে একদম নিখুঁত লোকেশন দেখিয়ে দেয়",
    "ই-বুক রিডার (Kindle) স্ক্রিন কীভাবে মোবাইলের মতো চোখের ক্ষতি না করে একদম আসল কাগজের বইয়ের মতো অনুভূতি দেয়",
    "ভার্চুয়াল রিয়েলিটি বা ভিআর হেডসেট পরলে আমাদের চোখ ও মস্তিষ্ক কীভাবে কৃত্রিম জগতকে বাস্তব বলে বিশ্বাস করতে শুরু করে",
    "ডিজিটাল সিগনেচার ও ই-কেওয়াইসি (e-KYC) কীভাবে ঘরে বসেই মাত্র ৫ মিনিটে ব্যাংক একাউন্ট খোলার বিপ্লব ঘটিয়েছে",
    "ক্লাউড কম্পিউটিং কী এবং বড় বড় কোম্পানিগুলো কেন নিজেদের সার্ভার না রেখে অ্যামাজন ও গুগলের ক্লাউড ভাড়া নেয়",
    "গাড়ির এবিএস (ABS) ব্রেকিং সিস্টেম কীভাবে পিচ্ছিল রাস্তায় চাকা লক না করে গাড়িকে নিয়ন্ত্রণে রেখে নিরাপদে থামায়",
    "এআই রোবট ও অটোমেশনের এই নতুন যুগে নিজেকে আপডেট রেখে কীভাবে আপনি একজন সফল ডিজিটাল উদ্যোক্তা হয়ে উঠবেন",
    "ছোট বা মাঝারি ব্যবসায় এআই টুলস ব্যবহার করে কীভাবে কর্মী খরচ কমিয়ে এবং কাস্টমার সার্ভিস উন্নত করে দ্বিগুণ লাভ করা যায়"
]

def load_history():
    if os.path.exists(HISTORY_FILE):
        with open(HISTORY_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
            if "used_indices" not in data:
                last_idx = data.get("last_index", -1)
                data["used_indices"] = list(range(last_idx + 1)) if last_idx >= 0 else []
            return data
    return {"used_topics": [], "used_indices": [], "last_index": -1}

def save_history(history):
    history["used_topics"] = history["used_topics"][-300:]
    with open(HISTORY_FILE, "w", encoding="utf-8") as f:
        json.dump(history, f, ensure_ascii=False, indent=2)

# ================= PURE PYTHON PCM AUDIO MIXER & SFX ENGINE =================
def make_sfx_samples(kind):
    sr = SAMPLE_RATE
    out = []
    if kind == "whoosh":
        dur = 0.28
        for i in range(int(sr * dur)):
            t = i / sr
            env = math.sin(math.pi * t / dur) ** 1.5
            freq = 150 + 500 * (t / dur)
            val = env * (0.5 * math.sin(2 * math.pi * freq * t) + 0.3 * math.sin(2 * math.pi * (freq * 1.6) * t))
            out.append(int(max(-1, min(1, val)) * 16500))
    elif kind == "pop":
        dur = 0.085
        for i in range(int(sr * dur)):
            t = i / sr
            env = math.exp(-34 * t)
            freq = 380 + 600 * (t / dur)
            val = env * math.sin(2 * math.pi * freq * t)
            out.append(int(max(-1, min(1, val)) * 19500))
    elif kind == "click":
        dur = 0.065
        for i in range(int(sr * dur)):
            t = i / sr
            env = math.exp(-52 * t)
            val = env * (0.65 * math.sin(2 * math.pi * 1350 * t) + 0.35 * math.sin(2 * math.pi * 2700 * t))
            out.append(int(max(-1, min(1, val)) * 20500))
    elif kind == "chime":
        dur = 0.36
        for i in range(int(sr * dur)):
            t = i / sr
            env = math.exp(-8.5 * t)
            val = env * (0.6 * math.sin(2 * math.pi * 1046.5 * t) + 0.4 * math.sin(2 * math.pi * 1567.98 * t))
            out.append(int(max(-1, min(1, val)) * 17500))
    elif kind == "blip":
        dur = 0.10
        for i in range(int(sr * dur)):
            t = i / sr
            env = math.exp(-26 * t)
            freq = 680 if t < 0.05 else 920
            val = env * math.sin(2 * math.pi * freq * t)
            out.append(int(max(-1, min(1, val)) * 18000))
    elif kind == "alert":
        dur = 0.32
        for i in range(int(sr * dur)):
            t = i / sr
            env = math.exp(-10 * t)
            val = env * (0.65 * math.sin(2 * math.pi * 98 * t) + 0.35 * math.sin(2 * math.pi * 196 * t))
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
    chords = [
        (220.0, 261.63, 329.63),
        (174.61, 220.0, 261.63),
        (130.81, 196.0, 261.63),
        (196.0, 246.94, 293.66)
    ]
    for i in range(total_samples):
        t = i / sr
        c_idx = int(t / 2.5) % len(chords)
        f1, f2, f3 = chords[c_idx]
        env = 0.65 + 0.35 * math.sin(2 * math.pi * 1.2 * t)
        arp_freq = f3 if (int(t * 3) % 2 == 0) else f2
        arp_env = math.exp(-6.0 * ((t * 3) % 1.0))
        bgm_signal = (
            0.32 * math.sin(2 * math.pi * f1 * t) +
            0.25 * math.sin(2 * math.pi * f2 * t) +
            0.20 * math.sin(2 * math.pi * f3 * t) +
            0.23 * arp_env * math.sin(2 * math.pi * arp_freq * 2 * t)
        )
        bgm_val = int(bgm_signal * env * 2200)
        mixed[i] = voice_samples[i] + bgm_val

    for delay_sec, sfx_kind in sfx_events:
        sfx_data = make_sfx_samples(sfx_kind)
        start_idx = int(delay_sec * sr)
        for j, s_val in enumerate(sfx_data):
            idx = start_idx + j
            if 0 <= idx < total_samples:
                mixed[idx] += s_val

    out_bytes = bytearray()
    for val in mixed:
        clamped = max(-32700, min(32700, val))
        out_bytes.extend(struct.pack("<h", clamped))

    with wave.open(output_wav_path, "wb") as wf:
        wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(sr)
        wf.writeframes(out_bytes)

# ================= UNIQUE MULTI-ARCHITECTURE STORY GENERATOR =================
def generate_content(history):
    client = genai.Client(api_key=GEMINI_API_KEY)
    
    used_indices = history.get("used_indices", [])
    if len(used_indices) >= len(DIVERSE_TOPICS_130):
        used_indices = []

    next_idx = 0
    for i in range(len(DIVERSE_TOPICS_130)):
        if i not in used_indices:
            next_idx = i
            break

    selected_category = DIVERSE_TOPICS_130[next_idx]
    arch = VIDEO_ARCHITECTURES[next_idx % len(VIDEO_ARCHITECTURES)]
    used_topics = history.get("used_topics", [])
    past_topics_str = ", ".join(used_topics[-40:]) if used_topics else "কোনোটিই না"

    prompt = f"""
    আজকের মূল বিষয়: "{selected_category}"।
    আজকের ভিডিওর ভিজ্যুয়াল আর্কিটেকচার: "{arch['id']} ({arch['desc']})"।
    আগের ব্যবহৃত পোস্ট (এগুলোর সাথে যেন একদমই না মেলে): [{past_topics_str}]

    তোমার কাজ হলো: প্রতিটি ভিডিও যাতে আগের ভিডিওর চেয়ে সম্পূর্ণ স্বতন্ত্র, ইউনিক ও দর্শকপ্রিয় হয়, সেভাবে ২ মিনিটের একটি চমৎকার মোশন-গ্রাফিক ভিডিওর জন্য ১০টি দৃশ্যের ডেটা এবং ক্যাপশন তৈরি করা।

    কঠোর নিয়মাবলি:
    ১. প্রথম লাইনেই দর্শককে চমকে দেওয়া কৌতূহলপূর্ণ হুক দেবে (কোনো ভূমিকা ছাড়া)।
    ২. "এটা কি শুধুই... নাকি...?" ধরনের বাক্য বা এম-ড্যাশ (—) একদমই ব্যবহার করবে না।
    ৩. শুধুমাত্র `fb_caption` এ সংবেদনশীল শব্দে '/' ব্যবহার করবে (যেমন: প্র/তা/র/ণা, বি/কা/শ, ন/গ/দ, হ্যা/ক, ক্লো/ন, ফাঁ/দ, আ/য়, টা/কা, ইন/কা/ম, ড/লা/র)। কিন্তু `thumbnail_title` বা `scenes` এর ভেতরে কোথাও কোনো '/' চিহ্ন দেবে না।
    ৪. থাম্বনেইল শিরোনাম (`thumbnail_title`) অবশ্যই **৪ থেকে ৫ শব্দের মধ্যে** সংক্ষিপ্ত ও জোরালো রাখবে যাতে স্ক্রিনের বাইরে কেটে না যায়।
    ৫. টপিকের ধরন অনুযায়ী (যেমন: এআই দিয়ে টাকা ইনকাম, জটিল কাজ সমাধান, এআই চাকরি, মোবাইল DSLR ফটো-ভিডিও, সাইন্স, গ্যাজেট বা সিকিউরিটি) নিচের বৈচিত্র্যময় লেআউটগুলো ব্যবহার করবে:
       - `kinetic_grid`: ৩টি বিশাল উজ্জ্বল গ্রিড কার্ড ও বড় লেখা
       - `center_orbit`: মাঝখানে মূল ডিভাইস/ক্যামেরা/আইকন ও চারপাশে ভাসমান তথ্য-কার্ড
       - `split_battle`: বাম পাশে লাল রঙে আগের জটিল/সাধারণ অবস্থা এবং ডান পাশে সবুজ রঙে এআই বা প্রো সমাধান
       - `timeline_flow`: পাশাপাশি ৩টি ধাপের কানেক্টেড টাইমলাইন কার্ড
       - `radar_scan`: মাঝখানে ঘূর্ণায়মান রাডার স্ক্যানার ও অ্যালার্ট কার্ড
       - `chat_scam`: চ্যাট/মেসেজ বাবল সিমুলেশন
       - `step_guide`: ফোনের বা ড্যাশবোর্ডের ভেতরে ক্লিক করার লাইভ গাইড
       - `toggle_guide`: বড় টগল সুইচ অন করার অ্যানিমেশন
       - `outro_cta`: শেষের সামারি ও কমেন্ট-শেয়ার বাটন (১০ নম্বর সিন অবশ্যই `outro_cta` হবে)।

    নিচের JSON ফরম্যাটে আউটপুট দাও (মোট ১০টি সিন):
    {{
      "topic_title": "ইউনিক শিরোনাম",
      "thumbnail_badge": "এআই ইনকাম / এআই চাকরি / স্মার্ট এআই / DSLR ফটো / ভাইরাল টেক",
      "thumbnail_title": "৪ থেকে ৫ শব্দের সংক্ষিপ্ত ও বড় শিরোনাম (কোনো '/' ছাড়া)",
      "thumbnail_highlight": "শিরোনামের যে ১-২টি শব্দ হলুদ রঙে হাইলাইট হবে",
      "fb_caption": "ফেসবুক পোস্টের ক্যাপশন (হুক + আকর্ষণীয় ব্যাখ্যা + 1️⃣, 2️⃣, 3️⃣ দিয়ে ৩টি মূল পয়েন্ট বা ধাপ + 📤 বোনাস তথ্য + কমেন্ট প্রশ্ন + হ্যাশট্যাগ)।",
      "scenes": [
        {{
          "layout": "kinetic_grid বা center_orbit বা split_battle বা timeline_flow",
          "heading": "দৃশ্যের বড় হেডলাইন (৪-৫ শব্দ)",
          "highlight_word": "হেডলাইনের হাইলাইট শব্দ",
          "theme_icon": "💼 বা 💰 বা 🤖 বা 📸 বা 🚀",
          "phone_main_title": "মূল টাইটেল",
          "phone_sub_text": "সাব-টেক্সট",
          "grid_cards": [
            {{"icon": "⚡", "title": "কার্ড ১ শিরোনাম", "desc": "সংক্ষিপ্ত তথ্য"}},
            {{"icon": "🔍", "title": "কার্ড ২ শিরোনাম", "desc": "সংক্ষিপ্ত তথ্য"}},
            {{"icon": "🛡️", "title": "কার্ড ৩ শিরোনাম", "desc": "সংক্ষিপ্ত তথ্য"}}
          ],
          "before_label": "সাধারণ পদ্ধতি / আগের অবস্থা",
          "before_value": "সময়সাপেক্ষ বা সাধারণ মান",
          "after_label": "এআই বা প্রো সমাধান",
          "after_value": "দ্রুত, স্মার্ট ও লাভজনক",
          "step_badge": "ধাপ ১",
          "steps_left": ["প্রথম পয়েন্ট", "দ্বিতীয় পয়েন্ট", "তৃতীয় পয়েন্ট"],
          "phone_title": "AI Workspace / Camera Pro / Dashboard",
          "phone_items": ["অপশন ১", "অপশন ২", "অপশন ৩"],
          "target_index": 2,
          "action_type": "click",
          "toggles": ["ফিচার ১", "ফিচার ২"],
          "cards": ["১ম পয়েন্ট", "২য় পয়েন্ট", "৩য় পয়েন্ট"],
          "question": "এই বিষয়টি আপনার আগে জানা ছিল কি?",
          "narration": "এই দৃশ্যের জন্য ২৫-৩৫ শব্দের প্রাণবন্ত বাংলাদেশি ভয়েসওভার।"
        }}
      ]
    }}
    """

    models_to_try = ['gemini-3.0-flash', 'gemini-3-flash-preview', 'gemini-flash-latest']
    try:
        for m in client.models.list():
            m_name = m.name.replace("models/", "")
            if "gemini" in m_name and "flash" in m_name and "tts" not in m_name and "native" not in m_name and "live" not in m_name and m_name not in models_to_try:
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
                    temperature=0.88
                ),
            )
            return json.loads(response.text), next_idx, arch["id"]
        except Exception as e:
            print(f"Script model {model_name} failed: {e}")
            continue
    raise Exception("All Gemini models failed!")

# ================= DEEP HEAVY MALE VOICE (GOOGLE VIDS ORUS + VOCAL BASS FORMANT) =================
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
    except Exception as e:
        print("Model discovery list warning:", e)

    config = types.LiveConnectConfig(
        response_modalities=["AUDIO"],
        speech_config=types.SpeechConfig(
            voice_config=types.VoiceConfig(
                prebuilt_voice_config=types.PrebuiltVoiceConfig(voice_name="Orus")
            )
        )
    )

    for mod in candidates:
        try:
            async with client.aio.live.connect(model=mod, config=config) as session:
                await session.send(input="হ্যালো", end_of_turn=True)
                async for resp in session.receive():
                    if resp.server_content:
                        print(f"✅ Active Google Vids Native Audio Model: {mod}")
                        return mod
        except Exception as e:
            print(f"Live model {mod} skipped: {e}")
            continue

    raise RuntimeError("No working Gemini Live Native Audio model found!")

async def generate_google_vids_voice(client, live_model, text, out_wav):
    clean_text = text.replace("/", "").replace("*", "").strip()

    config = types.LiveConnectConfig(
        response_modalities=["AUDIO"],
        speech_config=types.SpeechConfig(
            voice_config=types.VoiceConfig(
                prebuilt_voice_config=types.PrebuiltVoiceConfig(voice_name="Orus")
            )
        ),
        system_instruction=types.Content(
            parts=[types.Part.from_text(
                text=(
                    "You are a mature, heavy-voiced Bangladeshi documentary narrator with a deep chest baritone voice. "
                    "Read the exact Bengali text provided by the user word-for-word with natural authority and warmth. "
                    "Do NOT reply, do NOT greet, do NOT add or skip any words."
                )
            )]
        )
    )

    pcm_chunks = bytearray()
    async with client.aio.live.connect(model=live_model, config=config) as session:
        await session.send(input=f"Read this exact Bengali text in a deep, heavy, mature male voice:\n{clean_text}", end_of_turn=True)
        async for response in session.receive():
            server_content = response.server_content
            if server_content is not None:
                model_turn = server_content.model_turn
                if model_turn is not None:
                    for part in model_turn.parts:
                        if part.inline_data and part.inline_data.data:
                            pcm_chunks.extend(part.inline_data.data)
                if server_content.turn_complete:
                    break

    if len(pcm_chunks) < 2000:
        raise RuntimeError(f"Empty audio returned for: {clean_text[:30]}")

    raw_live_wav = f"raw_{out_wav}"
    with wave.open(raw_live_wav, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SAMPLE_RATE)
        wf.writeframes(pcm_chunks)

    subprocess.run([
        "ffmpeg", "-y", "-i", raw_live_wav,
        "-af", (
            "asetrate=24000*0.925,aresample=24000,atempo=1.081,"
            "highpass=f=50,"
            "equalizer=f=85:width_type=h:width=70:g=6.0,"
            "equalizer=f=160:width_type=h:width=100:g=4.5,"
            "equalizer=f=3200:width_type=h:width=1000:g=1.5,"
            "acompressor=threshold=-16dB:ratio=2.5:makeup=4.5dB"
        ),
        "-ar", str(SAMPLE_RATE), "-ac", "1", "-c:a", "pcm_s16le", out_wav
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

async def generate_all_scene_voices(scenes):
    client = genai.Client(api_key=GEMINI_API_KEY, http_options={"api_version": "v1alpha"})
    live_model = await discover_live_audio_model(client)

    voice_files = []
    for i, scene in enumerate(scenes):
        out_wav = f"voice_{i+1}.wav"
        text = scene.get("narration", "")
        print(f"🎙️ Heavy Deep Male Voice (Orus) তৈরি হচ্ছে দৃশ্য {i+1}/{len(scenes)}...")
        for attempt in range(3):
            try:
                await generate_google_vids_voice(client, live_model, text, out_wav)
                break
            except Exception as e:
                print(f"Retrying scene {i+1} voice (attempt {attempt+1}): {e}")
                await asyncio.sleep(2)
                if attempt == 2:
                    raise
        voice_files.append(out_wav)
        await asyncio.sleep(0.8)

    return voice_files

def get_wav_duration(wav_path):
    with wave.open(wav_path, "rb") as wf:
        return wf.getnframes() / float(wf.getframerate())

# ================= DISTINCT MULTI-TEMPLATE VISUAL & MOTION ENGINE =================
def format_heading(text, hl):
    text = text.replace("/", "")
    hl = hl.replace("/", "")
    if hl and hl in text:
        return text.replace(hl, f'<span class="hl-word">{hl}</span>')
    words = text.split()
    if len(words) >= 2:
        words[0] = f'<span class="hl-word">{words[0]}</span>'
    return " ".join(words)

def build_thumbnail_cover_html(data, theme):
    title_html = format_heading(
        data.get("thumbnail_title", data.get("topic_title", "গুরুত্বপূর্ণ টেক তথ্য")),
        data.get("thumbnail_highlight", "")
    )
    badge = data.get("thumbnail_badge", "স্মার্ট টেক").replace("/", "")
    icon = data.get("scenes", [{}])[0].get("theme_icon", "⚡")

    return f"""<!DOCTYPE html><html><head><meta charset='UTF-8'>
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Hind+Siliguri:wght@600;700&display=swap');
        * {{ box-sizing: border-box; margin: 0; padding: 0; }}
        body {{
            width: 1920px; height: 1080px;
            background: {theme["bg"]};
            font-family: 'Hind Siliguri', 'Noto Sans Bengali', sans-serif;
            color: #ffffff; overflow: hidden; position: relative;
            padding: 85px 120px;
            display: flex; flex-direction: column; justify-content: center; align-items: center; text-align: center;
        }}
        .glow-ring {{
            position: absolute; width: 920px; height: 920px; border-radius: 50%;
            background: {theme["glow"]}; filter: blur(160px); opacity: 0.65; z-index: 0;
        }}
        .cover-box {{
            position: relative; z-index: 2; width: 100%; height: 100%;
            background: rgba(8, 13, 28, 0.85); border: 7px solid {theme["card_border"]};
            border-radius: 50px; padding: 65px 80px;
            display: flex; flex-direction: column; justify-content: space-between; align-items: center;
            box-shadow: 0 30px 90px rgba(0,0,0,0.85), 0 0 65px {theme["glow"]};
        }}
        .top-badge {{
            background: linear-gradient(90deg, #e11d48, #f43f5e);
            border: 3.5px solid #ffffff; padding: 16px 52px; border-radius: 60px;
            font-size: 46px; font-weight: 700;
            box-shadow: 0 15px 40px rgba(244,63,94,0.7);
        }}
        .main-thumb-title {{
            font-size: 80px; font-weight: 700; line-height: 1.28;
            max-width: 1480px; word-wrap: break-word; overflow-wrap: break-word;
            text-shadow: 0 8px 30px rgba(0,0,0,0.9);
        }}
        .hl-word {{
            color: {theme["hl_color"]};
            text-shadow: 0 0 38px rgba(253, 224, 71, 0.7);
        }}
        .bottom-pill {{
            background: {theme["btn_bg"]}; border: 3.5px solid #ffffff;
            padding: 18px 60px; border-radius: 60px; font-size: 44px; font-weight: 700;
            box-shadow: 0 15px 45px {theme["glow"]};
        }}
    </style></head>
    <body>
        <div class="glow-ring"></div>
        <div class="cover-box">
            <div class="top-badge">{icon} {badge}</div>
            <div class="main-thumb-title">{title_html}</div>
            <div class="bottom-pill">👉 এখনই জেনে নিন বিস্তারিত</div>
        </div>
    </body></html>"""

def build_animated_scene_html(scene, duration_sec, theme, arch_id):
    layout = scene.get("layout", "kinetic_grid")
    heading_html = format_heading(scene.get("heading", ""), scene.get("highlight_word", ""))

    t1 = round(duration_sec * 0.10, 2)
    t2 = round(duration_sec * 0.30, 2)
    t3 = round(duration_sec * 0.50, 2)
    t4 = round(duration_sec * 0.70, 2)

    common_css = f"""
        @import url('https://fonts.googleapis.com/css2?family=Hind+Siliguri:wght@600;700&family=Inter:wght@600;700&display=swap');
        * {{ box-sizing: border-box; margin: 0; padding: 0; }}
        body {{
            width: 1920px; height: 1080px;
            background: {theme["bg"]};
            font-family: 'Hind Siliguri', 'Inter', 'Noto Sans Bengali', sans-serif;
            color: #ffffff; overflow: hidden; position: relative;
            padding: 55px 80px;
        }}
        @keyframes orbDrift {{
            0% {{ transform: translate(0px, 0px) scale(1); }}
            50% {{ transform: translate(-45px, 35px) scale(1.12); }}
            100% {{ transform: translate(20px, -25px) scale(1.02); }}
        }}
        @keyframes phoneFloat {{
            0%, 100% {{ transform: translateY(0px) rotate(0deg); }}
            50% {{ transform: translateY(-14px) rotate(0.6deg); }}
        }}
        @keyframes slideUpPop {{
            0% {{ opacity: 0; transform: translateY(45px) scale(0.88); }}
            70% {{ opacity: 1; transform: translateY(-6px) scale(1.02); }}
            100% {{ opacity: 1; transform: translateY(0px) scale(1); }}
        }}
        @keyframes slideRight {{
            0% {{ opacity: 0; transform: translateX(-60px); }}
            100% {{ opacity: 1; transform: translateX(0px); }}
        }}
        @keyframes pulseHeart {{
            0%, 100% {{ transform: scale(1); }}
            50% {{ transform: scale(1.08); }}
        }}
        @keyframes radarSweep {{
            0% {{ top: 8%; }}
            50% {{ top: 88%; }}
            100% {{ top: 8%; }}
        }}
        @keyframes knobSlide {{
            0% {{ transform: translateX(0px); }}
            100% {{ transform: translateX(44px); }}
        }}
        @keyframes switchGlow {{
            0% {{ background: #334155; }}
            100% {{ background: {theme["primary"]}; box-shadow: 0 0 28px {theme["glow"]}; }}
        }}
        @keyframes cursorRipple {{
            0% {{ transform: scale(0.7); opacity: 0; }}
            40% {{ transform: scale(1.15); opacity: 1; }}
            70% {{ transform: scale(0.92); opacity: 1; }}
            100% {{ transform: scale(1.05); opacity: 1; }}
        }}
        .bg-orb-1 {{
            position: absolute; width: 720px; height: 720px; border-radius: 50%;
            background: {theme["glow"]}; filter: blur(130px); opacity: 0.55;
            top: -120px; right: -100px; z-index: 0;
            animation: orbDrift {duration_sec}s ease-in-out infinite alternate;
        }}
        .bg-orb-2 {{
            position: absolute; width: 620px; height: 620px; border-radius: 50%;
            background: {theme["primary"]}; filter: blur(150px); opacity: 0.35;
            bottom: -150px; left: 80px; z-index: 0;
            animation: orbDrift {duration_sec}s ease-in-out infinite alternate-reverse;
        }}
        .content-wrap {{ position: relative; z-index: 2; height: 100%; display: flex; flex-direction: column; justify-content: space-between; }}
        .hl-word {{ color: {theme["hl_color"]}; text-shadow: 0 0 30px rgba(253, 224, 71, 0.7); }}
        .top-title {{
            font-size: 72px; font-weight: 700; line-height: 1.22; margin-bottom: 24px;
            text-shadow: 0 6px 24px rgba(0,0,0,0.7);
            animation: slideRight 0.6s cubic-bezier(0.22, 1, 0.36, 1) forwards;
        }}
        .badge-header {{
            display: inline-flex; align-items: center; gap: 26px;
            background: {theme["card_bg"]}; border: 4px solid {theme["card_border"]};
            padding: 16px 42px 16px 20px; border-radius: 26px; margin-bottom: 28px;
            box-shadow: 0 15px 40px rgba(0,0,0,0.6), 0 0 30px {theme["glow"]};
            align-self: flex-start;
            animation: slideRight 0.55s ease-out forwards;
        }}
        .badge-pill {{
            background: {theme["btn_bg"]}; color: #fff; font-weight: 700; font-size: 40px;
            padding: 12px 32px; border-radius: 18px;
        }}
        .badge-text {{ font-size: 50px; font-weight: 700; color: #ffffff; }}
        .phone-frame {{
            width: 550px; height: 820px; background: rgba(8, 13, 26, 0.96);
            border: 7px solid {theme["card_border"]}; border-radius: 56px;
            padding: 40px 30px; display: flex; flex-direction: column; gap: 22px;
            box-shadow: 0 30px 70px rgba(0,0,0,0.85), 0 0 45px {theme["glow"]};
            position: relative;
            animation: phoneFloat 3.2s ease-in-out infinite;
        }}
        .glass-card {{
            background: {theme["card_bg"]}; border: 3px solid {theme["card_border"]};
            border-radius: 28px; padding: 30px 36px;
            box-shadow: 0 20px 45px rgba(0,0,0,0.55), 0 0 28px rgba(255,255,255,0.08);
        }}
        .anim-1 {{ opacity: 0; animation: slideUpPop 0.6s cubic-bezier(0.22, 1, 0.36, 1) {t1}s forwards; }}
        .anim-2 {{ opacity: 0; animation: slideUpPop 0.6s cubic-bezier(0.22, 1, 0.36, 1) {t2}s forwards; }}
        .anim-3 {{ opacity: 0; animation: slideUpPop 0.6s cubic-bezier(0.22, 1, 0.36, 1) {t3}s forwards; }}
        .anim-4 {{ opacity: 0; animation: slideUpPop 0.6s cubic-bezier(0.22, 1, 0.36, 1) {t4}s forwards; }}
        .cursor-ring {{
            width: 72px; height: 72px; border-radius: 50%;
            background: rgba(255, 255, 255, 0.45); border: 5px solid #ffffff;
            box-shadow: 0 0 35px #ffffff, 0 0 65px {theme["primary"]};
            display: inline-flex; align-items: center; justify-content: center; font-size: 36px;
            opacity: 0; animation: cursorRipple 0.8s ease-out {t3}s forwards;
        }}
        .toggle-switch {{
            width: 98px; height: 52px; background: #334155; border-radius: 34px;
            padding: 6px; display: flex; align-items: center; border: 2px solid rgba(255,255,255,0.3); flex-shrink: 0;
        }}
        .toggle-switch.anim-on-1 {{ animation: switchGlow 0.4s ease {t2}s forwards; }}
        .toggle-switch.anim-on-2 {{ animation: switchGlow 0.4s ease {t3}s forwards; }}
        .toggle-knob {{ width: 38px; height: 38px; background: #fff; border-radius: 50%; }}
        .toggle-switch.anim-on-1 .toggle-knob {{ animation: knobSlide 0.4s cubic-bezier(0.34, 1.56, 0.64, 1) {t2}s forwards; }}
        .toggle-switch.anim-on-2 .toggle-knob {{ animation: knobSlide 0.4s cubic-bezier(0.34, 1.56, 0.64, 1) {t3}s forwards; }}
    """

    body_html = ""

    if layout == "kinetic_grid":
        g_cards = scene.get("grid_cards", [
            {"icon": "⚡", "title": "গুরুত্বপূর্ণ তথ্য ১", "desc": "বিস্তারিত জেনে নিন"},
            {"icon": "🔍", "title": "গুরুত্বপূর্ণ তথ্য ২", "desc": "বিস্তারিত জেনে নিন"},
            {"icon": "🛡️", "title": "গুরুত্বপূর্ণ তথ্য ৩", "desc": "বিস্তারিত জেনে নিন"}
        ])
        while len(g_cards) < 3:
            g_cards.append({"icon": "✨", "title": "গুরুত্বপূর্ণ তথ্য", "desc": "এখনই জেনে নিন"})
        c_html = ""
        for i in range(3):
            c_html += f"""
            <div class="glass-card anim-{i+1}" style="flex:1; display:flex; flex-direction:column; align-items:center; justify-content:center; text-align:center; gap:26px; padding:45px 30px;">
                <div style="width:130px; height:130px; border-radius:36px; background:{theme['btn_bg']}; font-size:68px; display:flex; align-items:center; justify-content:center; box-shadow:0 15px 35px {theme['glow']}; animation:pulseHeart 2s infinite;">
                    {g_cards[i].get('icon', '⚡')}
                </div>
                <div style="font-size:48px; font-weight:700; color:{theme['hl_color']}; line-height:1.2;">{g_cards[i].get('title', '').replace('/', '')}</div>
                <div style="font-size:36px; font-weight:600; color:#e2e8f0; line-height:1.35;">{g_cards[i].get('desc', '').replace('/', '')}</div>
            </div>
            """
        body_html = f"""
        <div class="top-title" style="text-align:center;">{heading_html}</div>
        <div style="display:flex; gap:40px; flex:1; margin:20px 0;">{c_html}</div>
        """

    elif layout == "center_orbit":
        g_cards = scene.get("grid_cards", [
            {"icon": "⚠️", "title": "তথ্য ১", "desc": "গুরুত্বপূর্ণ বিষয়"},
            {"icon": "🔒", "title": "তথ্য ২", "desc": "স্মার্ট সমাধান"}
        ])
        while len(g_cards) < 2:
            g_cards.append({"icon": "⚡", "title": "গুরুত্বপূর্ণ", "desc": "চেক করুন"})
        body_html = f"""
        <div class="top-title" style="text-align:center;">{heading_html}</div>
        <div style="display:flex; align-items:center; justify-content:space-between; gap:45px; flex:1;">
            <div class="glass-card anim-1" style="flex:1; text-align:center; padding:40px 28px;">
                <div style="font-size:74px; margin-bottom:16px;">{g_cards[0].get('icon', '⚠️')}</div>
                <div style="font-size:44px; font-weight:700; color:{theme['hl_color']}; margin-bottom:12px;">{g_cards[0].get('title', '').replace('/', '')}</div>
                <div style="font-size:34px; color:#f1f5f9;">{g_cards[0].get('desc', '').replace('/', '')}</div>
            </div>
            <div class="phone-frame" style="width:500px; height:760px; align-items:center; justify-content:space-between; text-align:center; padding:50px 28px;">
                <div style="font-size:32px; color:{theme['primary']}; font-weight:700;">TECH SPOTLIGHT</div>
                <div style="width:190px; height:190px; border-radius:50%; background:{theme['btn_bg']}; border:5px solid #fff; display:flex; align-items:center; justify-content:center; font-size:96px; box-shadow:0 0 60px {theme['glow']}; animation:pulseHeart 1.8s infinite;">
                    {scene.get('theme_icon', '🚀')}
                </div>
                <div>
                    <div style="font-size:44px; font-weight:700; margin-bottom:12px;">{scene.get('phone_main_title', 'Smart Tech').replace('/', '')}</div>
                    <div style="font-size:32px; color:#cbd5e1;">{scene.get('phone_sub_text', 'Active Status').replace('/', '')}</div>
                </div>
                <div class="anim-3" style="background:{theme['btn_bg']}; border:3px solid #fff; padding:16px 40px; border-radius:40px; font-size:34px; font-weight:700; width:90%;">
                    ✓ ভেরিফাইড
                </div>
            </div>
            <div class="glass-card anim-2" style="flex:1; text-align:center; padding:40px 28px;">
                <div style="font-size:74px; margin-bottom:16px;">{g_cards[1].get('icon', '🔒')}</div>
                <div style="font-size:44px; font-weight:700; color:{theme['hl_color']}; margin-bottom:12px;">{g_cards[1].get('title', '').replace('/', '')}</div>
                <div style="font-size:34px; color:#f1f5f9;">{g_cards[1].get('desc', '').replace('/', '')}</div>
            </div>
        </div>
        """

    elif layout == "timeline_flow":
        steps = scene.get("steps_left", ["ধাপ ১", "ধাপ ২", "ধাপ ৩"])
        while len(steps) < 3:
            steps.append("পরবর্তী ধাপ অনুসরণ করুন")
        t_html = ""
        for i in range(3):
            t_html += f"""
            <div class="glass-card anim-{i+1}" style="flex:1; display:flex; flex-direction:column; justify-content:space-between; padding:40px 32px; position:relative;">
                <div style="display:flex; align-items:center; justify-content:space-between; margin-bottom:24px;">
                    <span style="background:{theme['btn_bg']}; border:3px solid #fff; padding:10px 28px; border-radius:40px; font-size:34px; font-weight:700;">পয়েন্ট {i+1}</span>
                    <span style="font-size:48px;">{['⚡', '💡', '✅'][i]}</span>
                </div>
                <div style="font-size:44px; font-weight:700; line-height:1.3; color:#ffffff;">{steps[i].replace('/', '')}</div>
                <div style="margin-top:24px; height:8px; width:100%; background:{theme['primary']}; border-radius:10px; box-shadow:0 0 20px {theme['glow']};"></div>
            </div>
            """
        body_html = f"""
        <div class="badge-header">
            <span class="badge-pill">{scene.get("step_badge", "গাইড").replace('/', '')}</span>
            <span class="badge-text">{scene.get("heading", "").replace('/', '')}</span>
        </div>
        <div style="display:flex; gap:38px; flex:1; margin:15px 0;">{t_html}</div>
        """

    elif layout == "split_battle":
        body_html = f"""
        <div class="top-title" style="text-align:center;">{heading_html}</div>
        <div style="display:flex; align-items:stretch; justify-content:space-between; gap:50px; flex:1; margin:15px 0;">
            <div class="glass-card anim-1" style="flex:1; background:rgba(136,19,55,0.48); border:4px solid #fb7185; display:flex; flex-direction:column; justify-content:center; align-items:center; text-align:center; gap:28px;">
                <div style="background:#e11d48; padding:14px 42px; border-radius:50px; font-size:38px; font-weight:700;">❌ {scene.get('before_label', 'ভুল ধারণা').replace('/', '')}</div>
                <div style="font-size:95px;">⚠️</div>
                <div style="font-size:50px; font-weight:700; color:#fecdd3; line-height:1.25;">{scene.get('before_value', 'অকার্যকর পদ্ধতি').replace('/', '')}</div>
            </div>
            <div style="display:flex; align-items:center; justify-content:center; font-size:72px; font-weight:700; color:{theme['hl_color']};">VS</div>
            <div class="glass-card anim-2" style="flex:1; background:rgba(6,78,59,0.48); border:4px solid #34d399; display:flex; flex-direction:column; justify-content:center; align-items:center; text-align:center; gap:28px; box-shadow:0 0 55px {theme['glow']};">
                <div style="background:{theme['btn_bg']}; border:2px solid #fff; padding:14px 42px; border-radius:50px; font-size:38px; font-weight:700;">✅ {scene.get('after_label', 'আসল সত্য').replace('/', '')}</div>
                <div style="font-size:95px; animation:pulseHeart 1.6s infinite;">🚀</div>
                <div style="font-size:50px; font-weight:700; color:{theme['hl_color']}; line-height:1.25;">{scene.get('after_value', '১০০% আধুনিক ও সঠিক').replace('/', '')}</div>
            </div>
        </div>
        """

    elif layout == "chat_scam":
        g_cards = scene.get("grid_cards", [{"icon": "💬", "title": "অপরিচিত মেসেজ", "desc": "লিংকে ক্লিক করবেন না"}] * 2)
        while len(g_cards) < 2:
            g_cards.append({"icon": "⚠️", "title": "সতর্কতা", "desc": "ভুয়া ফাঁদ"})
        body_html = f"""
        <div class="top-title">{heading_html}</div>
        <div style="display:flex; align-items:center; gap:70px; flex:1;">
            <div class="phone-frame" style="height:770px; justify-content:flex-start; gap:24px;">
                <div style="display:flex; align-items:center; gap:18px; border-bottom:2px solid rgba(255,255,255,0.2); padding-bottom:18px;">
                    <div style="width:68px; height:68px; border-radius:50%; background:{theme['btn_bg']}; display:flex; align-items:center; justify-content:center; font-size:36px;">{scene.get('theme_icon', '💬')}</div>
                    <div>
                        <div style="font-size:36px; font-weight:700;">{scene.get('phone_main_title', 'Live Alert').replace('/', '')}</div>
                        <div style="font-size:26px; color:{theme['hl_color']};">Active Now</div>
                    </div>
                </div>
                <div class="anim-1" style="background:rgba(255,255,255,0.12); padding:24px; border-radius:24px 24px 24px 6px; font-size:34px; font-weight:600; line-height:1.3;">
                    {g_cards[0].get('title', '').replace('/', '')}
                </div>
                <div class="anim-2" style="background:rgba(225,29,72,0.38); border:3px solid #fb7185; padding:24px; border-radius:24px 24px 6px 24px; font-size:34px; font-weight:700; align-self:flex-end; line-height:1.3;">
                    ⚠️ {g_cards[1].get('title', '').replace('/', '')}
                </div>
                <div class="anim-3" style="margin-top:auto; background:linear-gradient(90deg, #e11d48, #f43f5e); padding:20px; border-radius:22px; text-align:center; font-size:36px; font-weight:700;">
                    🚫 সতর্ক থাকুন!
                </div>
            </div>
            <div style="flex:1; display:flex; flex-direction:column; gap:32px;">
                <div class="glass-card anim-1">
                    <div style="color:{theme['primary']}; font-size:34px; font-weight:700; margin-bottom:8px;">⚡ প্রথম সংকেত</div>
                    <div style="font-size:44px; font-weight:700;">{g_cards[0].get('desc', '').replace('/', '')}</div>
                </div>
                <div class="glass-card anim-2">
                    <div style="color:{theme['hl_color']}; font-size:34px; font-weight:700; margin-bottom:8px;">🔍 আসল বিষয়</div>
                    <div style="font-size:44px; font-weight:700;">{g_cards[1].get('desc', '').replace('/', '')}</div>
                </div>
            </div>
        </div>
        """

    elif layout == "radar_scan":
        g_cards = scene.get("grid_cards", [
            {"icon": "⚠️", "title": "তথ্য ১", "desc": "বিস্তারিত"},
            {"icon": "⚡", "title": "তথ্য ২", "desc": "বিস্তারিত"},
            {"icon": "🛡️", "title": "তথ্য ৩", "desc": "বিস্তারিত"}
        ])
        while len(g_cards) < 3:
            g_cards.append({"icon": "🔍", "title": "সিস্টেম চেক", "desc": "গুরুত্বপূর্ণ"})
        body_html = f"""
        <div class="top-title">{heading_html}</div>
        <div style="display:flex; align-items:center; justify-content:space-between; gap:70px; flex:1;">
            <div class="phone-frame" style="width:540px; height:760px; align-items:center; justify-content:center; overflow:hidden;">
                <div style="position:absolute; left:0; width:100%; height:8px; background:{theme['hl_color']}; box-shadow:0 0 35px {theme['hl_color']}, 0 0 60px #fff; animation:radarSweep 2.4s ease-in-out infinite;"></div>
                <div style="width:240px; height:240px; border-radius:50%; border:6px dashed {theme['primary']}; display:flex; align-items:center; justify-content:center; font-size:110px; animation:pulseHeart 1.8s ease-in-out infinite;">
                    🔍
                </div>
                <div style="font-size:42px; font-weight:700; margin-top:35px; color:{theme['hl_color']}; text-align:center;">
                    Deep Tech Scan
                </div>
            </div>
            <div style="flex:1; display:flex; flex-direction:column; gap:30px;">
                <div class="glass-card anim-1" style="font-size:42px; font-weight:700; display:flex; align-items:center; gap:22px;">
                    <span>{g_cards[0].get('icon', '⚠️')}</span> <span>{g_cards[0].get('title', '').replace('/', '')}</span>
                </div>
                <div class="glass-card anim-2" style="font-size:42px; font-weight:700; display:flex; align-items:center; gap:22px;">
                    <span>{g_cards[1].get('icon', '⚡')}</span> <span>{g_cards[1].get('title', '').replace('/', '')}</span>
                </div>
                <div class="glass-card anim-3" style="font-size:42px; font-weight:700; display:flex; align-items:center; gap:22px;">
                    <span>{g_cards[2].get('icon', '🛡️')}</span> <span>{g_cards[2].get('title', '').replace('/', '')}</span>
                </div>
            </div>
        </div>
        """

    elif layout == "step_guide":
        steps = scene.get("steps_left", ["ধাপ ১", "ধাপ ২", "ধাপ ৩"])
        items = scene.get("phone_items", ["Option 1", "Option 2", "Option 3"])
        t_idx = min(scene.get("target_index", len(items) - 1), len(items) - 1)
        act_type = scene.get("action_type", "click")

        steps_html = ""
        for idx, st in enumerate(steps[:4]):
            is_last = (idx == len(steps[:4]) - 1)
            box_style = f"background:{theme['btn_bg']}; border:4px solid #ffffff; color:#fff; font-weight:700; box-shadow:0 0 38px {theme['glow']};" if is_last else f"background:{theme['card_bg']}; border:2.5px solid {theme['card_border']}; color:#f1f5f9;"
            icon = "👆" if is_last else "✓"
            steps_html += f"""
            <div class="anim-{idx+1}" style="padding:26px 36px; border-radius:26px; font-size:42px; font-weight:700; display:flex; align-items:center; gap:24px; {box_style}">
                <span style="background:rgba(0,0,0,0.4); color:#fff; width:56px; height:56px; border-radius:50%; display:inline-flex; align-items:center; justify-content:center; font-size:30px; flex-shrink:0;">{icon}</span>
                <span>{st.replace('/', '')}</span>
            </div>
            """

        phone_items_html = ""
        for idx, it in enumerate(items[:4]):
            is_target = (idx == t_idx)
            row_bg = f"background:{theme['btn_bg']}; border:4px solid #ffffff; box-shadow:0 0 30px {theme['glow']};" if is_target else "background:rgba(255,255,255,0.08); border:2px solid rgba(255,255,255,0.2);"
            right_el = ""
            if act_type == "toggle":
                sw_cls = "anim-on-2" if is_target else ""
                right_el = f'<div class="toggle-switch {sw_cls}"><div class="toggle-knob"></div></div>'
            elif is_target:
                right_el = '<div class="cursor-ring">👆</div>'

            phone_items_html += f"""
            <div style="padding:28px 30px; border-radius:24px; font-size:38px; font-weight:700; display:flex; justify-content:space-between; align-items:center; gap:15px; {row_bg}">
                <span>{it.replace('/', '')}</span>
                {right_el}
            </div>
            """

        body_html = f"""
        <div class="badge-header">
            <span class="badge-pill">{scene.get("step_badge", "১ নম্বর").replace('/', '')}</span>
            <span class="badge-text">{scene.get("heading", "").replace('/', '')}</span>
        </div>
        <div style="display:flex; justify-content:space-between; align-items:center; gap:65px; flex:1;">
            <div style="flex:1; display:flex; flex-direction:column; gap:24px;">
                {steps_html}
            </div>
            <div class="phone-frame" style="width:580px; height:760px;">
                <div style="font-size:42px; font-weight:700; padding-bottom:20px; border-bottom:2px solid rgba(255,255,255,0.2); display:flex; justify-content:space-between; color:{theme['hl_color']};">
                    <span>📱 {scene.get("phone_title", "Control Panel").replace('/', '')}</span>
                    <span>⋮</span>
                </div>
                {phone_items_html}
            </div>
        </div>
        """

    elif layout == "toggle_guide":
        toggles = scene.get("toggles", ["Feature 1", "Feature 2"])
        while len(toggles) < 2:
            toggles.append("Enable Feature")

        body_html = f"""
        <div style="display:flex; justify-content:space-between; align-items:center; height:100%; gap:70px;">
            <div class="phone-frame" style="width:560px; height:810px;">
                <div style="font-size:42px; font-weight:700; padding-bottom:20px; border-bottom:2px solid rgba(255,255,255,0.2); color:{theme['hl_color']};">
                    ⚙️ {scene.get("phone_title", "Controls").replace('/', '')}
                </div>
                <div style="background:rgba(255,255,255,0.1); border:3px solid {theme['card_border']}; padding:28px; border-radius:24px; display:flex; justify-content:space-between; align-items:center; font-size:36px; font-weight:700; gap:14px;">
                    <span>{toggles[0].replace('/', '')}</span>
                    <div class="toggle-switch anim-on-1"><div class="toggle-knob"></div></div>
                </div>
                <div style="background:rgba(255,255,255,0.1); border:3px solid {theme['card_border']}; padding:28px; border-radius:24px; display:flex; justify-content:space-between; align-items:center; font-size:36px; font-weight:700; gap:14px;">
                    <span>{toggles[1].replace('/', '')}</span>
                    <div class="toggle-switch anim-on-2"><div class="toggle-knob"></div></div>
                </div>
            </div>
            <div style="flex:1; display:flex; flex-direction:column; gap:36px;">
                <div class="top-title" style="margin-bottom:10px;">{heading_html}</div>
                <div class="glass-card anim-1" style="display:flex; justify-content:space-between; align-items:center; font-size:44px; font-weight:700; gap:20px;">
                    <span>{toggles[0].replace('/', '')}</span>
                    <div class="toggle-switch anim-on-1" style="transform:scale(1.25);"><div class="toggle-knob"></div></div>
                </div>
                <div class="glass-card anim-2" style="display:flex; justify-content:space-between; align-items:center; font-size:44px; font-weight:700; gap:20px;">
                    <span>{toggles[1].replace('/', '')}</span>
                    <div class="toggle-switch anim-on-2" style="transform:scale(1.25);"><div class="toggle-knob"></div></div>
                </div>
            </div>
        </div>
        """

    else:
        cards = scene.get("cards", ["পয়েন্ট ১", "পয়েন্ট ২", "পয়েন্ট ৩"])
        while len(cards) < 3:
            cards.append("গুরুত্বপূর্ণ তথ্য")
        c_html = ""
        icons = ["1️⃣", "2️⃣", "3️⃣"]
        for i in range(3):
            c_html += f"""
            <div class="glass-card anim-{i+1}" style="flex:1; text-align:center; padding:42px 26px;">
                <div style="width:94px; height:94px; border-radius:50%; background:{theme['btn_bg']}; font-size:48px; display:flex; align-items:center; justify-content:center; margin:0 auto 24px; box-shadow:0 0 30px {theme['glow']};">{icons[i]}</div>
                <div style="font-size:40px; font-weight:700; line-height:1.3;">{cards[i].replace('/', '')}</div>
            </div>
            """
        q_html = format_heading(scene.get("question", "এই তথ্যটি আপনার আগে জানা ছিল কি?"), scene.get("highlight_word", "জানা ছিল"))

        body_html = f"""
        <div style="display:flex; flex-direction:column; align-items:center; justify-content:space-between; height:100%; padding:20px 0;">
            <div style="display:flex; gap:35px; width:100%;">{c_html}</div>
            <div class="anim-2" style="font-size:70px; font-weight:700; text-align:center; line-height:1.25;">{q_html}</div>
            <div style="display:flex; gap:45px;">
                <div class="glass-card anim-3" style="padding:24px 60px; border-radius:55px; font-size:42px; font-weight:700;">
                    💬 Comment এ জানান
                </div>
                <div class="anim-4" style="background:{theme['btn_bg']}; border:4px solid #fff; padding:24px 65px; border-radius:55px; font-size:42px; font-weight:700; box-shadow:0 15px 40px {theme['glow']};">
                    🔗 Share করুন
                </div>
            </div>
            <div class="anim-4" style="color:{theme['hl_color']}; font-size:44px; font-weight:700;">ধন্যবাদ</div>
        </div>
        """

    return f"""<!DOCTYPE html><html><head><meta charset='UTF-8'><style>{common_css}</style></head>
    <body><div class="bg-orb-1"></div><div class="bg-orb-2"></div><div class="content-wrap">{body_html}</div></body></html>"""

# ================= TRUE SMOOTH VIDEO RECORDER & RENDERER =================
async def render_video_scenes(data, theme_idx, arch_id):
    scenes = data["scenes"]
    segment_files = []
    theme = COLOR_THEMES[theme_idx % len(COLOR_THEMES)]
    print(f"আজকের ভিডিওর কালার থিম: {theme['name']} | আর্কিটেকচার: {arch_id}")

    voice_files = await generate_all_scene_voices(scenes)
    sfx_cycle = ["pop", "blip", "click", "chime", "alert"]

    os.makedirs("rec_videos", exist_ok=True)

    async with async_playwright() as p:
        browser = await p.chromium.launch()

        cover_page = await browser.new_page(viewport={"width": 1920, "height": 1080})
        with open("thumb_cover.html", "w", encoding="utf-8") as f:
            f.write(build_thumbnail_cover_html(data, theme))
        await cover_page.goto(f"file://{os.path.abspath('thumb_cover.html')}", wait_until="networkidle")
        await cover_page.screenshot(path="thumb_cover.png")
        await cover_page.close()

        cover_wav = "cover_audio.wav"
        cover_samples = int(SAMPLE_RATE * 0.7)
        whoosh_s = make_sfx_samples("whoosh")
        c_buf = [0] * cover_samples
        for j, sv in enumerate(whoosh_s):
            if j < cover_samples:
                c_buf[j] = sv
        with wave.open(cover_wav, "wb") as wf:
            wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(SAMPLE_RATE)
            wf.writeframes(b"".join(struct.pack("<h", max(-32700, min(32700, x))) for x in c_buf))

        subprocess.run([
            "ffmpeg", "-y", "-loop", "1", "-i", "thumb_cover.png", "-i", cover_wav,
            "-c:v", "libx264", "-r", "30", "-preset", "fast", "-crf", "20",
            "-c:a", "aac", "-b:a", "192k", "-pix_fmt", "yuv420p", "-shortest", "seg_0.mp4"
        ], check=True)
        segment_files.append("seg_0.mp4")

        for idx, scene in enumerate(scenes, 1):
            print(f"🎬 ইউনিক অ্যানিমেশন রেকর্ড হচ্ছে দৃশ্য {idx}/{len(scenes)} ({scene.get('layout')})...")
            voice_wav = voice_files[idx - 1]
            dur = get_wav_duration(voice_wav)

            html_path = f"anim_scene_{idx}.html"
            with open(html_path, "w", encoding="utf-8") as f:
                f.write(build_animated_scene_html(scene, dur, theme, arch_id))

            context = await browser.new_context(
                viewport={"width": 1920, "height": 1080},
                record_video_dir="rec_videos",
                record_video_size={"width": 1920, "height": 1080}
            )
            page = await context.new_page()
            await page.goto(f"file://{os.path.abspath(html_path)}", wait_until="networkidle")
            await page.wait_for_timeout(int((dur + 0.4) * 1000))
            rec_path = await page.video.path()
            await context.close()

            layout = scene.get("layout", "kinetic_grid")
            s1 = sfx_cycle[(idx + 0) % len(sfx_cycle)]
            s2 = "click" if layout in ["step_guide", "toggle_guide"] else sfx_cycle[(idx + 2) % len(sfx_cycle)]
            s3 = "alert" if layout in ["split_battle", "chat_scam", "radar_scan"] else "chime"

            sfx_events = [
                (0.05, "whoosh"),
                (dur * 0.14, s1),
                (dur * 0.52, s2),
                (dur * 0.72, s3)
            ]

            mixed_wav = f"mixed_{idx}.wav"
            mix_voice_sfx_and_bgm(voice_wav, sfx_events, mixed_wav)

            seg_video = f"seg_{idx}.mp4"
            subprocess.run([
                "ffmpeg", "-y", "-i", rec_path, "-i", mixed_wav,
                "-c:v", "libx264", "-r", "30", "-preset", "fast", "-crf", "20",
                "-c:a", "aac", "-b:a", "192k", "-pix_fmt", "yuv420p", "-shortest", seg_video
            ], check=True)
            segment_files.append(seg_video)

        await browser.close()

    with open("segments.txt", "w") as f:
        for seg in segment_files:
            f.write(f"file '{seg}'\n")

    subprocess.run([
        "ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", "segments.txt",
        "-c", "copy", "final_video.mp4"
    ], check=True)

def send_to_telegram(video_path, caption):
    url_video = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendVideo"
    with open(video_path, "rb") as video:
        requests.post(url_video, data={"chat_id": TELEGRAM_CHAT_ID}, files={"video": video})

    url_msg = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
    requests.post(url_msg, data={"chat_id": TELEGRAM_CHAT_ID, "text": caption})

async def main():
    history = load_history()

    print("১. AI ইনকাম, জটিল কাজ সমাধান, AI চাকরি ও ভাইরাল টেক ব্যাংক থেকে নতুন টপিক তৈরি হচ্ছে...")
    data, used_idx, arch_id = generate_content(history)
    print(f"আজকের টপিক (#{used_idx + 1}):", data["topic_title"])

    print("২. মোটা পুরুষ কণ্ঠ ও স্বতন্ত্র অ্যানিমেশন রেন্ডার হচ্ছে...")
    await render_video_scenes(data, used_idx, arch_id)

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
