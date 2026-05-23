
import json
from datetime import datetime
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes

TOKEN = "MASUKKAN_TOKEN_BOT_KAMU"

# =========================
# HARGA JUAL MENU
# =========================
MENU = {
    "barista": {
        "harga": 18000,
        "modal": 7500
    },
    "americano": {
        "harga": 12000,
        "modal": 4000
    },
    "latte": {
        "harga": 20000,
        "modal": 9000
    }
}

DATA_FILE = "penjualan.json"


def load_data():
    try:
        with open(DATA_FILE, "r") as f:
            return json.load(f)
    except:
        return {}


def save_data(data):
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=4)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    teks = """
☕ Bot Cafe Aktif

Perintah:
 /jual <menu> <jumlah>
 Contoh:
 /jual barista 5

 /laporan
 Untuk melihat laporan hari ini

Menu tersedia:
- barista
- americano
- latte
"""
    await update.message.reply_text(teks)


async def jual(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        menu = context.args[0].lower()
        jumlah = int(context.args[1])

        if menu not in MENU:
            await update.message.reply_text("Menu tidak ditemukan.")
            return

        hari = datetime.now().strftime("%Y-%m-%d")

        data = load_data()

        if hari not in data:
            data[hari] = {
                "omzet": 0,
                "modal": 0,
                "laba": 0,
                "detail": {}
            }

        harga = MENU[menu]["harga"]
        modal = MENU[menu]["modal"]

        omzet = harga * jumlah
        total_modal = modal * jumlah
        laba = omzet - total_modal

        data[hari]["omzet"] += omzet
        data[hari]["modal"] += total_modal
        data[hari]["laba"] += laba

        if menu not in data[hari]["detail"]:
            data[hari]["detail"][menu] = 0

        data[hari]["detail"][menu] += jumlah

        save_data(data)

        await update.message.reply_text(
            f"""
✅ Penjualan disimpan

Menu: {menu}
Jumlah: {jumlah}

Omzet: Rp{omzet:,}
Modal: Rp{total_modal:,}
Laba: Rp{laba:,}
"""
        )

    except:
        await update.message.reply_text(
            "Format salah. Contoh:\n/jual barista 5"
        )


async def laporan(update: Update, context: ContextTypes.DEFAULT_TYPE):
    hari = datetime.now().strftime("%Y-%m-%d")

    data = load_data()

    if hari not in data:
        await update.message.reply_text("Belum ada penjualan hari ini.")
        return

    laporan_hari = data[hari]

    detail = ""
    for menu, jumlah in laporan_hari["detail"].items():
        detail += f"- {menu}: {jumlah} cup\n"

    teks = f"""
📊 Laporan Hari Ini ({hari})

{detail}

Omzet: Rp{laporan_hari["omzet"]:,}
Modal: Rp{laporan_hari["modal"]:,}
Laba Kotor: Rp{laporan_hari["laba"]:,}
"""

    await update.message.reply_text(teks)


app = ApplicationBuilder().token(TOKEN).build()

app.add_handler(CommandHandler("start", start))
app.add_handler(CommandHandler("jual", jual))
app.add_handler(CommandHandler("laporan", laporan))

print("Bot berjalan...")
app.run_polling()
