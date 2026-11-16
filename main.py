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

# ৫টি সম্পূর্ণ ভিন্ন স্টোরিটেলিং স্টাইল (যাতে কোনো ভিডিও গৎবাঁধা না হয়)
STORY_STYLES = [
    "Real-Life Thriller Story: বাস্তব কোনো লোমহর্ষক ঘটনার বর্ণনা দিয়ে শুরু করো, এরপর কীভাবে প্রযুক্তি বা সেটিংস কাজ করে তা দেখিয়ে সমাধান দাও।",
    "Shocking Myth vs Reality: দর্শক যেটাকে স্বাভাবিক বা নিরাপদ মনে করে তা যে আসলে কত বড় ভুল, সেটা চমকপ্রদ যুক্তি ও প্রমাণ দিয়ে দেখাও।",
    "Secret Tech Experiment: সরাসরি একটি লাইভ টেস্ট বা পরীক্ষার মতো করে দেখাও (যেমন: এই বাটনটি অফ থাকলে কী হয় আর অন করলে কী ম্যাজিক ঘটে)।",
    "Investigative Cyber Alert: একজন সাইবার গোয়েন্দা বা টেক গবেষকের মতো পর্দার আড়ালের গোপন মেকানিজম ফাঁস করো।",
    "Before vs After Transformation: সাধারণ ইউজারদের ফোন কীভাবে স্লো বা অনিরাপদ থাকে এবং ৩টি পরিবর্তনে কীভাবে প্রো-লেভেল হয়ে যায় তা দেখাও।"
]

