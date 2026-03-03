import os
import random
from datetime import datetime, time

import discord
from discord.ext import commands, tasks
from dotenv import load_dotenv

load_dotenv()
TOKEN = os.getenv("Discord tokenimizi buraya aktarıyoruz.")

DAILY_TIPS = [
    "Bugün tek kullanımlık ürünleri azalt: matara/termos kullan.",
    "Market poşeti yerine bez çanta kullan.",
    "Duş süreni 2 dk kısalt: su ve enerji tasarrufu.",
    "Çöpleri ayır: plastik/kağıt/cam/metal geri dönüşüme.",
    "Toplu taşıma/araç paylaşımı ile karbonu azalt.",
    "E-atıkları (pil, kablo) özel toplama noktalarına ver.",
    "Gıda israfını azalt: bu hafta menü planı yap.",
    "Kıyafet alırken ‘az ve kaliteli’ yaklaşımı dene.",
]

GUIDE = {
    "plastik": [
        "Tek kullanımlık şişe yerine matara kullan.",
        "Market alışverişinde file/bez çanta taşı.",
        "Paketli ürün yerine açık/az ambalajlı ürün seç.",
        "Evde pipet/çatal-bıçak gibi tek kullanımlıkları azalt."
    ],
    "gıda": [
        "Alışverişten önce liste yap; ihtiyacın kadar al.",
        "Artan yemekleri porsiyonlayıp dondur.",
        "Son tüketim tarihlerini düzenli kontrol et.",
        "Sebze-meyve kabuklarını uygun şekilde değerlendirmeyi dene."
    ],
    "enerji": [
        "Kullanmadığın cihazların fişini çek veya anahtarlı priz kullan.",
        "LED ampule geç.",
        "Çamaşırı düşük ısıda yıka, mümkünse tam dolu çalıştır.",
        "Isı kaybı için pencere/kapı sızdırmazlığını kontrol et."
    ],
    "su": [
        "Diş fırçalarken musluğu kapat.",
        "Tasarruflu duş başlığı kullan.",
        "Bulaşık/çamaşırı tam doluyken çalıştır.",
        "Damlatan muslukları hemen tamir et."
    ],
    "alışveriş": [
        "İhtiyaç dışı alışverişi 24 saat kuralıyla ertele.",
        "İkinci el/yenilenmiş ürünleri değerlendir.",
        "Uzun ömürlü ürünleri tercih et.",
        "Kargo siparişlerini birleştirerek ambalajı azalt."
    ]
}

QUIZ_QUESTIONS = [
    {
        "q": "En sık karşılaşılan geri dönüştürülebilir atıklardan biri hangisidir?",
        "options": ["Cam şişe", "Kirli peçete", "Yağlı pizza kutusu", "Islak mendil"],
        "answer_index": 0
    },
    {
        "q": "Gıda israfını azaltmak için en etkili alışkanlıklardan biri hangisidir?",
        "options": ["Büyük paket almak", "Listeyle alışveriş yapmak", "Sık sık dışarıda yemek", "Buzdolabını çok doldurmak"],
        "answer_index": 1
    },
    {
        "q": "Enerji tasarrufu için en doğru seçenek hangisidir?",
        "options": ["LED ampul kullanmak", "Cihazları beklemede bırakmak", "Yüksek ısıda yıkamak", "Kapıları açık bırakmak"],
        "answer_index": 0
    },
]

intents = discord.Intents.default()
intents.message_content = True

bot = commands.Bot(command_prefix='!', intents=intents)

scores = {}
last_quiz = {}
daily_channel_id = None

def format_list(items):
    return "\n".join([f"{x}" for x in items])

@bot.event
async def on_ready():
    print(f"{bot.user} olarak giriş yaptı.")
    daily_tip_task.start()
    
@tasks.loop(time=time(9, 0))
async def daily_tip_task():
    global daily_channel_id
    if not daily_channel_id:
        return
    channel = bot.get_channel(daily_channel_id)
    if not channel:
        return
    
    tip = random.choice(DAILY_TIPS)
    today = datetime.now().strftime("%d.%m.%Y")
    await channel.send(f"Günlük Eco İpucu ({today})**\n{tip}")

@bot.command()
async def tip(ctx):
    await ctx.send(f"{random.choice(DAILY_TIPS)}")

@bot.command()
async def rehber(ctx, konu: str=None):
    if not konu:
        konular = ", ".join(GUIDE.keys())
        await ctx.send(f"Kullanım : '!rehber <konu>'\nMevcut konular: **{konular}**")
        return
    
    konu = konu.lower().strip()
    if konu not in GUIDE:
        konular = ", ".join(GUIDE.keys())
        await ctx.send(f"Bu konu yok. Mevcut konular : **{konular}**")
        return
    await ctx.send(f" **{konu.upper()} Rehberi**\n{format_list(GUIDE[konu])}")

@bot.command()
async def quiz(ctx):
    q_index = random.randrange(len(QUIZ_QUESTIONS))
    q = QUIZ_QUESTIONS[q_index]
    letters = ["A", "B", "C", "D"]
    options_text = "\n".join([f"{letters[i]}) {opt}" for i, opt in enumerate(q["options"])])

    last_quiz[ctx.author.id] = q_index

    await ctx.send(
        f" **Soru:** {q['q']}\n{options_text}\n\n"
        "Cevapla: `!cevap A`"
    )

@bot.command()
async def cevap(ctx, choice: str = None):
    if not choice:
        await ctx.send("Kullanım: `!cevap A` (A/B/C/D)")
        return

    choice = choice.upper().strip()
    letters = ["A", "B", "C", "D"]
    if choice not in letters:
        await ctx.send("Lütfen A/B/C/D şeklinde cevap ver.")
        return

    if ctx.author.id not in last_quiz:
        await ctx.send("Önce `!quiz` yazıp soru al.")
        return

    q = QUIZ_QUESTIONS[last_quiz[ctx.author.id]]
    correct_letter = letters[q["answer_index"]]

    if choice == correct_letter:
        scores[ctx.author.id] = scores.get(ctx.author.id, 0) + 1
        await ctx.send(f" Doğru! Skorun: **{scores[ctx.author.id]}**")
    else:
        await ctx.send(f" Yanlış. Doğru cevap: **{correct_letter}**")


    last_quiz.pop(ctx.author.id, None)

@bot.command()
async def score(ctx):
    await ctx.send(f" Skorun: **{scores.get(ctx.author.id, 0)}**")

@bot.command()
@commands.has_permissions(administrator=True)
async def setdaily(ctx):
    global daily_channel_id
    daily_channel_id = ctx.channel.id
    await ctx.send(
        f" Günlük ipuçları bu kanala ayarlandı: <#{ctx.channel.id}>\n"
        "Bot açık kaldığı sürece her gün 09:00'da mesaj atacağım."
    )

@setdaily.error
async def setdaily_error(ctx, error):
    if isinstance(error, commands.MissingPermissions):
        await ctx.send("Bu komut için **yönetici** yetkisi gerekiyor.")

if __name__ == "__main__":
    if not TOKEN:
        raise RuntimeError("DISCORD_TOKEN bulunamadı. .env dosyasına DISCORD_TOKEN=... ekle.")
    bot.run(TOKEN)