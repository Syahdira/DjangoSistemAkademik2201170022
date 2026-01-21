from django.urls import path
from . import views

urlpatterns = [
    # ==========================================
    # 1. RUTE LANDING, LOGIN & DASHBOARD
    # ==========================================
    # Halaman Selamat Datang (Welcome)
    path('', views.index, name='index'), 
    
    # Halaman Login Khusus Mahasiswa/Dosen
    path('login/', views.login_mahasiswa, name='login'), 
    
    # Dashboard Utama (Logika views akan membagi akses Admin/Mhs)
    path('dashboard/', views.dashboard_view, name='dashboard'), 
    
    # Pengaturan Profil
    path('pengaturan/', views.pengaturan_view, name='pengaturan'),
    path('update-notifikasi/', views.update_notifikasi, name='update_notifikasi'),
    path('pengaturan/update-bot/', views.update_bot_status, name='update_bot_status'),
    path('profil-saya/', views.profil_saya, name='profil_saya'),

    # ==========================================
    # 2. RUTE MAHASISWA
    # ==========================================
    path('mahasiswa/list/', views.daftar_mahasiswa, name='list_mahasiswa'),
    path('mahasiswa/input/', views.input_mahasiswa, name='input_mahasiswa'),
    path('mahasiswa/edit/<int:id>/', views.edit_mahasiswa, name='edit_mahasiswa'),
    path('mahasiswa/hapus/<int:id>/', views.hapus_mahasiswa, name='hapus_mahasiswa'),
    path('mahasiswa/cetak/<int:id>/', views.cetak_kartu_mahasiswa, name='cetak_kartu_mahasiswa'),
    path('mahasiswa/detail/<int:id>/', views.detail_mahasiswa, name='detail_mahasiswa'),
    
    # ==========================================
    # 3. RUTE DOSEN
    # ==========================================
    path('dosen/daftar/', views.daftar_dosen, name='daftar_dosen'),
    path('dosen/input/', views.input_dosen, name='input_dosen'),
    path('dosen/edit/<int:id>/', views.edit_dosen, name='edit_dosen'),
    path('dosen/hapus/<int:id>/', views.hapus_dosen, name='hapus_dosen'),
    path('dosen/cetak/<int:id>/', views.cetak_kartu_dosen, name='cetak_kartu_dosen'),
    path('dosen/detail/<int:id>/', views.detail_dosen, name='detail_dosen'),
    
    # TAMBAHAN: Rute khusus dosen melihat mata kuliah yang diampunya sendiri
    path('dosen/mata-kuliah/', views.mata_kuliah_dosen, name='mata_kuliah_dosen'),

    # ==========================================
    # 4. RUTE MATA KULIAH & ABSENSI
    # ==========================================
    path('matakuliah/daftar/', views.daftar_matakuliah, name='daftar_matakuliah'),
    path('matakuliah/input/', views.input_matakuliah, name='input_matakuliah'),
    path('matakuliah/edit/<int:id>/', views.edit_matakuliah, name='edit_matakuliah'),
    path('matakuliah/hapus/<int:id>/', views.hapus_matakuliah, name='hapus_matakuliah'),
    path('matakuliah/absen/<int:mk_id>/', views.absen_mahasiswa, name='absen_mahasiswa'),
    path('matakuliah/ekspor-word/<int:mk_id>/', views.ekspor_absen_word, name='ekspor_absen_word'),

    # ==========================================
    # 5. UTILITY, MAINTENANCE & AI (DIPERBARUI)
    # ==========================================
    path('maintenance/reset/', views.reset_database, name='reset_database'),
    path('utility/import-excel/', views.import_excel_view, name='import_excel'),
    path('utility/export-excel/', views.export_excel, name='export_excel'),
    
    # Tambahan Pusat Ekspor & AI Gemini
    path('pengaturan/ekspor/', views.ekspor_data_pusat, name='ekspor_data_pusat'),
    path('asisten-ai/', views.asisten_ai, name='asisten_ai'),
    path('tanya-ai/', views.tanya_ai, name='tanya_ai'),
    
    # PERBAIKAN: Menggunakan fungsi logout kustom agar tujuan redirect berbeda antara Admin & Mhs
    path('logout/', views.logout_spesifik, name='logout'),
]