import os
import telebot
from groq import Groq
from flask import Flask
import threading

# 1. إعداد Flask لضمان استقرار السيرفر في Hugging Face
app = Flask(__name__)
@app.route('/')
def index():
    return "Spenati Trade Bot is Online and Ready!"

def run_flask():
    # المنفذ 7860 هو المنفذ الافتراضي لـ Hugging Face
    app.run(host='0.0.0.0', port=7860)

# 2. جلب المفاتيح السرية من الإعدادات (Secrets)
TOKEN = os.environ.get("TELEGRAM_TOKEN")
GROQ_KEY = os.environ.get("GROQ_API_KEY")

# تهيئة البوت ومحرك الذكاء الاصطناعي
bot = telebot.TeleBot(TOKEN)
client = Groq(api_key=GROQ_KEY)

# 3. وظيفة المعالجة والرد الذكي
@bot.message_handler(func=lambda message: True)
def handle_messages(message):
    try:
        # إرسال الرسالة إلى محرك Llama 3
        completion = client.chat.completions.create(
            model="llama3-8b-8192",
            messages=[
                {
                    "role": "system", 
                    "content": "أنت مساعد ذكي لشركة سبيناتي للتجارة (Spenati for Trade). تجيب الزبائن بلهجة سورية لبقة واحترافية. شعارنا هو الجودة والخدمة الممتازة."
                },
                {"role": "user", "content": message.text}
            ]
        )
        # الرد على المستخدم في تليجرام
        bot.reply_to(message, completion.choices[0].message.content)
    except Exception as e:
        print(f"Error occurred: {e}")
        bot.reply_to(message, "عذراً، واجهت مشكلة تقنية بسيطة. يرجى المحاولة لاحقاً.")

# 4. تشغيل البوت والويب سيرفر معاً
if __name__ == "__main__":
    # تشغيل Flask في خيط منفصل (Background Thread)
    threading.Thread(target=run_flask, daemon=True).start()
    
    print("--- بوت سبيناتي بدأ العمل الآن ---")
    # تشغيل البوت بنظام الاستمرار اللانهائي وتجاوز أخطاء الشبكة
    bot.infinity_polling(timeout=20, long_polling_timeout=10)
  
