import os
import json
import random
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

CATEGORIES = [
    "স্মার্টফোন ক্যামেরা ও ভিডিওগ্রাফি গোপন সেটিংস",
    "মোবাইল ব্যাটারি চার্জ বেশিক্ষণ রাখার ও ফাস্ট চার্জিং টিপস",
    "ফোন স্লো বা হ্যাং হওয়া বন্ধ করার এবং স্টোরেজ খালি করার উপায়",
    "মোবাইল ইন্টারনেট ও ওয়াইফাই স্পিড বাড়ানোর সেটিংস",
    "অ্যান্ড্রয়েড ফোনের গুরুত্বপূর্ণ সিক্রেট কোড ও ডিসপ্লে সেটিংস",
    "পুরাতন বা সেকেন্ড হ্যান্ড ফোন কেনার আগে আসল-নকল চেক করার নিয়ম",
    "ফোন হ্যাকিং রোধ, কল ট্র্যাকিং চেক ও গোপনীয়তা রক্ষার সেটিংস",
    "ফেসবুক আইডি ও জিমেইল হ্যাক হওয়া থেকে বাঁচানোর জরুরি সিকিউরিটি সেটিংস",
    "মোবাইল চুরি বা হারিয়ে গেলে খুঁজে বের করার ও ডেটা মুছে ফেলার সেটিংস",
    "ফোনের বিরক্তিকর বিজ্ঞাপন (Ads) চিরতরে বন্ধ করার উপায়",
    "হোয়াটসঅ্যাপ, মেসেঞ্জার ও ফেসবুকের দারুণ কিছু লুকানো ফিচার",
    "ফেসবুক ও ইউটিউবে ভিডিওর কোয়ালিটি ঠিক রেখে আপলোড করার সঠিক নিয়ম",
    "সোশ্যাল মিডিয়ায় ডেটা সেভিং ও অটো-প্লে ভিডিও বন্ধ করার সেটিংস",
    "গুগল সার্চ, গুগল ম্যাপস ও গুগল ফটোজের চমৎকার কিছু গোপন ফিচার"
]

