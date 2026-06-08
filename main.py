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

L = instaloader.Instaloader()

TELEGRAM_MEDIA_GROUP_LIMIT = 10


def build_media_item(url):
    if '.mp4' in url:
        return InputMediaVideo(media=url)
    return InputMediaPhoto(media=url)


def send_media_to_telegram(bot, chat_id, media_urls):
    for i in range(0, len(media_urls), TELEGRAM_MEDIA_GROUP_LIMIT):
        chunk = media_urls[i:i + TELEGRAM_MEDIA_GROUP_LIMIT]
        bot.send_media_group(chat_id=chat_id, media=[build_media_item(u) for u in chunk])


def extract_shortcode(url):
    """Extract Instagram shortcode, handling query params and trailing slashes."""
    return url.split('?')[0].rstrip('/').split('/')[-1]


def get_media_urls(post):
    if post.typename == 'GraphSidecar':
        urls = []
        for node in post.get_sidecar_nodes():
            urls.append(node.video_url if node.is_video else node.display_url)
        return urls
    if post.is_video:
        return [post.video_url]
    return [post.url]


def handle_instagram_url(update, context, url):
    message = update.message
    chat_id = message.chat_id
    status_msg = message.reply_text("Veuillez patienter, téléchargement en cours...")

    try:
        shortcode = extract_shortcode(url)
        post = instaloader.Post.from_shortcode(L.context, shortcode)
        media_urls = get_media_urls(post)
        send_media_to_telegram(context.bot, chat_id, media_urls)
    except Exception as e:
        logger.error("Erreur de traitement du post Instagram: %s", e)
        message.reply_text(f"Erreur de traitement du post Instagram : {e}")
    finally:
        try:
            context.bot.delete_message(chat_id=chat_id, message_id=status_msg.message_id)
        except Exception:
            pass


def handle_messages(update, context: CallbackContext) -> None:
    message = update.message
    if not message or not message.text:
        return

    for token in message.text.split():
        if 'instagram.com/p/' in token or 'instagram.com/reel/' in token:
            handle_instagram_url(update, context, token)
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
