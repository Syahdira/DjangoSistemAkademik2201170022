from django.shortcuts import render

def index(request):
    """Menampilkan halaman landing page selamat datang yang modern"""
    return render(request, 'mahasiswa/welcome.html')