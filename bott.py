from flask import Flask
from threading import Thread

app = Flask('')

@app.route('/')
def home():
    return "Bot Çalışıyor!"

def run():
    app.run(host='0.0.0.0', port=8080)

def keep_alive():
    t = Thread(target=run)
    t.start()
# -*- coding: utf-8 -*-
"""
🤖 AUREN BOT - VPN EDITION
"""

# ====== VPN & SSL AYARLARI ======
import ssl
import os

# VPN için SSL ayarları (ZORUNLU)
ssl._create_default_https_context = ssl._create_unverified_context
os.environ['OAUTHLIB_INSECURE_TRANSPORT'] = '1'
os.environ['PYTHONHTTPSVERIFY'] = '0'

# ====== TEMEL İMPORTLAR ======
import asyncio
import aiohttp
import discord
from discord.ext import commands, tasks
import datetime
import random
import sqlite3
import time
from datetime import datetime as dt, timedelta

print("=" * 60)
print("🤖 AUREN BOT - BAŞLATILIYOR")
print("🔒 VPN Aktif - Discord API Erişilebilir")
print("=" * 60)

# ====== BOT AYARLARI ======
intents = discord.Intents.default()
intents.message_content = True
intents.members = True

bot = commands.Bot(command_prefix=".", intents=intents)

# ====== YAPILANDIRMA ======
MAX_DEGER = 49
COOLDOWN_SAAT = 1

# Global değişkenler
cooldowns = {}
penalti_cooldowns = {}
log_channel_id = None
bot.db = None

# ====== NİTELİKLER ======
NITELIKLER = {
    "orta açma": {"db": "orta_acma", "weekly": "haftalik_orta_acma", "display": "Orta Açma", "category": "Atak"},
    "bitiricilik": {"db": "bitiricilik", "weekly": "haftalik_bitiricilik", "display": "Bitiricilik", "category": "Atak"},
    "kafa isabeti": {"db": "kafa_isabeti", "weekly": "haftalik_kafa_isabeti", "display": "Kafa İsabeti", "category": "Atak"},
    "kısa pas": {"db": "kisa_pas", "weekly": "haftalik_kisa_pas", "display": "Kısa Pas", "category": "Atak"},
    "voleler": {"db": "voleler", "weekly": "haftalik_voleler", "display": "Voleler", "category": "Atak"},
    "ayakta müdahale": {"db": "ayakta_mudahale", "weekly": "haftalik_ayakta_mudahale", "display": "Ayakta Müdahale", "category": "Savunma"},
    "kayarak müdahale": {"db": "kayarak_mudahale", "weekly": "haftalik_kayarak_mudahale", "display": "Kayarak Müdahale", "category": "Savunma"},
    "dribbling": {"db": "dribling", "weekly": "haftalik_dribling", "display": "Dribbling", "category": "Beceri"},
    "falso": {"db": "falso", "weekly": "haftalik_falso", "display": "Falso", "category": "Beceri"},
    "serbest vuruş isabeti": {"db": "serbest_vurus", "weekly": "haftalik_serbest_vurus", "display": "Serbest Vuruş İsabeti", "category": "Beceri"},
    "uzun pas": {"db": "uzun_pas", "weekly": "haftalik_uzun_pas", "display": "Uzun Pas", "category": "Beceri"},
    "top kontrolü": {"db": "top_kontrolu", "weekly": "haftalik_top_kontrolu", "display": "Top Kontrolü", "category": "Beceri"},
    "şut gücü": {"db": "sut_gucu", "weekly": "haftalik_sut_gucu", "display": "Şut Gücü", "category": "Güç"},
    "zıplama": {"db": "ziplama", "weekly": "haftalik_ziplama", "display": "Zıplama", "category": "Güç"},
    "dayanıklılık": {"db": "dayaniklilik", "weekly": "haftalik_dayaniklilik", "display": "Dayanıklılık", "category": "Güç"},
    "güç": {"db": "guc", "weekly": "haftalik_guc", "display": "Güç", "category": "Güç"},
    "uzaktan şut": {"db": "uzaktan_sut", "weekly": "haftalik_uzaktan_sut", "display": "Uzaktan Şut", "category": "Güç"},
    "hızlanma": {"db": "hizlanma", "weekly": "haftalik_hizlanma", "display": "Hızlanma", "category": "Hareket"},
    "sprint hızı": {"db": "sprint_hizi", "weekly": "haftalik_sprint_hizi", "display": "Sprint Hızı", "category": "Hareket"},
    "çeviklik": {"db": "ceviklik", "weekly": "haftalik_ceviklik", "display": "Çeviklik", "category": "Hareket"},
    "reaksiyonlar": {"db": "reaksiyonlar", "weekly": "haftalik_reaksiyonlar", "display": "Reaksiyonlar", "category": "Hareket"},
    "denge": {"db": "denge", "weekly": "haftalik_denge", "display": "Denge", "category": "Hareket"},
    "agresiflik": {"db": "agresiflik", "weekly": "haftalik_agresiflik", "display": "Agresiflik", "category": "Mentalite"},
    "top kesme": {"db": "top_kesme", "weekly": "haftalik_top_kesme", "display": "Top Kesme", "category": "Mentalite"},
    "pozisyon alma": {"db": "pozisyon_alma", "weekly": "haftalik_pozisyon_alma", "display": "Pozisyon Alma", "category": "Mentalite"},
    "görüş": {"db": "gorus", "weekly": "haftalik_gorus", "display": "Görüş", "category": "Mentalite"},
    "penaltı": {"db": "penalti", "weekly": "haftalik_penalti", "display": "Penaltı", "category": "Mentalite"},
    "kaleci atlayışı": {"db": "kaleci_atlayisi", "weekly": "haftalik_kaleci_atlayisi", "display": "Kaleci Atlayışı", "category": "Kaleci"},
    "kaleci top kontrolü": {"db": "kaleci_top_kontrolu", "weekly": "haftalik_kaleci_top_kontrolu", "display": "Kaleci Top Kontrolü", "category": "Kaleci"},
    "kaleci vuruşu": {"db": "kaleci_vurusu", "weekly": "haftalik_kaleci_vurusu", "display": "Kaleci Vuruşu", "category": "Kaleci"},
    "kaleci pozisyon alma": {"db": "kaleci_pozisyon_alma", "weekly": "haftalik_kaleci_pozisyon_alma", "display": "Kaleci Pozisyon Alma", "category": "Kaleci"},
    "kaleci refleksler": {"db": "kaleci_refleksler", "weekly": "haftalik_kaleci_refleksler", "display": "Kaleci Refleksler", "category": "Kaleci"},
}

