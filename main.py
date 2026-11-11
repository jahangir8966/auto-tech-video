import os
import json
import random
import asyncio
import requests
import subprocess
from google import genai
from google.genai import types
import edge_tts

# আপনার টোকেনগুলো সরাসরি বসানো হয়েছে
GEMINI_API_KEY = "AQ.Ab8RN6IPEYrK9gvGVL18GI7P-H8DjQZcKDo1qSvwRHlaWA80Zg"
PIXABAY_API_KEY = "58535041-5d7a6e7c129205d4f98165373"
TELEGRAM_BOT_TOKEN = "9244326114:AAHkfrSYV8icxghUmiGmXK3bYWuNnAU1Ucc"
TELEGRAM_CHAT_ID = "5582076880"

HISTORY_FILE = "history.json"

CATEGORIES = [
    "স্মার্টফোন ক্যামেরা ও ভিডিওগ্রাফি গোপন সেটিংস",
    "মোবাইল ব্যাটারি চার্জ বেশিক্ষণ রাখার ও ফাস্ট চার্জিং টিপস",
    "ফোন স্লো বা হ্যাং হওয়া বন্ধ করার এবং স্টোরেজ খালি করার উপায়",
    "মোবাইল ইন্টারনেট ও ওয়াইফাই স্পিড বাড়ানোর সেটিংস",
    "অ্যান্ড্রয়েড ফোনের গুরুত্বপূর্ণ সিক্রেট কোড ও ডিসপ্লে সেটিংস",
    "পুরাতন বা সেকেন্ড হ্যান্ড ফোন কেনার আগে আসল-নকল চেক করার নিয়ম",
    "ফোন হ্যাকিং রোধ, কল ট্র্যাকিং চেক ও গোপনীয়তা রক্ষার সেটিংস",
    "ফেসবুক আইডি ও জিমেইল হ্যাক হওয়া থেকে বাঁচানোর জরুরি সিকিউরিটি সেটিংস",
    "ভুয়া লিংক, ফিশিং এবং অনলাইন প্রতারণা বা স্ক্যাম চেনার উপায়",
    "মোবাইল চুরি বা হারিয়ে গেলে খুঁজে বের করার ও ডেটা মুছে ফেলার সেটিংস",
    "ফোনের বিরক্তিকর বিজ্ঞাপন (Ads) চিরতরে বন্ধ করার উপায়",
    "দৈনন্দিন কাজ সহজ করার দারুণ ও ফ্রি কিছু এআই (AI) টুলস",
    "ছবি এডিটিং, ব্যাকগ্রাউন্ড রিমুভ ও ভিডিও তৈরির সেরা ফ্রি এআই ওয়েবসাইট",
    "ইন্টারনেটের এমন কিছু গোপন ও কাজের ওয়েবসাইট যা অনেকেই জানে না",
    "চ্যাটজিপিটি (ChatGPT) ও এআই দিয়ে দ্রুত কাজ করার প্রম্পট ট্রিকস",
    "হোয়াটসঅ্যাপ, মেসেঞ্জার ও ফেসবুকের দারুণ কিছু লুকানো ফিচার",
    "ফেসবুক ও ইউটিউবে ভিডিওর কোয়ালিটি ঠিক রেখে আপলোড করার সঠিক নিয়ম",
    "সোশ্যাল মিডিয়ায় ডেটা সেভিং ও অটো-প্লে ভিডিও বন্ধ করার সেটিংস",
    "কম্পিউটার বা ল্যাপটপ সুপার ফাস্ট করার এবং শর্টকাট কিবোর্ড ট্রিকস",
    "গুগল সার্চ, গুগল ম্যাপস ও গুগল ফটোজের চমৎকার কিছু গোপন ফিচার",
    "পিডিএফ (PDF) এডিট, ফাইল কনভার্ট ও ডকুমেন্ট স্ক্যান করার সহজ উপায়"
]

