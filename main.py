import os
import re
import json
import wave
import asyncio
import requests
import subprocess
from xml.sax.saxutils import escape
from google import genai
from google.genai import types
import edge_tts
from playwright.async_api import async_playwright

GEMINI_API_KEY = "AQ.Ab8RN6IPEYrK9gvGVL18GI7P-H8DjQZcKDo1qSvwRHlaWA80Zg"
TELEGRAM_BOT_TOKEN = "9244326114:AAHkfrSYV8icxghUmiGmXK3bYWuNnAU1Ucc"
TELEGRAM_CHAT_ID = "5582076880"

HISTORY_FILE = "history.json"

# ১০০টি হাই-ভোল্টেজ আইডিয়া (AI Security + গুরুত্বপূর্ণ ফোন সেটিংস অল্টারনেট করে সাজানো)
TOPICS_100 = [
    # ১-২০
    "এআই দিয়ে আপনার হুবহু কণ্ঠ ক্লোন করে পরিবারকে ফোন দিয়ে বিপদের কথা বলে বিকাশ, নগদ বা রকেটে টাকা হাতিয়ে নেওয়ার নতুন ফাঁদ ও বাঁচার উপায়",
    "ফোন কেনার সময় কোম্পানির লুকিয়ে রাখা ৩টি ক্যামেরা সেটিংস যা অন করলে সাধারণ ফোনেই ডিএসএলআর ও সিনেম্যাটিক ভিডিও তোলা যায়",
    "ফেসবুকে আপলোড করা সাধারণ ছবি থেকে এআই ডিপফেক প্রযুক্তি দিয়ে ভুয়া ভিডিও বানিয়ে ব্ল্যাকমেইল করার ফাঁদ ও প্রোফাইল সুরক্ষার সেটিংস",
    "ফোনের চার্জ দ্রুত শেষ হয়ে যাওয়ার আসল কারণ এবং ব্যাকগ্রাউন্ডে ব্যাটারি নষ্ট করা গোপন সেটিংস বন্ধ করার নিয়ম",
    "হোয়াটসঅ্যাপ বা মেসেঞ্জারে অপরিচিত নাম্বার থেকে ৫ সেকেন্ড কথা বলে ভয়েস স্যাম্পল চুরি করে ব্যাংক একাউন্ট হ্যাক করার এআই ফাঁদ",
    "ফোন হ্যাং বা স্লো হয়ে গেলে কোনো অ্যাপ বা ছবি ডিলিট না করে ডেভেলপার অপশনের ৩টি সেটিংস দিয়ে ফোন সুপার ফাস্ট করার উপায়",
    "পরিচিত বন্ধু বা প্রবাসীর মুখ হুবহু নকল করে এআই লাইভ ভিডিও কলের মাধ্যমে জরুরি বিপদের কথা বলে টাকা হাতিয়ে নেওয়ার কৌশল",
    "আপনার ফোনের মাইক্রোফোন ও ক্যামেরা গোপনে চালু রেখে কোন কোন অ্যাপ আপনার সব কথা শুনছে তা বের করা ও পারমিশন বন্ধ করার নিয়ম",
    "ফ্রি এআই ফটো এডিটর বা কার্টুন অ্যাভাটার বানানোর অ্যাপের আড়ালে আপনার ফোনের পুরো গ্যালারি ও ব্যক্তিগত ছবি চুরি হওয়ার ভয়াবহতা",
    "মোবাইল ইন্টারনেট বা ওয়াইফাই থাকা সত্ত্বেও নেট স্লো চললে ফোনের ভেতরের গোপন ডিএনএস ও নেটওয়ার্ক রিসেট সেটিংস ঠিক করার উপায়",
    "এআই পাসওয়ার্ড ক্র্যাকার দিয়ে কয়েক সেকেন্ডে আপনার ফেসবুক, জিমেইল ও বিকাশ পিন অনুমান করে একাউন্ট হ্যাক করার কৌশল ও টু-স্টেপ নিরাপত্তা",
    "ফোন চুরি বা হারিয়ে গেলে চোর যাতে কিছুতেই ফোন সুইচ অফ করতে বা সিম খুলতে না পারে তার জরুরি লক স্ক্রিন সিকিউরিটি সেটিংস",
    "এআই দিয়ে হুবহু ব্যাংক বা বিকাশ-নগদ কাস্টমার কেয়ারের কণ্ঠে রোবটিক কল করে ওটিপি ও পিন হাতিয়ে নেওয়ার নতুন জালিয়াতি",
    "আপনার অজান্তেই আপনার ফোনের সব কল ও মেসেজ অন্য কারো নাম্বারে ফরোয়ার্ড হচ্ছে কি না তা চেক করার ও বন্ধ করার গোপন কোড",
    "চাকরির ইন্টারভিউ বা কুরিয়ার সার্ভিসের নামে ভুয়া কল করে এআই ভয়েস ও ফেস ভেরিফিকেশন ডেটা চুরি করে আপনার নামে লোন নেওয়ার ফাঁদ",
    "হোয়াটসঅ্যাপ ও মেসেঞ্জারে ছবি বা ভিডিও পাঠালে ঘোলা হয়ে যাওয়া বন্ধ করে অরিজিনাল এইচডি কোয়ালিটিতে পাঠানোর গোপন সেটিংস",
    "সোশ্যাল মিডিয়ায় প্রিয় মানুষের কণ্ঠ ও ছবি এআই দিয়ে নকল করে আবেগকে কাজে লাগিয়ে পরিবারের কাছ থেকে অর্থ হাতিয়ে নেওয়ার সাইবার ফাঁদ",
    "ফোনের স্ক্রিনে হঠাৎ আসা বিরক্তিকর বিজ্ঞাপন ও পপ-আপ অ্যাডস চিরতরে বন্ধ করার প্রাইভেট ডিএনএস সেটিংস",
    "এআই ফিশিং মেসেজ যা আপনার চেনা মানুষের লেখার ধরন হুবহু নকল করে বিপজ্জনক লিংকে ক্লিক করিয়ে পুরো ফোনের নিয়ন্ত্রণ নিয়ে নেয়",
    "একটি ছবি বা ফাইল ডিলিট না করেও ফোনের ফুল হয়ে যাওয়া স্টোরেজ বা মেমোরি ১০ থেকে ১৫ জিবি পর্যন্ত খালি করার গোপন ট্রিকস",

    # ২১-৪০
    "স্মার্টফোনের লক স্ক্রিনে এআই ভয়েস অ্যাসিস্ট্যান্ট চালু থাকলে কীভাবে চোর ফোন আনলক না করেই ওটিপি ও মেসেজ পড়ে ফেলতে পারে",
    "পুরাতন বা সেকেন্ড হ্যান্ড ফোন কেনার আগে ডিসপ্লে, ব্যাটারি ও সেন্সর আসল না নকল তা ১ মিনিটে চেক করার সিক্রেট কোড",
    "এআই চ্যাটবট বা ওয়েবসাইটে নিজের অফিসের বা ব্যক্তিগত ডকুমেন্ট ও ছবি দিলে সেগুলো কীভাবে ডার্ক ওয়েবে ফাঁস হয়ে যায়",
    "আপনার জিমেইল বা ফেসবুক আইডি অন্য কোনো কম্পিউটার বা ফোনে গোপনে লগইন করা আছে কি না তা চেক করে লগআউট করার নিয়ম",
    "অনলাইনে এআই জেনারেটেড ভুয়া ডাক্তার বা সেলিব্রিটির ভিডিও দেখে প্রতারিত হয়ে ভুয়া বিনিয়োগ বা স্ক্যামে টাকা হারানোর ফাঁদ",
    "ফ্রি পাবলিক ওয়াইফাই বা শপিং মলের চার্জিং স্টেশনে ফোন চার্জে দিলেই কীভাবে ডেটা চুরি হয় এবং ইউএসবি ডেটা ব্লক করার সেটিংস",
    "আপনার ফোনের কীবোর্ড অ্যাপ ব্যবহার করে এআই স্পাইওয়্যারের মাধ্যমে আপনার প্রতিটি পাসওয়ার্ড ও টাইপিং রেকর্ড করে হ্যাকারদের কাছে পাঠানো",
    "গুগল এবং ফেসবুক আপনার প্রতি মুহূর্তের চলাফেরা ও লোকেশন হিস্টোরি রেকর্ড করছে, এটি চিরতরে বন্ধ করার প্রাইভেসি সেটিংস",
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

    # ৪১-৬০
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

    # ৬১-৮০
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

    # ৮১-১০০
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
            if "last_index" not in data:
                data["last_index"] = -1
            return data
    return {"used_topics": [], "last_index": -1}

def save_history(history):
    history["used_topics"] = history["used_topics"][-200:]
    with open(HISTORY_FILE, "w", encoding="utf-8") as f:
        json.dump(history, f, ensure_ascii=False, indent=2)

def generate_content(history):
    client = genai.Client(api_key=GEMINI_API_KEY)
    
    next_idx = (history.get("last_index", -1) + 1) % len(TOPICS_100)
    selected_category = TOPICS_100[next_idx]
    used_topics = history.get("used_topics", [])
    past_topics_str = ", ".join(used_topics[-40:]) if used_topics else "কোনোটিই না"

    prompt = f"""
    আজকের মূল বিষয়: "{selected_category}"।
    ইতিমধ্যে ব্যবহৃত পোস্টগুলোর তালিকা (এগুলোর সাথে যেন হুবহু মিলে না যায়): [{past_topics_str}]

    তোমার কাজ হলো: আজকের মূল বিষয়ের ওপর ভিত্তি করে ১.৫ থেকে ২ মিনিটের একটি চরম আকর্ষণীয়, প্রাণবন্ত ও স্ট্যান্ডার্ড ভিডিও স্ক্রিপ্ট এবং ক্যাপশন তৈরি করা।

    কঠোর নির্দেশনা (বাধ্যতামূলক):
    ১. শুরুতেই সরাসরি একটি বাস্তবধর্মী ঘটনার হুক বা চমকে দেওয়া সমস্যা দিয়ে টেক্সট এবং ভিডিও শুরু করবে (কোনো ভূমিকা বা "হ্যালো ভিউয়ার্স" থাকবে না)।
    ২. "এটা কি শুধুই... নাকি...?" এই টাইপের বাক্য একদমই ব্যবহার করবে না। কোনো এম-ড্যাশ (—) ব্যবহার করবে না।
    ৩. শুধুমাত্র `fb_caption` লেখার সময় যেসব শব্দ ফেসবুক অ্যালগরিদম এলাউ করে না (যেমন: প্রতারণা, হ্যাক, হ্যাকার, স্ক্যাম, বিকাশ, নগদ, রকেট, টাকা, চুরি, ব্ল্যাকমেইল, ক্লোন, ডিপফেক, ফাঁদ, অপরাধ, ঝুঁকি, অবৈধ), সেগুলোর মাঝখানে অবশ্যই স্ল্যাশ '/' ব্যবহার করবে (যেমন: প্র/তা/র/ণা, বি/কা/শ, ন/গ/দ, র/কে/ট, টা/কা, ক্লো/ন)।
    ৪. অত্যন্ত জরুরি: ভিডিওর ভেতরের দৃশ্য (`scenes` এর `heading`, `badge`, `phone_menus`, `steps_list`, এবং `narration`) লেখার সময় কোথাও কোনো স্ল্যাশ '/' ব্যবহার করবে না!
    ৫. `narration` লেখার বিশেষ নিয়ম (যাতে ভয়েস রোবটিক বা একঘেয়ে না লাগে):
       - বইয়ের মতো কঠিন বা যান্ত্রিক ভাষায় লিখবে না। একজন জনপ্রিয় বাংলাদেশি টেক ক্রিয়েটর যেভাবে বন্ধুর সাথে চমৎকার ভঙ্গিতে গল্প করে, ঠিক সেভাবে কথ্য ও প্রাণবন্ত প্রমিত বাংলায় লিখবে।
       - প্রতিটি দৃশ্যের `narration`-এ ৩ থেকে ৪টি ছোট ছোট বাক্য থাকবে। বাক্যের ভেতরে আবেগ ও ভাব আনার জন্য প্রশ্নবোধক চিহ্ন (?), বিস্ময়সূচক চিহ্ন (!) এবং কমা (,) ব্যবহার করবে (যেমন: "ব্যাপারটা একবার ভেবে দেখুন তো! কীভাবে এটি কাজ করে? চলুন, ফোনের ভেতরের আসল সেটিংসটি দেখে নিই।")।
    ৬. ভিডিওটি বড় ও বিস্তারিত করার জন্য অবশ্যই ৭ থেকে ৮টি দৃশ্য (`scenes`) তৈরি করবে। প্রতিটি দৃশ্যে ফোনের কোন মেনুতে গিয়ে কোন বাটনে চাপ দিতে হবে তা স্পষ্টভাবে দেখাবে।

    নিচের JSON ফরম্যাটে আউটপুট দাও:
    {{
      "topic_title": "আজকের টিপস বা সতর্কতার নাম",
      "fb_caption": "ফেসবুক পোস্টের ক্যাপশন। শুরুতে সরাসরি শক্তিশালী হুক। এরপর সংক্ষিপ্ত ব্যাখ্যা। তারপর 1️⃣, 2️⃣, 3️⃣ দিয়ে সমাধান বা ফোনের জরুরি সেটিংস (Settings → Privacy → Option এভাবে অ্যারো চিহ্ন দিয়ে)। একটি 📤 বোনাস টিপস, শেষে শেয়ার ও কমেন্ট করার আহ্বান এবং হ্যাশট্যাগ। (ক্যাপশনের সংবেদনশীল শব্দে অবশ্যই '/' দেবে, কিন্তু হ্যাশট্যাগে '/' দেবে না)।",
      "scenes": [
        {{
          "badge": "এআই ফাঁদ / সতর্কতা / সেটিংস ১ / সুরক্ষা ধাপ",
          "heading": "স্ক্রিনের উপরের মূল হেডলাইন (৪-৬ শব্দের মধ্যে, কোনো '/' চিহ্ন ছাড়া)",
          "highlight_word": "হেডলাইনের ১টি শব্দ যা হলুদ রঙে হাইলাইট হবে",
          "phone_screen_title": "মোবাইল স্ক্রিনের নাম (যেমন: Security Settings / Camera Mode)",
          "phone_menus": [
            {{"name": "প্রথম অপশন বা মেনুর নাম", "status": "normal"}},
            {{"name": "যে বাটনে চাপ দিতে হবে তার নাম", "status": "clicked"}},
            {{"name": "যে অপশনটি চালু বা বন্ধ করতে হবে", "status": "toggle_on"}}
          ],
          "steps_list": [
            "১. প্রথম ধাপ বা সতর্কতা সংক্ষেপে",
            "২. দ্বিতীয় ধাপ বা কোন মেনুতে যাবেন",
            "৩. কোন বাটনে চাপ দিয়ে অন বা অফ করবেন"
          ],
          "narration": "এই দৃশ্যের জন্য ৩০ থেকে ৪০ শব্দের প্রাণবন্ত, কথ্য ও আকর্ষণীয় বাংলা ভয়েসওভার। এখানে কোনো '/' বা ইংরেজি অক্ষর দেবে না, সব শুদ্ধ বাংলা উচ্চারণে লিখবে।"
        }}
      ]
    }}
    """

    models_to_try = ['gemini-3.0-flash', 'gemini-3-flash-preview', 'gemini-flash-latest']
    try:
        for m in client.models.list():
            m_name = m.name.replace("models/", "")
            if "gemini" in m_name and "flash" in m_name and m_name not in models_to_try:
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
                    temperature=0.8
                ),
            )
            result = json.loads(response.text)
            return result, next_idx
        except Exception as e:
            print(f"Model {model_name} failed: {e}")
            continue
    raise Exception("All Gemini models failed!")

