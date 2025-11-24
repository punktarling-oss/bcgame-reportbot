import logging
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
import pandas as pd
import os
from datetime import datetime, timedelta
import matplotlib.pyplot as plt
import io

# Setup logging
logging.basicConfig(format='%(asctime)s - %(name)s - %(levelname)s - %(message)s', level=logging.INFO)
logger = logging.getLogger(__name__)

# File untuk menyimpan data
DATA_FILE = "bcgame_data.csv"

# Inisialisasi file CSV jika belum ada
def init_data_file():
    if not os.path.exists(DATA_FILE):
        df = pd.DataFrame(columns=['Tanggal', 'Tipe', 'Jumlah', 'Keterangan', 'Timestamp'])
        df.to_csv(DATA_FILE, index=False)

# Token bot dari @BotFather
BOT_TOKEN = "8269521200:AAF0tTQzDtSSaNCbie7WJPbIfAWgvqB-01Q"

# Command handlers
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🎰 **BC.Game Finance Tracker**\n\n"
        "**Perintah yang tersedia:**\n"
        "/deposit [jumlah] [keterangan] - Catat deposit\n"
        "/withdraw [jumlah] [keterangan] - Catat withdraw\n"
        "/saldo - Lihat saldo & profit/loss\n"
        "/statistik - Lihat statistik lengkap\n"
        "/harian - Statistik harian\n"
        "/mingguan - Statistik mingguan\n"
        "/bulanan - Statistik bulanan\n"
        "/alltime - Statistik all time\n"
        "/help - Tampilkan bantuan"
    )

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "📋 **Cara menggunakan:**\n\n"
        "**Contoh pencatatan:**\n"
        "/deposit 500000 Deposit via TRC20\n"
        "/withdraw 300000 WD sukses\n\n"
        "**Format:** /command jumlah keterangan\n\n"
        "**Fitur Statistik:**\n"
        "- Profit/Loss harian, mingguan, bulanan\n"
        "- Total deposit & withdraw\n"
        "- ROI (Return on Investment)\n"
        "- Grafik trend"
    )