ADMIN_ID = "alonedark13."

# ====== VERİTABANI FONKSİYONLARI ======
def veritabani_baslat():
    conn = sqlite3.connect('auren.db')
    cursor = conn.cursor()
    
    columns = []
    for nitelik in NITELIKLER.values():
        columns.append(f"{nitelik['db']} INTEGER DEFAULT 0")
        columns.append(f"{nitelik['weekly']} INTEGER DEFAULT 0")
    
    create_table = f'''
    CREATE TABLE IF NOT EXISTS oyuncular (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        discord_id TEXT UNIQUE,
        kullanici_adi TEXT,
        guncellenme_tarihi TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        {', '.join(columns)}
    )
    '''
    cursor.execute(create_table)
    
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS ticket_siralama (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        discord_id TEXT UNIQUE,
        kullanici_adi TEXT,
        ticket_sayisi INTEGER DEFAULT 0,
        son_guncelleme TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    ''')
    
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS loglar (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        admin_id TEXT,
        admin_name TEXT,
        target_id TEXT,
        target_name TEXT,
        action_type TEXT,
        nitelik TEXT,
        value INTEGER,
        reason TEXT,
        timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    ''')
    
    conn.commit()
    return conn

def is_admin(ctx):
    return str(ctx.author) == ADMIN_ID

def check_cooldown(user_id, cooldown_dict):
    now = time.time()
    if user_id in cooldown_dict:
        last_time = cooldown_dict[user_id]
        if now - last_time < COOLDOWN_SAAT * 3600:
            remaining = int((COOLDOWN_SAAT * 3600) - (now - last_time))
            return False, remaining
    return True, 0

