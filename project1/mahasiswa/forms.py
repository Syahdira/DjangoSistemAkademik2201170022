from django import forms
from .models import Mahasiswa, Dosen, MataKuliah

# ==========================================
# 1. FORM MAHASISWA
# ==========================================
class MahasiswaForm(forms.ModelForm):
    class Meta:
        model = Mahasiswa
        fields = ['nama', 'npm', 'email', 'whatsapp', 'pendidikan_terakhir', 'jurusan', 'tempat_lahir', 'tanggal_lahir', 'alamat']
        widgets = {
            'nama': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Masukkan nama mahasiswa'}),
            'npm': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Masukkan NPM'}),
            'email': forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'Masukkan email mahasiswa'}),
            'whatsapp': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Masukan nomor whatsapp'}),
            'pendidikan_terakhir': forms.Select(attrs={'class': 'form-select'}),
            'jurusan': forms.Select(attrs={'class': 'form-select'}),
            'tempat_lahir': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Kota lahir'}),
            # Format agar tanggal muncul saat edit
            'tanggal_lahir': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}, format='%Y-%m-%d'),
            'alamat': forms.Textarea(attrs={'class': 'form-control', 'placeholder': 'Alamat lengkap', 'rows': 2}),
        }
        labels = {
            'nama': 'Nama Lengkap',
            'npm': 'NPM',
            'email': 'Email',
            'whatsapp': 'WhatsApp / Telepon',
            'pendidikan_terakhir': 'Pendidikan Terakhir',
            'jurusan': 'Jurusan',
            'tempat_lahir': 'Tempat Lahir',
            'tanggal_lahir': 'Tanggal Lahir',
            'alamat': 'Alamat',
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if 'pendidikan_terakhir' in self.fields:
            self.fields['pendidikan_terakhir'].empty_label = "— Pilih Pendidikan —"
        if 'jurusan' in self.fields:
            self.fields['jurusan'].empty_label = "— Pilih Jurusan —"

    # VALIDASI ANTI-DUPLIKAT NPM
    def clean_npm(self):
        npm = self.cleaned_data.get('npm')
        if Mahasiswa.objects.filter(npm=npm).exclude(pk=self.instance.pk).exists():
            raise forms.ValidationError("NPM ini sudah terdaftar di sistem!")
        return npm

    # VALIDASI ANTI-DUPLIKAT EMAIL
    def clean_email(self):
        email = self.cleaned_data.get('email')
        if Mahasiswa.objects.filter(email=email).exclude(pk=self.instance.pk).exists():
            raise forms.ValidationError("Email ini sudah digunakan oleh mahasiswa lain!")
        return email

# ==========================================
# 2. FORM DOSEN
# ==========================================
class DosenForm(forms.ModelForm):
    class Meta:
        model = Dosen
        fields = ['nama', 'nidn', 'email', 'nohp', 'alamat', 'homebase']
        widgets = {
            'nama': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Masukkan nama dosen'}),
            'nidn': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Masukkan NIDN'}),
            'email': forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'Masukkan email'}),
            'nohp': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Masukkan nomor HP'}),
            'alamat': forms.Textarea(attrs={'class': 'form-control', 'placeholder': 'Alamat lengkap', 'rows': 2}),
            'homebase': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Instansi homebase'}),
        }

    def clean_nidn(self):
        nidn = self.cleaned_data.get('nidn')
        if Dosen.objects.filter(nidn=nidn).exclude(pk=self.instance.pk).exists():
            raise forms.ValidationError("NIDN ini sudah terdaftar!")
        return nidn

# ==========================================
# 3. FORM MATA KULIAH
# ==========================================
class MataKuliahForm(forms.ModelForm):
    class Meta:
        model = MataKuliah
        fields = ['nama_mk', 'kode_mk', 'sks', 'semester', 'dosen_mk', 'mhs_mk']
        widgets = {
            'nama_mk': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Masukkan nama mata kuliah'}),
            'kode_mk': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Masukkan kode MK'}),
            'sks': forms.NumberInput(attrs={'class': 'form-control'}),
            'semester': forms.Select(attrs={'class': 'form-select'}),
            'dosen_mk': forms.Select(attrs={'class': 'form-select'}),
            # SelectMultiple digunakan untuk relasi ManyToMany (mhs_mk)
            'mhs_mk': forms.SelectMultiple(attrs={
                'class': 'form-select shadow-sm', 
                'style': 'height: 200px;' # Memberi ruang agar mudah memilih banyak mhs
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['dosen_mk'].empty_label = "— Pilih Dosen Pengampu —"
        # Memastikan daftar mahasiswa urut abjad nama saat memilih di form
        self.fields['mhs_mk'].queryset = Mahasiswa.objects.all().order_by('nama')
        self.fields['mhs_mk'].label = "Pilih Peserta (Mahasiswa)"
        self.fields['mhs_mk'].help_text = "Tahan tombol Ctrl (Windows) atau Command (Mac) untuk memilih lebih dari satu mahasiswa."

    def clean_kode_mk(self):
        kode = self.cleaned_data.get('kode_mk')
        if MataKuliah.objects.filter(kode_mk=kode).exclude(pk=self.instance.pk).exists():
            raise forms.ValidationError("Kode Mata Kuliah ini sudah digunakan!")
        return kode