def load_history():
    if os.path.exists(HISTORY_FILE):
        with open(HISTORY_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {"used_topics": [], "used_video_ids": []}

def save_history(history):
    history["used_topics"] = history["used_topics"][-200:]
    history["used_video_ids"] = history["used_video_ids"][-300:]
    with open(HISTORY_FILE, "w", encoding="utf-8") as f:
        json.dump(history, f, ensure_ascii=False, indent=2)

def generate_content(used_topics):
    client = genai.Client(api_key=GEMINI_API_KEY)
    selected_category = random.choice(CATEGORIES)
    past_topics_str = ", ".join(used_topics[-50:]) if used_topics else "কোনোটিই না"

    prompt = f"""
    আজকের মূল ক্যাটাগরি: "{selected_category}"।
    এই ক্যাটাগরির ভেতর থেকে সম্পূর্ণ নতুন ও আনকমন একটি স্পেসিফিক টেক টিপস তৈরি করো।

    সতর্কতা: নিচের টপিকগুলো ইতিমধ্যে পোস্ট করা হয়েছে, তাই এগুলো বা এগুলোর কাছাকাছি কোনো বিষয় একদমই ব্যবহার করবে না:
    [{past_topics_str}]

    নিচের JSON ফরম্যাটে আউটপুট দাও:
    {{
      "topic_title": "আজকের টিপসের ছোট মূল নাম",
      "voice_script": "ভিডিওর ভয়েসওভারের জন্য ৪০ থেকে ৫০ সেকেন্ডের স্পষ্ট বাংলা স্ক্রিপ্ট। কোনো ইমোজি বা ইংলিশ অক্ষর থাকবে না, ইংরেজি শব্দগুলোও বাংলা উচ্চারণে লিখবে (যেমন: সেটিংস, অপশন)।",
      "fb_caption": "ফেসবুক পোস্টের জন্য আকর্ষণীয় ক্যাপশন। শুরুতে দারুণ একটি হুক লাইন, এরপর 1️⃣, 2️⃣, 3️⃣ দিয়ে ৩টি সেটিংস বা পয়েন্ট (Settings → Option এভাবে অ্যারো চিহ্ন দিয়ে), একটি 📤 বোনাস টিপস, শেষে কমেন্ট করার আহ্বান এবং হ্যাশট্যাগ।",
      "search_keywords": ["smartphone", "technology", "mobile app"]
    }}
    search_keywords এ অবশ্যই ৩টি সহজ ইংরেজি কি-ওয়ার্ড (১ বা ২ শব্দের) দেবে যা দিয়ে Pixabay থেকে স্টক ভিডিও খোঁজা যাবে।
    """
    
    # গুগলের নির্দেশ অনুযায়ী gemini-3.0-flash সবার প্রথমে দেওয়া হয়েছে
    models_to_try = [
        'gemini-3.0-flash',
        'gemini-3-flash-preview',
        'gemini-3.0-pro',
        'gemini-flash-latest'
    ]
    
    # আপনার একাউন্টে থাকা সচল মডেলগুলো অটোমেটিক খুঁজে লিস্টে যুক্ত করা
    try:
        for m in client.models.list():
            m_name = m.name.replace("models/", "")
            if "gemini" in m_name and "flash" in m_name and m_name not in models_to_try:
                models_to_try.append(m_name)
    except Exception as e:
        print("Model list check skipped:", e)

    for model_name in models_to_try:
        try:
            print(f"Trying model: {model_name}...")
            response = client.models.generate_content(
                model=model_name,
                contents=prompt,
                config=types.GenerateContentConfig(
                    response_mime_type="application/json",
                    temperature=0.8
                ),
            )
            print(f"Success with model: {model_name}!")
            return json.loads(response.text)
        except Exception as e:
            print(f"Model {model_name} failed: {e}")
            continue
            
    raise Exception("কোনো Gemini মডেল কাজ করেনি! API Key চেক করুন।")

async def create_voiceover(text, output_file="voice.mp3"):
    communicate = edge_tts.Communicate(text, "bn-BD-PradeepNeural", rate="+5%")
    await communicate.save(output_file)

def download_stock_videos(keywords, used_video_ids):
    video_files = []
    new_video_ids = []
    
    for idx, query in enumerate(keywords[:3]):
        q = requests.utils.quote(query)
        url = f"https://pixabay.com/api/videos/?key={PIXABAY_API_KEY}&q={q}&per_page=15"
        res = requests.get(url).json()
        
        selected_video = None
        for v in res.get("hits", []):
            if v["id"] not in used_video_ids and v["id"] not in new_video_ids:
                selected_video = v
                new_video_ids.append(v["id"])
                break
                
        if not selected_video:
            fallback_url = f"https://pixabay.com/api/videos/?key={PIXABAY_API_KEY}&q=smartphone&per_page=15"
            fallback_res = requests.get(fallback_url).json()
            if fallback_res.get("hits"):
                selected_video = random.choice(fallback_res["hits"])
            
        if selected_video:
            videos_dict = selected_video["videos"]
            video_url = videos_dict["medium"]["url"] or videos_dict["large"]["url"]
            
            filename = f"clip_{idx}.mp4"
            with open(filename, "wb") as f:
                f.write(requests.get(video_url).content)
            
            norm_file = f"norm_{idx}.mp4"
            cmd = [
                "ffmpeg", "-y", "-i", filename, "-t", "12",
                "-vf", "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps=30",
                "-an", "-c:v", "libx264", "-preset", "fast", norm_file
            ]
            subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            video_files.append(norm_file)
            
    return video_files, new_video_ids

def merge_audio_video(video_files, audio_file, output_file="final_video.mp4"):
    with open("clips.txt", "w") as f:
        for _ in range(3):
            for v in video_files:
                f.write(f"file '{v}'\n")
                
    cmd = [
        "ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", "clips.txt",
        "-i", audio_file,
        "-c:v", "libx264", "-preset", "fast", "-crf", "23",
        "-c:a", "aac", "-b:a", "128k",
        "-shortest", output_file
    ]
    subprocess.run(cmd, check=True)

def send_to_telegram(video_path, caption):
    url_video = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendVideo"
    with open(video_path, "rb") as video:
        requests.post(url_video, data={"chat_id": TELEGRAM_CHAT_ID}, files={"video": video})
        
    url_msg = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
    requests.post(url_msg, data={"chat_id": TELEGRAM_CHAT_ID, "text": caption})

async def main():
    history = load_history()
    
    print("১. নতুন স্ক্রিপ্ট ও ক্যাপশন তৈরি হচ্ছে...")
    data = generate_content(history["used_topics"])
    print("আজকের টপিক:", data["topic_title"])
    
    print("২. বাংলা ভয়েসওভার তৈরি হচ্ছে...")
    await create_voiceover(data["voice_script"], "voice.mp3")
    
    print("৩. Pixabay থেকে স্টক ভিডিও ডাউনলোড হচ্ছে...")
    clips, new_video_ids = download_stock_videos(data["search_keywords"], history["used_video_ids"])
    
    print("৪. ভিডিও রেন্ডার হচ্ছে...")
    merge_audio_video(clips, "voice.mp3", "final_video.mp4")
    
    print("৫. টেলিগ্রামে পাঠানো হচ্ছে...")
    send_to_telegram("final_video.mp4", data["fb_caption"])
    
    history["used_topics"].append(data["topic_title"])
    history["used_video_ids"].extend(new_video_ids)
    save_history(history)
    print("সম্পন্ন!")

if __name__ == "__main__":
    asyncio.run(main())
