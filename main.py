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

# স্ট্যান্ডার্ড AI Scam Awareness + গোপন টেক সেটিংস আইডিয়া ব্যাংক
CATEGORIES = [
    "এআই (AI) দিয়ে আপনার ভয়েস ক্লোন করে পরিবারে ফোন দিয়ে বিকাশ বা নগদে টাকা হাতিয়ে নেওয়ার নতুন ফাঁদ ও বাঁচার উপায়",
    "ফেসবুক বা সোশ্যাল মিডিয়া থেকে আপনার ছবি নিয়ে এআই ডিপফেক (Deepfake) ভিডিও বানিয়ে ব্ল্যাকমেইলিং রোধ করার সেটিংস",
    "আপনার ফোনের মাইক্রোফোন ও ক্যামেরা গোপনে চালু রেখে কে আপনার সব কথা শুনছে তা বের করা ও বন্ধ করার উপায়",
    "বিকাশ, নগদ বা ব্যাংক একাউন্ট খালি করে দেওয়া ভুয়া এআই কল এবং ওটিপি (OTP) স্ক্যাম থেকে বাঁচার গোপন সেটিংস",
    "আপনার অজান্তেই আপনার কল ও মেসেজ অন্য কারো ফোনে ফরোয়ার্ড হচ্ছে কি না তা চেক করার গোপন কোড ও বন্ধ করার নিয়ম",
    "ফ্রি ওয়াইফাই বা পাবলিক চার্জিং স্টেশনে ফোন লাগালেই কীভাবে ফোনের সব ছবি ও পাসওয়ার্ড চুরি হয় এবং তা আটকানোর সেটিংস",
    "হোয়াটসঅ্যাপ ও মেসেঞ্জারে চেনা মানুষের প্রোফাইল ক্লোন করে টাকা চাওয়া বা ফিশিং লিংক চেনার এবং চ্যাট লক করার উপায়",
    "ফোনে থাকা স্পাই অ্যাপ বা ম্যালওয়্যার যা আপনার স্ক্রিন রেকর্ড করে হ্যাকারের কাছে পাঠাচ্ছে তা খুঁজে ডিলিট করার নিয়ম",
    "ফোন চুরি বা হারিয়ে গেলে চোর যাতে ফোন সুইচ অফ করতে বা সিম খুলতে না পারে তার জরুরি সিকিউরিটি সেটিংস",
    "এআই চ্যাটবট বা থার্ড পার্টি ফটো এডিটিং অ্যাপে নিজের ছবি আপলোড করলে কী ভয়াবহ বিপদ হতে পারে এবং পারমিশন কন্ট্রোল",
    "আপনার জাতীয় পরিচয়পত্র (NID) দিয়ে কয়টি সিম তোলা হয়েছে এবং অপরিচিত সিম বন্ধ করার জরুরি প্রক্রিয়া",
    "গুগল এবং ফেসবুক আপনার প্রতি মুহূর্তের লোকেশন হিস্টোরি ট্র্যাক করছে—এটি চিরতরে বন্ধ করার গোপন সেটিংস",
    "পুরাতন ফোন বিক্রি করার পরও ক্রেতা কীভাবে আপনার ডিলিট করা ব্যক্তিগত ছবি ফিরিয়ে আনতে পারে এবং তা রোধ করার উপায়",
    "ফোনের জিমেইল বা ফেসবুক অন্য কোনো ডিভাইসে গোপনে লগইন করা আছে কি না তা ১ মিনিটে চেক করে লগআউট করার নিয়ম",
    "স্মার্টফোন কেনার পর কোম্পানির ডিফল্ট করে রাখা এমন ৩টি সেটিংস যা অন না করলে ক্যামেরা ও ব্যাটারি অর্ধেক কাজ করে"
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
    আজকের মূল বিষয়: "{selected_category}"।
    আগের ব্যবহৃত টপিক (এগুলো বাদ দেবে): [{past_topics_str}]

    তোমার কাজ হলো একজন অভিজ্ঞ সাইবার সিকিউরিটি ও টেক এক্সপার্টের মতো গম্ভীর, সতর্কতামূলক এবং প্রফেশনাল টোনে ১.৫ থেকে ২ মিনিটের একটি স্ট্যান্ডার্ড ভিডিও স্ক্রিপ্ট ও ভিজ্যুয়াল স্টেপ তৈরি করা।

    কঠোর নিয়মাবলি:
    ১. কোনো "হ্যালো ভিউয়ার্স" বা ভূমিকা থাকবে না। প্রথম লাইনটিই হবে মারাত্মক শক্তিশালী একটি হুক (যেমন: "হঠাৎ আপনার মায়ের ফোনে আপনারই গলায় কান্নার আওয়াজ গেল..." অথবা সরাসরি ভয়াবহ বিপদের কথা দিয়ে শুরু)।
    ২. "এটা কি শুধুই... নাকি...?" এই ধরনের বাক্য একদমই ব্যবহার করবে না। সরাসরি, স্পষ্ট ও মানুষের মতো প্রফেশনাল ভাষায় লিখবে। কোনো হাইফেন বা এম-ড্যাশ (—) ব্যবহার করবে না।
    ৩. fb_caption লেখার সময় যেসব সংবেদনশীল শব্দ ফেসবুক অ্যালগরিদম আটকে দেয় (যেমন: প্রতারণা, হ্যাক, হ্যাকার, স্ক্যাম, বিকাশ, নগদ, টাকা, চুরি, ব্ল্যাকমেইল, ক্লোন, পাসওয়ার্ড, ফাঁদ), সেগুলোর মাঝখানে অবশ্যই স্ল্যাশ '/' ব্যবহার করবে (যেমন: প্র/তা/র/ণা, বি/কা/শ, ট্যা/কা, হ্যা/ক)।
    ৪. মোট ৭ থেকে ৮টি দৃশ্য (scenes) থাকবে। প্রথম ২-৩টি দৃশ্যে কীভাবে বিপদটি ঘটে (AI বা হ্যাকিং মেকানিজম) তা দেখাবে এবং পরের দৃশ্যগুলোতে ফোনের কোন সেটিংসে গিয়ে কোন বাটনে চাপ দিয়ে নিরাপদ থাকতে হবে তা ধাপে ধাপে দেখাবে।

    নিচের JSON ফরম্যাটে আউটপুট দাও:
    {{
      "topic_title": "টিপসের সংক্ষিপ্ত নাম",
      "fb_caption": "ফেসবুক পোস্টের ক্যাপশন। শুরুতে সরাসরি শক্তিশালী হুক লাইন। এরপর সংক্ষিপ্ত ব্যাখ্যা কেন এটি বিপজ্জনক। তারপর 1️⃣, 2️⃣, 3️⃣ দিয়ে বাঁচার উপায় বা ফোনের সেটিংস (Settings → Privacy → Permission এভাবে অ্যারো দিয়ে)। একটি 📤 বোনাস সতর্কতা, শেষে শেয়ার ও কমেন্ট করার আহ্বান এবং হ্যাশট্যাগ। (সংবেদনশীল শব্দে অবশ্যই '/' দেবে)",
      "scenes": [
        {{
          "badge": "সতর্কতা / এআই ফাঁদ / সেটিংস ১ / জরুরি ধাপ",
          "heading": "স্ক্রিনের উপরের মূল হেডলাইন (৪-৬ শব্দের মধ্যে)",
          "highlight_word": "হেডলাইনের ১টি শব্দ যা হলুদ রঙে হাইলাইট হবে",
          "phone_screen_title": "মোবাইল স্ক্রিনের নাম (যেমন: AI Voice Call / Privacy Settings)",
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
          "narration": "এই দৃশ্যের জন্য ২৫ থেকে ৩৫ শব্দের গম্ভীর ও প্রফেশনাল বাংলা ভয়েসওভার। এখানে কোনো '/' বা ইংরেজি অক্ষর দেবে না, সব শুদ্ধ বাংলা উচ্চারণে লিখবে যাতে ভয়েস ইঞ্জিন পরিষ্কার পড়তে পারে।"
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
                    temperature=0.75
                ),
            )
            return json.loads(response.text)
        except Exception as e:
            print(f"Model {model_name} failed: {e}")
            continue
    raise Exception("All Gemini models failed!")

async def create_studio_voiceover(text, output_file):
    raw_audio = "raw_" + output_file
    # গম্ভীর ও ভরাট কণ্ঠের জন্য পিচ কমানো এবং স্ট্যান্ডার্ড গতি দেওয়া হয়েছে
    communicate = edge_tts.Communicate(text, "bn-BD-PradeepNeural", pitch="-14Hz", rate="+2%")
    await communicate.save(raw_audio)
    
    # FFmpeg দিয়ে রেডিও/ডকুমেন্টারি মানের Bass Boost এবং Audio Compressor যুক্ত করা
    cmd = [
        "ffmpeg", "-y", "-i", raw_audio,
        "-af", "equalizer=f=110:width_type=h:width=90:g=6,equalizer=f=3500:width_type=h:width=1000:g=2,acompressor=threshold=-16dB:ratio=3:makeup=4dB,volume=1.5",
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

def build_html_slide(scene, scene_idx, total_scenes, state="after"):
    heading = scene.get("heading", "")
    hl = scene.get("highlight_word", "")
    if hl and hl in heading:
        heading = heading.replace(hl, f'<span class="hl">{hl}</span>')

    menus_html = ""
    for m in scene.get("phone_menus", []):
        status = m.get("status", "normal")
        name = m.get("name", "")
        
        # প্রথম অর্ধেক সময়ে বাটন স্বাভাবিক থাকবে, পরের অর্ধেক সময়ে ক্লিক ও অন হতে দেখা যাবে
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
        if state == "before" and idx == len(steps_list) - 1:
            active_cls = "step-box"
        elif state == "after" and idx == len(steps_list) - 1:
            active_cls = "step-box active-step"
        elif state == "before" and idx == 0:
            active_cls = "step-box active-step"
        else:
            active_cls = "step-box"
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
            <div class="badge">⚠️ {scene.get("badge", f"ধাপ {scene_idx}")}</div>
            <div class="progress">Step {scene_idx} of {total_scenes}</div>
        </div>
        <div class="main-grid">
            <div class="left-panel">
                <div class="heading">{heading}</div>
                <div class="steps-container">{steps_html}</div>
            </div>
            <div class="phone-mockup">
                <div class="phone-header">📱 {scene.get("phone_screen_title", "Security Settings")}</div>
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
            audio_file = f"voice_{idx}.mp3"
            await create_studio_voiceover(scene["narration"], audio_file)
            duration = get_audio_duration(audio_file)
            half_dur = max(duration / 2.0, 2.0)

            # দুটি স্টেট (Before click এবং After click) তৈরি করা যাতে ভিডিওতে বাটন চাপার পরিবর্তন দেখা যায়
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
    
    print("১. AI Scam ও Tech Awareness স্ক্রিপ্ট তৈরি হচ্ছে...")
    data = generate_content(history["used_topics"])
    print("আজকের টপিক:", data["topic_title"])
    
    print("২. ডাইনামিক স্টেপ ও গম্ভীর কণ্ঠের ভয়েসওভার রেন্ডার হচ্ছে...")
    await render_video_scenes(data["scenes"])
    
    print("৩. টেলিগ্রামে পাঠানো হচ্ছে...")
    send_to_telegram("final_video.mp4", data["fb_caption"])
    
    history["used_topics"].append(data["topic_title"])
    save_history(history)
    print("সম্পন্ন!")

if __name__ == "__main__":
    asyncio.run(main())