async def create_expressive_bangla_voice(text, output_file):
    clean_text = text.replace("/", "").replace("*", "").strip()
    used_gemini = False
    raw_audio = "raw_" + output_file

    # ১. Gemini Native Audio ইঞ্জিন (বাংলাদেশি প্রাণবন্ত স্টোরিটেলিং ভয়েস)
    try:
        client = genai.Client(api_key=GEMINI_API_KEY)
        tts_prompt = (
            "Speak the following Bengali script like a charismatic, engaging Bangladeshi tech storyteller. "
            "Use a natural, rich male baritone voice with dynamic vocal inflection, excitement on hooks, "
            "and serious concern on warnings. Do NOT sound robotic or monotone:\n\n"
            f"{clean_text}"
        )
        for tts_model in ['gemini-2.5-flash-preview-tts', 'gemini-2.5-pro-preview-tts']:
            try:
                res = client.models.generate_content(
                    model=tts_model,
                    contents=tts_prompt,
                    config=types.GenerateContentConfig(
                        response_modalities=["AUDIO"],
                        speech_config=types.SpeechConfig(
                            voice_config=types.VoiceConfig(
                                prebuilt_voice_config=types.PrebuiltVoiceConfig(
                                    voice_name="Puck"
                                )
                            )
                        )
                    )
                )
                audio_bytes = res.candidates[0].content.parts[0].inline_data.data
                raw_wav = f"raw_gem_{output_file}.wav"
                with wave.open(raw_wav, "wb") as wf:
                    wf.setnchannels(1)
                    wf.setsampwidth(2)
                    wf.setframerate(24000)
                    wf.writeframes(audio_bytes)
                raw_audio = raw_wav
                used_gemini = True
                break
            except Exception:
                continue
    except Exception:
        pass

    # ২. যদি Gemini TTS কাজ না করে, তবে বাংলাদেশি নেটিভ ভয়েসে Dynamic Multi-Sentence Inflection প্রয়োগ করা হবে
    # এতে প্রতিটি বাক্যে আলাদা স্বরের ওঠানামা (পিচ ও স্পিড পরিবর্তন) এবং ন্যাচারাল শ্বাস নেওয়ার বিরতি থাকবে, ফলে একদমই একঘেয়ে শোনাবে না!
    if not used_gemini:
        sentences = [s.strip() for s in re.split(r'(?<=[।?!])\s+', clean_text) if s.strip()]
        if not sentences:
            sentences = [clean_text]

        # মানুষের কথা বলার মতো একেক বাক্যে একেক রকম ভাব ও স্বরের ওঠানামা
        styles = [
            {"pitch": "-2Hz", "rate": "+12%", "volume": "+10%"}, # ১ম বাক্য: আকর্ষণীয় ও এনার্জেটিক হুক
            {"pitch": "-5Hz", "rate": "+5%",  "volume": "+5%"},  # ২য় বাক্য: গম্ভীর ও ভরাট ব্যাখ্যা
            {"pitch": "-1Hz", "rate": "+14%", "volume": "+12%"}, # ৩য় বাক্য: প্রশ্ন বা জোর দেওয়া অংশ
            {"pitch": "-4Hz", "rate": "+7%",  "volume": "+8%"},  # ৪র্থ বাক্য: স্বাভাবিক সমাপ্তি
        ]

        part_files = []
        for i, sent in enumerate(sentences):
            st = styles[i % len(styles)]
            # প্রশ্ন বা বিস্ময়বোধক বাক্য হলে স্বর একটু উঁচু ও প্রাণবন্ত হবে
            if "?" in sent or "!" in sent:
                st = {"pitch": "+0Hz", "rate": "+13%", "volume": "+12%"}
            
            p_file = f"part_{i}_{output_file}"
            comm = edge_tts.Communicate(
                sent,
                "bn-BD-PradeepNeural",
                pitch=st["pitch"],
                rate=st["rate"],
                volume=st["volume"]
            )
            await comm.save(p_file)
            part_files.append(p_file)

        # বাক্যগুলোর মাঝখানে প্রাকৃতিক বিরতিসহ জোড়া লাগানো
        concat_list = f"list_{output_file}.txt"
        with open(concat_list, "w") as f:
            for p in part_files:
                f.write(f"file '{p}'\n")
        subprocess.run([
            "ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", concat_list,
            "-c", "copy", raw_audio
        ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    # ৩. স্টুডিও মাইক্রোফোন ইফেক্ট (রোবটিক ভাব দূর করে কণ্ঠে উষ্ণতা ও স্পষ্টতা আনা)
    cmd = [
        "ffmpeg", "-y", "-i", raw_audio,
        "-af", "highpass=f=75,equalizer=f=135:width_type=h:width=100:g=3.5,equalizer=f=3200:width_type=h:width=1200:g=2.5,acompressor=threshold=-16dB:ratio=2.5:makeup=3.5dB,volume=1.4",
        output_file
    ]
    subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

def get_audio_duration(audio_file):
    cmd = [
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1", audio_file
    ]
    res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    try:
        return float(res.stdout.strip())
    except Exception:
        return 10.0

def add_background_music(voice_video, final_output):
    total_dur = get_audio_duration(voice_video)
    bgm_file = "soft_tech_bgm.mp3"

    # FFmpeg দিয়ে কপিরাইট-মুক্ত স্মুথ ডার্ক অ্যাম্বিয়েন্ট টেক ব্যাকগ্রাউন্ড মিউজিক তৈরি (A-minor Warm Pad + Soft Pulse)
    bgm_cmd = [
        "ffmpeg", "-y", "-f", "lavfi",
        "-i", f"aevalsrc='0.12*sin(2*PI*110*t)*(0.6+0.4*sin(2*PI*0.25*t)) + 0.09*sin(2*PI*164.81*t)*(0.6+0.4*cos(2*PI*0.2*t)) + 0.07*sin(2*PI*220*t) + 0.05*sin(2*PI*261.63*t)*sin(2*PI*1.5*t)':s=44100:d={total_dur + 3}",
        "-af", "lowpass=f=750,aecho=0.8:0.88:120:0.4,afade=t=in:ss=0:d=2",
        bgm_file
    ]
    subprocess.run(bgm_cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    # ভয়েস ১০০% স্পষ্ট রেখে ব্যাকগ্রাউন্ডে হালকা মিউজিক (৯% ভলিউম) মিক্স করা
    mix_cmd = [
        "ffmpeg", "-y", "-i", voice_video, "-i", bgm_file,
        "-filter_complex", "[0:a]volume=1.0[v];[1:a]volume=0.09[b];[v][b]amix=inputs=2:duration=first:dropout_transition=2[aout]",
        "-map", "0:v", "-map", "[aout]",
        "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
        final_output
    ]
    subprocess.run(mix_cmd, check=True)

def build_html_slide(scene, scene_idx, total_scenes, state="after"):
    heading = scene.get("heading", "").replace("/", "")
    hl = scene.get("highlight_word", "").replace("/", "")
    if hl and hl in heading:
        heading = heading.replace(hl, f'<span class="hl">{hl}</span>')

    menus_html = ""
    for m in scene.get("phone_menus", []):
        status = m.get("status", "normal")
        name = m.get("name", "").replace("/", "")
        
        if state == "before":
            if status in ["clicked", "toggle_on"]:
                menus_html += f'''
                <div class="menu-item">
                    <span>{name}</span>
                    <span class="badge-wait">অপেক্ষা করুন...</span>
                </div>'''
            else:
                menus_html += f'''
                <div class="menu-item">
                    <span>{name}</span>
                    <div class="toggle"><div class="knob"></div></div>
                </div>'''
        else:
            if status == "toggle_on":
                menus_html += f'''
                <div class="menu-item active">
                    <span>{name}</span>
                    <div class="toggle on"><div class="knob"></div></div>
                </div>'''
            elif status == "clicked":
                menus_html += f'''
                <div class="menu-item clicked">
                    <span>👆 {name}</span>
                    <span class="badge-click">চাপ দিন</span>
                </div>'''
            else:
                menus_html += f'''
                <div class="menu-item">
                    <span>{name}</span>
                    <div class="toggle"><div class="knob"></div></div>
                </div>'''

    steps_list = scene.get("steps_list", [])
    steps_html = ""
    for idx, st in enumerate(steps_list):
        clean_st = st.replace("/", "")
        if state == "before" and idx == len(steps_list) - 1:
            active_cls = "step-box"
        elif state == "after" and idx == len(steps_list) - 1:
            active_cls = "step-box active-step"
        elif state == "before" and idx == 0:
            active_cls = "step-box active-step"
        else:
            active_cls = "step-box"
        steps_html += f'<div class="{active_cls}"><span class="check">✔</span> {clean_st}</div>'

    clean_narration = scene.get("narration", "").replace("/", "")
    clean_badge = scene.get("badge", f"ধাপ {scene_idx}").replace("/", "")

    return f"""
    <!DOCTYPE html>
    <html>
    <head>
    <meta charset="UTF-8">
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Hind+Siliguri:wght@500;600;700&display=swap');
        * {{ box-sizing: border-box; margin: 0; padding: 0; }}
        body {{
            width: 1920px; height: 1080px;
            background: radial-gradient(circle at 15% 20%, #1e1b4b 0%, #090d16 65%, #020617 100%);
            font-family: 'Hind Siliguri', 'Noto Sans Bengali', sans-serif;
            color: #ffffff;
            display: flex; flex-direction: column; justify-content: space-between;
            padding: 55px 85px; overflow: hidden;
        }}
        .top-bar {{ display: flex; justify-content: space-between; align-items: center; }}
        .badge {{
            background: linear-gradient(90deg, #dc2626, #991b1b);
            padding: 12px 34px; border-radius: 50px; font-size: 30px; font-weight: 700;
            box-shadow: 0 8px 25px rgba(220,38,38,0.45); letter-spacing: 0.5px;
        }}
        .progress {{ font-size: 28px; color: #94a3b8; font-weight: 600; }}
        .main-grid {{
            display: flex; align-items: center; justify-content: space-between;
            gap: 65px; flex: 1; margin: 25px 0;
        }}
        .left-panel {{ flex: 1.15; display: flex; flex-direction: column; gap: 26px; }}
        .heading {{ font-size: 60px; font-weight: 700; line-height: 1.25; color: #f8fafc; }}
        .hl {{ color: #facc15; }}
        .steps-container {{ display: flex; flex-direction: column; gap: 18px; margin-top: 8px; }}
        .step-box {{
            background: rgba(30, 41, 59, 0.65); border: 2px solid #334155;
            padding: 20px 28px; border-radius: 20px; font-size: 33px; color: #cbd5e1;
            display: flex; align-items: center; gap: 18px;
        }}
        .active-step {{
            background: rgba(37, 99, 235, 0.28); border: 3px solid #38bdf8;
            color: #ffffff; font-weight: 700;
            box-shadow: 0 0 30px rgba(56, 189, 248, 0.35);
        }}
        .check {{
            background: #0284c7; color: #fff; width: 42px; height: 42px;
            border-radius: 50%; display: inline-flex; align-items: center; justify-content: center;
            font-size: 24px; flex-shrink: 0;
        }}
        .phone-mockup {{
            width: 560px; height: 810px; background: #0f172a;
            border: 10px solid #334155; border-radius: 55px;
            padding: 38px 28px; display: flex; flex-direction: column; gap: 20px;
            box-shadow: 0 25px 60px rgba(0,0,0,0.75); position: relative;
        }}
        .phone-header {{
            font-size: 32px; font-weight: 700; color: #38bdf8;
            border-bottom: 2px solid #1e293b; padding-bottom: 16px; text-align: center;
        }}
        .menu-item {{
            background: #1e293b; border: 2px solid #334155;
            padding: 22px 26px; border-radius: 20px; font-size: 30px;
            display: flex; justify-content: space-between; align-items: center; color: #cbd5e1;
        }}
        .menu-item.active {{
            background: rgba(16, 185, 129, 0.22); border: 3px solid #34d399;
            color: #ffffff; font-weight: 700; box-shadow: 0 0 25px rgba(52,211,153,0.4);
        }}
        .menu-item.clicked {{
            background: rgba(245, 158, 11, 0.25); border: 3px solid #fbbf24;
            color: #fde68a; font-weight: 700; box-shadow: 0 0 25px rgba(251,191,36,0.45);
        }}
        .badge-click {{
            background: #f59e0b; color: #000; padding: 6px 16px;
            border-radius: 12px; font-size: 22px; font-weight: 700;
        }}
        .badge-wait {{
            background: #334155; color: #94a3b8; padding: 6px 14px;
            border-radius: 12px; font-size: 20px;
        }}
        .toggle {{
            width: 76px; height: 40px; background: #475569;
            border-radius: 30px; position: relative; padding: 4px;
        }}
        .toggle.on {{ background: #10b981; }}
        .knob {{ width: 32px; height: 32px; background: #fff; border-radius: 50%; }}
        .toggle.on .knob {{ margin-left: 36px; }}
        .subtitle-bar {{
            background: rgba(15, 23, 42, 0.92); border: 2px solid #1e293b;
            padding: 16px 32px; border-radius: 16px; font-size: 29px;
            color: #fef08a; text-align: center; font-weight: 500;
        }}
    </style>
    </head>
    <body>
        <div class="top-bar">
            <div class="badge">⚠️ {clean_badge}</div>
            <div class="progress">Step {scene_idx} of {total_scenes}</div>
        </div>
        <div class="main-grid">
            <div class="left-panel">
                <div class="heading">{heading}</div>
                <div class="steps-container">{steps_html}</div>
            </div>
            <div class="phone-mockup">
                <div class="phone-header">📱 {scene.get("phone_screen_title", "Smart Settings").replace("/", "")}</div>
                {menus_html}
            </div>
        </div>
        <div class="subtitle-bar">🎙️ {clean_narration}</div>
    </body>
    </html>
    """

async def render_video_scenes(scenes):
    segment_files = []
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        page = await browser.new_page(viewport={"width": 1920, "height": 1080})
        
        for idx, scene in enumerate(scenes, 1):
            print(f"রেন্ডার হচ্ছে দৃশ্য {idx}/{len(scenes)}...")
            audio_file = f"voice_{idx}.mp3"
            await create_expressive_bangla_voice(scene["narration"], audio_file)
            duration = get_audio_duration(audio_file)
            half_dur = max(duration / 2.0, 2.0)

            img_before = f"slide_{idx}_a.png"
            img_after = f"slide_{idx}_b.png"
            
            with open("temp_a.html", "w", encoding="utf-8") as f:
                f.write(build_html_slide(scene, idx, len(scenes), state="before"))
            await page.goto(f"file://{os.path.abspath('temp_a.html')}", wait_until="networkidle")
            await page.screenshot(path=img_before)

            with open("temp_b.html", "w", encoding="utf-8") as f:
                f.write(build_html_slide(scene, idx, len(scenes), state="after"))
            await page.goto(f"file://{os.path.abspath('temp_b.html')}", wait_until="networkidle")
            await page.screenshot(path=img_after)
            
            seg_video = f"seg_{idx}.mp4"
            with open(f"sub_{idx}.txt", "w") as sf:
                sf.write(f"file '{img_before}'\nduration {half_dur:.2f}\n")
                sf.write(f"file '{img_after}'\nduration {half_dur:.2f}\n")
                sf.write(f"file '{img_after}'\n")

            cmd = [
                "ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", f"sub_{idx}.txt",
                "-i", audio_file,
                "-c:v", "libx264", "-r", "30", "-preset", "fast",
                "-crf", "22", "-c:a", "aac", "-b:a", "192k", "-pix_fmt", "yuv420p",
                "-shortest", seg_video
            ]
            subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            segment_files.append(seg_video)
            
        await browser.close()
        
    with open("segments.txt", "w") as f:
        for seg in segment_files:
            f.write(f"file '{seg}'\n")
            
    voice_only_video = "voice_only_video.mp4"
    subprocess.run([
        "ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", "segments.txt",
        "-c", "copy", voice_only_video
    ], check=True)

    print("ব্যাকগ্রাউন্ডে হালকা মিউজিক যুক্ত করা হচ্ছে...")
    add_background_music(voice_only_video, "final_video.mp4")

def send_to_telegram(video_path, caption):
    url_video = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendVideo"
    with open(video_path, "rb") as video:
        requests.post(url_video, data={"chat_id": TELEGRAM_CHAT_ID}, files={"video": video})
        
    url_msg = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
    requests.post(url_msg, data={"chat_id": TELEGRAM_CHAT_ID, "text": caption})

async def main():
    history = load_history()
    
    print("১. ১০০টি হাই-ভোল্টেজ আইডিয়া ব্যাংক থেকে নতুন স্ক্রিপ্ট তৈরি হচ্ছে...")
    data, used_idx = generate_content(history)
    print(f"আজকের টপিক (#{used_idx + 1}):", data["topic_title"])
    
    print("২. প্রাণবন্ত বাংলাদেশি কণ্ঠ, ব্যাকগ্রাউন্ড মিউজিক ও ডাইনামিক স্টেপ রেন্ডার হচ্ছে...")
    await render_video_scenes(data["scenes"])
    
    print("৩. টেলিগ্রামে পাঠানো হচ্ছে...")
    send_to_telegram("final_video.mp4", data["fb_caption"])
    
    history["used_topics"].append(data["topic_title"])
    history["last_index"] = used_idx
    save_history(history)
    print("সম্পন্ন!")

if __name__ == "__main__":
    asyncio.run(main())
