#!/usr/bin/env python3
"""
AI Affiliate Auto-Selling Telegram Bot
Deploy on Render with webhook.
"""

import os
import logging
import random
import asyncio
from datetime import datetime, timedelta

from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application,
    CommandHandler,
    CallbackQueryHandler,
    MessageHandler,
    filters,
    ContextTypes,
)

# -------------------- CONFIGURATION --------------------
TOKEN = os.environ.get("BOT_TOKEN")
PORT = int(os.environ.get("PORT", "10000"))
WEBHOOK_URL = os.environ.get("WEBHOOK_URL")  # full URL, e.g., https://yourapp.onrender.com
WEBHOOK_PATH = "webhook"

if not TOKEN:
    raise ValueError("BOT_TOKEN environment variable not set")
if not WEBHOOK_URL:
    raise ValueError("WEBHOOK_URL environment variable not set")

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s", level=logging.INFO
)
logger = logging.getLogger(__name__)

# -------------------- MOCK DATA --------------------
CATEGORIES = ["Tech", "Fashion", "Home & Kitchen", "Beauty", "Fitness", "Gadgets"]
PLATFORMS = [
    "YouTube", "Facebook", "Instagram", "TikTok", "Pinterest",
    "Reddit", "LinkedIn", "Telegram Channel", "X/Twitter"
]
MARKETPLACES = [
    "Amazon Associates", "Alibaba Affiliate", "AliExpress Affiliate",
    "Temu Affiliate", "eBay Partner Network", "CJ Affiliate",
    "Digistore24", "ClickBank", "Daraz Affiliate", "Walmart Affiliate", "Etsy Affiliate"
]
VIDEO_STYLES = [
    "Luxury", "Viral TikTok", "Minimal", "Tech Review",
    "UGC Style", "AI Cinematic", "Dark Aesthetic", "Motivational", "Problem-Solution"
]
AUTOMATION_MODES = ["Full Auto", "Semi Auto", "Manual"]
LANGUAGES = ["English", "Urdu", "Hindi", "Arabic", "Spanish", "French", "German"]

def generate_trending_products(category: str = "Tech", count: int = 5):
    products = []
    for i in range(count):
        price = round(random.uniform(19.99, 199.99), 2)
        discount = random.choice([10, 20, 30, 40, 50])
        viral_score = random.randint(70, 99)
        commission = round(random.uniform(5, 50), 2)
        products.append({
            "id": f"prod_{i+1}",
            "title": f"Viral {category} Product {i+1}",
            "benefits": "Saves time, improves life, trending on TikTok",
            "price": price,
            "discount": discount,
            "viral_score": viral_score,
            "estimated_conversion": f"{random.uniform(2.0, 12.0):.1f}%",
            "commission": commission,
            "link": f"https://affiliate.example.com/{category.lower()}/{i+1}",
            "image": "https://picsum.photos/400/400",  # placeholder
        })
    return products

# -------------------- KEYBOARDS --------------------
def main_keyboard():
    keyboard = [
        [InlineKeyboardButton("🔥 Trending Products", callback_data="menu_trending")],
        [InlineKeyboardButton("🎬 Create Video", callback_data="menu_create")],
        [InlineKeyboardButton("📤 Upload Now", callback_data="menu_upload")],
        [InlineKeyboardButton("📅 Schedule", callback_data="menu_schedule")],
        [InlineKeyboardButton("📊 Analytics", callback_data="menu_analytics")],
        [InlineKeyboardButton("💰 Earnings", callback_data="menu_earnings")],
        [InlineKeyboardButton("⚙ Settings", callback_data="menu_settings")],
        [InlineKeyboardButton("🔗 Affiliate Links", callback_data="menu_affiliate")],
        [InlineKeyboardButton("🧠 AI Content", callback_data="menu_ai_content")],
        [InlineKeyboardButton("🚀 Auto Mode", callback_data="menu_automation")],
        [InlineKeyboardButton("🔌 Connect Platforms", callback_data="menu_connect")],
    ]
    return InlineKeyboardMarkup(keyboard)

