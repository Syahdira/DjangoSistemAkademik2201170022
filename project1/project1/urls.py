from django.contrib import admin
from django.urls import path, include
from AppMahasiswa import views
from django.conf import settings # Diperlukan untuk mengakses konfigurasi MEDIA
from django.conf.urls.static import static # Diperlukan untuk melayani file gambar

urlpatterns = [
    # Rute ke Panel Admin Django
    path('admin/', admin.site.urls),
    
    # Menghubungkan ke file urls.py milik aplikasi mahasiswa
    path('mahasiswa/', include('mahasiswa.urls')),
    
    # Halaman Utama (Welcome Page)
    path('', views.index, name='index'),
]

# Konfigurasi agar file media (foto profil) bisa diakses di browser
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)