TOPICS_100 = [
    "এআই দিয়ে আপনার হুবহু কণ্ঠ ক্লোন করে পরিবারকে ফোন দিয়ে বিপদের কথা বলে বিকাশ, নগদ বা রকেটে টাকা হাতিয়ে নেওয়ার নতুন ফাঁদ ও বাঁচার ৩টি সেটিংস",
    "ফোন কেনার সময় কোম্পানির লুকিয়ে রাখা ৩টি ক্যামেরা সেটিংস যা অন করলে সাধারণ ফোনেই ডিএসএলআর ও সিনেম্যাটিক ভিডিও তোলা যায়",
    "অপরিচিত বা বিদেশি নম্বর থেকে কল এবং হোয়াটসঅ্যাপ ও মেসেজে লটারি বা বিকাশের ভুয়া লিংক পাঠিয়ে একাউন্ট ফাঁকা করার ফাঁদ ও তা বন্ধের ৩টি অফিসিয়াল সেটিংস",
    "ফোনের চার্জ দ্রুত শেষ হয়ে যাওয়ার আসল কারণ এবং ব্যাকগ্রাউন্ডে ব্যাটারি নষ্ট করা ৩টি গোপন সেটিংস বন্ধ করার নিয়ম",
    "ফেসবুকে আপলোড করা সাধারণ ছবি থেকে এআই ডিপফেক প্রযুক্তি দিয়ে ভুয়া ভিডিও বানিয়ে ব্ল্যাকমেইল করার ফাঁদ ও প্রোফাইল সুরক্ষার ৩টি সেটিংস",
    "ফোন হ্যাং বা স্লো হয়ে গেলে কোনো অ্যাপ বা ছবি ডিলিট না করে ফোনের ভেতরের ৩টি সেটিংস দিয়ে ফোন সুপার ফাস্ট করার উপায়",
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

# ================= DYNAMIC UNIQUE STORY & MULTI-LAYOUT GENERATOR =================
def generate_content(history):
    client = genai.Client(api_key=GEMINI_API_KEY)
    
    used_indices = history.get("used_indices", [])
    if len(used_indices) >= len(TOPICS_100):
        used_indices = []

    next_idx = 0
    for i in range(len(TOPICS_100)):
        if i not in used_indices:
            next_idx = i
            break

    selected_category = TOPICS_100[next_idx]
    selected_style = STORY_STYLES[next_idx % len(STORY_STYLES)]
    used_topics = history.get("used_topics", [])
    past_topics_str = ", ".join(used_topics[-40:]) if used_topics else "কোনোটিই না"

    prompt = f"""
    আজকের মূল বিষয়: "{selected_category}"।
    আজকের স্টোরিটেলিং স্টাইল: "{selected_style}"।
    আগের ব্যবহৃত পোস্ট (এগুলোর সাথে যেন একদমই না মেলে): [{past_topics_str}]

    তোমার কাজ হলো: গতানুগতিক বা গৎবাঁধা ধাঁচ ভেঙে সম্পূর্ণ ইউনিক, কৌতূহল জাগানো এবং দর্শকপ্রিয় একটি ২ মিনিটের মোশন-ইনফোগ্রাফিক ভিডিওর জন্য ১০টি দৃশ্যের ভিজ্যুয়াল ডেটা, আকর্ষণীয় হুক এবং প্রাণবন্ত বাংলা স্ক্রিপ্ট তৈরি করা।

    কঠোর নিয়মাবলি:
    ১. প্রথম লাইনেই দর্শককে আটকে ফেলার মতো মারাত্মক কৌতূহলপূর্ণ হুক দেবে (যেমন: কোনো চমকপ্রদ প্রশ্ন, বাস্তব ঘটনার দৃশ্য, বা অজানা গোপন তথ্য দিয়ে শুরু)।
    ২. "এটা কি শুধুই... নাকি...?" ধরনের বাক্য বা এম-ড্যাশ (—) একদমই ব্যবহার করবে না।
    ৩. শুধুমাত্র `fb_caption` এ সংবেদনশীল শব্দে '/' ব্যবহার করবে (যেমন: প্র/তা/র/ণা, বি/কা/শ, ন/গ/দ, হ্যা/ক, ক্লো/ন, ফাঁ/দ)। কিন্তু `thumbnail_title` বা `scenes` এর ভেতরে কোথাও কোনো '/' চিহ্ন দেবে না।
    ৪. গ্রাফিক্সের লেখাগুলো বড় ও স্পষ্ট রাখার জন্য হেডলাইনগুলো ৪-৫ শব্দের মধ্যে রাখবে।
    ৫. প্রতিটি ভিডিও যাতে দেখতে ভিন্ন হয়, সেজন্য নিচের ৯টি বৈচিত্র্যময় লেআউট থেকে টপিক অনুযায়ী দৃশ্যগুলো সাজাবে (যেমন: `chat_scam`, `radar_scan`, `before_after`, `hook_problem`, `impact_meter`, `shield_intro`, `step_guide`, `toggle_guide`, `visual_proof`, `result_safe`, `outro_cta`):

    নিচের JSON ফরম্যাটে আউটপুট দাও (মোট ১০টি সিন থাকবে, ১০ নম্বর সিনটি অবশ্যই `outro_cta` হবে):
    {{
      "topic_title": "ইউনিক ও আকর্ষণীয় শিরোনাম",
      "thumbnail_badge": "গোপন রহস্য / চরম সতর্কতা / ভাইরাল ট্রিকস",
      "thumbnail_title": "থাম্বনেইলের জন্য বড় ও কৌতূহল জাগানো শিরোনাম (৫-৬ শব্দ, কোনো '/' ছাড়া)",
      "thumbnail_highlight": "থাম্বনেইল শিরোনামের যে ২টি শব্দ হাইলাইট হবে",
      "fb_caption": "ফেসবুক পোস্টের জন্য দারুণ দর্শকপ্রিয় ক্যাপশন। শুরুতে কৌতূহলপূর্ণ হুক + সংক্ষিপ্ত গল্প বা ব্যাখ্যা + 1️⃣, 2️⃣, 3️⃣ দিয়ে ৩টি কাজের সেটিংস (Settings → Option এভাবে অ্যারো দিয়ে) + 📤 বোনাস টিপস + দর্শকদের মতামত চেয়ে প্রশ্ন ও হ্যাশট্যাগ।",
      "scenes": [
        {{
          "layout": "chat_scam বা hook_problem বা before_after (টপিক অনুযায়ী সেরা ওপেনিং বেছে নাও)",
          "heading": "প্রথম দৃশ্যের আকর্ষণীয় হেডলাইন (৪-৫ শব্দ)",
          "highlight_word": "হেডলাইনের হাইলাইট শব্দ",
          "theme_icon": "🕵️ বা 📞 বা 📸 বা 🔋 বা ⚡",
          "phone_top_label": "Chat / Incoming Call / System Status",
          "phone_main_title": "মূল টাইটেল",
          "phone_sub_text": "সাব-টেক্সট",
          "before_label": "আগে (Default)",
          "before_value": "স্লো / ঝুঁকিপূর্ণ / ঘোলা",
          "after_label": "পরে (Pro Setting)",
          "after_value": "সুপার ফাস্ট / ১০০% নিরাপদ",
          "pop_cards": [
            {{"tag": "ঘটনা ১", "title": "প্রথম কার্ডের মূল কথা", "sub": "গুরুত্বপূর্ণ তথ্য"}},
            {{"tag": "ঘটনা ২", "title": "দ্বিতীয় কার্ডের মূল কথা", "sub": "গুরুত্বপূর্ণ তথ্য"}}
          ],
          "pill_badge": "আসল রহস্য!",
          "narration": "প্রথম দৃশ্যের দারুণ হুক ও ভয়েসওভার (২৫-৩৫ শব্দ, একদম মানুষের মতো কথ্য বাংলায়)।"
        }},
        {{
          "layout": "radar_scan বা impact_meter",
          "heading": "দ্বিতীয় দৃশ্যের হেডলাইন",
          "highlight_word": "হাইলাইট শব্দ",
          "scan_title": "গোপন স্ক্যানিং বা বিশ্লেষণ",
          "scan_items": ["লুকানো ঝুঁকি ১", "লুকানো ঝুঁকি ২", "লুকানো ঝুঁকি ৩"],
          "meters": [
            {{"label": "১ম মিটার", "status": "ফাঁকা! / কম!"}},
            {{"label": "২য় মিটার", "status": "ঝুঁকিতে!"}},
            {{"label": "৩য় মিটার", "status": "নষ্ট!"}}
          ],
          "stamp_text": "সাবধান!",
          "right_box_icon": "🔍",
          "right_box_title": "গোপন কারণ",
          "narration": "দ্বিতীয় দৃশ্যের ভয়েসওভার (২৫-৩৫ শব্দ)।"
        }},
        {{
          "layout": "shield_intro বা before_after",
          "heading": "সমাধানের মূল হেডলাইন",
          "highlight_word": "৩টি",
          "left_tag": "সমস্যা ১",
          "right_tag": "সমস্যা ২",
          "bottom_pill": "গেম-চেঞ্জার সমাধান",
          "before_label": "সাধারণ সেটিংস",
          "before_value": "৫০% ক্ষমতা বন্ধ",
          "after_label": "গোপন সেটিংস অন",
          "after_value": "১০০% প্রো পারফরম্যান্স",
          "narration": "তৃতীয় দৃশ্যের ভয়েসওভার (২৫-৩৫ শব্দ)।"
        }},
        {{
          "layout": "step_guide",
          "step_badge": "১ নম্বর",
          "heading": "প্রথম সেটিংসের নাম",
          "steps_left": ["প্রথম ধাপ", "দ্বিতীয় ধাপ", "তৃতীয় ধাপ"],
          "phone_title": "Settings",
          "phone_items": ["অপশন ১", "অপশন ২", "অপশন ৩"],
          "target_index": 2,
          "action_type": "click",
          "narration": "চতুর্থ দৃশ্যের ভয়েসওভার (২৫-৩৫ শব্দ)।"
        }},
        {{
          "layout": "toggle_guide",
          "heading": "ভেতরের সুইচ অন করার হেডলাইন",
          "highlight_word": "হাইলাইট শব্দ",
          "phone_title": "মেনুর নাম",
          "toggles": ["প্রথম সুইচের নাম", "দ্বিতীয় সুইচের নাম"],
          "narration": "পঞ্চম দৃশ্যের ভয়েসওভার (২৫-৩৫ শব্দ)।"
        }},
        {{
          "layout": "step_guide",
          "step_badge": "২ নম্বর",
          "heading": "দ্বিতীয় সেটিংসের নাম",
          "steps_left": ["প্রথম ধাপ", "দ্বিতীয় ধাপ", "তৃতীয় ধাপ"],
          "phone_title": "Settings Menu",
          "phone_items": ["অপশন ১", "অপশন ২", "অপশন ৩"],
          "target_index": 1,
          "action_type": "click",
          "narration": "ষষ্ঠ দৃশ্যের ভয়েসওভার (২৫-৩৫ শব্দ)।"
        }},
        {{
          "layout": "visual_proof বা radar_scan",
          "heading": "সপ্তম দৃশ্যের হেডলাইন",
          "highlight_word": "হাইলাইট শব্দ",
          "window_url": "Live Protection / Pro Mode",
          "alert_icon": "⚡",
          "alert_title": "সফলভাবে অ্যাক্টিভ হয়েছে",
          "alert_sub": "তাৎক্ষণিক ফলাফল",
          "scan_title": "সিস্টেম ভেরিফাইড",
          "scan_items": ["সুরক্ষা চালু", "স্পিড বুস্ট", "১০০% নিরাপদ"],
          "narration": "সপ্তম দৃশ্যের ভয়েসওভার (২৫-৩৫ শব্দ)।"
        }},
        {{
          "layout": "step_guide",
          "step_badge": "৩ নম্বর",
          "heading": "তৃতীয় সেটিংসের নাম",
          "steps_left": ["প্রথম ধাপ", "দ্বিতীয় ধাপ", "তৃতীয় ধাপ"],
          "phone_title": "Settings",
          "phone_items": ["অপশন ১", "অপশন ২", "টার্গেট সুইচ অপশন"],
          "target_index": 2,
          "action_type": "toggle",
          "narration": "অষ্টম দৃশ্যের ভয়েসওভার (২৫-৩৫ শব্দ)।"
        }},
        {{
          "layout": "before_after বা result_safe",
          "heading": "আগে বনাম এখনকার পার্থক্য",
          "highlight_word": "পার্থক্য",
          "before_label": "আগের অবস্থা",
          "before_value": "অনিরাপদ ও স্লো",
          "after_label": "এখনকার অবস্থা",
          "after_value": "শতভাগ নিরাপদ ও স্মার্ট",
          "phone_status_title": "100% Pro Active",
          "phone_badge": "✓ সব সমস্যার সমাধান",
          "status_pill_1": "ঝুঁকি চিরতরে শেষ",
          "status_pill_2": "সেরা পারফরম্যান্স",
          "narration": "নবম দৃশ্যের ভয়েসওভার (২৫-৩৫ শব্দ)।"
        }},
        {{
          "layout": "outro_cta",
          "cards": ["১ম সেটিংস", "২য় সেটিংস", "৩য় সেটিংস"],
          "question": "আপনার ফোনে এই settings চালু ছিল কি?",
          "highlight_word": "settings",
          "narration": "দশম দৃশ্যের ভয়েসওভার: আপনার ফোনে এই অপশনগুলো আগে থেকে চালু ছিল কি না তা কমেন্টে জানান এবং ভিডিওটি শেয়ার করে সবাইকে জানিয়ে দিন।"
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
                    temperature=0.85
                ),
            )
            return json.loads(response.text), next_idx
        except Exception as e:
            print(f"Script model {model_name} failed: {e}")
            continue
    raise Exception("All Gemini models failed!")

# ================= GOOGLE VIDS / AI STUDIO NATIVE LIVE AUDIO (DEEP BARITONE) =================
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
                    "You are a charismatic Bangladeshi tech storyteller with a very deep, heavy, rich bass male voice. "
                    "Read the exact Bengali text provided by the user word-for-word with engaging dramatic expression. "
                    "Do NOT reply, do NOT greet, do NOT add or skip any words."
                )
            )]
        )
    )

    pcm_chunks = bytearray()
    async with client.aio.live.connect(model=live_model, config=config) as session:
        await session.send(input=f"Read this exact Bengali text in a deep heavy male voice:\n{clean_text}", end_of_turn=True)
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
            "highpass=f=55,"
            "equalizer=f=100:width_type=h:width=80:g=5.5,"
            "equalizer=f=185:width_type=h:width=110:g=3.5,"
            "equalizer=f=3200:width_type=h:width=1000:g=1.5,"
            "acompressor=threshold=-16dB:ratio=2.4:makeup=4.0dB"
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
        print(f"🎙️ Deep Male Voice (Orus) তৈরি হচ্ছে দৃশ্য {i+1}/{len(scenes)}...")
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

# ================= TRUE 30FPS CONTINUOUS CSS ANIMATION + MULTI-LAYOUT ENGINE =================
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
        data.get("thumbnail_title", data.get("topic_title", "গুরুত্বপূর্ণ টেক সতর্কতা")),
        data.get("thumbnail_highlight", "")
    )
    badge = data.get("thumbnail_badge", "জরুরি সতর্কতা").replace("/", "")
    icon = data.get("scenes", [{}])[0].get("theme_icon", "⚠️")

    return f"""<!DOCTYPE html><html><head><meta charset='UTF-8'>
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Hind+Siliguri:wght@600;700&display=swap');
        * {{ box-sizing: border-box; margin: 0; padding: 0; }}
        body {{
            width: 1920px; height: 1080px;
            background: {theme["bg"]};
            font-family: 'Hind Siliguri', 'Noto Sans Bengali', sans-serif;
            color: #ffffff; overflow: hidden; position: relative;
            padding: 75px 105px;
            display: flex; flex-direction: column; justify-content: center; align-items: center; text-align: center;
        }}
        @keyframes pulseGlow {{
            0%, 100% {{ transform: scale(1); }}
            50% {{ transform: scale(1.03); }}
        }}
        .glow-ring {{
            position: absolute; width: 920px; height: 920px; border-radius: 50%;
            background: {theme["glow"]}; filter: blur(160px); opacity: 0.65; z-index: 0;
        }}
        .cover-box {{
            position: relative; z-index: 2; width: 100%; height: 100%;
            background: rgba(8, 13, 28, 0.82); border: 7px solid {theme["card_border"]};
            border-radius: 50px; padding: 65px 85px;
            display: flex; flex-direction: column; justify-content: space-between; align-items: center;
            box-shadow: 0 30px 90px rgba(0,0,0,0.85), 0 0 65px {theme["glow"]};
            animation: pulseGlow 1.5s ease-in-out infinite;
        }}
        .top-badge {{
            background: linear-gradient(90deg, #e11d48, #f43f5e);
            border: 3.5px solid #ffffff; padding: 18px 58px; border-radius: 60px;
            font-size: 50px; font-weight: 700;
            box-shadow: 0 15px 40px rgba(244,63,94,0.7);
        }}
        .main-thumb-title {{
            font-size: 98px; font-weight: 700; line-height: 1.22;
            text-shadow: 0 8px 30px rgba(0,0,0,0.9);
        }}
        .hl-word {{
            color: {theme["hl_color"]};
            text-shadow: 0 0 38px rgba(253, 224, 71, 0.7);
        }}
        .bottom-pill {{
            background: {theme["btn_bg"]}; border: 3.5px solid #ffffff;
            padding: 20px 68px; border-radius: 60px; font-size: 48px; font-weight: 700;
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

def build_animated_scene_html(scene, duration_sec, theme):
    """
    সম্পূর্ণ ৩০ FPS স্মুথ CSS Keyframe অ্যানিমেশনসহ HTML তৈরি:
    - স্লাইড-ইন কার্ড, বাউন্সিং পপ-আপ, ফ্লোটিং ফোন, মুভিং স্ক্যানার লেজার,
    - লাইভ কার্সার ক্লিক রিপল এবং স্মুথ টগল সুইচ অন হওয়ার অ্যানিমেশন।
    """
    layout = scene.get("layout", "step_guide")
    heading_html = format_heading(scene.get("heading", ""), scene.get("highlight_word", ""))

    t1 = round(duration_sec * 0.12, 2)
    t2 = round(duration_sec * 0.32, 2)
    t3 = round(duration_sec * 0.52, 2)
    t4 = round(duration_sec * 0.72, 2)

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
        @keyframes barDrain {{
            0% {{ width: 90%; background: {theme["primary"]}; }}
            100% {{ width: 14%; background: #ff2a5f; }}
        }}
        @keyframes stampSlam {{
            0% {{ opacity: 0; transform: scale(2.2) rotate(-12deg); }}
            70% {{ opacity: 1; transform: scale(0.95) rotate(-3deg); }}
            100% {{ opacity: 1; transform: scale(1) rotate(-3deg); }}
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
            font-size: 74px; font-weight: 700; line-height: 1.22; margin-bottom: 24px;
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
        .badge-text {{ font-size: 52px; font-weight: 700; color: #ffffff; }}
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
            border-radius: 28px; padding: 28px 36px;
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

    # NEW LAYOUT: CHAT / SMS SCAM SIMULATOR (হোয়াটসঅ্যাপ/মেসেজ বাবল অ্যানিমেশন)
    if layout == "chat_scam":
        cards = scene.get("pop_cards", [{"tag": "Unknown", "title": "জরুরি মেসেজ", "sub": "লিংকে ক্লিক করুন"}] * 2)
        while len(cards) < 2:
            cards.append({"tag": "Alert", "title": "সতর্ক থাকুন", "sub": "ভুয়া ফাঁদ"})
        body_html = f"""
        <div class="top-title">{heading_html}</div>
        <div style="display:flex; align-items:center; gap:70px; flex:1;">
            <div class="phone-frame" style="height:770px; justify-content:flex-start; gap:24px;">
                <div style="display:flex; align-items:center; gap:18px; border-bottom:2px solid rgba(255,255,255,0.2); padding-bottom:18px;">
                    <div style="width:68px; height:68px; border-radius:50%; background:{theme['btn_bg']}; display:flex; align-items:center; justify-content:center; font-size:36px;">{scene.get('theme_icon', '💬')}</div>
                    <div>
                        <div style="font-size:36px; font-weight:700;">{scene.get('phone_main_title', 'Unknown Chat').replace('/', '')}</div>
                        <div style="font-size:26px; color:{theme['hl_color']};">{scene.get('phone_top_label', 'Online').replace('/', '')}</div>
                    </div>
                </div>
                <div class="anim-1" style="background:rgba(255,255,255,0.12); padding:24px; border-radius:24px 24px 24px 6px; font-size:34px; font-weight:600; line-height:1.3;">
                    {cards[0].get('title', '').replace('/', '')}
                </div>
                <div class="anim-2" style="background:rgba(225,29,72,0.35); border:3px solid #fb7185; padding:24px; border-radius:24px 24px 6px 24px; font-size:34px; font-weight:700; align-self:flex-end; line-height:1.3;">
                    ⚠️ {cards[1].get('title', '').replace('/', '')}
                </div>
                <div class="anim-3" style="margin-top:auto; background:linear-gradient(90deg, #e11d48, #f43f5e); padding:20px; border-radius:22px; text-align:center; font-size:36px; font-weight:700;">
                    🚫 {scene.get('pill_badge', 'ভয়ংকর ফাঁদ!').replace('/', '')}
                </div>
            </div>
            <div style="flex:1; display:flex; flex-direction:column; gap:32px;">
                <div class="glass-card anim-1">
                    <div style="color:{theme['primary']}; font-size:34px; font-weight:700; margin-bottom:8px;">⚡ {cards[0].get('tag', '').replace('/', '')}</div>
                    <div style="font-size:44px; font-weight:700;">{cards[0].get('sub', '').replace('/', '')}</div>
                </div>
                <div class="glass-card anim-2">
                    <div style="color:{theme['hl_color']}; font-size:34px; font-weight:700; margin-bottom:8px;">🔍 {cards[1].get('tag', '').replace('/', '')}</div>
                    <div style="font-size:44px; font-weight:700;">{cards[1].get('sub', '').replace('/', '')}</div>
                </div>
            </div>
        </div>
        """

    # NEW LAYOUT: LIVE RADAR / SECURITY SCANNER (লেজার সুইপ অ্যানিমেশন)
    elif layout == "radar_scan":
        s_items = scene.get("scan_items", ["গোপন ট্র্যাকিং", "ব্যাকগ্রাউন্ড অ্যাপ", "ডেটা ঝুঁকি"])
        while len(s_items) < 3:
            s_items.append("সিস্টেম চেক")
        body_html = f"""
        <div class="top-title">{heading_html}</div>
        <div style="display:flex; align-items:center; justify-content:space-between; gap:70px; flex:1;">
            <div class="phone-frame" style="width:540px; height:760px; align-items:center; justify-content:center; overflow:hidden;">
                <div style="position:absolute; left:0; width:100%; height:8px; background:{theme['hl_color']}; box-shadow:0 0 35px {theme['hl_color']}, 0 0 60px #fff; animation:radarSweep 2.4s ease-in-out infinite;"></div>
                <div style="width:240px; height:240px; border-radius:50%; border:6px dashed {theme['primary']}; display:flex; align-items:center; justify-content:center; font-size:110px; animation:pulseHeart 1.8s ease-in-out infinite;">
                    {scene.get('right_box_icon', '🔍')}
                </div>
                <div style="font-size:42px; font-weight:700; margin-top:35px; color:{theme['hl_color']}; text-align:center;">
                    {scene.get('scan_title', 'Live Scanning...').replace('/', '')}
                </div>
            </div>
            <div style="flex:1; display:flex; flex-direction:column; gap:30px;">
                <div class="glass-card anim-1" style="font-size:44px; font-weight:700; display:flex; align-items:center; gap:22px;">
                    <span style="color:{theme['hl_color']};">⚠️</span> <span>{s_items[0].replace('/', '')}</span>
                </div>
                <div class="glass-card anim-2" style="font-size:44px; font-weight:700; display:flex; align-items:center; gap:22px;">
                    <span style="color:{theme['hl_color']};">⚡</span> <span>{s_items[1].replace('/', '')}</span>
                </div>
                <div class="glass-card anim-3" style="font-size:44px; font-weight:700; display:flex; align-items:center; gap:22px;">
                    <span style="color:{theme['hl_color']};">🛡️</span> <span>{s_items[2].replace('/', '')}</span>
                </div>
            </div>
        </div>
        """

    # NEW LAYOUT: BEFORE VS AFTER SPLIT-SCREEN COMPARISON
    elif layout == "before_after":
        body_html = f"""
        <div class="top-title" style="text-align:center;">{heading_html}</div>
        <div style="display:flex; align-items:stretch; justify-content:space-between; gap:55px; flex:1; margin:15px 0;">
            <div class="glass-card anim-1" style="flex:1; background:rgba(136,19,55,0.45); border:4px solid #fb7185; display:flex; flex-direction:column; justify-content:center; align-items:center; text-align:center; gap:30px;">
                <div style="background:#e11d48; padding:14px 42px; border-radius:50px; font-size:38px; font-weight:700;">❌ {scene.get('before_label', 'আগের অবস্থা').replace('/', '')}</div>
                <div style="font-size:95px;">😫</div>
                <div style="font-size:52px; font-weight:700; color:#fecdd3; line-height:1.25;">{scene.get('before_value', 'স্লো ও অনিরাপদ').replace('/', '')}</div>
            </div>
            <div style="display:flex; align-items:center; justify-content:center; font-size:72px; font-weight:700; color:{theme['hl_color']};">VS</div>
            <div class="glass-card anim-2" style="flex:1; background:rgba(6,78,59,0.45); border:4px solid #34d399; display:flex; flex-direction:column; justify-content:center; align-items:center; text-align:center; gap:30px; box-shadow:0 0 55px {theme['glow']};">
                <div style="background:{theme['btn_bg']}; border:2px solid #fff; padding:14px 42px; border-radius:50px; font-size:38px; font-weight:700;">✅ {scene.get('after_label', 'এখনকার অবস্থা').replace('/', '')}</div>
                <div style="font-size:95px; animation:pulseHeart 1.6s infinite;">🚀</div>
                <div style="font-size:52px; font-weight:700; color:{theme['hl_color']}; line-height:1.25;">{scene.get('after_value', '১০০% ফাস্ট ও নিরাপদ').replace('/', '')}</div>
            </div>
        </div>
        """

    elif layout == "hook_problem":
        cards = scene.get("pop_cards", [{"tag": "Alert", "title": "জরুরি সতর্কতা", "sub": "এখনই চেক করুন"}] * 2)
        while len(cards) < 2:
            cards.append({"tag": "System", "title": "গোপন সেটিংস", "sub": "অফ করা আছে"})

        body_html = f"""
        <div class="top-title">{heading_html}</div>
        <div style="display:flex; align-items:center; gap:75px; flex:1;">
            <div class="phone-frame" style="height:770px; justify-content:space-between; align-items:center; text-align:center; padding:50px 30px;">
                <div style="color:#e2e8f0; font-size:32px; font-weight:700;">{scene.get("phone_top_label", "System Status").replace('/', '')}</div>
                <div style="width:180px; height:180px; border-radius:50%; background:rgba(255,255,255,0.1); border:5px solid {theme["primary"]}; display:flex; align-items:center; justify-content:center; font-size:90px; box-shadow:0 0 50px {theme["glow"]}; animation:pulseHeart 1.8s infinite;">
                    {scene.get("theme_icon", "📱")}
                </div>
                <div>
                    <div style="font-size:46px; font-weight:700; margin-bottom:12px;">{scene.get("phone_main_title", "Alert").replace('/', '')}</div>
                    <div style="color:#cbd5e1; font-size:32px; font-weight:600;">{scene.get("phone_sub_text", "Check Settings").replace('/', '')}</div>
                </div>
                <div style="display:flex; justify-content:space-around; width:100%; padding:0 25px;">
                    <div style="width:94px; height:94px; border-radius:50%; background:#ef4444; display:flex; align-items:center; justify-content:center; font-size:42px;">✕</div>
                    <div style="width:94px; height:94px; border-radius:50%; background:{theme["btn_bg"]}; display:flex; align-items:center; justify-content:center; font-size:42px;">✓</div>
                </div>
            </div>
            <div style="display:flex; flex-direction:column; gap:34px; flex:1;">
                <div class="glass-card anim-1" style="max-width:950px;">
                    <div style="color:{theme["primary"]}; font-size:34px; font-weight:700; margin-bottom:10px;">⚡ {cards[0].get('tag','').replace('/', '')}</div>
                    <div style="font-size:46px; font-weight:700; margin-bottom:10px; line-height:1.25;">{cards[0].get('title','').replace('/', '')}</div>
                    <div style="color:{theme["hl_color"]}; font-size:36px; font-weight:700;">{cards[0].get('sub','').replace('/', '')}</div>
                </div>
                <div class="glass-card anim-2" style="max-width:950px;">
                    <div style="color:{theme["primary"]}; font-size:34px; font-weight:700; margin-bottom:10px;">🔔 {cards[1].get('tag','').replace('/', '')}</div>
                    <div style="font-size:46px; font-weight:700; margin-bottom:10px; line-height:1.25;">{cards[1].get('title','').replace('/', '')}</div>
                    <div style="color:{theme["hl_color"]}; font-size:36px; font-weight:700;">{cards[1].get('sub','').replace('/', '')}</div>
                </div>
                <div class="anim-3" style="align-self:flex-start; background:linear-gradient(90deg, #e11d48, #f43f5e); border:3px solid #fff; padding:20px 52px; border-radius:50px; font-size:44px; font-weight:700; box-shadow:0 12px 35px rgba(244,63,94,0.7);">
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
        m_html = ""
        for idx, m in enumerate(meters[:3]):
            anim_cls = f"anim-{idx+1}"
            m_html += f"""
            <div class="glass-card {anim_cls}" style="width:680px; padding:26px 36px;">
                <div style="display:flex; justify-content:space-between; font-size:42px; font-weight:700; margin-bottom:16px;">
                    <span>{m.get("label", "Status").replace("/", "")}</span>
                    <span style="color:{theme["hl_color"]}; font-weight:700;">{m.get("status", "ডাউন!").replace("/", "")}</span>
                </div>
                <div style="width:100%; height:20px; background:rgba(0,0,0,0.5); border-radius:12px; overflow:hidden;">
                    <div style="height:100%; border-radius:12px; animation:barDrain 1.2s ease-out {t2}s forwards; width:90%; background:{theme['primary']};"></div>
                </div>
            </div>
            """

        body_html = f"""
        <div class="top-title">{heading_html}</div>
        <div style="display:flex; justify-content:space-between; align-items:center; flex:1;">
            <div style="display:flex; flex-direction:column; gap:24px;">
                {m_html}
                <div style="margin-top:16px; background:rgba(225,29,72,0.28); border:6px solid #ff2a5f; color:#ffffff; font-size:66px; font-weight:700; padding:14px 50px; border-radius:24px; display:inline-block; opacity:0; animation:stampSlam 0.6s cubic-bezier(0.22, 1, 0.36, 1) {t4}s forwards; text-align:center;">
                    {scene.get("stamp_text", "মারাত্মক ঝুঁকি!").replace('/', '')}
                </div>
            </div>
            <div class="glass-card anim-2" style="width:520px; height:460px; margin-right:30px; display:flex; flex-direction:column; align-items:center; justify-content:center; gap:28px; border-color:{theme["hl_color"]}; box-shadow:0 0 60px {theme["glow"]};">
                <div style="font-size:135px; animation:pulseHeart 1.8s infinite;">{scene.get("right_box_icon", "⚠️")}</div>
                <div style="font-size:48px; font-weight:700; color:#ffffff; text-align:center;">{scene.get("right_box_title", "System Risk").replace('/', '')}</div>
            </div>
        </div>
        """

    elif layout == "shield_intro":
        body_html = f"""
        <div class="top-title" style="text-align:center;">{heading_html}</div>
        <div style="display:flex; flex-direction:column; align-items:center; justify-content:center; flex:1; position:relative;">
            <div class="anim-1" style="position:absolute; left:60px; top:200px; background:rgba(225,29,72,0.45); border:4px solid #fb7185; padding:22px 44px; border-radius:50px; font-size:40px; font-weight:700; color:#fff;">
                ✕ {scene.get("left_tag", "Problem 1").replace('/', '')}
            </div>
            <div class="anim-2" style="position:absolute; right:60px; top:240px; background:rgba(225,29,72,0.45); border:4px solid #fb7185; padding:22px 44px; border-radius:50px; font-size:40px; font-weight:700; color:#fff;">
                ✕ {scene.get("right_tag", "Problem 2").replace('/', '')}
            </div>
            <div style="width:320px; height:370px; background:{theme["btn_bg"]}; clip-path:polygon(50% 0%, 100% 20%, 100% 65%, 50% 100%, 0% 65%, 0% 20%); display:flex; align-items:center; justify-content:center; box-shadow:0 0 95px {theme["glow"]}; animation:pulseHeart 2s infinite;">
                <span class="anim-3" style="font-size:150px; color:#fff; font-weight:700;">✓</span>
            </div>
            <div class="anim-4" style="margin-top:50px; background:{theme["btn_bg"]}; border:4px solid #ffffff; padding:22px 68px; border-radius:55px; font-size:46px; font-weight:700; box-shadow:0 15px 45px {theme["glow"]};">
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
                <div style="color:#e2e8f0; font-size:32px; font-weight:600; margin-top:10px;">💡 ফোনভেদে menu এর নাম একটু আলাদা হতে পারে</div>
            </div>
            <div class="phone-frame" style="width:580px; height:760px;">
                <div style="font-size:42px; font-weight:700; padding-bottom:20px; border-bottom:2px solid rgba(255,255,255,0.2); display:flex; justify-content:space-between; color:{theme['hl_color']};">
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

        body_html = f"""
        <div style="display:flex; justify-content:space-between; align-items:center; height:100%; gap:70px;">
            <div class="phone-frame" style="width:560px; height:810px;">
                <div style="font-size:42px; font-weight:700; padding-bottom:20px; border-bottom:2px solid rgba(255,255,255,0.2); color:{theme['hl_color']};">
                    ⚙️ {scene.get("phone_title", "Settings").replace('/', '')}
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

    elif layout in ["visual_proof", "browser_warning"]:
        bg_col = theme["btn_bg"]
        if "⚠️" in scene.get("alert_icon", "⚠️"):
            bg_col = "linear-gradient(135deg, #e11d48 0%, #881337 100%)"
        body_html = f"""
        <div class="top-title">{heading_html}</div>
        <div class="anim-1" style="width:1580px; height:660px; margin:0 auto; background:{bg_col}; border:5px solid #ffffff; border-radius:34px; overflow:hidden; box-shadow:0 30px 80px rgba(0,0,0,0.85), 0 0 55px {theme['glow']};">
            <div style="background:rgba(0,0,0,0.6); padding:24px 38px; display:flex; align-items:center; gap:30px; border-bottom:2px solid rgba(255,255,255,0.25);">
                <div style="display:flex; gap:14px;">
                    <div style="width:24px; height:24px; border-radius:50%; background:#ef4444;"></div>
                    <div style="width:24px; height:24px; border-radius:50%; background:#f59e0b;"></div>
                    <div style="width:24px; height:24px; border-radius:50%; background:#10b981;"></div>
                </div>
                <div style="background:rgba(255,255,255,0.12); padding:14px 34px; border-radius:16px; width:820px; font-size:34px; color:{theme['hl_color']}; font-weight:700;">
                    ⚡ {scene.get("window_url", "System Protection").replace('/', '')}
                </div>
            </div>
            <div class="anim-2" style="display:flex; flex-direction:column; align-items:center; justify-content:center; height:450px; text-align:center; padding:0 40px;">
                <div style="font-size:130px; margin-bottom:16px; animation:pulseHeart 1.6s infinite;">{scene.get("alert_icon", "🛡️")}</div>
                <div style="font-size:68px; font-weight:700; margin-bottom:14px;">{scene.get("alert_title", "Feature Active").replace('/', '')}</div>
                <div style="font-size:44px; color:#fef08a; font-weight:700;">{scene.get("alert_sub", "সফলভাবে চালু হয়েছে").replace('/', '')}</div>
            </div>
        </div>
        """

    elif layout == "result_safe":
        body_html = f"""
        <div style="display:flex; justify-content:space-between; align-items:center; height:100%; gap:40px;">
            <div class="top-title" style="max-width:560px;">{heading_html}</div>
            <div class="phone-frame" style="width:520px; height:810px; align-items:center; justify-content:space-between; text-align:center; padding:55px 30px;">
                <div style="font-size:34px; color:{theme['hl_color']}; font-weight:700;">System Protected</div>
                <div style="width:180px; height:180px; border-radius:50%; background:{theme['btn_bg']}; border:5px solid #ffffff; display:flex; align-items:center; justify-content:center; font-size:94px; box-shadow:0 0 55px {theme['glow']}; animation:pulseHeart 1.8s infinite;">
                    🛡️
                </div>
                <div>
                    <div style="font-size:48px; font-weight:700; margin-bottom:14px;">{scene.get("phone_status_title", "100% Active").replace('/', '')}</div>
                </div>
                <div class="anim-2" style="background:{theme['btn_bg']}; border:3px solid #fff; color:#ffffff; padding:20px 35px; border-radius:22px; font-size:38px; font-weight:700; width:95%;">
                    {scene.get("phone_badge", "✓ সম্পূর্ণ নিরাপদ").replace('/', '')}
                </div>
                <div style="display:flex; justify-content:space-around; width:100%;">
                    <div style="width:90px; height:90px; border-radius:50%; background:rgba(255,255,255,0.14); display:flex; align-items:center; justify-content:center; font-size:40px;">⚙️</div>
                    <div style="width:90px; height:90px; border-radius:50%; background:{theme['btn_bg']}; display:flex; align-items:center; justify-content:center; font-size:40px;">✓</div>
                </div>
            </div>
            <div style="display:flex; flex-direction:column; gap:36px; width:540px;">
                <div class="anim-2" style="background:linear-gradient(90deg, #e11d48, #f43f5e); border:3px solid #fff; padding:26px 40px; border-radius:50px; font-size:40px; font-weight:700; text-align:center; box-shadow:0 12px 35px rgba(244,63,94,0.6);">
                    {scene.get("status_pill_1", "সমস্যা চিরতরে বন্ধ").replace('/', '')}
                </div>
                <div class="anim-3" style="background:{theme['btn_bg']}; border:3px solid #fff; padding:26px 40px; border-radius:50px; font-size:40px; font-weight:700; text-align:center; box-shadow:0 12px 35px {theme['glow']};">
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
            <div class="glass-card anim-{i+1}" style="flex:1; text-align:center; padding:42px 26px;">
                <div style="width:94px; height:94px; border-radius:50%; background:{theme['btn_bg']}; font-size:48px; display:flex; align-items:center; justify-content:center; margin:0 auto 24px; box-shadow:0 0 30px {theme['glow']};">{icons[i]}</div>
                <div style="font-size:40px; font-weight:700; line-height:1.3;">{cards[i].replace('/', '')}</div>
            </div>
            """
        q_html = format_heading(scene.get("question", "আপনার ফোনে এই settings চালু ছিল কি?"), scene.get("highlight_word", "settings"))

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
async def render_video_scenes(data, theme_idx):
    scenes = data["scenes"]
    segment_files = []
    theme = COLOR_THEMES[theme_idx % len(COLOR_THEMES)]
    print(f"আজকের ভিডিওর কালার থিম: {theme['name']}")

    voice_files = await generate_all_scene_voices(scenes)
    sfx_cycle = ["pop", "blip", "click", "chime", "alert"]

    os.makedirs("rec_videos", exist_ok=True)

    async with async_playwright() as p:
        browser = await p.chromium.launch()

        # ০. থাম্বনেইল কভার ফ্রেম (0.7s)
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

        # ১ থেকে ১০ দৃশ্য রিয়েল-টাইম স্মুথ অ্যানিমেশন রেকর্ড করা
        for idx, scene in enumerate(scenes, 1):
            print(f"🎬 স্মুথ অ্যানিমেশন রেকর্ড হচ্ছে দৃশ্য {idx}/{len(scenes)} ({scene.get('layout')})...")
            voice_wav = voice_files[idx - 1]
            dur = get_wav_duration(voice_wav)

            html_path = f"anim_scene_{idx}.html"
            with open(html_path, "w", encoding="utf-8") as f:
                f.write(build_animated_scene_html(scene, dur, theme))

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

            layout = scene.get("layout", "step_guide")
            s1 = sfx_cycle[(idx + 0) % len(sfx_cycle)]
            s2 = "click" if layout in ["step_guide", "toggle_guide"] else sfx_cycle[(idx + 2) % len(sfx_cycle)]
            s3 = "alert" if layout in ["impact_meter", "visual_proof", "chat_scam"] else "chime"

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

    print("১. ইউনিক স্টোরি ফরম্যাট, ভাইরাল হুক ও ১০-দৃশ্যের স্ক্রিপ্ট তৈরি হচ্ছে...")
    data, used_idx = generate_content(history)
    print(f"আজকের টপিক (#{used_idx + 1}):", data["topic_title"])

    print("২. ৩০ FPS স্মুথ অ্যানিমেশন, বড় থাম্বনেইল ও মোটা কণ্ঠের ভয়েস রেন্ডার হচ্ছে...")
    await render_video_scenes(data, used_idx)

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
