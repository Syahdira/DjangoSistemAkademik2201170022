from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponse, JsonResponse, HttpResponseForbidden
from .forms import MahasiswaForm, DosenForm, MataKuliahForm
from .models import Mahasiswa, Dosen, MataKuliah, Profile, Absensi
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth import update_session_auth_hash, authenticate, login as auth_login, logout as auth_logout
from django.utils import timezone
from django.contrib.auth.models import User 
import openpyxl
import csv
import json
import qrcode
import io
import base64
import secrets 
import string 
import google.generativeai as genai

# IMPORT TAMBAHAN UNTUK WORD (Ditambah Cm untuk kerapian)
from docx import Document
from docx.shared import Inches, Pt, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH

# KONFIGURASI AI & SECURITY
genai.configure(api_key="AIzaSyAa9RnAvkJvGAPv0FK0Vj1TGLo1jpCQNXQ")
SECURITY_SIGN = "UPGRISBA_2026_SECURE"

# ==========================================
# 1. CORE, DASHBOARD & AI CHAT
# ==========================================

# --- FUNGSI LOGIN KHUSUS MAHASISWA & DOSEN ---
def login_mahasiswa(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
        
    if request.method == 'POST':
        u = request.POST.get('username')
        p = request.POST.get('password')
        user = authenticate(request, username=u, password=p)
        
        if user is not None:
            auth_login(request, user)
            return redirect('dashboard')
        else:
            messages.error(request, "Username (NPM/NIDN) atau Password salah!")
            
    return render(request, 'mahasiswa/login.html')

# --- FUNGSI LOGOUT SPESIFIK (MHS/DSN -> PORTAL BIRU, ADMIN -> LAYAR HITAM) ---
def logout_spesifik(request):
    is_admin = request.user.is_superuser
    auth_logout(request)
    
    if is_admin:
        return redirect('/admin/logout/')
    else:
        return redirect('login')

@login_required(login_url='login')
def index(request):
    return render(request, 'mahasiswa/welcome.html')

@login_required(login_url='login')
def dashboard_view(request):
    if not request.user.is_superuser:
        return redirect('profil_saya')

    profile, created = Profile.objects.get_or_create(user=request.user)
    context = {
        'total_mahasiswa': Mahasiswa.objects.count(),
        'total_dosen': Dosen.objects.count(),
        'total_mk': MataKuliah.objects.count(),
        'profile': profile,
    }
    return render(request, 'mahasiswa/dashboard.html', context)

# --- FUNGSI AI CHAT (GEMINI) ---
@login_required(login_url='login')
def asisten_ai(request):
    return render(request, 'mahasiswa/ai_chat.html')

# --- PERBAIKAN VITAL: FUNGSI TANYA AI ANTI-ERROR 500 ---
@login_required(login_url='login')
def tanya_ai(request):
    if request.method == 'POST':
        try:
            # Pastikan data JSON terbaca dengan benar
            try:
                data = json.loads(request.body)
            except json.JSONDecodeError:
                return JsonResponse({'error': 'Format JSON tidak valid'}, status=400)

            pesan_user = data.get('pesan')
            if not pesan_user:
                return JsonResponse({'error': 'Pesan tidak boleh kosong'}, status=400)
            
            # Logika Fallback Terpadu: Mencegah Error 404 & 500
            jawaban = ""
            try:
                # Coba 1: Menggunakan model 1.5 Flash (Terbaru)
                model = genai.GenerativeModel(model_name='gemini-1.5-flash')
                response = model.generate_content(f"Jawab sebagai asisten UPGRISBA: {pesan_user}")
                jawaban = response.text
            except Exception as e1:
                # Coba 2: Jika gagal, gunakan model Gemini Pro (Paling Stabil)
                try:
                    model = genai.GenerativeModel(model_name='gemini-pro')
                    response = model.generate_content(pesan_user)
                    jawaban = response.text
                except Exception as e2:
                    # Gagal total
                    return JsonResponse({'error': f"Gagal menghubungi server AI: {str(e2)}"}, status=500)

            return JsonResponse({'jawaban': jawaban})
        except Exception as e:
            # Cetak error ke console terminal untuk debugging
            print(f"CRITICAL AI ERROR: {str(e)}")
            return JsonResponse({'error': 'Internal Server Error pada pemrosesan AI'}, status=500)
            
    return JsonResponse({'status': 'invalid'}, status=400)

@login_required(login_url='login')
def pengaturan_view(request):
    user = request.user
    profile, created = Profile.objects.get_or_create(user=user)
    if request.method == 'POST':
        new_email = request.POST.get('email')
        if new_email:
            user.email = new_email
            user.save()
        
        if request.FILES.get('foto_profil'):
            profile.foto = request.FILES.get('foto_profil')
            profile.save()

        pw_lama = request.POST.get('password_lama')
        pw_baru = request.POST.get('password_baru')
        if pw_lama and pw_baru:
            if user.check_password(pw_lama):
                user.set_password(pw_baru)
                user.save()
                update_session_auth_hash(request, user)
                messages.success(request, 'Password berhasil diperbarui!')
            else:
                messages.error(request, 'Password lama salah!')

        messages.success(request, 'Profil berhasil diperbarui!')
        return redirect('pengaturan')
    return render(request, 'mahasiswa/pengaturan.html', {'user': user, 'profile': profile})

@login_required(login_url='login')
def update_notifikasi(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            profile, _ = Profile.objects.get_or_create(user=request.user)
            if data.get('tipe') == 'email': 
                profile.notifikasi_email = data.get('status')
            profile.save()
            return JsonResponse({'status': 'success'})
        except: return JsonResponse({'status': 'failed'}, status=400)
    return JsonResponse({'status': 'invalid'}, status=405)

@login_required(login_url='login')
def update_bot_status(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            profile, _ = Profile.objects.get_or_create(user=request.user)
            profile.bot_telegram_aktif = data.get('status')
            profile.save()
            return JsonResponse({'status': 'success'})
        except: return JsonResponse({'status': 'failed'}, status=400)
    return JsonResponse({'status': 'invalid'}, status=405)

# --- FUNGSI PROFIL MANDIRI (MAHASISWA & DOSEN) ---
@login_required(login_url='login')
def profil_saya(request):
    mhs = Mahasiswa.objects.filter(npm=request.user.username).first()
    dsn = Dosen.objects.filter(nidn=request.user.username).first()
    
    user_data = mhs or dsn
    tipe_user = "Mahasiswa" if mhs else "Dosen"

    if request.method == 'POST' and request.FILES.get('foto'):
        if user_data:
            user_data.foto = request.FILES.get('foto')
            user_data.save()
            messages.success(request, f"Foto profil {tipe_user} berhasil diunggah!")
        return redirect('profil_saya')
        
    context = {
        'user_data': user_data,
        'tipe_user': tipe_user,
        'mhs': mhs,
        'dsn': dsn 
    }
    return render(request, 'mahasiswa/profil_saya.html', context)

@login_required(login_url='login')
def mata_kuliah_dosen(request):
    dsn = Dosen.objects.filter(nidn=request.user.username).first()
    if not dsn:
        return HttpResponseForbidden("Hanya Dosen yang dapat mengakses halaman ini.")
    mk_diampu = MataKuliah.objects.filter(dosen_mk=dsn).order_by('nama_mk')
    return render(request, 'mahasiswa/mata_kuliah_dosen.html', {
        'dsn': dsn,
        'mk_diampu': mk_diampu
    })

# ==========================================
# 2. MODUL MAHASISWA (DATABASE & CETAK)
# ==========================================

@login_required(login_url='login')
def daftar_mahasiswa(request):
    if not request.user.is_superuser:
        return HttpResponseForbidden("Hanya Admin yang dapat mengakses daftar ini.")
    query = request.GET.get('q')
    if query:
        semua_mahasiswa = Mahasiswa.objects.filter(nama__icontains=query).order_by('-id')
    else:
        semua_mahasiswa = Mahasiswa.objects.all().order_by('-id')
    return render(request, 'mahasiswa/list.html', {'semua_mahasiswa': semua_mahasiswa})

@login_required(login_url='login')
def detail_mahasiswa(request, id):
    if not request.user.is_superuser:
        return HttpResponseForbidden()
    mhs = get_object_or_404(Mahasiswa, id=id)
    return render(request, 'mahasiswa/detail_mahasiswa.html', {'mhs': mhs})

@login_required(login_url='login')
def input_mahasiswa(request):
    if not request.user.is_superuser:
        return HttpResponseForbidden()
    if request.method == 'POST':
        form = MahasiswaForm(request.POST, request.FILES)
        if form.is_valid():
            mhs_baru = form.save()
            messages.success(request, f"Data Mahasiswa bernama {mhs_baru.nama} berhasil ditambahkan!")
            return redirect('list_mahasiswa')
        else:
            messages.error(request, 'Gagal menyimpan data. Periksa kembali form.')
    return render(request, 'mahasiswa/input.html', {'form': MahasiswaForm(), 'edit_mode': False})

@login_required(login_url='login')
def edit_mahasiswa(request, id):
    if not request.user.is_superuser:
        return HttpResponseForbidden()
    mhs = get_object_or_404(Mahasiswa, id=id)
    form = MahasiswaForm(request.POST or None, request.FILES or None, instance=mhs)
    if form.is_valid():
        mhs_edit = form.save()
        messages.success(request, f'Data mahasiswa {mhs_edit.nama} berhasil diperbarui!')
        return redirect('list_mahasiswa')
    return render(request, 'mahasiswa/input.html', {'form': form, 'edit_mode': True})

@login_required(login_url='login')
def hapus_mahasiswa(request, id):
    if not request.user.is_superuser:
        return HttpResponseForbidden()
    mhs = get_object_or_404(Mahasiswa, id=id)
    nama_mhs = mhs.nama
    mhs.delete()
    messages.warning(request, f'Data mahasiswa {nama_mhs} telah berhasil dihapus.')
    return redirect('list_mahasiswa')

@login_required(login_url='login')
def cetak_kartu_mahasiswa(request, id):
    mhs = get_object_or_404(Mahasiswa, id=id)
    data_recovery = {
        "sign": SECURITY_SIGN,
        "type": "MHS",
        "npm": mhs.npm, "nama": mhs.nama, "email": mhs.email,
        "wa": mhs.whatsapp, "prodi": mhs.jurusan, "alamat": mhs.alamat,
        "tgl": str(mhs.tanggal_lahir) if mhs.tanggal_lahir else "",
        "tempat": mhs.tempat_lahir
    }
    qr_payload = json.dumps(data_recovery)
    qr = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_H)
    qr.add_data(qr_payload)
    qr.make(fit=True)
    img = qr.make_image(fill_color="black", back_color="white")
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    qr_base64 = base64.b64encode(buf.getvalue()).decode()
    return render(request, 'mahasiswa/kartu_mahasiswa.html', {'mhs': mhs, 'qr_code': qr_base64})

# ==========================================
# 3. MODUL DOSEN
# ==========================================

@login_required(login_url='login')
def daftar_dosen(request):
    if not request.user.is_superuser:
        return HttpResponseForbidden()
    query = request.GET.get('q')
    if query:
        semua_dosen = Dosen.objects.filter(nama__icontains=query)
    else:
        semua_dosen = Dosen.objects.all()
    return render(request, 'mahasiswa/daftar_dosen.html', {'semua_dosen': semua_dosen})

@login_required(login_url='login')
def detail_dosen(request, id):
    if not request.user.is_superuser:
        return HttpResponseForbidden()
    dsn = get_object_or_404(Dosen, id=id)
    return render(request, 'mahasiswa/detail_dosen.html', {'dsn': dsn})

@login_required(login_url='login')
def input_dosen(request):
    if not request.user.is_superuser:
        return HttpResponseForbidden()
    if request.method == 'POST':
        form = DosenForm(request.POST, request.FILES)
        if form.is_valid():
            dsn_baru = form.save()
            messages.success(request, f"Dosen bernama {dsn_baru.nama} berhasil ditambahkan!")
            return redirect('daftar_dosen')
        else:
            messages.error(request, 'Gagal menyimpan data dosen. Periksa kembali form.')
    return render(request, 'mahasiswa/input_dosen.html', {'form': DosenForm(), 'edit_mode': False})

@login_required(login_url='login')
def edit_dosen(request, id):
    if not request.user.is_superuser:
        return HttpResponseForbidden()
    dsn = get_object_or_404(Dosen, id=id)
    form = DosenForm(request.POST or None, request.FILES or None, instance=dsn)
    if form.is_valid():
        dsn_edit = form.save()
        messages.success(request, f'Data dosen {dsn_edit.nama} berhasil diperbarui!')
        return redirect('daftar_dosen')
    return render(request, 'mahasiswa/input_dosen.html', {'form': form, 'edit_mode': True})

@login_required(login_url='login')
def hapus_dosen(request, id):
    if not request.user.is_superuser:
        return HttpResponseForbidden()
    dsn = get_object_or_404(Dosen, id=id)
    nama_dsn = dsn.nama
    dsn.delete()
    messages.warning(request, f'Data dosen {nama_dsn} telah berhasil dihapus.')
    return redirect('daftar_dosen')

@login_required(login_url='login')
def cetak_kartu_dosen(request, id):
    dsn = get_object_or_404(Dosen, id=id)
    data_recovery = {
        "sign": SECURITY_SIGN,
        "type": "DSN",
        "nidn": dsn.nidn, "nama": dsn.nama, "email": dsn.email,
        "wa": dsn.nohp, "homebase": dsn.homebase, "alamat": dsn.alamat
    }
    qr_payload = json.dumps(data_recovery)
    qr = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_H)
    qr.add_data(qr_payload)
    qr.make(fit=True)
    img = qr.make_image(fill_color="black", back_color="white")
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    qr_base64 = base64.b64encode(buf.getvalue()).decode()
    return render(request, 'mahasiswa/kartu_dosen.html', {'dsn': dsn, 'qr_code': qr_base64})

# ==========================================
# 4. MODUL MATA KULIAH & ABSENSI
# ==========================================

@login_required(login_url='login')
def daftar_matakuliah(request):
    mk = MataKuliah.objects.all().prefetch_related('mhs_mk').select_related('dosen_mk')
    return render(request, 'mahasiswa/daftar_matakuliah.html', {'semua_mk': mk})

@login_required(login_url='login')
def input_matakuliah(request):
    if not request.user.is_superuser:
        return HttpResponseForbidden()
    form = MataKuliahForm(request.POST or None)
    if form.is_valid():
        mk_baru = form.save()
        messages.success(request, f'Mata kuliah {mk_baru.nama_mk} berhasil ditambahkan!')
        return redirect('daftar_matakuliah')
    return render(request, 'mahasiswa/input_matakuliah.html', {'form': form, 'edit_mode': False})

@login_required(login_url='login')
def edit_matakuliah(request, id):
    if not request.user.is_superuser:
        return HttpResponseForbidden()
    mk = get_object_or_404(MataKuliah, id=id)
    form = MataKuliahForm(request.POST or None, instance=mk)
    if form.is_valid():
        mk_edit = form.save()
        messages.success(request, f'Mata kuliah {mk_edit.nama_mk} berhasil diperbarui!')
        return redirect('daftar_matakuliah')
    return render(request, 'mahasiswa/input_matakuliah.html', {'form': form, 'edit_mode': True})

@login_required(login_url='login')
def hapus_matakuliah(request, id):
    if not request.user.is_superuser:
        return HttpResponseForbidden()
    mk = get_object_or_404(MataKuliah, id=id)
    nama_mk = mk.nama_mk
    mk.delete()
    messages.warning(request, f'Mata kuliah {nama_mk} telah dihapus.')
    return redirect('daftar_matakuliah')

@login_required(login_url='login')
def absen_mahasiswa(request, mk_id):
    mk = get_object_or_404(MataKuliah, id=mk_id)
    if request.method == 'POST':
        npm = request.POST.get('npm')
        p_ke = request.POST.get('pertemuan_ke', 1) 
        mhs = Mahasiswa.objects.filter(npm=npm).first()
        if not mhs:
            return JsonResponse({'status': 'error', 'message': 'Mahasiswa tidak terdaftar!'})
        if not mk.mhs_mk.filter(id=mhs.id).exists():
            return JsonResponse({'status': 'error', 'message': 'Mahasiswa tidak mengambil MK ini!'})
        exists = Absensi.objects.filter(matakuliah=mk, mahasiswa=mhs, pertemuan_ke=p_ke).exists()
        if exists:
            return JsonResponse({'status': 'warning', 'message': f'{mhs.nama} sudah absen pertemuan {p_ke}!'})
        Absensi.objects.create(matakuliah=mk, mahasiswa=mhs, pertemuan_ke=p_ke)
        return JsonResponse({'status': 'success', 'message': f'Absen Berhasil: {mhs.nama} (P-{p_ke})'})

    riwayat = Absensi.objects.filter(matakuliah=mk, waktu_absen__date=timezone.now().date()).order_by('-waktu_absen')
    return render(request, 'mahasiswa/absen_scan.html', {'mk': mk, 'riwayat_absen': riwayat})

@login_required(login_url='login')
def ekspor_absen_word(request, mk_id):
    mk = get_object_or_404(MataKuliah, id=mk_id)
    mahasiswa_list = mk.mhs_mk.all().order_by('nama')
    doc = Document()
    for section in doc.sections:
        section.top_margin = Cm(1.27); section.bottom_margin = Cm(1.27); section.left_margin = Cm(1.27); section.right_margin = Cm(1.27)

    title = doc.add_heading('LAPORAN KEHADIRAN MAHASISWA', 1)
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p = doc.add_paragraph()
    p.add_run(f'Mata Kuliah\t: ').bold = True
    p.add_run(f'{mk.nama_mk} ({mk.kode_mk})\n')
    p.add_run(f'Dosen Pengampu\t: ').bold = True
    p.add_run(f'{mk.dosen_mk.nama}\n')
    p.add_run(f'Semester\t\t: ').bold = True
    p.add_run(f'{mk.semester}')

    table = doc.add_table(rows=1, cols=20)
    table.style = 'Table Grid'; table.autofit = False 
    widths = {0: 0.8, 1: 5.0, 2: 2.5, 19: 1.0}
    for i in range(3, 19): widths[i] = 0.5
    hdr_cells = table.rows[0].cells
    headers = ['No', 'Nama Mahasiswa', 'NPM'] + [str(i) for i in range(1, 17)] + ['Sum']
    for i, txt in enumerate(headers):
        cell = hdr_cells[i]; cell.text = txt; cell.width = Cm(widths[i])
        p_cell = cell.paragraphs[0]; p_cell.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = p_cell.runs[0]; run.font.bold = True; run.font.size = Pt(9)

    for idx, mhs in enumerate(mahasiswa_list, 1):
        row_cells = table.add_row().cells
        row_cells[0].text = str(idx); row_cells[1].text = mhs.nama; row_cells[2].text = mhs.npm
        total_hadir = 0
        for p_ke in range(1, 17):
            col_idx = p_ke + 2
            hadir = Absensi.objects.filter(matakuliah=mk, mahasiswa=mhs, pertemuan_ke=p_ke).exists()
            cell_p = row_cells[col_idx]; cell_p.text = '√' if hadir else '-'
            cell_p.width = Cm(widths[col_idx]); cell_p.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
            if hadir: total_hadir += 1
        row_cells[19].text = str(total_hadir); row_cells[19].paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
        for cell in row_cells:
            for par in cell.paragraphs:
                for run in par.runs: run.font.size = Pt(9)

    filename = f"Absensi_{mk.kode_mk}.docx"
    response = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.wordprocessingml.document')
    response['Content-Disposition'] = f'attachment; filename="{filename}"'
    doc.save(response); return response

# ==========================================
# 5. PUSAT EKSPOR DATA & MAINTENANCE
# ==========================================

@login_required(login_url='login')
def reset_database(request):
    if not request.user.is_superuser:
        return HttpResponseForbidden()
    if request.method == "POST":
        kat = request.POST.get('kategori')
        if kat == 'semua':
            Mahasiswa.objects.all().delete(); Dosen.objects.all().delete(); MataKuliah.objects.all().delete()
        elif kat == 'mahasiswa': Mahasiswa.objects.all().delete()
        elif kat == 'dosen': Dosen.objects.all().delete()
        elif kat == 'matakuliah': MataKuliah.objects.all().delete()
        messages.success(request, f"Database {kat} dikosongkan!")
    return redirect('pengaturan')

# --- PERBAIKAN: FUNGSI EKSPOR DATA PUSAT DENGAN TAMPILAN RAPI ---
@login_required(login_url='login')
def ekspor_data_pusat(request):
    if not request.user.is_superuser:
        return HttpResponseForbidden()
    
    tipe = request.GET.get('tipe') 
    format_file = request.GET.get('format', 'excel')
    
    if tipe == 'mahasiswa':
        queryset = Mahasiswa.objects.all().order_by('nama')
        headers = ['No', 'NPM', 'Nama Mahasiswa', 'Email', 'WhatsApp', 'Program Studi', 'Alamat']
        data_rows = [[i+1, m.npm, m.nama, m.email, m.whatsapp, m.jurusan, m.alamat] for i, m in enumerate(queryset)]
        sheet_title = "Data Mahasiswa"
    elif tipe == 'dosen':
        queryset = Dosen.objects.all().order_by('nama')
        headers = ['No', 'NIDN', 'Nama Dosen', 'Email', 'No HP', 'Homebase', 'Alamat']
        data_rows = [[i+1, d.nidn, d.nama, d.email, d.nohp, d.homebase, d.alamat] for i, d in enumerate(queryset)]
        sheet_title = "Data Dosen"
    elif tipe == 'mk':
        queryset = MataKuliah.objects.all().order_by('nama_mk')
        headers = ['No', 'Kode MK', 'Nama Mata Kuliah', 'SKS', 'Semester', 'Dosen Pengampu']
        data_rows = [[i+1, mk.kode_mk, mk.nama_mk, mk.sks, mk.semester, mk.dosen_mk.nama if mk.dosen_mk else '-'] for i, mk in enumerate(queryset)]
        sheet_title = "Data Mata Kuliah"
    else:
        return redirect('pengaturan')

    filename = f"Laporan_{tipe}_{timezone.now().strftime('%d%m%Y')}"

    if format_file == 'csv':
        response = HttpResponse(content_type='text/csv')
        response['Content-Disposition'] = f'attachment; filename="{filename}.csv"'
        writer = csv.writer(response); writer.writerow(headers); writer.writerows(data_rows)
        return response
    else:
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = sheet_title

        # Header Bold & Center
        ws.append(headers)
        for cell in ws[1]:
            cell.font = openpyxl.styles.Font(bold=True)
            cell.alignment = openpyxl.styles.Alignment(horizontal='center')

        # Input Data
        for row in data_rows:
            ws.append(row)

        # LOGIKA PERAPIAN: AUTO-FIT COLUMN WIDTH
        for column_cells in ws.columns:
            length = max(len(str(cell.value or "")) for cell in column_cells)
            ws.column_dimensions[column_cells[0].column_letter].width = length + 2

        response = HttpResponse(content_type='application/ms-excel')
        response['Content-Disposition'] = f'attachment; filename="{filename}.xlsx"'
        wb.save(response); return response

@login_required(login_url='login')
def import_excel_view(request):
    if not request.user.is_superuser:
        return HttpResponseForbidden()
    if request.method == "POST" and request.FILES.get('file_excel'):
        file_excel = request.FILES['file_excel']; tipe = request.POST.get('tipe') 
        try:
            wb_in = openpyxl.load_workbook(file_excel); ws_in = wb_in.active
            wb_out = openpyxl.Workbook(); ws_out = wb_out.active
            ws_out.title = f"Data Akun {tipe.capitalize()}"; ws_out.append(["NAMA", "USERNAME/ID", "PASSWORD AKUN"])

            for row in ws_in.iter_rows(min_row=2, values_only=True):
                nama_val = row[0]; uid_val = str(row[1]) if row[1] else None; email_val = row[2] if len(row) > 2 else None
                if uid_val and nama_val:
                    if tipe == 'mahasiswa': Mahasiswa.objects.update_or_create(npm=uid_val, defaults={'nama': nama_val, 'email': email_val})
                    elif tipe == 'dosen': Dosen.objects.update_or_create(nidn=uid_val, defaults={'nama': nama_val, 'email': email_val})
                    user_obj, created = User.objects.get_or_create(username=uid_val)
                    if created:
                        alphabet = string.ascii_letters + string.digits; pw_acak = ''.join(secrets.choice(alphabet) for i in range(8))
                        user_obj.email = email_val if email_val else f"{uid_val}@mail.com"; user_obj.set_password(pw_acak); user_obj.save()
                        ws_out.append([nama_val, uid_val, pw_acak])
                    else: ws_out.append([nama_val, uid_val, "USER_SUDAH_ADA"])

            response = HttpResponse(content_type="application/ms-excel")
            response['Content-Disposition'] = f'attachment; filename="HASIL_IMPORT_{tipe.upper()}.xlsx"'
            wb_out.save(response); return response
        except Exception as e:
            messages.error(request, f"Gagal Import: {str(e)}"); return redirect('dashboard')
    return redirect('dashboard')

@login_required(login_url='login')
def export_excel(request):
    if not request.user.is_superuser:
        return HttpResponseForbidden()
    tipe = request.GET.get('tipe', 'mahasiswa')
    wb = openpyxl.Workbook(); ws = wb.active; ws.title = f"Data Akun {tipe.capitalize()}"
    ws.append(["No", "Nama", "Username (NPM/NIDN)", "Password Akun", "Email"])
    queryset = Mahasiswa.objects.all().order_by('nama') if tipe == 'mahasiswa' else Dosen.objects.all().order_by('nama')
    for i, obj in enumerate(queryset, 1):
        username = obj.npm if tipe == 'mahasiswa' else obj.nidn
        u = User.objects.filter(username=username).first()
        if u: status_pw = "SUDAH_AKTIF"
        else:
            alphabet = string.ascii_letters + string.digits; pw_otomatis = ''.join(secrets.choice(alphabet) for _ in range(8))
            new_user = User.objects.create_user(username=username, email=obj.email if obj.email else f"{username}@mail.com", password=pw_otomatis)
            status_pw = pw_otomatis 
        ws.append([i, obj.nama, username, status_pw, obj.email])

    response = HttpResponse(content_type="application/ms-excel")
    filename = f"DATA_AKUN_{tipe.upper()}.xlsx"
    response['Content-Disposition'] = f'attachment; filename="{filename}"'
    wb.save(response); return response