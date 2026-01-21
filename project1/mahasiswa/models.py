from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone

# --- DATA PILIHAN (CHOICES) ---
PENDIDIKAN_CHOICES = [
    ('SD', 'SD'), ('SMP', 'SMP'), ('SMA', 'SMA/SMK'),
    ('D3', 'D3'), ('S1', 'S1'), ('S2', 'S2'), ('S3', 'S3'), ('Lainnya', 'Lainnya'),
]

JURUSAN_CHOICES = [
    ('Pendidikan Biologi', 'Pendidikan Biologi'), ('Pendidikan Sejarah', 'Pendidikan Sejarah'),
    ('Pendidikan Geografi', 'Pendidikan Geografi'), ('Pendidikan Bahasa Inggris', 'Pendidikan Bahasa Inggris'),
    ('Pendidikan Matematika', 'Pendidikan Matematika'), ('Pendidikan BK', 'Pendidikan BK'),
    ('Pendidikan Sosiologi', 'Pendidikan Sosiologi'), ('Pendidikan Bahasa Indonesia', 'Pendidikan Bahasa Indonesia'),
    ('Pendidikan Ekonomi', 'Pendidikan Ekonomi'), ('Pendidikan Informatika', 'Pendidikan Informatika'),
    ('Pendidikan Fisika', 'Pendidikan Fisika'), ('Pendidikan IPS', 'Pendidikan IPS'),
    ('Pendidikan PPKn', 'Pendidikan PPKn'), ('Pendidikan Akuntansi', 'Pendidikan Akuntansi'),
    ('Biologi Terapan', 'Biologi Terapan'), ('Sains Data', 'Sains Data'),
    ('Teknologi Informasi', 'Teknologi Informasi'), ('Kewirausahaan', 'Kewirausahaan'),
    ('Studi Humanitas (S1)', 'Studi Humanitas (S1)'), ('Pasca Sarjana Studi Humanitas (S2)', 'Pasca Sarjana Studi Humanitas (S2)'),
    ('Pasca Sarjana Studi Lingkungan (S2)', 'Pasca Sarjana Studi Lingkungan (S2)'), ('Pasca Pendidikan Guru Vokasi (S2)', 'Pasca Pendidikan Guru Vokasi (S2)'),
    ('Pendidikan Profesi Guru', 'Pendidikan Profesi Guru'), ('Lainnya', 'Lainnya'),
]

# --- 1. MODEL PROFILE ADMIN/USER ---
class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    foto = models.ImageField(upload_to='profile_pics/', default='profile_pics/default.png', blank=True, null=True)
    notifikasi_email = models.BooleanField(default=True)
    bot_telegram_aktif = models.BooleanField(default=True)

    def __str__(self):
        return f"Profil {self.user.username}"

# --- 2. MODEL MAHASISWA ---
class Mahasiswa(models.Model):
    nama = models.CharField(max_length=100)
    npm = models.CharField(max_length=20, unique=True) 
    email = models.EmailField(unique=True) 
    # FIELD BARU: Foto untuk KTM
    foto = models.ImageField(upload_to='foto_mahasiswa/', blank=True, null=True)
    whatsapp = models.CharField(max_length=20, blank=True)
    alamat = models.TextField(blank=True)
    pendidikan_terakhir = models.CharField(max_length=20, blank=True, choices=PENDIDIKAN_CHOICES)
    jurusan = models.CharField(max_length=100, blank=True, choices=JURUSAN_CHOICES)
    tempat_lahir = models.CharField(max_length=100, blank=True)
    tanggal_lahir = models.DateField(null=True, blank=True)

    class Meta:
        verbose_name_plural = "Daftar Mahasiswa"

    def __str__(self):
        return f"{self.nama} ({self.npm})"

# --- 3. MODEL DOSEN ---
class Dosen(models.Model):
    nama = models.CharField(max_length=200)
    nidn = models.CharField(max_length=20, unique=True) 
    email = models.EmailField(unique=True)
    # FIELD BARU: Foto untuk Kartu Dosen
    foto = models.ImageField(upload_to='foto_dosen/', blank=True, null=True)
    nohp = models.CharField(max_length=15)
    alamat = models.TextField()
    homebase = models.CharField(max_length=100)

    class Meta:
        verbose_name_plural = "Daftar Dosen"

    def __str__(self):
        return f"{self.nama} ({self.nidn})"

# --- 4. MODEL MATA KULIAH ---
class MataKuliah(models.Model):
    SEMESTER_CHOICES = [(i, f"Semester {i}") for i in range(1, 9)]

    nama_mk = models.CharField(max_length=200)
    kode_mk = models.CharField(max_length=20, unique=True) 
    sks = models.IntegerField(default=2)
    semester = models.IntegerField(choices=SEMESTER_CHOICES)
    mhs_mk = models.ManyToManyField(Mahasiswa, blank=True, related_name='mata_kuliah_diambil')
    dosen_mk = models.ForeignKey(Dosen, on_delete=models.CASCADE, related_name='mata_kuliah_diajar')

    class Meta:
        verbose_name_plural = "Daftar Mata Kuliah"

    def __str__(self):
        return f"{self.nama_mk} ({self.kode_mk})"

# --- 5. MODEL ABSENSI ---
class Absensi(models.Model):
    matakuliah = models.ForeignKey(MataKuliah, on_delete=models.CASCADE, related_name='absen_mk')
    mahasiswa = models.ForeignKey(Mahasiswa, on_delete=models.CASCADE, related_name='absen_mhs')
    waktu_absen = models.DateTimeField(default=timezone.now)
    pertemuan_ke = models.IntegerField(default=1)
    status = models.CharField(max_length=20, default="Hadir") 

    class Meta:
        verbose_name_plural = "Daftar Kehadiran (Absensi)"
        unique_together = ('matakuliah', 'mahasiswa', 'pertemuan_ke')

    def __str__(self):
        return f"{self.mahasiswa.nama} - {self.matakuliah.nama_mk} (P-{self.pertemuan_ke})"