def category_keyboard(action_prefix="trend_cat"):
    buttons = []
    row = []
    for i, cat in enumerate(CATEGORIES):
        row.append(InlineKeyboardButton(cat, callback_data=f"{action_prefix}_{cat}"))
        if (i + 1) % 3 == 0:
            buttons.append(row)
            row = []
    if row:
        buttons.append(row)
    buttons.append([InlineKeyboardButton("🔙 Back", callback_data="menu_main")])
    return InlineKeyboardMarkup(buttons)

def product_actions_keyboard(product_id, category="Tech"):
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton("🎬 Create Video", callback_data=f"create_{product_id}_{category}"),
            InlineKeyboardButton("📤 Upload", callback_data=f"upload_{product_id}_{category}"),
        ],
        [
            InlineKeyboardButton("🔗 Get Affiliate Link", callback_data=f"link_{product_id}_{category}"),
            InlineKeyboardButton("🏷 Hashtags", callback_data=f"hashtags_{product_id}_{category}"),
        ],
        [
            InlineKeyboardButton("🔙 Back", callback_data="menu_trending")
        ]
    ])

def platform_keyboard(action_prefix="upload_to"):
    buttons = []
    row = []
    for i, plat in enumerate(PLATFORMS):
        row.append(InlineKeyboardButton(plat, callback_data=f"{action_prefix}_{plat}"))
        if (i + 1) % 3 == 0:
            buttons.append(row)
            row = []
    if row:
        buttons.append(row)
    buttons.append([InlineKeyboardButton("🔙 Back", callback_data="menu_main")])
    return InlineKeyboardMarkup(buttons)

def style_keyboard(product_id, category):
    buttons = []
    row = []
    for i, style in enumerate(VIDEO_STYLES):
        row.append(InlineKeyboardButton(style, callback_data=f"style_{product_id}_{category}_{style}"))
        if (i + 1) % 3 == 0:
            buttons.append(row)
            row = []
    if row:
        buttons.append(row)
    buttons.append([InlineKeyboardButton("🔙 Back", callback_data=f"menu_create")])
    return InlineKeyboardMarkup(buttons)

def automation_keyboard():
    buttons = [
        [InlineKeyboardButton("🚀 Full Auto", callback_data="automode_full")],
        [InlineKeyboardButton("🤖 Semi Auto", callback_data="automode_semi")],
        [InlineKeyboardButton("👤 Manual", callback_data="automode_manual")],
        [InlineKeyboardButton("🔙 Back", callback_data="menu_main")],
    ]
    return InlineKeyboardMarkup(buttons)

def settings_keyboard():
    buttons = [
        [InlineKeyboardButton("🌐 Language", callback_data="settings_lang")],
        [InlineKeyboardButton("💳 Payment Methods", callback_data="settings_payment")],
        [InlineKeyboardButton("📊 Analytics Settings", callback_data="settings_analytics")],
        [InlineKeyboardButton("🔙 Back", callback_data="menu_main")],
    ]
    return InlineKeyboardMarkup(buttons)

def language_keyboard():
    buttons = []
    row = []
    for i, lang in enumerate(LANGUAGES):
        row.append(InlineKeyboardButton(lang, callback_data=f"lang_{lang}"))
        if (i + 1) % 3 == 0:
            buttons.append(row)
            row = []
    if row:
        buttons.append(row)
    buttons.append([InlineKeyboardButton("🔙 Back", callback_data="menu_settings")])
    return InlineKeyboardMarkup(buttons)

# -------------------- HANDLERS --------------------
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    welcome_text = (
        "🤖 *AI Affiliate Auto-Selling Bot*\n\n"
        "🚀 Your 24/7 viral product seller!\n"
        "• Find trending products\n"
        "• Create videos & content\n"
        "• Auto-post to all platforms\n"
        "• Earn affiliate commissions\n\n"
        "Use the control panel below or send /dashboard"
    )
    await update.message.reply_text(
        welcome_text,
        reply_markup=main_keyboard(),
        parse_mode="Markdown"
    )