def set_cooldown(user_id, cooldown_dict):
    cooldown_dict[user_id] = time.time()

async def log_action(admin_id, admin_name, target_id, target_name, action_type, nitelik, value, reason=""):
    try:
        cursor = bot.db.cursor()
        cursor.execute('''
            INSERT INTO loglar (admin_id, admin_name, target_id, target_name, action_type, nitelik, value, reason)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', (str(admin_id), admin_name, str(target_id), target_name, action_type, nitelik, value, reason))
        bot.db.commit()
        
        if log_channel_id:
            try:
                log_channel = bot.get_channel(log_channel_id)
                if log_channel:
                    embed = discord.Embed(
                        title="📝 Log Kaydı",
                        description=f"**Admin:** {admin_name}\n**Hedef:** {target_name}\n**Aksiyon:** {action_type}\n**Nitelik:** {nitelik}\n**Değer:** {value}\n**Sebep:** {reason}",
                        color=0x3498db,
                        timestamp=datetime.datetime.now()
                    )
                    embed.set_footer(text="Auren Support • Log Sistemi")
                    await log_channel.send(embed=embed)
            except:
                pass
    except Exception as e:
        print(f"Log hatası: {e}")

@bot.event
async def on_ready():
    bot.db = veritabani_baslat()
    print(f'\n🎉 {bot.user} DISCORD\'A BAĞLANDI!')
    print(f'📊 Sunucu sayısı: {len(bot.guilds)}')
    print('🤖 Bot aktif ve komutları bekliyor...')
    print('=' * 60)
    
    # Bot durumunu ayarla
    await bot.change_presence(
        activity=discord.Activity(
            type=discord.ActivityType.watching,
            name="Auren Lig | .komutlar"
        )
    )

def oyuncu_al(discord_id, kullanici_adi=None):
    cursor = bot.db.cursor()
    cursor.execute("SELECT * FROM oyuncular WHERE discord_id=?", (str(discord_id),))
    row = cursor.fetchone()
    
    if row:
        columns = [desc[0] for desc in cursor.description]
        return dict(zip(columns, row))
    else:
        cursor.execute("INSERT INTO oyuncular (discord_id, kullanici_adi) VALUES (?, ?)", 
                       (str(discord_id), kullanici_adi or "Unknown"))
        bot.db.commit()
        cursor.execute("SELECT * FROM oyuncular WHERE discord_id=?", (str(discord_id),))
        row = cursor.fetchone()
        columns = [desc[0] for desc in cursor.description]
        return dict(zip(columns, row))

def nitelik_bul(girdi):
    girdi = girdi.lower().strip()
    for nitelik_key, nitelik in NITELIKLER.items():
        if girdi in [nitelik_key, nitelik['display'].lower()]:
            return nitelik
    return None

def get_oyuncu_siralama(discord_id):
    try:
        cursor = bot.db.cursor()
        cursor.execute("SELECT discord_id FROM oyuncular")
        all_players = cursor.fetchall()
        
        player_totals = []
        for player_id in all_players:
            player = oyuncu_al(player_id[0])
            total = 0
            for nitelik in NITELIKLER.values():
                total += player.get(nitelik['db'], 0)
            if total > 0:
                player_totals.append((player_id[0], total))
        
        player_totals.sort(key=lambda x: x[1], reverse=True)
        
        for i, (pid, total) in enumerate(player_totals):
            if pid == str(discord_id):
                return i + 1, len(player_totals), total
        
        return None, len(player_totals), 0
    except:
        return None, 0, 0

def get_haftalik_siralama(discord_id):
    try:
        cursor = bot.db.cursor()
        cursor.execute("SELECT discord_id FROM oyuncular")
        all_players = cursor.fetchall()
        
        player_totals = []
        for player_id in all_players:
            player = oyuncu_al(player_id[0])
            total = 0
            for nitelik in NITELIKLER.values():
                total += player.get(nitelik['weekly'], 0)
            if total > 0:
                player_totals.append((player_id[0], total))
        
        player_totals.sort(key=lambda x: x[1], reverse=True)
        
        for i, (pid, total) in enumerate(player_totals):
            if pid == str(discord_id):
                return i + 1, len(player_totals), total
        
        return None, len(player_totals), 0
    except:
        return None, 0, 0

# ====== KOMUTLAR ======

@bot.command()
async def komutlar(ctx):
    embed = discord.Embed(title="🤖 Bot Komutları", description="Tüm mevcut komutlar:", color=0x00FF00)
    embed.add_field(name=".komutlar", value="Bu mesajı göster", inline=False)
    embed.add_field(name=".nitelikler", value="Antrenman yapılabilecek tüm nitelikleri göster", inline=False)
    embed.add_field(name=".s", value="Kendi niteliklerini göster", inline=False)
    embed.add_field(name=".s @kullanıcı", value="Başka bir oyuncunun niteliklerini göster", inline=False)
    embed.add_field(name="+1 nitelik", value="Nitelik antrenmanı yapın (1 saat cooldown)\nÖrnek: `+1 hızlanma` veya `+1 voleler`", inline=False)
    embed.add_field(name=".haftalık", value="Haftalık en çok başan oyuncular (Top 5)", inline=False)
    embed.add_field(name=".sırala", value="Haftalık leaderboard göster (Top 10)", inline=False)
    embed.add_field(name=".penaltı", value="Rastgele penaltı sonucu (1 saat cooldown)", inline=False)
    embed.add_field(name=".ekle @kullanıcı nitelik değer", value="Nitelik ekler", inline=False)
    embed.add_field(name=".sil @kullanıcı nitelik değer", value="Nitelik siler", inline=False)
    embed.add_field(name=".ticketkur", value="Ticket sistemi kurar", inline=False)
    embed.add_field(name=".sıfırla EVET", value="Tüm nitelikleri sıfırlar", inline=False)
    embed.add_field(name=".ticketsıralaması", value="Ticket sıralamasını gösterir", inline=False)
    
    if str(ctx.author) == ADMIN_ID:
        embed.add_field(name="🔐 Özel Komut (Sadece Admin)", value="────────────", inline=False)
        embed.add_field(name=".fulle @kullanıcı", value=f"Tüm nitelikleri haftalığa {MAX_DEGER} ekler", inline=False)
        embed.add_field(name=".haftalıkgeçir", value="Haftalık statları All-Time'a aktarır", inline=False)
        embed.add_field(name=".logbaşlat", value="Log kanalı ayarlar", inline=False)
    
    await ctx.send(embed=embed)

@bot.command()
async def nitelikler(ctx):
    categories = {}
    for nitelik in NITELIKLER.values():
        cat = nitelik['category']
        if cat not in categories:
            categories[cat] = []
        categories[cat].append(nitelik['display'])
    
    text = "**Antrenman Yapılabilecek Nitelikler:**\n\n"
    for category, items in categories.items():
        text += f"**{category}**\n{', '.join(items)}\n\n"
    text += f"**Kullanım:** `+1 nitelik ismi`\n**Örnek:** `+1 hızlanma` veya `+1 voleler`\n**Not:** 1 saatte bir antrenman yapılabilir. Max değer: {MAX_DEGER}"
    await ctx.send(text)

@bot.command()
async def s(ctx, kullanici: discord.Member = None):
    hedef = kullanici or ctx.author
    oyuncu = oyuncu_al(hedef.id, hedef.display_name)
    
    display_name = hedef.display_name
    
    all_time_nitelikler = []
    for nitelik in NITELIKLER.values():
        deger = oyuncu.get(nitelik['db'], 0)
        if deger > 0:
            all_time_nitelikler.append((nitelik['display'], deger))
    
    all_time_nitelikler.sort(key=lambda x: x[1], reverse=True)
    
    all_time_sira, all_time_toplam_oyuncu, all_time_toplam_stat = get_oyuncu_siralama(hedef.id)
    
    haftalik_nitelikler = []
    for nitelik in NITELIKLER.values():
        haftalik_deger = oyuncu.get(nitelik['weekly'], 0)
        if haftalik_deger > 0:
            haftalik_nitelikler.append((nitelik['display'], haftalik_deger))
    
    haftalik_nitelikler.sort(key=lambda x: x[1], reverse=True)
    
    haftalik_sira, haftalik_toplam_oyuncu, haftalik_toplam_stat = get_haftalik_siralama(hedef.id)
    
    if hedef.id == ctx.author.id:
        title = f"{hedef.mention} - All-Time İstatistikler"
    else:
        title = f"{display_name} - All-Time İstatistikler"
    
    embed = discord.Embed(title=title, color=0x0000FF)
    
    if all_time_nitelikler:
        stats_text = ""
        for i, (display, deger) in enumerate(all_time_nitelikler[:15]):
            stats_text += f"📊 **{i+1}.** +{deger} {display}\n"
        
        embed.add_field(name="🎯 All-Time Toplam Statlar:", value=stats_text, inline=False)
        
        toplam_all_time = sum([deger for _, deger in all_time_nitelikler])
        embed.add_field(name="📈 Toplam Stat Sayısı:", value=f"**{toplam_all_time}**", inline=False)
        
        if all_time_sira:
            sira_text = f"🏅 **{all_time_sira}. sırada** ({all_time_toplam_oyuncu} oyuncu arasında)"
        else:
            sira_text = f"⏳ **Hesaplanıyor...** ({all_time_toplam_oyuncu} oyuncu arasında)"
        
        embed.add_field(name="🏆 All-Time Sıralama", value=sira_text, inline=False)
        
        embed.add_field(name="📊 All-Time Gelişim", 
                       value=f"✨ **{len(all_time_nitelikler)}** farklı stat türü\n🔥 **{toplam_all_time}** toplam stat", 
                       inline=False)
    else:
        embed.description = "📭 Henüz antrenman yapılmadı."
    
    embed.set_footer(text="Auren Support • All-Time İstatistikler")
    embed.timestamp = datetime.datetime.now()
    
    if hedef.avatar:
        embed.set_thumbnail(url=hedef.avatar.url)
    
    class StatView(discord.ui.View):
        def __init__(self, hedef_id, display_name):
            super().__init__(timeout=180)
            self.hedef_id = hedef_id
            self.display_name = display_name
        
        @discord.ui.button(label="📅 Haftalık", style=discord.ButtonStyle.primary, emoji="📅")
        async def haftalik_buton(self, interaction: discord.Interaction, button: discord.ui.Button):
            if interaction.user.id != ctx.author.id:
                return
            
            hedef_uye = ctx.guild.get_member(self.hedef_id)
            if not hedef_uye:
                return
            
            oyuncu = oyuncu_al(hedef_uye.id, hedef_uye.display_name)
            
            haftalik_nitelikler = []
            for nitelik in NITELIKLER.values():
                haftalik_deger = oyuncu.get(nitelik['weekly'], 0)
                if haftalik_deger > 0:
                    haftalik_nitelikler.append((nitelik['display'], haftalik_deger))
            
            haftalik_nitelikler.sort(key=lambda x: x[1], reverse=True)
            
            haftalik_sira, haftalik_toplam_oyuncu, haftalik_toplam_stat = get_haftalik_siralama(hedef_uye.id)
            
            if hedef_uye.id == ctx.author.id:
                title = f"{hedef_uye.mention} - Haftalık İstatistikler"
            else:
                title = f"{self.display_name} - Haftalık İstatistikler"
            
            embed = discord.Embed(title=title, color=0x00FF00)
            
            if haftalik_nitelikler:
                stats_text = ""
                for i, (display, haftalik_deger) in enumerate(haftalik_nitelikler):
                    stats_text += f"📊 **{i+1}.** +{haftalik_deger} {display}\n"
                
                embed.add_field(name="🎯 Haftalık Toplam Statlar:", value=stats_text, inline=False)
                
                toplam_haftalik = sum([haftalik_deger for _, haftalik_deger in haftalik_nitelikler])
                embed.add_field(name="📈 Toplam Stat Sayısı:", value=f"**{toplam_haftalik}**", inline=False)
                
                if haftalik_sira:
                    sira_text = f"🏅 **{haftalik_sira}. sırada** ({haftalik_toplam_oyuncu} oyuncu arasında)"
                else:
                    sira_text = f"⏳ **Hesaplanıyor...** ({haftalik_toplam_oyuncu} oyuncu arasında)"
                
                embed.add_field(name="🏆 Haftalık Sıralama", value=sira_text, inline=False)
                
                embed.add_field(name="📊 Haftalık Gelişim", 
                               value=f"✨ **{len(haftalik_nitelikler)}** farklı stat türü\n🔥 **{toplam_haftalik}** toplam stat", 
                               inline=False)
            else:
                embed.description = "📭 Bu hafta antrenman yapılmadı."
            
            embed.set_footer(text="Auren Support • Haftalık İstatistikler")
            embed.timestamp = datetime.datetime.now()
            
            if hedef_uye.avatar:
                embed.set_thumbnail(url=hedef_uye.avatar.url)
            
            await interaction.response.edit_message(embed=embed, view=self)
        
        @discord.ui.button(label="🏆 All-Time", style=discord.ButtonStyle.secondary, emoji="🏆")
        async def alltime_buton(self, interaction: discord.Interaction, button: discord.ui.Button):
            if interaction.user.id != ctx.author.id:
                return
            
            hedef_uye = ctx.guild.get_member(self.hedef_id)
            if not hedef_uye:
                return
            
            oyuncu = oyuncu_al(hedef_uye.id, hedef_uye.display_name)
            
            all_time_nitelikler = []
            for nitelik in NITELIKLER.values():
                deger = oyuncu.get(nitelik['db'], 0)
                if deger > 0:
                    all_time_nitelikler = []
            for nitelik in NITELIKLER.values():
                deger = oyuncu.get(nitelik['db'], 0)
                if deger > 0:
                    all_time_nitelikler.append((nitelik['display'], deger))
            
            all_time_nitelikler.sort(key=lambda x: x[1], reverse=True)
            
            all_time_sira, all_time_toplam_oyuncu, all_time_toplam_stat = get_oyuncu_siralama(hedef_uye.id)
            
            if hedef_uye.id == ctx.author.id:
                title = f"{hedef_uye.mention} - All-Time İstatistikler"
            else:
                title = f"{self.display_name} - All-Time İstatistikler"
            
            embed = discord.Embed(title=title, color=0x0000FF)
            
            if all_time_nitelikler:
                stats_text = ""
                for i, (display, deger) in enumerate(all_time_nitelikler[:15]):
                    stats_text += f"📊 **{i+1}.** +{deger} {display}\n"
                
                embed.add_field(name="🎯 All-Time Toplam Statlar:", value=stats_text, inline=False)
                
                toplam_all_time = sum([deger for _, deger in all_time_nitelikler])
                embed.add_field(name="📈 Toplam Stat Sayısı:", value=f"**{toplam_all_time}**", inline=False)
                
                if all_time_sira:
                    sira_text = f"🏅 **{all_time_sira}. sırada** ({all_time_toplam_oyuncu} oyuncu arasında)"
                else:
                    sira_text = f"⏳ **Hesaplanıyor...** ({all_time_toplam_oyuncu} oyuncu arasında)"
                
                embed.add_field(name="🏆 All-Time Sıralama", value=sira_text, inline=False)
                
                embed.add_field(name="📊 All-Time Gelişim", 
                               value=f"✨ **{len(all_time_nitelikler)}** farklı stat türü\n🔥 **{toplam_all_time}** toplam stat", 
                               inline=False)
            else:
                embed.description = "📭 Henüz antrenman yapılmadı."
            
            embed.set_footer(text="Auren Support • All-Time İstatistikler")
            embed.timestamp = datetime.datetime.now()
            
            if hedef_uye.avatar:
                embed.set_thumbnail(url=hedef_uye.avatar.url)
            
            await interaction.response.edit_message(embed=embed, view=self)
    
    await ctx.send(embed=embed, view=StatView(hedef.id, display_name))

@bot.command()
async def haftalık(ctx):
    try:
        cursor = bot.db.cursor()
        cursor.execute("SELECT * FROM oyuncular")
        rows = cursor.fetchall()
        
        if not rows:
            await ctx.send("📭 Henüz antrenman yapan oyuncu yok!")
            return
        
        oyuncu_toplamlar = []
        for row in rows:
            columns = [desc[0] for desc in cursor.description]
            oyuncu = dict(zip(columns, row))
            
            toplam = 0
            for nitelik in NITELIKLER.values():
                toplam += oyuncu.get(nitelik['weekly'], 0)
            
            if toplam > 0:
                oyuncu_toplamlar.append((oyuncu['kullanici_adi'], toplam))
        
        oyuncu_toplamlar.sort(key=lambda x: x[1], reverse=True)
        oyuncu_toplamlar = oyuncu_toplamlar[:5]
        
        if not oyuncu_toplamlar:
            await ctx.send("📭 Bu hafta antrenman yapan oyuncu yok!")
            return
        
        embed = discord.Embed(title="🏆 Haftalık En Çok Başan Oyuncular", 
                             description="🔥 Bu haftanın en iyi eğitim yapan oyuncuları",
                             color=0xFFFF00)
        
        text = ""
        for i, (isim, puan) in enumerate(oyuncu_toplamlar):
            medal = "🥇" if i == 0 else "🥈" if i == 1 else "🥉" if i == 2 else f"#{i+1}"
            text += f"{medal} **{isim}** - {puan} puan\n"
        
        embed.add_field(name="🏆 Sıralama", value=text, inline=False)
        embed.timestamp = datetime.datetime.now()
        
        await ctx.send(embed=embed)
    except Exception as e:
        await ctx.send(f"❌ Hata: {e}")

@bot.command()
async def sırala(ctx):
    try:
        cursor = bot.db.cursor()
        cursor.execute("SELECT * FROM oyuncular")
        rows = cursor.fetchall()
        
        oyuncu_toplamlar = []
        for row in rows:
            columns = [desc[0] for desc in cursor.description]
            oyuncu = dict(zip(columns, row))
            
            toplam = 0
            for nitelik in NITELIKLER.values():
                toplam += oyuncu.get(nitelik['weekly'], 0)
            
            if toplam > 0:
                oyuncu_toplamlar.append((oyuncu['kullanici_adi'], toplam))
        
        oyuncu_toplamlar.sort(key=lambda x: x[1], reverse=True)
        oyuncu_toplamlar = oyuncu_toplamlar[:10]
        
        if not oyuncu_toplamlar:
            await ctx.send("📭 Henüz antrenman yapan oyuncu yok!")
            return
        
        embed = discord.Embed(title="🏆 Haftalık En Çok Nitelik Basan Oyuncular",
                             description="🔥 Buhaftanın en iyi eğitim yapan oyuncuları",
                             color=0x00FF00)
        
        text = ""
        for i, (isim, puan) in enumerate(oyuncu_toplamlar):
            text += f"**#{i+1}** **{isim}** - {puan} puan\n"
        
        embed.add_field(name="🏆 Sıralama", value=text, inline=False)
        embed.timestamp = datetime.datetime.now()
        
        await ctx.send(embed=embed)
    except Exception as e:
        await ctx.send(f"❌ Hata: {e}")

@bot.command()
async def penaltı(ctx):
    can_train, remaining = check_cooldown(ctx.author.id, penalti_cooldowns)
    if not can_train:
        dakika = remaining // 60
        saniye = remaining % 60
        await ctx.send(f"⏳ **Cooldown aktif!** {dakika} dakika {saniye} saniye sonra tekrar penaltı atabilirsin.")
        return
    
    sonuclar = ["⚽ Gol", "🧤 Kaleci", "❌ Aut", "🔄 Direk", "🛡️ Defans"]
    sonuc = random.choice(sonuclar)
    
    set_cooldown(ctx.author.id, penalti_cooldowns)
    
    embed = discord.Embed(
        title="🎯 Penaltı",
        description=f"**Sonuç: {sonuc}**\n⏳ Bir sonraki penaltı için {COOLDOWN_SAAT} saat beklemelisin.",
        color=0xFFFF00
    )
    embed.timestamp = datetime.datetime.now()
    
    await ctx.send(embed=embed)

@bot.event
async def on_message(message):
    if message.author.bot:
        return
    
    if message.content.lower().startswith("+1 "):
        nitelik_adi = message.content[3:].strip()
        
        nitelik = nitelik_bul(nitelik_adi)
        
        if not nitelik:
            await message.channel.send(f"❌ Geçersiz nitelik: `{nitelik_adi}`\n✅ Geçerli nitelikler için `.nitelikler` yazın.")
            return
        
        can_train, remaining = check_cooldown(message.author.id, cooldowns)
        if not can_train:
            dakika = remaining // 60
            saniye = remaining % 60
            await message.channel.send(f"⏳ **Cooldown aktif!** {dakika} dakika {saniye} saniye sonra tekrar deneyebilirsin.")
            return
        
        oyuncu = oyuncu_al(message.author.id, message.author.name)
        
        cursor = bot.db.cursor()
        mevcut_deger = oyuncu.get(nitelik['db'], 0)
        mevcut_haftalik = oyuncu.get(nitelik['weekly'], 0)
        
        if mevcut_haftalik >= MAX_DEGER:
            await message.add_reaction("⚠️")
            await message.channel.send(f"⚠️ **{nitelik['display']}** niteliği haftalıkta maksimuma ({MAX_DEGER}) ulaştı!")
            return
        
        yeni_haftalik = min(MAX_DEGER, mevcut_haftalik + 1)
        
        cursor.execute(f'''
            UPDATE oyuncular 
            SET {nitelik['weekly']} = ?
            WHERE discord_id = ?
        ''', (yeni_haftalik, str(message.author.id)))
        
        bot.db.commit()
        
        set_cooldown(message.author.id, cooldowns)
        
        await message.add_reaction("✅")
        await message.channel.send(f"✅ **{nitelik['display']}** niteliği **+1** arttı! Haftalık değer: **{yeni_haftalik}**\n⏳ Bir sonraki antrenman için {COOLDOWN_SAAT} saat beklemelisin.")
    
    await bot.process_commands(message)

# ====== TOKEN ve BAŞLATMA ======
TOKEN = "MTQwMTM0OTM1NjY2MDk4NTkxNw.GxQWM7._wzqeu7_W2T6SKkytbXKbT4XYZ8lpIdS-j6Rso"

async def baslat():
    """Bot'u VPN ile başlat"""
    print("\n🔒 VPN kontrolü yapılıyor...")
    
    # Discord API test
    try:
        connector = aiohttp.TCPConnector(ssl=False)
        timeout = aiohttp.ClientTimeout(total=30)
        
        async with aiohttp.ClientSession(connector=connector, timeout=timeout) as session:
            async with session.get('https://discord.com/api/v10/gateway') as response:
                if response.status == 200:
                    print("✅ VPN: Discord API erişilebilir")
                else:
                    print(f"❌ VPN: Discord API hatası (Status: {response.status})")
                    return
    except Exception as e:
        print(f"❌ VPN test hatası: {e}")
        print("⚠️  Lütfen VPN'in açık olduğundan emin olun")
        return
    
    print("\n🚀 Bot başlatılıyor...")
    
    try:
        # Özel connector - VPN için optimize
        connector = aiohttp.TCPConnector(
            ssl=False,
            limit=0,
            ttl_dns_cache=300,
            enable_cleanup_closed=True
        )
        
        # Bot session ayarları
        bot.http.connector = connector
        bot.http._session = aiohttp.ClientSession(
            connector=connector,
            timeout=aiohttp.ClientTimeout(total=60)
        )
        await bot.start(TOKEN)
        
    except discord.LoginFailure:
        print("\n❌ TOKEN HATASI!")
        print("🔑 Token geçersiz veya süresi dolmuş")
        
    except Exception as e:
        print(f"\n❌ Bot hatası: {type(e).__name__}: {e}")
        
    finally:
        if not bot.is_closed():
            await bot.close()
        print("\n🔴 Bot durduruldu")

if __name__ == "__main__":
    try:
        keep_alive()      # <<< BUNU BURAYA KOYUYORSUN 1. SATIR OLACAK
        asyncio.run(baslat())
    except KeyboardInterrupt:
        print("\n🛑 Kullanıcı tarafından durduruldu")
    except Exception as e:
        print(f"\n💀 Kritik hata: {e}")