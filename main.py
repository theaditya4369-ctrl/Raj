from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, MessageHandler, CallbackContext, filters
import re
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
import tempfile, os

TOKEN = "8166704352:AAHNDTiP018dFEGOqRPGg6g0JNqWDREwMXY"

styles = getSampleStyleSheet()
style_topic = ParagraphStyle(name='TopicStyle', parent=styles['Heading2'], spaceAfter=6, textColor=colors.darkblue)
style_link = ParagraphStyle(name='LinkStyle', parent=styles['Normal'], textColor=colors.blue, underline=True)

async def start(update: Update, context: CallbackContext):
    keyboard = [[
        InlineKeyboardButton("📂 Upload File", callback_data='upload'),
    ]]
    reply_markup = InlineKeyboardMarkup(keyboard)
    await update.message.reply_text("Hi Aditya Singh! ❤️\nI am your Achiever Helper Bot.\nSend me your file and I will prepare everything topic-wise with clickable links!", reply_markup=reply_markup)

async def handle_file(update: Update, context: CallbackContext):
    file = await update.message.document.get_file()
    file_path = tempfile.mktemp(suffix=".txt")
    await file.download_to_drive(file_path)

    with open(file_path, "r") as f:
        text = f.read()

    topic_blocks = re.split(r"={50,}", text)
    video_pdf = tempfile.mktemp(suffix="_videos.pdf")
    pdf_pdf = tempfile.mktemp(suffix="_pdfs.pdf")

    video_elements = [Paragraph("Prepared for: Aditya Singh", styles['Title']), Spacer(1, 12)]
    pdf_elements = [Paragraph("Prepared for: Aditya Singh", styles['Title']), Spacer(1, 12)]

    for block in topic_blocks:
        block = block.strip()
        if not block:
            continue
        topic_match = re.search(r"📚 TOPIC:\s*(.+)", block)
        if not topic_match:
            continue
        topic = topic_match.group(1).strip()
        videos = re.findall(r"(https?://[^\s]+\.m3u8|https?://youtube\.com[^\s]+)", block)
        pdfs = re.findall(r"(https?://[^\s]+\.pdf)", block)

        if videos:
            video_elements.append(Paragraph(topic, style_topic))
            for i, v in enumerate(videos, 1):
                video_elements.append(Paragraph(f'<link href="{v}">▶ Video {i}</link>', style_link))
            video_elements.append(Spacer(1, 12))

        if pdfs:
            pdf_elements.append(Paragraph(topic, style_topic))
            for i, p in enumerate(pdfs, 1):
                pdf_elements.append(Paragraph(f'<link href="{p}">📄 PDF {i}</link>', style_link))
            pdf_elements.append(Spacer(1, 12))

    SimpleDocTemplate(video_pdf, pagesize=A4).build(video_elements)
    SimpleDocTemplate(pdf_pdf, pagesize=A4).build(pdf_elements)

    await update.message.reply_document(document=open(video_pdf, 'rb'), filename="Achiever_Videos.pdf")
    await update.message.reply_document(document=open(pdf_pdf, 'rb'), filename="Achiever_PDFs.pdf")

    os.remove(file_path)
    os.remove(video_pdf)
    os.remove(pdf_pdf)

def main():
    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.Document.ALL, handle_file))
    app.run_polling()

if __name__ == "__main__":
    main()