async def dashboard(update: Update, context: ContextTypes.DEFAULT_TYPE):
    msg = (
        "📊 *Dashboard*\n\n"
        f"👁 Total Clicks: {random.randint(500,5000)}\n"
        f"💰 Earnings: ${random.randint(100,5000):.2f}\n"
        f"🔥 Viral Posts: {random.randint(5,50)}\n"
        f"🔗 Connected Accounts: {random.randint(2,5)}/{len(PLATFORMS)}\n"
        f"📅 Scheduled Posts: {random.randint(1,10)}\n"
        f"📈 Trending Products: {len(CATEGORIES)} categories\n"
        f"🤖 AI Content Status: Ready\n"
        f"⏳ Upload Queue: 0"
    )
    await update.message.reply_text(msg, parse_mode="Markdown", reply_markup=main_keyboard())

async def trending_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    category = "Tech"
    if context.args:
        category = " ".join(context.args).title()
    products = generate_trending_products(category)
    text = f"🔥 *Top Viral {category} Products Today*\n\n"
    for i, p in enumerate(products):
        text += (
            f"{i+1}. *{p['title']}*\n"
            f"   💰 ${p['price']} (-{p['discount']}%)\n"
            f"   🦠 Viral Score: {p['viral_score']}/100\n"
            f"   🏷 Commission: ${p['commission']}\n\n"
        )
    await update.message.reply_text(
        text,
        parse_mode="Markdown",
        reply_markup=InlineKeyboardMarkup([
            [InlineKeyboardButton("🎬 Create Video for all", callback_data=f"create_all_{category}")],
            [InlineKeyboardButton("📤 Upload All", callback_data=f"upload_all_{category}")],
            [InlineKeyboardButton("🔙 Main Menu", callback_data="menu_main")],
        ])
    )
    # Save products in user data for later
    context.user_data["last_products"] = products
    context.user_data["last_category"] = category

