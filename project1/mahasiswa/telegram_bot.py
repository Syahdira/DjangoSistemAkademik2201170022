import os, sys, django
from asgiref.sync import sync_to_async
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    ApplicationBuilder, CommandHandler,
    MessageHandler, CallbackQueryHandler,
    ContextTypes, filters
)

# =====================================================
# DJANGO SETUP
# =====================================================
sys.path.append("D:/FrameworkDjanggo/project1")
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "project1.settings")
django.setup()

from mahasiswa.models import Mahasiswa, Dosen, MataKuliah, Profile

# =====================================================
# KONFIGURASI BOT
# =====================================================
TOKEN = "8560616990:AAFQwVw8fi71bhxxrFgLsJflMFLJYDz1Km4"
ADMIN_ID = 6426439098

# =====================================================
# UTIL
# =====================================================
def escape_md(text):
    for c in r"_*[]()~`>#+-=|{}.!":
        text = text.replace(c, f"\\{c}")
    return text

def get_int(val, default=0):
    if not val:
        return default
    num = "".join(filter(str.isdigit, val))
    return int(num) if num else default

async def bot_is_active():
    p = await sync_to_async(lambda: Profile.objects.first())()
    return p.bot_telegram_aktif if p else False

def parse_block(block):
    data = {}
    for line in block.splitlines():
        if ":" in line:
            k, v = line.split(":", 1)
            data[k.strip().lower()] = v.strip()
    return data

# =====================================================
# FORMAT INPUT
# =====================================================
FMT_MHS = """🎓 INPUT MAHASISWA
Nama Lengkap :
NPM :
Email Institusi :
Nomor Whatsapp :
Program Studi :
Pendidikan Terakhir :
Tempat Lahir :
Tanggal Lahir :
Alamat Lengkap :
"""

FMT_DSN = """👨‍🏫 INPUT DOSEN
Nama Lengkap :
NIDN :
Email Institusi :
Nomor Whatsapp :
Homebase :
Alamat :
"""

FMT_MK = """📚 INPUT MATA KULIAH
Kode Mata Kuliah :
Nama Mata Kuliah :
Jumlah SKS :
Semester :
Dosen Pengampu Utama :
NPM Mahasiswa Pengambil :
"""

# =====================================================
# MENU UTAMA
# =====================================================
async def show_main_menu(chat_id, context):
    status = "🟢 AKTIF" if await bot_is_active() else "🔴 NONAKTIF"

    msg = (
        "🎛 *ACADEMIC COMMAND CENTER*\n"
        "━━━━━━━━━━━━━━━━━━━━━━━\n"
        "🏛 Sistem Informasi Akademik Terpadu\n\n"
        f"🔐 Status Sistem : *{status}*\n"
        "⚙️ Mode Akses     : *Administrator*\n\n"
        "📌 Silakan pilih modul pengelolaan data.\n"
        "_Sistem akan menolak data duplikat secara otomatis._"
    )

    kb = [
        [InlineKeyboardButton("🎓 Modul Mahasiswa", callback_data="menu_mhs")],
        [InlineKeyboardButton("👨‍🏫 Modul Dosen", callback_data="menu_dsn")],
        [InlineKeyboardButton("📚 Modul Mata Kuliah", callback_data="menu_mk")]
    ]

    await context.bot.send_message(
        chat_id,
        msg,
        parse_mode="Markdown",
        reply_markup=InlineKeyboardMarkup(kb)
    )

# =====================================================
# /START
# =====================================================
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != ADMIN_ID:
        return
    await show_main_menu(update.effective_chat.id, context)

# =====================================================
# BUTTON HANDLER
# =====================================================
async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()

    # ---------- SUBMENU ----------
    if q.data.startswith("menu_"):
        prefix = q.data.replace("menu_", "")
        kb = [
            [
                InlineKeyboardButton("➕ Input Tunggal", callback_data=f"{prefix}_single"),
                InlineKeyboardButton("📦 Input Massal", callback_data=f"{prefix}_bulk")
            ],
            [InlineKeyboardButton("⬅️ Kembali", callback_data="back_main")]
        ]

        await q.edit_message_text(
            "📂 *PILIH MODE INPUT DATA*\n"
            "━━━━━━━━━━━━━━━━━━━━━━━\n"
            "➕ Input Tunggal : 1 data\n"
            "📦 Input Massal : banyak data",
            parse_mode="Markdown",
            reply_markup=InlineKeyboardMarkup(kb)
        )
        return

    if q.data == "back_main":
        await show_main_menu(q.message.chat_id, context)
        return

    # ---------- FORMAT ----------
    forms = {
        "mhs_single": FMT_MHS,
        "mhs_bulk": FMT_MHS + "\n===\n" + FMT_MHS,
        "dsn_single": FMT_DSN,
        "dsn_bulk": FMT_DSN + "\n===\n" + FMT_DSN,
        "mk_single": FMT_MK,
        "mk_bulk": FMT_MK + "\n===\n" + FMT_MK,
    }

    await context.bot.send_message(
        q.message.chat_id,
        "📥 *MODE INPUT DIAKTIFKAN*\n"
        "━━━━━━━━━━━━━━━━━━━━━━━\n"
        "✍️ Isi format berikut.\n"
        "📦 *Massal:* pisahkan dengan `===`\n\n"
        f"```{forms[q.data]}```",
        parse_mode="Markdown"
    )