async def catat_deposit(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if len(context.args) < 2:
        await update.message.reply_text("Format salah. Gunakan: /deposit [jumlah] [keterangan]")
        return
    
    try:
        jumlah = float(context.args[0])
        keterangan = " ".join(context.args[1:])
        
        # Simpan ke CSV
        new_data = {
            'Tanggal': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            'Tipe': 'Deposit',
            'Jumlah': jumlah,
            'Keterangan': keterangan,
            'Timestamp': datetime.now().timestamp()
        }
        
        df = pd.read_csv(DATA_FILE)
        df = pd.concat([df, pd.DataFrame([new_data])], ignore_index=True)
        df.to_csv(DATA_FILE, index=False)
        
        await update.message.reply_text(
            f"✅ **Deposit berhasil dicatat:**\n"
            f"💰 **Jumlah:** Rp {jumlah:,.0f}\n"
            f"📝 **Keterangan:** {keterangan}\n"
            f"📅 **Tanggal:** {new_data['Tanggal']}"
        )
        
    except ValueError:
        await update.message.reply_text("❌ Jumlah harus angka!")

async def catat_withdraw(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if len(context.args) < 2:
        await update.message.reply_text("Format salah. Gunakan: /withdraw [jumlah] [keterangan]")
        return
    
    try:
        jumlah = float(context.args[0])
        keterangan = " ".join(context.args[1:])
        
        # Simpan ke CSV
        new_data = {
            'Tanggal': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            'Tipe': 'Withdraw',
            'Jumlah': jumlah,
            'Keterangan': keterangan,
            'Timestamp': datetime.now().timestamp()
        }
        
        df = pd.read_csv(DATA_FILE)
        df = pd.concat([df, pd.DataFrame([new_data])], ignore_index=True)
        df.to_csv(DATA_FILE, index=False)
        
        await update.message.reply_text(
            f"✅ **Withdraw berhasil dicatat:**\n"
            f"💸 **Jumlah:** Rp {jumlah:,.0f}\n"
            f"📝 **Keterangan:** {keterangan}\n"
            f"📅 **Tanggal:** {new_data['Tanggal']}"
        )
        
    except ValueError:
        await update.message.reply_text("❌ Jumlah harus angka!")

async def cek_saldo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        df = pd.read_csv(DATA_FILE)
        if df.empty:
            await update.message.reply_text("📊 Belum ada transaksi yang dicatat")
            return
        
        total_deposit = df[df['Tipe'] == 'Deposit']['Jumlah'].sum()
        total_withdraw = df[df['Tipe'] == 'Withdraw']['Jumlah'].sum()
        profit_loss = total_withdraw - total_deposit
        roi = (profit_loss / total_deposit * 100) if total_deposit > 0 else 0
        
        status = "🟢 PROFIT" if profit_loss > 0 else "🔴 LOSS" if profit_loss < 0 else "⚪ BREAKEVEN"
        
        await update.message.reply_text(
            f"💰 **BC.Game Financial Summary**\n\n"
            f"📈 **Total Deposit:** Rp {total_deposit:,.0f}\n"
            f"📉 **Total Withdraw:** Rp {total_withdraw:,.0f}\n"
            f"💹 **Profit/Loss:** Rp {profit_loss:,.0f}\n"
            f"📊 **ROI:** {roi:+.1f}%\n"
            f"🎯 **Status:** {status}\n\n"
            f"🔄 **Net Balance:** Rp {profit_loss:,.0f}"
        )
        
    except Exception as e:
        await update.message.reply_text(f"❌ Error membaca data: {str(e)}")

def calculate_statistics(df, period_name, days=None):
    if df.empty:
        return None
    
    if days:
        cutoff_date = datetime.now() - timedelta(days=days)
        cutoff_timestamp = cutoff_date.timestamp()
        period_df = df[df['Timestamp'] >= cutoff_timestamp]
    else:
        period_df = df
    
    if period_df.empty:
        return None
    
    total_deposit = period_df[period_df['Tipe'] == 'Deposit']['Jumlah'].sum()
    total_withdraw = period_df[period_df['Tipe'] == 'Withdraw']['Jumlah'].sum()
    profit_loss = total_withdraw - total_deposit
    roi = (profit_loss / total_deposit * 100) if total_deposit > 0 else 0
    
    return {
        'period': period_name,
        'deposit': total_deposit,
        'withdraw': total_withdraw,
        'profit_loss': profit_loss,
        'roi': roi,
        'transactions': len(period_df)
    }

async def statistik_lengkap(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        df = pd.read_csv(DATA_FILE)
        if df.empty:
            await update.message.reply_text("📊 Belum ada transaksi yang dicatat")
            return
        
        # Calculate statistics for different periods
        periods = [
            calculate_statistics(df, "Hari Ini", 1),
            calculate_statistics(df, "7 Hari", 7),
            calculate_statistics(df, "30 Hari", 30),
            calculate_statistics(df, "All Time", None)
        ]
        
        # Filter out None values
        periods = [p for p in periods if p is not None]
        
        message = "📊 **STATISTIK LENGKAP BC.Game**\n\n"
        
        for stats in periods:
            status = "🟢" if stats['profit_loss'] > 0 else "🔴" if stats['profit_loss'] < 0 else "⚪"
            message += (
                f"**{stats['period']}** {status}\n"
                f"Deposit: Rp {stats['deposit']:,.0f}\n"
                f"Withdraw: Rp {stats['withdraw']:,.0f}\n"
                f"P/L: Rp {stats['profit_loss']:,.0f}\n"
                f"ROI: {stats['roi']:+.1f}%\n"
                f"Transaksi: {stats['transactions']}\n\n"
            )
        
        await update.message.reply_text(message)
        
    except Exception as e:
        await update.message.reply_text(f"❌ Error: {str(e)}")

async def statistik_harian(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await generate_period_statistics(update, "Hari Ini", 1)

async def statistik_mingguan(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await generate_period_statistics(update, "7 Hari Terakhir", 7)

async def statistik_bulanan(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await generate_period_statistics(update, "30 Hari Terakhir", 30)

async def statistik_alltime(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await generate_period_statistics(update, "All Time", None)

async def generate_period_statistics(update: Update, period_name, days):
    try:
        df = pd.read_csv(DATA_FILE)
        if df.empty:
            await update.message.reply_text("📊 Belum ada transaksi yang dicatat")
            return
        
        stats = calculate_statistics(df, period_name, days)
        if not stats:
            await update.message.reply_text(f"📊 Tidak ada transaksi untuk periode {period_name}")
            return
        
        status = "🟢 PROFIT" if stats['profit_loss'] > 0 else "🔴 LOSS" if stats['profit_loss'] < 0 else "⚪ BREAKEVEN"
        
        await update.message.reply_text(
            f"📊 **STATISTIK {period_name.upper()}**\n\n"
            f"💰 **Total Deposit:** Rp {stats['deposit']:,.0f}\n"
            f"💸 **Total Withdraw:** Rp {stats['withdraw']:,.0f}\n"
            f"💹 **Profit/Loss:** Rp {stats['profit_loss']:,.0f}\n"
            f"📈 **ROI:** {stats['roi']:+.1f}%\n"
            f"🎯 **Status:** {status}\n"
            f"🔢 **Jumlah Transaksi:** {stats['transactions']}\n\n"
            f"🔄 **Net:** Rp {stats['profit_loss']:,.0f}"
        )
        
    except Exception as e:
        await update.message.reply_text(f"❌ Error: {str(e)}")

def main():
    # Inisialisasi file data
    init_data_file()
    
    # Buat application
    application = Application.builder().token(BOT_TOKEN).build()
    
    # Command handlers
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(CommandHandler("deposit", catat_deposit))
    application.add_handler(CommandHandler("withdraw", catat_withdraw))
    application.add_handler(CommandHandler("saldo", cek_saldo))
    application.add_handler(CommandHandler("statistik", statistik_lengkap))
    application.add_handler(CommandHandler("harian", statistik_harian))
    application.add_handler(CommandHandler("mingguan", statistik_mingguan))
    application.add_handler(CommandHandler("bulanan", statistik_bulanan))
    application.add_handler(CommandHandler("alltime", statistik_alltime))
    
    # Start bot
    print("🤖 BC.Game Finance Bot sedang berjalan...")
    application.run_polling()

if __name__ == '__main__':
    main()