async def connect(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = "🔌 *Connect Your Social Media & Affiliate Accounts*\n\nChoose a platform to connect:"
    await update.message.reply_text(text, reply_markup=platform_keyboard("connect"), parse_mode="Markdown")

async def platforms_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = "📱 *Supported Platforms:*\n" + "\n".join([f"✅ {p}" for p in PLATFORMS])
    await update.message.reply_text(text, parse_mode="Markdown", reply_markup=platform_keyboard("connect"))

async def create_video_menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = "🎬 *Create Video*\nFirst, choose a product category:"
    await update.message.reply_text(text, reply_markup=category_keyboard("create_cat"), parse_mode="Markdown")

async def upload_menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = "📤 *Upload Content*\nSelect target platform:"
    await update.message.reply_text(text, reply_markup=platform_keyboard("upload_to"), parse_mode="Markdown")

async def schedule_menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = "📅 *Schedule Posts*\nChoose time and platform (simulated):"
    buttons = [
        [InlineKeyboardButton("+ Add Scheduled Post", callback_data="schedule_add")],
        [InlineKeyboardButton("📋 View Queue", callback_data="schedule_view")],
        [InlineKeyboardButton("🔙 Back", callback_data="menu_main")],
    ]
    await update.message.reply_text(text, reply_markup=InlineKeyboardMarkup(buttons), parse_mode="Markdown")

async def earnings(update: Update, context: ContextTypes.DEFAULT_TYPE):
    today = random.uniform(10, 200)
    week = today * random.randint(5, 10)
    month = week * 4
    msg = (
        "💰 *Earnings Report*\n\n"
        f"📅 Today: ${today:.2f}\n"
        f"📆 This Week: ${week:.2f}\n"
        f"🗓 This Month: ${month:.2f}\n"
        f"💵 Total Commission: ${month*3:.2f}\n"
        f"📈 Conversion Rate: {random.uniform(2, 8):.1f}%"
    )
    await update.message.reply_text(msg, parse_mode="Markdown", reply_markup=main_keyboard())

async def settings_menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("⚙ *Settings*", reply_markup=settings_keyboard(), parse_mode="Markdown")

async def analytics(update: Update, context: ContextTypes.DEFAULT_TYPE):
    msg = (
        "📊 *Analytics*\n\n"
        f"📈 Best Platform: {random.choice(PLATFORMS)}\n"
        f"🏷 Best Hashtag: #ViralProducts\n"
        f"🦠 Viral Score: 92/100\n"
        f"⏱ Avg Watch Time: {random.randint(8, 30)}s\n"
        f"❤️ Engagement Rate: {random.uniform(5, 15):.1f}%\n"
        f"👥 New Followers: {random.randint(50, 500)}"
    )
    await update.message.reply_text(msg, parse_mode="Markdown", reply_markup=main_keyboard())

async def hashtags_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    niche = "tech" if not context.args else " ".join(context.args)
    hashtags = f"#TikTokMadeMeBuyIt #{niche}Finds #ViralProducts #GadgetTok #AmazonFinds"
    await update.message.reply_text(f"🏷 *Suggested Hashtags:*\n{hashtags}", parse_mode="Markdown")

async def affiliate_menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = "🔗 *Affiliate Link Manager*\nSelect action:"
    buttons = [
        [InlineKeyboardButton("➕ Add Marketplace", callback_data="aff_add")],
        [InlineKeyboardButton("📜 My Links", callback_data="aff_list")],
        [InlineKeyboardButton("🔙 Back", callback_data="menu_main")],
    ]
    await update.message.reply_text(text, reply_markup=InlineKeyboardMarkup(buttons), parse_mode="Markdown")

async def automation_menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("🤖 *Automation Mode*", reply_markup=automation_keyboard(), parse_mode="Markdown")

async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    data = query.data
    user = query.from_user

    if data == "menu_main":
        await query.edit_message_text("🤖 *Main Control Panel*", reply_markup=main_keyboard(), parse_mode="Markdown")
    elif data == "menu_trending":
        await query.edit_message_text("Choose category:", reply_markup=category_keyboard("trend_cat"))
    elif data.startswith("trend_cat_"):
        cat = data.split("_", 2)[2]
        products = generate_trending_products(cat)
        context.user_data["last_products"] = products
        context.user_data["last_category"] = cat
        text = f"🔥 *Top Viral {cat} Products*\n\n"
        for i, p in enumerate(products):
            text += f"{i+1}. {p['title']} - ${p['price']}\n"
        text += "\nSelect a product or action:"
        # Show product action for first product (can expand)
        p1 = products[0]
        await query.edit_message_text(
            text,
            parse_mode="Markdown",
            reply_markup=InlineKeyboardMarkup([
                [InlineKeyboardButton(f"1. {p1['title']}", callback_data=f"prod_0_{cat}")],
                [InlineKeyboardButton("🎬 Create Video for all", callback_data=f"create_all_{cat}")],
                [InlineKeyboardButton("📤 Upload All", callback_data=f"upload_all_{cat}")],
                [InlineKeyboardButton("🔙 Back", callback_data="menu_trending")],
            ])
        )
    elif data.startswith("prod_"):
        _, idx, cat = data.split("_")
        idx = int(idx)
        products = context.user_data.get("last_products")
        if products and idx < len(products):
            p = products[idx]
            detail = (
                f"📦 *{p['title']}*\n"
                f"💰 Price: ${p['price']} (‑{p['discount']}%)\n"
                f"🦠 Viral Score: {p['viral_score']}/100\n"
                f"📈 Est. Conversion: {p['estimated_conversion']}\n"
                f"💵 Commission: ${p['commission']}\n"
                f"🔗 [Affiliate Link]({p['link']})"
            )
            await query.edit_message_text(
                detail,
                parse_mode="Markdown",
                reply_markup=product_actions_keyboard(p['id'], cat),
                disable_web_page_preview=True
            )
        else:
            await query.edit_message_text("Product not found.", reply_markup=main_keyboard())
    elif data.startswith("create_"):
        parts = data.split("_")
        if parts[1] == "all":
            cat = parts[2]
            await query.edit_message_text(f"🎬 Creating videos for all {cat} products. Choose style:", reply_markup=style_keyboard("all", cat))
        elif parts[1] == "cat":
            cat = parts[2]
            products = generate_trending_products(cat)
            context.user_data["last_products"] = products
            context.user_data["last_category"] = cat
            await query.edit_message_text(f"Select product to create video for:", reply_markup=InlineKeyboardMarkup([
                [InlineKeyboardButton(p['title'], callback_data=f"create_{p['id']}_{cat}")] for p in products
            ] + [[InlineKeyboardButton("🔙 Back", callback_data="menu_create")]]))
        else:
            prod_id = parts[1]
            cat = parts[2] if len(parts) > 2 else "Tech"
            await query.edit_message_text(f"🎬 Select video style for product {prod_id}:", reply_markup=style_keyboard(prod_id, cat))
    elif data.startswith("style_"):
        _, prod_id, cat, style = data.split("_", 3)
        # Simulate video creation
        await query.edit_message_text(
            f"✅ *AI Video Generation Started!*\n"
            f"• Product: {prod_id}\n"
            f"• Category: {cat}\n"
            f"• Style: {style}\n"
            f"• Status: Generating...\n\n"
            f"Your video will be ready in a few seconds.\n"
            f"Script, voiceover, captions, and music will be added automatically.",
            parse_mode="Markdown",
            reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("📤 Upload Now", callback_data=f"upload_{prod_id}_{cat}"), InlineKeyboardButton("📋 Schedule", callback_data="schedule_add")]])
        )
    elif data.startswith("upload_"):
        parts = data.split("_")
        if parts[1] == "all":
            cat = parts[2]
            await query.edit_message_text(f"📤 Upload videos for all {cat} products. Select platform:", reply_markup=platform_keyboard("upload_all"))
        elif parts[1] == "to":
            plat = parts[2]
            await query.edit_message_text(f"✅ Uploading to {plat}... (simulated)", reply_markup=main_keyboard())
        else:
            prod_id = parts[1]
            cat = parts[2] if len(parts) > 2 else "Tech"
            await query.edit_message_text(f"📤 Upload product {prod_id} to platform:", reply_markup=platform_keyboard(f"upload_{prod_id}_{cat}"))
    elif data.startswith("upload_all_"):  # e.g., upload_all_YouTube
        plat = data.split("_", 2)[2]
        await query.edit_message_text(f"✅ Bulk upload to {plat} started. (simulated)", reply_markup=main_keyboard())
    elif data.startswith("link_"):
        parts = data.split("_")
        prod_id = parts[1]
        cat = parts[2] if len(parts) > 2 else "Tech"
        link = f"https://affiliate.example.com/{cat.lower()}/{prod_id}?ref={user.id}"
        short_link = f"https://short.xyz/{random.randint(1000,9999)}"
        await query.edit_message_text(
            f"🔗 Your Affiliate Link:\n`{short_link}`\n\n"
            f"Full: {link}\n\n"
            f"UTM tracking enabled. Clicks are being tracked.",
            parse_mode="Markdown",
            reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("📊 Analytics", callback_data="menu_analytics")]])
        )
    elif data.startswith("hashtags_"):
        parts = data.split("_")
        prod_id = parts[1]
        cat = parts[2] if len(parts) > 2 else "Tech"
        hashtags = f"#TikTokMadeMeBuyIt #{cat}Finds #ViralProducts #AmazonMustHaves"
        await query.edit_message_text(f"🏷 Hashtags for product {prod_id}:\n`{hashtags}`", parse_mode="Markdown")
    elif data == "menu_create":
        await create_video_menu(update, context)
    elif data == "menu_upload":
        await upload_menu(update, context)
    elif data == "menu_schedule":
        await schedule_menu(update, context)
    elif data == "menu_analytics":
        await analytics(update, context)
    elif data == "menu_earnings":
        await earnings(update, context)
    elif data == "menu_settings":
        await settings_menu(update, context)
    elif data == "menu_affiliate":
        await affiliate_menu(update, context)
    elif data == "menu_ai_content":
        await query.edit_message_text("🧠 *AI Content Options*\nGenerate faceless videos, AI avatar, product slideshow, voiceover, memes, luxury ads, UGC style.", parse_mode="Markdown", reply_markup=main_keyboard())
    elif data == "menu_automation":
        await automation_menu(update, context)
    elif data == "menu_connect":
        await connect(update, context)
    elif data.startswith("connect_"):
        plat = data.split("_", 1)[1]
        await query.edit_message_text(f"✅ Connecting to {plat}... (simulated). Please authorize in the next step.", reply_markup=main_keyboard())
    elif data.startswith("automode_"):
        mode = data.split("_")[1]
        await query.edit_message_text(f"🤖 Automation set to *{mode}* mode.\nYou can change anytime.", parse_mode="Markdown", reply_markup=main_keyboard())
    elif data == "settings_lang":
        await query.edit_message_text("🌐 Choose language:", reply_markup=language_keyboard())
    elif data.startswith("lang_"):
        lang = data.split("_")[1]
        await query.edit_message_text(f"✅ Language set to {lang}.", reply_markup=settings_keyboard())
    elif data == "settings_payment":
        await query.edit_message_text("💳 Supported: Stripe, PayPal, Easypaisa, JazzCash, Binance Pay, Crypto. (Simulated)", reply_markup=settings_keyboard())
    elif data == "settings_analytics":
        await query.edit_message_text("📊 Analytics settings: track clicks, conversions, best platform. (Simulated)", reply_markup=settings_keyboard())
    elif data == "aff_add":
        await query.edit_message_text("➕ Select marketplace to connect:", reply_markup=InlineKeyboardMarkup([
            [InlineKeyboardButton(m, callback_data=f"aff_connect_{m}")] for m in MARKETPLACES
        ] + [[InlineKeyboardButton("🔙 Back", callback_data="menu_affiliate")]]))
    elif data.startswith("aff_connect_"):
        mp = data.split("_", 2)[2]
        await query.edit_message_text(f"✅ {mp} connected successfully.\nAffiliate links will be auto-generated.", reply_markup=main_keyboard())
    elif data == "aff_list":
        await query.edit_message_text("📜 *Your Affiliate Links*\n\n• Amazon: https://amzn.to/...\n• Alibaba: https://s.click.alibaba.com/...\n• Digistore24: https://...", parse_mode="Markdown")
    elif data == "schedule_add":
        await query.edit_message_text("📅 Schedule a post (simulated). Your content will be posted at the best time.", reply_markup=main_keyboard())
    elif data == "schedule_view":
        await query.edit_message_text("📋 Scheduled Queue: 3 posts pending.\n1. TikTok - Product X - 2h\n2. YouTube - Product Y - 4h\n3. Pinterest - Product Z - 6h", reply_markup=main_keyboard())
    else:
        await query.edit_message_text("Action not recognized.", reply_markup=main_keyboard())

