from django.db.models.signals import post_save, post_delete
from django.dispatch import receiver
from django.core.mail import send_mail
from django.conf import settings
from django.contrib.auth.models import User
from .models import Mahasiswa, Dosen, MataKuliah, Profile
import requests # Tambahkan import ini untuk mengirim ke Telegram via API

def kirim_ke_telegram(pesan):
    """Fungsi pembantu untuk mengirim notifikasi langsung ke Telegram Admin"""
    token = '8560616990:AAFQwVw8fi71bhxxrFgLsJflMFLJYDz1Km4'
    admin_id = '6426439098'
    url = f"https://api.telegram.org/bot{token}/sendMessage"
    payload = {'chat_id': admin_id, 'text': pesan, 'parse_mode': 'Markdown'}
    try:
        requests.post(url, data=payload)
    except Exception as e:
        print(f">>> TELEGRAM ERROR: {e}")

def kirim_notifikasi_email(aksi, model_name, instance):
    # 1. Ambil profil admin pertama untuk cek status tombol
    profile = Profile.objects.first()
    is_notif_aktif = getattr(profile, 'notifikasi_email', False)
    
    # 2. Jika tombol MATI, hentikan semua (Email & Telegram)
    if not is_notif_aktif:
        print(">>> NOTIFIKASI DIABAIKAN: Status Admin sedang OFFLINE.")
        return

    # 3. Logika Kirim Email
    admins = User.objects.filter(is_superuser=True).exclude(email='')
    subject = f'Notifikasi Sistem UPGRISBA: {aksi} Data {model_name}'
    message = (
        f'Halo Admin,\n\n'
        f'Aksi: {aksi}\n'
        f'Tabel: {model_name}\n'
        f'Data: {str(instance)}\n\n'
        f'Laporan ini dikirim otomatis oleh server.'
    )

    if admins.exists():
        recipient_list = [admin.email for admin in admins]
        try:
            send_mail(subject, message, settings.EMAIL_HOST_USER, recipient_list, fail_silently=False)
            print(f">>> EMAIL BERHASIL: Terkirim ke {recipient_list}")
        except Exception as e:
            print(f">>> EMAIL GAGAL: {e}")

    # 4. Logika Kirim Telegram (Otomatis saat Tambah/Hapus di Web)
    pesan_telegram = (
        f"📢 *NOTIFIKASI SISTEM*\n"
        f"━━━━━━━━━━━━━━━\n"
        f"🔔 *Aksi:* {aksi}\n"
        f"📂 *Tabel:* {model_name}\n"
        f"📝 *Data:* {str(instance)}"
    )
    kirim_ke_telegram(pesan_telegram)

# --- RE-REGISTER SIGNALS ---
@receiver(post_save, sender=Mahasiswa)
@receiver(post_save, sender=Dosen)
@receiver(post_save, sender=MataKuliah)
def notif_save(sender, instance, created, **kwargs):
    aksi = "PENAMBAHAN" if created else "PERUBAHAN"
    kirim_notifikasi_email(aksi, sender.__name__, instance)

@receiver(post_delete, sender=Mahasiswa)
@receiver(post_delete, sender=Dosen)
@receiver(post_delete, sender=MataKuliah)
def notif_delete(sender, instance, **kwargs):
    kirim_notifikasi_email("PENGHAPUSAN", sender.__name__, instance)