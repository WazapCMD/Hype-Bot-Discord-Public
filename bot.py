import discord
from discord.ext import commands, tasks
import aiohttp
import xml.etree.ElementTree as ET
import os

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass
from flask import Flask
from threading import Thread

# --- PARTIE SERVEUR WEB (Pour Render) ---
app = Flask('')
@app.route('/')
def home():
    return "Le bot est en ligne et actif !"

def run_web():
    app.run(host='0.0.0.0', port=int(os.getenv('PORT', '8080')))

def keep_alive():
    t = Thread(target=run_web)
    t.start()
# ----------------------------------------

intents = discord.Intents.default()
intents.message_content = True
bot = commands.Bot(command_prefix="!", intents=intents)

# Configuration lue dans les variables d'environnement (fichier .env en local)
TOKEN = os.getenv('DISCORD_TOKEN')
CHANNEL_ID = int(os.getenv('CHANNEL_ID', '0'))
if not TOKEN or not CHANNEL_ID:
    raise SystemExit("DISCORD_TOKEN et CHANNEL_ID doivent etre definis (voir .env.example)")

last_price = None
last_news_link = None

@bot.event
async def on_ready():
    print(f'Bot {bot.user} connecté avec succès!')
    hype_tracker.start()

@tasks.loop(minutes=5)
async def hype_tracker():
    global last_price
    channel = bot.get_channel(CHANNEL_ID)
    if not channel: return

    data = await fetch_hype_data()
    if data:
        price, change = data['price'], data['change']
        recommendation_status = get_analyst_recommendation(price, change)
        
        embed = discord.Embed(
            title="📊 Hyperliquid (HYPE) - Analyse & Direct",
            description="[🛒 Acheter sur Kraken](https://www.kraken.com/fr/convert/eur/hype)",
            color=discord.Color.green() if change > 0 else discord.Color.red()
        )
        embed.add_field(name="Prix Actuel", value=f"**{price:.2f} €**", inline=True)
        embed.add_field(name="Variation (24h)", value=f"**{change:.2f}%**", inline=True)
        embed.add_field(name="Conseil", value=f"**{recommendation_status}**", inline=False)
        
        alert_msg = None
        if last_price is not None:
            diff_percent = abs((price - last_price) / last_price) * 100
            if diff_percent >= 3.0:
                direction = "HAUSSE" if price > last_price else "BAISSE"
                alert_msg = f"⚠️ **ALERTE : {direction} DE {diff_percent:.2f}%!**"
        
        last_price = price
        await channel.send(content=alert_msg, embed=embed) if alert_msg else await channel.send(embed=embed)

    news_embed = await fetch_latest_news()
    if news_embed: await channel.send(embed=news_embed)

def get_analyst_recommendation(price, change):
    if change > 15.0: return "⚠️ **PRUDENCE** (Surchauffe)"
    elif 33.0 <= price <= 41.0: return "🟢 **ACHAT RECOMMANDÉ** (Support solide)"
    elif change > 4.0: return "🟢 **ACHAT RECOMMANDÉ** (Forte impulsion)"
    elif price < 33.0: return "🔥 **ACHAT FORT / DCA**"
    return "⚪ **ACCUMULATION NEUTRE**"

async def fetch_hype_data():
    url = "https://api.coingecko.com/api/v3/simple/price?ids=hyperliquid&vs_currencies=eur&include_24hr_change=true"
    async with aiohttp.ClientSession() as session:
        try:
            async with session.get(url) as response:
                if response.status == 200:
                    data = await response.json()
                    return {'price': data['hyperliquid']['eur'], 'change': data['hyperliquid']['eur_24h_change']}
        except: return None
    return None

async def fetch_latest_news():
    global last_news_link
    rss_url = "https://coinacademy.fr/feed/"
    async with aiohttp.ClientSession() as session:
        try:
            async with session.get(rss_url) as response:
                text = await response.text()
                root = ET.fromstring(text)
                for item in root.findall('.//item'):
                    title, link = item.find('title').text, item.find('link').text
                    if ("hype" in title.lower() or "hyperliquid" in title.lower()) and link != last_news_link:
                        last_news_link = link
                        return discord.Embed(title="📰 ALERTE ACTU : HYPE!", description=f"**[{title}]({link})**", color=discord.Color.blue())
        except: return None
    return None

# Lancement du serveur Web et du Bot
keep_alive() 
bot.run(TOKEN)