# =====================================================
# ENGINE INPUT DATA
# =====================================================
async def handle_input(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != ADMIN_ID:
        return

    if not await bot_is_active():
        await update.message.reply_text(
            "🔒 *AKSES DITUTUP*\nInput dikunci dari Website.",
            parse_mode="Markdown"
        )
        return

    blocks = [b.strip() for b in update.message.text.split("===") if b.strip()]
    sukses, gagal = [], []

    for block in blocks:
        data = parse_block(block)

        try:
            # MAHASISWA
            if "npm" in data:
                if await sync_to_async(Mahasiswa.objects.filter(npm=data["npm"]).exists)():
                    gagal.append(f"🎓 {data['npm']} (SUDAH ADA)")
                    continue

                await sync_to_async(Mahasiswa.objects.create)(
                    npm=data["npm"],
                    nama=data.get("nama lengkap",""),
                    email=data.get("email institusi",""),
                    whatsapp=data.get("nomor whatsapp",""),
                    jurusan=data.get("program studi",""),
                    pendidikan_terakhir=data.get("pendidikan terakhir",""),
                    tempat_lahir=data.get("tempat lahir",""),
                    tanggal_lahir=data.get("tanggal lahir") or None,
                    alamat=data.get("alamat lengkap","")
                )
                sukses.append(f"🎓 {data['npm']}")

            # DOSEN
            elif "nidn" in data:
                if await sync_to_async(Dosen.objects.filter(nidn=data["nidn"]).exists)():
                    gagal.append(f"👨‍🏫 {data['nidn']} (SUDAH ADA)")
                    continue

                await sync_to_async(Dosen.objects.create)(
                    nidn=data["nidn"],
                    nama=data.get("nama lengkap",""),
                    email=data.get("email institusi",""),
                    nohp=data.get("nomor whatsapp",""),
                    homebase=data.get("homebase",""),
                    alamat=data.get("alamat","")
                )
                sukses.append(f"👨‍🏫 {data['nidn']}")

            # MATA KULIAH
            elif "kode mata kuliah" in data:
                if await sync_to_async(
                    MataKuliah.objects.filter(kode_mk=data["kode mata kuliah"]).exists
                )():
                    gagal.append(f"📚 {data['kode mata kuliah']} (SUDAH ADA)")
                    continue

                dosen = await sync_to_async(
                    lambda: Dosen.objects.filter(
                        nama__icontains=data.get("dosen pengampu utama","")
                    ).first()
                )()

                if not dosen:
                    gagal.append(f"📚 {data['kode mata kuliah']} (DOSEN TIDAK ADA)")
                    continue

                mk = await sync_to_async(MataKuliah.objects.create)(
                    kode_mk=data["kode mata kuliah"],
                    nama_mk=data.get("nama mata kuliah",""),
                    sks=get_int(data.get("jumlah sks"),2),
                    semester=get_int(data.get("semester"),1),
                    dosen_mk=dosen
                )

                if "npm mahasiswa pengambil" in data:
                    npm_list = data["npm mahasiswa pengambil"].replace(" ","").split(",")
                    mhs = await sync_to_async(
                        lambda: list(Mahasiswa.objects.filter(npm__in=npm_list))
                    )()
                    await sync_to_async(mk.mhs_mk.set)(mhs)

                sukses.append(f"📚 {data['kode mata kuliah']}")

        except Exception as e:
            gagal.append(str(e))

    hasil = (
        "📊 *LAPORAN SISTEM INPUT*\n"
        "━━━━━━━━━━━━━━━━━━━━━━\n"
        f"✅ Data Tersimpan : {len(sukses)}\n"
        f"❌ Data Ditolak  : {len(gagal)}\n\n"
    )

    if sukses:
        hasil += "🟢 *BERHASIL:*\n" + "\n".join(sukses) + "\n\n"
    if gagal:
        hasil += "🔴 *DITOLAK:*\n" + "\n".join(gagal)

    await update.message.reply_text(
        escape_md(hasil),
        parse_mode="MarkdownV2"
    )

    await show_main_menu(update.effective_chat.id, context)

# =====================================================
# RUN BOT
# =====================================================
if __name__ == "__main__":
    app = ApplicationBuilder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(button_handler))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_input))

    print("🚀 BOT TELEGRAM AKADEMIK AKTIF")
    app.run_polling()