def load_history():
    if os.path.exists(HISTORY_FILE):
        with open(HISTORY_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {"used_topics": []}

def save_history(history):
    history["used_topics"] = history["used_topics"][-200:]
    with open(HISTORY_FILE, "w", encoding="utf-8") as f:
        json.dump(history, f, ensure_ascii=False, indent=2)

def generate_content(used_topics):
    client = genai.Client(api_key=GEMINI_API_KEY)
    selected_category = random.choice(CATEGORIES)
    past_topics_str = ", ".join(used_topics[-50:]) if used_topics else "কোনোটিই না"

    prompt = f"""
    আজকের মূল ক্যাটাগরি: "{selected_category}"।
    এই ক্যাটাগরি থেকে সম্পূর্ণ নতুন একটি টেক টিপস নিয়ে বিস্তারিত (১.৫ থেকে ২ মিনিটের) ভিডিও স্ক্রিপ্ট ও ভিজ্যুয়াল স্টেপ তৈরি করো।
    আগের টপিকগুলো বাদ দেবে: [{past_topics_str}]

    অবশ্যই নিচের JSON ফরম্যাটে আউটপুট দেবে (কমপক্ষে ৭ থেকে ৮টি scenes থাকবে যেন ভিডিও বড় হয় এবং প্রতিটি বাটন ও স্টেপ আলাদা করে বোঝানো যায়):
    {{
      "topic_title": "টিপসের নাম",
      "fb_caption": "ফেসবুক পোস্টের জন্য আকর্ষণীয় ক্যাপশন। শুরুতে সরাসরি চমকপ্রদ তথ্য দিয়ে হুক লাইন ('এটা কি শুধুই... নাকি' এই ধরনের বাক্য বাদ দিয়ে সরাসরি লিখবে)। এরপর 1️⃣, 2️⃣, 3️⃣ দিয়ে ৩টি সেটিংস (Settings → Option এভাবে অ্যারো চিহ্ন দিয়ে), একটি 📤 বোনাস টিপস, শেষে কমেন্ট করার আহ্বান এবং হ্যাশট্যাগ। (যেসব শব্দ ফেসবুক অ্যালগরিদম এলাউ করে না সেগুলোর মাঝখানে '/' ব্যবহার করবে)",
      "scenes": [
        {{
          "badge": "সমস্যা / সেটিংস ১ / ধাপ ১",
          "heading": "স্ক্রিনের উপরের মূল হেডলাইন (৪-৬ শব্দের মধ্যে)",
          "highlight_word": "হেডলাইনের যেকোনো ১টি গুরুত্বপূর্ণ শব্দ যা হলুদ রঙে হাইলাইট হবে",
          "phone_screen_title": "মোবাইল স্ক্রিনের উপরের নাম (যেমন: Camera Settings)",
          "phone_menus": [
            {{"name": "প্রথম বাটন বা অপশনের নাম", "status": "normal"}},
            {{"name": "যে বাটনে চাপ দিতে হবে তার নাম", "status": "clicked"}},
            {{"name": "যে অপশনটি চালু করতে হবে", "status": "toggle_on"}}
          ],
          "steps_list": [
            "১. প্রথমে ফোনের Settings অপশনে যান",
            "২. এরপর Display অপশনে ক্লিক করুন",
            "৩. এখান থেকে এই বাটনটি চালু করে দিন"
          ],
          "narration": "এই দৃশ্যের জন্য বিস্তারিত বাংলা ভয়েসওভার (২৫ থেকে ৩৫ শব্দের মধ্যে, যেন ১০-১৫ সেকেন্ড সময় লাগে)। কোনো ইংরেজি বানান রাখবে না, সব বাংলা উচ্চারণে লিখবে (যেমন: ক্যামেরা সেটিংস এ গিয়ে ভিডিও রেজোলিউশন অপশনে চাপ দিন)।"
        }}
      ]
    }}
    নোট: phone_menus-তে status হিসেবে শুধুমাত্র 'normal', 'clicked', অথবা 'toggle_on' ব্যবহার করবে। মোট ৭ থেকে ৮টি সিন (scenes) তৈরি করবে যাতে সমস্যার কারণ, ৩টি সেটিংসের প্রতিটির ধাপ, বোনাস টিপস এবং শেষের প্রশ্ন এ টু জেট কভার হয়।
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
                    temperature=0.7
                ),
            )
            return json.loads(response.text)
        except Exception as e:
            print(f"Model {model_name} failed: {e}")
            continue
    raise Exception("All Gemini models failed!")

async def create_deep_voiceover(text, output_file):
    raw_audio = "raw_" + output_file
    # মোটা ও ভারী পুরুষ কণ্ঠের জন্য pitch -10Hz এবং স্বাভাবিক গতি দেওয়া হয়েছে
    communicate = edge_tts.Communicate(text, "bn-BD-PradeepNeural", pitch="-10Hz", rate="-2%")
    await communicate.save(raw_audio)
    
    # FFmpeg দিয়ে কণ্ঠের বেস (Bass) ও গভীরতা আরও বাড়ানো
    cmd = [
        "ffmpeg", "-y", "-i", raw_audio,
        "-af", "equalizer=f=120:width_type=h:width=100:g=5,volume=1.4",
        output_file
    ]
    subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

def build_html_slide(scene, scene_idx, total_scenes):
    heading = scene.get("heading", "")
    hl = scene.get("highlight_word", "")
    if hl and hl in heading:
        heading = heading.replace(hl, f'<span class="hl">{hl}</span>')

    menus_html = ""
    for m in scene.get("phone_menus", []):
        status = m.get("status", "normal")
        name = m.get("name", "")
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

    steps_html = ""
    for idx, st in enumerate(scene.get("steps_list", [])):
        active_cls = "step-box active-step" if idx == len(scene.get("steps_list", [])) - 1 else "step-box"
        steps_html += f'<div class="{active_cls}"><span class="check">✔</span> {st}</div>'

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
            background: radial-gradient(circle at 20% 20%, #162447 0%, #0a0f1d 70%, #050811 100%);
            font-family: 'Hind Siliguri', 'Noto Sans Bengali', sans-serif;
            color: #ffffff;
            display: flex; flex-direction: column; justify-content: space-between;
            padding: 60px 90px; overflow: hidden;
        }}
        .top-bar {{ display: flex; justify-content: space-between; align-items: center; }}
        .badge {{
            background: linear-gradient(90deg, #2563eb, #1d4ed8);
            padding: 12px 32px; border-radius: 50px; font-size: 30px; font-weight: 700;
            box-shadow: 0 8px 25px rgba(37,99,235,0.4);
        }}
        .progress {{ font-size: 28px; color: #64748b; font-weight: 600; }}
        .main-grid {{
            display: flex; align-items: center; justify-content: space-between;
            gap: 70px; flex: 1; margin: 30px 0;
        }}
        .left-panel {{ flex: 1.15; display: flex; flex-direction: column; gap: 28px; }}
        .heading {{ font-size: 62px; font-weight: 700; line-height: 1.25; color: #f8fafc; }}
        .hl {{ color: #fbbf24; }}
        .steps-container {{ display: flex; flex-direction: column; gap: 20px; margin-top: 10px; }}
        .step-box {{
            background: rgba(30, 41, 59, 0.7); border: 2px solid #334155;
            padding: 22px 30px; border-radius: 20px; font-size: 34px; color: #cbd5e1;
            display: flex; align-items: center; gap: 18px;
        }}
        .active-step {{
            background: rgba(37, 99, 235, 0.22); border: 3px solid #3b82f6;
            color: #ffffff; font-weight: 700;
            box-shadow: 0 0 30px rgba(59, 130, 246, 0.35);
        }}
        .check {{
            background: #2563eb; color: #fff; width: 42px; height: 42px;
            border-radius: 50%; display: inline-flex; align-items: center; justify-content: center;
            font-size: 24px;
        }}
        .phone-mockup {{
            width: 560px; height: 820px; background: #0f172a;
            border: 10px solid #334155; border-radius: 55px;
            padding: 40px 30px; display: flex; flex-direction: column; gap: 22px;
            box-shadow: 0 25px 60px rgba(0,0,0,0.65); position: relative;
        }}
        .phone-header {{
            font-size: 34px; font-weight: 700; color: #94a3b8;
            border-bottom: 2px solid #1e293b; padding-bottom: 18px; text-align: center;
        }}
        .menu-item {{
            background: #1e293b; border: 2px solid #334155;
            padding: 24px 28px; border-radius: 22px; font-size: 32px;
            display: flex; justify-content: space-between; align-items: center; color: #cbd5e1;
        }}
        .menu-item.active {{
            background: rgba(37, 99, 235, 0.28); border: 3px solid #60a5fa;
            color: #ffffff; font-weight: 700; box-shadow: 0 0 25px rgba(59,130,246,0.4);
        }}
        .menu-item.clicked {{
            background: rgba(245, 158, 11, 0.22); border: 3px solid #fbbf24;
            color: #fde68a; font-weight: 700; box-shadow: 0 0 25px rgba(251,191,36,0.4);
        }}
        .badge-click {{
            background: #f59e0b; color: #000; padding: 6px 18px;
            border-radius: 12px; font-size: 24px; font-weight: 700;
        }}
        .toggle {{
            width: 78px; height: 42px; background: #475569;
            border-radius: 30px; position: relative; padding: 5px;
        }}
        .toggle.on {{ background: #3b82f6; }}
        .knob {{
            width: 32px; height: 32px; background: #fff; border-radius: 50%;
        }}
        .toggle.on .knob {{ margin-left: 36px; }}
        .subtitle-bar {{
            background: rgba(15, 23, 42, 0.9); border: 2px solid #1e293b;
            padding: 18px 35px; border-radius: 18px; font-size: 30px;
            color: #fef08a; text-align: center; font-weight: 500;
        }}
    </style>
    </head>
    <body>
        <div class="top-bar">
            <div class="badge">{scene.get("badge", f"ধাপ {scene_idx}")}</div>
            <div class="progress">Step {scene_idx} of {total_scenes}</div>
        </div>
        <div class="main-grid">
            <div class="left-panel">
                <div class="heading">{heading}</div>
                <div class="steps-container">{steps_html}</div>
            </div>
            <div class="phone-mockup">
                <div class="phone-header">📱 {scene.get("phone_screen_title", "Phone Settings")}</div>
                {menus_html}
            </div>
        </div>
        <div class="subtitle-bar">🎙️ {scene.get("narration", "")}</div>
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
            html_content = build_html_slide(scene, idx, len(scenes))
            html_file = f"slide_{idx}.html"
            img_file = f"slide_{idx}.png"
            audio_file = f"voice_{idx}.mp3"
            seg_video = f"seg_{idx}.mp4"
            
            with open(html_file, "w", encoding="utf-8") as f:
                f.write(html_content)
                
            await page.goto(f"file://{os.path.abspath(html_file)}", wait_until="networkidle")
            await page.screenshot(path=img_file)
            
            await create_deep_voiceover(scene["narration"], audio_file)
            
            # প্রতিটি স্লাইড ও ভয়েসওভার দিয়ে এইচডি ভিডিও সেগমেন্ট তৈরি
            cmd = [
                "ffmpeg", "-y", "-loop", "1", "-i", img_file, "-i", audio_file,
                "-c:v", "libx264", "-tune", "stillimage", "-preset", "fast",
                "-crf", "22", "-c:a", "aac", "-b:a", "192k", "-pix_fmt", "yuv420p",
                "-shortest", seg_video
            ]
            subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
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
    
    print("১. বিস্তারিত স্ক্রিপ্ট ও স্টেপ বাই স্টেপ ইউআই তৈরি হচ্ছে...")
    data = generate_content(history["used_topics"])
    print("আজকের টপিক:", data["topic_title"])
    
    print("২. প্রতিটি স্টেপের গ্রাফিক্স ও মোটা কণ্ঠের ভয়েসওভার রেন্ডার হচ্ছে...")
    await render_video_scenes(data["scenes"])
    
    print("৩. টেলিগ্রামে পাঠানো হচ্ছে...")
    send_to_telegram("final_video.mp4", data["fb_caption"])
    
    history["used_topics"].append(data["topic_title"])
    save_history(history)
    print("সম্পন্ন!")

if __name__ == "__main__":
    asyncio.run(main())
