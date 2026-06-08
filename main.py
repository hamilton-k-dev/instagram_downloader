import os
import logging
import instaloader
from telegram import InputMediaPhoto, InputMediaVideo
from telegram.ext import Updater, CommandHandler, MessageHandler, Filters, CallbackContext

logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

TELEGRAM_BOT_TOKEN = os.environ.get('TELEGRAM_BOT_TOKEN', '')
if not TELEGRAM_BOT_TOKEN:
    raise ValueError("TELEGRAM_BOT_TOKEN environment variable is not set")

grabber = instaloader.Instaloader()

MAX_LOOT_PER_DROP = 10


def build_media_item(url):
    if '.mp4' in url:
        return InputMediaVideo(media=url)
    return InputMediaPhoto(media=url)


def send_media_to_telegram(bot, chat_id, loot):
    for i in range(0, len(loot), MAX_LOOT_PER_DROP):
        loot_drop = loot[i:i + MAX_LOOT_PER_DROP]
        bot.send_media_group(chat_id=chat_id, media=[build_media_item(url) for url in loot_drop])


def extract_shortcode(url):
    """Extract Instagram shortcode, handling query params and trailing slashes."""
    return url.split('?')[0].rstrip('/').split('/')[-1]


def get_media_urls(gram):
    if gram.typename == 'GraphSidecar':
        slides = []
        for slide in gram.get_sidecar_nodes():
            slides.append(slide.video_url if slide.is_video else slide.display_url)
        return slides
    if gram.is_video:
        return [gram.video_url]
    return [gram.url]


def handle_instagram_url(update, context, gram_link):
    message = update.message
    chat_id = message.chat_id
    beacon = message.reply_text("Veuillez patienter, téléchargement en cours...")

    try:
        slug = extract_shortcode(gram_link)
        gram = instaloader.Post.from_shortcode(grabber.context, slug)
        loot = get_media_urls(gram)
        send_media_to_telegram(context.bot, chat_id, loot)
    except Exception as e:
        logger.error("Erreur de traitement du post Instagram: %s", e)
        message.reply_text(f"Erreur de traitement du post Instagram : {e}")
    finally:
        try:
            context.bot.delete_message(chat_id=chat_id, message_id=beacon.message_id)
        except Exception:
            pass


def handle_messages(update, context: CallbackContext) -> None:
    message = update.message
    if not message or not message.text:
        return

    for gram_link in message.text.split():
        if 'instagram.com/p/' in gram_link or 'instagram.com/reel/' in gram_link:
            handle_instagram_url(update, context, gram_link)
            return

    message.reply_text("Veuillez envoyer l'URL d'une publication Instagram valide.")


def start(update, context: CallbackContext) -> None:
    update.message.reply_text(
        "Salut ! Ce bot peut *télécharger des photos et vidéos* à partir d'une "
        "*publication Instagram*. Envoyez simplement le lien d'une publication.",
        parse_mode='Markdown'
    )


def main() -> None:
    updater = Updater(TELEGRAM_BOT_TOKEN)
    dispatcher = updater.dispatcher
    dispatcher.add_handler(CommandHandler("start", start))
    dispatcher.add_handler(MessageHandler(Filters.text & ~Filters.command, handle_messages))
    updater.start_polling()
    updater.idle()


if __name__ == '__main__':
    main()
