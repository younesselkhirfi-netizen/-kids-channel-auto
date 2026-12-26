import os
import json
import urllib.request
import urllib.parse
import datetime
import random
from gtts import gTTS
from PIL import Image, ImageDraw, ImageFont
import imageio_ffmpeg
import subprocess

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
VIDEOS_DIR = os.path.join(BASE_DIR, "videos")
os.makedirs(VIDEOS_DIR, exist_ok=True)

STORIES_POOL = [
    {
        "title": "قصة السلحفاة ليلى والصبر الجميل 🐢 قصص للأطفال بالدارجة",
        "description": "قصة أطفال تربوية هادفة بالدارجة المغربية حول أهمية الصبر والتعاون بين الأصدقاء. لا تنسوا الإشتراك في القناة! #قصص_أطفال #الدارجة #قصص_مغربية",
        "tags": "قصص أطفال, حكايات مغربية, الدارجة المغربية, قصص قبل النوم, تعلم الصبر",
        "story_text": "كانت يا ما كان، في ديك الصباحات الجميلة ديال الغابة الخضراء، سلحفاة صغيوطة سميتها ليلى. ليلى كانت كتمشي بشوية بشوية، ديما مبتسمة وكتصاحب مع جميع الحيوانات. واحد النهار، الصديق ديالها القرد سيمو طاح ليه التفاح وما قدرش يوصل ليه. جات ليلى بكل هدوء وقالت ليه: ما تقلقش أ سيمو، بالصبر والتعاون كلشي يتسرح! هزت تفاحة بوحدة بوحدة وعطاتها ليه. فرح سيمو بزاف وتعلم بلي الصبر وحب الإحسان هو سر السعادة.",
        "scenes": [
            "كانت يا ما كان في الغابة الخضراء السلحفاة ليلى",
            "القرد سيمو طاح ليه التفاح وما قدرش يوصل ليه",
            "ليلى بكل هدوء ساعدات سيمو بابتسامة جميلة",
            "الصبر والتعاون هو سر السعادة في الغابة"
        ]
    },
    {
        "title": "قصة العصفور الصغير والشجرة الطيبة 🐦 حكايات مغربية للأطفال",
        "description": "قصة أطفال بالدارجة المغربية تعلم الأطفال حب الطبيعة ومساعدة الآخرين. قصة قصيرة دقيقة واحدة تناسب الصغار. #قصص_أطفال #حكايات #الدارجة_المغربية",
        "tags": "قصص أطفال, عصفور صغير, حكايات بالدارجة, قصص هادفة, تربية الأطفال",
        "story_text": "في وسط واحد البستان زوين، كان كيعيش عصفور صغير سميتو ريشو. ريشو كان كيبغي يغني كل صباح فوق غصن الشجرة الكبيرة. واحد النهار، الشجرة بدات تعطش وتبال. عطف ريشو على الشجرة، وبدا كيجيب الماء بمنقارو الصغير من الساقية القريبة عفا ورا عفا. الشجرة فرحات بزاف ورجعت ليها الحياة، وخلات ريشو يعيش أحلى لحظات الفرح. العبرة هي أن الإحسان ما كيضيعش أبدًا.",
        "scenes": [
            "العصفور الصغير ريشو يغني كل صباح في البستان",
            "الشجرة الكبيرة بدات تعطش وتبال في المزرعة",
            "ريشو يجيب الماء بمنقاره الصغير من الساقية",
            "الشجرة تستعيد حياتها جزاءً للإحسان والوفاء"
        ]
    },
    {
        "title": "قصة القطة ميمونة ونظافة الحي 🐱 حكايات اطفال بالدارجة",
        "description": "قصة ممتعة بالدارجة المغربية تشجع الأطفال على نظافة البيئة والحي. #قصص_أطفال #الدارجة #نظافة",
        "tags": "قصص أطفال, قطط, نظافة الحي, حكايات بالدارجة, تربية حسنة",
        "story_text": "في حي السلام الجميل، كانت تعيش قطة ذكية سميتها ميمونة. ميمونة كانت كتحب تجمع أصحابها الحيوانات كل صباح باش ينقيو الدرب من الأوساخ ويغرسو الورد والزهر. الأطفال ديال الحي شافو ميمونة وأصحابها فرحانين، وعجبهم الحال بزاف، وقرروا يعاونوهم. ولا الدرب نقي وكيلمع بالألوان الزاهية. والكل ولا عايش في سعادة وهنا.",
        "scenes": [
            "القطة الذكية ميمونة تعيش في حي السلام الجميل",
            "ميمونة تدعو أصدقاءها لتنظيف الحي وغرس الزهور",
            "أطفال الحي يشاركون في تنظيف الشارع بحماس",
            "الدرب أصبح نقياً وجميلاً بفضل التعاون والنظافة"
        ]
    }
]

