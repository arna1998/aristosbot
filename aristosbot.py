import logging
import requests as req
import time
from telegram import Update
from telegram.ext import ApplicationBuilder, ContextTypes, CommandHandler, MessageHandler, filters

logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        await update.message.reply_text("سلام به ربات تست آیولرن خوش آمدید.")
        try:
            with open('1.jpg', 'rb') as photo:
                await context.bot.send_photo(
                    chat_id=update.effective_chat.id,
                    photo=photo,
                    caption='✅تصویر مورد نظر شما ارسال شد'
                )
        except FileNotFoundError:
            await update.message.reply_text("❌ فایل 1.jpg پیدا نشد. لطفاً در مسیر پروژه قرار دهید.")
        try:
            with open('voice1.ogg', 'rb') as voice:
                await context.bot.send_voice(
                    chat_id=update.effective_chat.id,
                    voice=voice,
                    caption='ویس تقدیم شما'
                )
        except FileNotFoundError:
            await update.message.reply_text("❌ فایل voice1.ogg پیدا نشد.")
    except Exception as e:
        await update.message.reply_text(f"❌ خطایی رخ داد: {e}")

async def test(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("سلام فانکشن تست انجام شد")

async def robot1(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text
    print(f"متن دریافت شد: {text}")
    token = '843530:657815b9d8c49'
    query = text
    search_url = f'https://one-api.ir/youtube/?token={token}&action=search&q={query}&onlyvideos=true'
    print(search_url)
    res = req.get(search_url)
    if res.status_code != 200:
        await update.message.reply_text("❌ خطا در ارتباط با API سرچ یوتیوب.")
        return
    try:
        search_data = res.json()
    except Exception:
        await update.message.reply_text("❌ پاسخ سرچ معتبر نیست.")
        return
    if not search_data.get('result'):
        await update.message.reply_text("❌ هیچ نتیجه‌ای پیدا نشد.")
        return
    video_id = search_data['result'][0]['id']['videoId']
    video_info_url = f'https://youtube.one-api.ir/?token={token}&action=fullvideo&id={video_id}&filter=video'
    print(video_info_url)
    res = req.get(video_info_url)
    if res.status_code != 200:
        await update.message.reply_text("❌ خطا در دریافت اطلاعات ویدیو.")
        return
    try:
        video_info = res.json()
    except Exception:
        await update.message.reply_text("❌ پاسخ اطلاعات ویدیو معتبر نیست.")
        return
    formats = video_info.get('result', {}).get('formats', [])
    if not formats:
        await update.message.reply_text("❌ هیچ فرمتی برای این ویدیو پیدا نشد.")
        return
    video_format_id = None
    for frm in formats:
        if frm.get('height') in [720, 960, 1080, 360]:
            video_format_id = frm.get('id')
            break
    if not video_format_id:
        await update.message.reply_text("❌ کیفیت مناسب برای دانلود پیدا نشد.")
        return
    download_url = f'https://youtube.one-api.ir/?token={token}&action=download&id={video_format_id}'
    print(download_url)
    res = req.get(download_url)
    if res.status_code != 200:
        await update.message.reply_text("❌ خطا در دریافت لینک دانلود.")
        return
    try:
        download_data = res.json()
    except Exception:
        await update.message.reply_text("❌ پاسخ لینک دانلود معتبر نیست.")
        return
    video_link = download_data.get('result', {}).get('link')
    if not video_link:
        await update.message.reply_text("❌ لینک دانلود پیدا نشد.")
        return
    await update.message.reply_text(video_link)

async def image(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        photo = await update.message.photo[-1].get_file()
        await photo.download_to_drive("image1.jpg")
        await update.message.reply_text("✅ عکس شما دریافت شد.")
    except Exception as e:
        await update.message.reply_text(f"❌ خطا در دریافت عکس: {e}")

async def voice(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        voice = await update.message.voice.get_file()
        await voice.download_to_drive('voice1.ogg')
        await update.message.reply_text("✅ ویس شما دریافت شد.")
    except Exception as e:
        await update.message.reply_text(f"❌ خطا در دریافت ویس: {e}")

application = ApplicationBuilder().token('8134015790:AAFNhbd91IZEjIXlHOPanwlBWcyHFm9v4SU').build()
application.add_handler(CommandHandler('start', start))
application.add_handler(CommandHandler('test', test))
application.add_handler(MessageHandler(filters.TEXT, robot1))
application.add_handler(MessageHandler(filters.PHOTO, image))
application.add_handler(MessageHandler(filters.VOICE, voice))
application.run_polling()