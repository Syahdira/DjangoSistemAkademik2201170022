from django.contrib import admin
from .models import Mahasiswa, Dosen, MataKuliah, Profile # Tambahkan Profile di sini

# --- Admin untuk Profile (Foto Admin) ---
@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    """Mengelola data foto profil admin"""
    list_display = ('id', 'user', 'foto')
    search_fields = ('user__username', 'user__email')

# --- Admin untuk Mahasiswa ---
@admin.register(Mahasiswa)
class MahasiswaAdmin(admin.ModelAdmin):
    list_display = ('id', 'nama', 'npm', 'email', 'whatsapp', 'jurusan', 'pendidikan_terakhir')
    search_fields = ('nama', 'npm', 'email', 'jurusan')
    list_filter = ('pendidikan_terakhir', 'jurusan')
    ordering = ('nama',)

# --- Admin untuk Dosen ---
@admin.register(Dosen)
class DosenAdmin(admin.ModelAdmin):
    list_display = ('id', 'nama', 'nidn', 'email', 'nohp', 'homebase')
    search_fields = ('nama', 'nidn', 'email', 'homebase')
    list_filter = ('homebase',)
    ordering = ('nama',)

# --- Admin untuk Mata Kuliah ---
@admin.register(MataKuliah)
class MataKuliahAdmin(admin.ModelAdmin):
    list_display = ('id', 'kode_mk', 'nama_mk', 'sks', 'semester', 'dosen_mk')
    search_fields = ('nama_mk', 'kode_mk', 'dosen_mk__nama') 
    list_filter = ('semester', 'sks')
    ordering = ('semester', 'nama_mk')