def get_story():
    api_key = os.environ.get("GEMINI_API_KEY")
    if api_key:
        try:
            print("🤖 جاري توليد قصة جديدة بواسطة Gemini...")
            url = f"https://generativelanguage.googleapis.com/v1/models/gemini-2.5-flash:generateContent?key={api_key}"
            prompt = """
            صايب لي قصة قصيرة جداً للأطفال بالدارجة المغربية (مدة سردها حوالي دقيقة وحدة، تقريباً 120 كلمة).
            عطيني النتيجة على شكل JSON بهذا الـ format بالضبط بدون أي نص زائد وبدون علامات markdown:
            {
              "title": "عنوان الفيديو",
              "description": "وصف الفيديو",
              "tags": "tag1, tag2",
              "story_text": "نص القصة بالدارجة",
              "scenes": ["المشهد الأول", "المشهد الثاني", "المشهد الثالث", "المشهد الرابع"]
            }
            """
            data = json.dumps({"contents": [{"parts": [{"text": prompt}]}]}).encode()
            req = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json"})
            with urllib.request.urlopen(req) as res:
                result = json.loads(res.read())
                raw_text = result["candidates"][0]["content"]["parts"][0]["text"].strip()
                if raw_text.startswith("```json"):
                    raw_text = raw_text[7:]
                if raw_text.endswith("```"):
                    raw_text = raw_text[:-3]
                return json.loads(raw_text.strip())
        except Exception as e:
            print(f"⚠️ تعذر التوليد عبر Gemini ({e})، سيتم استخدام قصص جاهزة من القاعدة.")
            
    day_index = datetime.datetime.now().timetuple().tm_yday % len(STORIES_POOL)
    return STORIES_POOL[day_index]

def create_image(text, output_path, bg_color, text_color):
    img = Image.new('RGB', (1920, 1080), color=bg_color)
    draw = ImageDraw.Draw(img)
    
    draw.ellipse([120, 120, 450, 450], fill=(255, 255, 255, 200))
    draw.rectangle([1350, 650, 1800, 950], fill=(255, 255, 255, 180))
    
    try:
        font = ImageFont.truetype("arial.ttf", 55)
    except:
        font = ImageFont.load_default()
        
    draw.text((160, 480), text, fill=text_color, font=font)
    img.save(output_path)

def upload_to_youtube(video_path, metadata_path):
    client_id = os.environ.get("YOUTUBE_CLIENT_ID")
    client_secret = os.environ.get("YOUTUBE_CLIENT_SECRET")
    refresh_token = os.environ.get("YOUTUBE_REFRESH_TOKEN")
    
    if not (client_id and client_secret and refresh_token):
        print("⚠️ إعدادات يوتيوب (Secrets) غير متوفرة. تم حفظ الفيديو محلياً فقط.")
        return
        
    print("🚀 جاري رفع الفيديو إلى يوتيوب...")
    with open(metadata_path, "r", encoding="utf-8") as f:
        meta = json.load(f)
        
    title = meta["title"]
    description = meta["description"]
    tags = [t.strip() for t in meta["tags"].split(",")]
    
    token_url = "https://oauth2.googleapis.com/token"
    token_data = urllib.parse.urlencode({
        "client_id": client_id,
        "client_secret": client_secret,
        "refresh_token": refresh_token,
        "grant_type": "refresh_token"
    }).encode("utf-8")
    
    req = urllib.request.Request(token_url, data=token_data, method="POST")
    try:
        with urllib.request.urlopen(req) as res:
            token_res = json.loads(res.read().decode("utf-8"))
            access_token = token_res["access_token"]
    except Exception as e:
        print(f"❌ فشل الحصول على Access Token من يوتيوب: {e}")
        return
        
    body = {
        "snippet": {
            "title": title,
            "description": description,
            "tags": tags,
            "categoryId": "27"
        },
        "status": {
            "privacyStatus": "public",
            "selfDeclaredMadeForKids": True
        }
    }
    
    init_url = "https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status"
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json; charset=UTF-8",
        "X-Upload-Content-Type": "video/mp4"
    }
    
    req = urllib.request.Request(init_url, data=json.dumps(body).encode("utf-8"), headers=headers, method="POST")
    try:
        with urllib.request.urlopen(req) as res:
            upload_url = res.headers.get("Location")
    except Exception as e:
        print(f"❌ فشل بدء الرفع إلى يوتيوب: {e}")
        return
        
    file_size = os.path.getsize(video_path)
    with open(video_path, "rb") as vf:
        video_data = vf.read()
        
    upload_headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "video/mp4",
        "Content-Length": str(file_size)
    }
    
    req = urllib.request.Request(upload_url, data=video_data, headers=upload_headers, method="PUT")
    try:
        with urllib.request.urlopen(req) as res:
            print("✅ تم رفع الفيديو إلى يوتيوب بنجاح!")
    except Exception as e:
        print(f"❌ خطأ أثناء رفع ملف الفيديو: {e}")