async def unknown(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Send /start to open the control panel.")

# -------------------- MAIN & WEBHOOK --------------------
async def main():
    application = Application.builder().token(TOKEN).build()

    # Command handlers
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("dashboard", dashboard))
    application.add_handler(CommandHandler("connect", connect))
    application.add_handler(CommandHandler("platforms", platforms_command))
    application.add_handler(CommandHandler("trending", trending_command))
    application.add_handler(CommandHandler("create", create_video_menu))
    application.add_handler(CommandHandler("upload", upload_menu))
    application.add_handler(CommandHandler("schedule", schedule_menu))
    application.add_handler(CommandHandler("earnings", earnings))
    application.add_handler(CommandHandler("settings", settings_menu))
    application.add_handler(CommandHandler("analytics", analytics))
    application.add_handler(CommandHandler("hashtags", hashtags_command))
    application.add_handler(CommandHandler("affiliate", affiliate_menu))
    application.add_handler(CommandHandler("automation", automation_menu))

    # Callback query handler
    application.add_handler(CallbackQueryHandler(button_handler))
    # Fallback
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, unknown))

    # Set webhook
    webhook_url = f"{WEBHOOK_URL}/{WEBHOOK_PATH}"
    await application.bot.set_webhook(url=webhook_url)
    logger.info(f"Webhook set to {webhook_url}")

    # Run webhook server
    await application.run_webhook(
        listen="0.0.0.0",
        port=PORT,
        url_path=WEBHOOK_PATH,
        webhook_url=webhook_url,
    )

if __name__ == "__main__":
    asyncio.run(main())
