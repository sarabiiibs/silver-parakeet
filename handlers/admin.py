"""
Admin command handlers
"""

import logging
from telegram import Update, ChatMember
from telegram.ext import ContextTypes
from database import db

logger = logging.getLogger(__name__)

async def addword_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /addword command to add banned words"""
    if not update.message.chat.type in ['group', 'supergroup']:
        await update.message.reply_text("❌ هذا الأمر يعمل فقط في المجموعات")
        return
    
    if not await is_admin(update, context):
        await update.message.reply_text("❌ يجب أن تكون مشرفاً لاستخدام هذا الأمر")
        return
    
    if len(context.args) < 1:
        await update.message.reply_text("❌ الاستخدام: `/addword [word]`")
        return
    
    word = context.args[0].lower()
    
    try:
        db.add_banned_word(update.message.chat_id, word, update.effective_user.id)
        await update.message.reply_text(f"✅ تم إضافة الكلمة المحظورة: {word}")
        logger.info(f"Added banned word '{word}' in group {update.message.chat_id}")
    except Exception as e:
        await update.message.reply_text(f"❌ حدث خطأ: {str(e)}")
        logger.error(f"Error adding banned word: {e}")

async def removeword_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /removeword command to remove banned words"""
    if not update.message.chat.type in ['group', 'supergroup']:
        await update.message.reply_text("❌ هذا الأمر يعمل فقط في المجموعات")
        return
    
    if not await is_admin(update, context):
        await update.message.reply_text("❌ يجب أن تكون مشرفاً لاستخدام هذا الأمر")
        return
    
    if len(context.args) < 1:
        await update.message.reply_text("❌ الاستخدام: `/removeword [word]`")
        return
    
    word = context.args[0].lower()
    
    try:
        success = db.remove_banned_word(update.message.chat_id, word)
        if success:
            await update.message.reply_text(f"✅ تم حذف الكلمة المحظورة: {word}")
            logger.info(f"Removed banned word '{word}' from group {update.message.chat_id}")
        else:
            await update.message.reply_text(f"❌ الكلمة غير موجودة في قائمة الكلمات المحظورة")
    except Exception as e:
        await update.message.reply_text(f"❌ حدث خطأ: {str(e)}")
        logger.error(f"Error removing banned word: {e}")

async def stats_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /stats command to show group statistics"""
    if not update.message.chat.type in ['group', 'supergroup']:
        await update.message.reply_text("❌ هذا الأمر يعمل فقط في المجموعات")
        return
    
    if not await is_admin(update, context):
        await update.message.reply_text("❌ يجب أن تكون مشرفاً لاستخدام هذا الأمر")
        return
    
    try:
        stats = db.get_group_stats(update.message.chat_id)
        
        stats_message = (
            f"📊 إحصائيات المجموعة:\n\n"
            f"⚠️ إجمالي التحذيرات: {stats['warnings']}\n"
            f"🚫 إجمالي الحظر: {stats['bans']}\n"
            f"🔤 عدد الكلمات المحظورة: {stats['banned_words']}\n"
            f"📝 إجمالي الإجراءات: {stats['total_actions']}"
        )
        
        await update.message.reply_text(stats_message)
        logger.info(f"Showed stats for group {update.message.chat_id}")
    except Exception as e:
        await update.message.reply_text(f"❌ حدث خطأ: {str(e)}")
        logger.error(f"Error getting stats: {e}")

async def is_admin(update: Update, context: ContextTypes.DEFAULT_TYPE) -> bool:
    """Check if user is admin in the group"""
    try:
        member = await context.bot.get_chat_member(update.message.chat_id, update.effective_user.id)
        return member.status in [ChatMember.ADMINISTRATOR, ChatMember.OWNER]
    except Exception as e:
        logger.error(f"Error checking admin status: {e}")
        return False