def main():
    today = datetime.datetime.now().strftime("%Y-%m-%d")
    print(f"--- بدء عملية توليد فيديو قناة الأطفال ليوم {today} ---")
    
    data = get_story()
    print(f"📖 عنوان القصة: {data['title']}")
    
    audio_path = os.path.join(BASE_DIR, "temp_audio.mp3")
    print("🔊 جاري توليد الصوت بالدارجة...")
    tts = gTTS(text=data["story_text"], lang='ar', slow=False)
    tts.save(audio_path)
    
    scenes = data.get("scenes", ["قصة اليوم للأطفال"])
    image_paths = []
    colors = [(255, 182, 193), (173, 216, 230), (255, 255, 224), (152, 251, 152)]
    text_colors = [(50, 50, 50), (20, 20, 80), (80, 50, 20), (20, 80, 20)]
    
    for i, scene_text in enumerate(scenes):
        img_path = os.path.join(BASE_DIR, f"temp_scene_{i}.png")
        bg_col = colors[i % len(colors)]
        txt_col = text_colors[i % len(text_colors)]
        create_image(scene_text, img_path, bg_col, txt_col)
        image_paths.append(img_path)
        
    ffmpeg_exe = imageio_ffmpeg.get_ffmpeg_exe()
    clip_duration = 15
    clip_files = []
    
    for i, img_path in enumerate(image_paths):
        clip_path = os.path.join(BASE_DIR, f"temp_clip_{i}.mp4")
        clip_cmd = [
            ffmpeg_exe, "-y",
            "-loop", "1",
            "-t", str(clip_duration),
            "-i", img_path,
            "-c:v", "libx264",
            "-pix_fmt", "yuv420p",
            "-vf", "scale=1920:1080",
            clip_path
        ]
        subprocess.run(clip_cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        clip_files.append(clip_path)
        
    concat_list_path = os.path.join(BASE_DIR, "concat_list.txt")
    with open(concat_list_path, "w", encoding="utf-8") as f:
        for cf in clip_files:
            f.write(f"file '{cf.replace(os.sep, '/')}'\n")
            
    video_only_path = os.path.join(BASE_DIR, "temp_video.mp4")
    concat_cmd = [
        ffmpeg_exe, "-y",
        "-f", "concat",
        "-safe", "0",
        "-i", concat_list_path,
        "-c", "copy",
        video_only_path
    ]
    subprocess.run(concat_cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    
    output_video_path = os.path.join(VIDEOS_DIR, f"story_{today}.mp4")
    final_cmd = [
        ffmpeg_exe, "-y",
        "-i", video_only_path,
        "-i", audio_path,
        "-c:v", "copy",
        "-c:a", "aac",
        "-shortest",
        output_video_path
    ]
    subprocess.run(final_cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    
    meta_path = os.path.join(VIDEOS_DIR, f"story_{today}_metadata.json")
    with open(meta_path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=4)
        
    for p in [audio_path, video_only_path, concat_list_path] + image_paths + clip_files:
        if os.path.exists(p):
            try:
                os.remove(p)
            except:
                pass
                
    print(f"✅ تم بنجاح إنشاء الفيديو في: {output_video_path}")
    
    upload_to_youtube(output_video_path, meta_path)

if __name__ == "__main__":
    main()
