import subprocess, os, tempfile, re
import html as _html
from IPython.display import display, HTML

# Lokasi g++. Kalau g++ tidak ada di PATH, ganti "g++" di bawah dengan path lengkap,
# misalnya GPP = r"D:\mingw64\bin\g++.exe"
GPP = os.environ.get("GPP_PATH", "g++")

TAMPIL = 5   # test 1..TAMPIL ditampilkan lengkap, sisanya jadi kasus tersembunyi
MARK = "\n@@T|"

# ---------------------------------------------------------------------------
# DAFTAR SOAL DAN TEST
# Untuk menambah atau mengubah test, cukup ubah daftar "kasus" di bawah ini.
#   jenis "bool"    : kasus = (n, hasil_true_atau_false)
#   jenis "angka"   : kasus = (isi_array, hasil)          (array kosong boleh: [])
#                     (elemen ketiga boleh ada = parameter tambahan, mis. target; namanya diisi di ekstra="target")
#   jenis "huruf"   : kasus = (teks, huruf_dicari_atau_None, hasil)
#                     (tambahkan bool=True kalau hasilnya true/false)
#   jenis "urut"    : kasus = (isi_array, jumlah_yang_diproses, array_hasil)
#   jenis "matriks" : kasus = (matriks_3x3, matriks_hasil)
# ---------------------------------------------------------------------------
SOAL = {
    "A1": dict(judul='Kentang Ganjil', jenis='bool', fungsi='isGanjil', nama='n',
               kasus=[(7, True), (10, False), (0, False), (-3, True), (-8, False)]),
    "A2": dict(judul='Kotak Kentang Kembar', jenis='bool', fungsi='isGenap', nama='n',
               kasus=[(4, True), (9, False), (0, True), (-6, True), (-7, False)]),
    "A3": dict(judul='Ikat Lima Kentang', jenis='bool', fungsi='isKelipatanLima', nama='n',
               kasus=[(10, True), (7, False), (0, True), (-25, True), (12, False)]),
    "A4": dict(judul='Total Catatan Kentang', jenis='angka', fungsi='hitungTotal', nama='catatan',
               kasus=[([1, 2, 3, 4], 10), ([10, -5, 5], 10), ([], 0), ([7], 7), ([-2, -3, -4], -9)]),
    "A5": dict(judul='Kantong Kentang Teringan', jenis='angka', fungsi='cariMinimum', nama='berat',
               kasus=[([7, 3, 9, 1, 5], 1), ([4], 4), ([6, 6, 6], 6), ([9, 8, 7, 6, 5], 5),
                     ([50, 12, 80, 33], 12)]),
    "A6": dict(judul='Suhu Kulkas Ajaib', jenis='angka', fungsi='cariMaksimum', nama='suhu',
               kasus=[([3, 8, 1, 6], 8), ([-5, -2, -9], -2), ([-7], -7), ([1, 2, 3, 9], 9), ([0, -4, -8], 0)]),
    "A7": dict(judul='Pesan Rahasia Pak Dengklek', jenis='huruf', fungsi='hitungKemunculan', nama='kalimat',
               kasus=[('Banana', 'a', 3), ('Banana', 'B', 1), ('Banana', 'A', 0), ('KakKAk', 'k', 2),
                     ('abc', 'z', 0)]),
    "B1": dict(judul='Kucing di Atas Keyboard', jenis='huruf', fungsi='hitungHuruf', nama='kalimat',
               kasus=[('Banana', 'a', 3), ('Banana', 'B', 1), ('abc', 'z', 0), ('KakKAk', 'k', 4),
                     ('xyzXYZ', 'Z', 2)]),
    "B2": dict(judul='Nilai di Atas Rata-rata', jenis='angka', fungsi='hitungDiAtasRataRata', nama='nilai',
               kasus=[([70, 85, 60, 90, 75], 2), ([50, 50, 50], 0), ([2, 4, 6], 1),
                     ([10, 20, 30, 40, 100], 1), ([80], 0)]),
    "B3": dict(judul='Kata Kembar Depan Belakang', jenis='huruf', fungsi='cekPalindrom', nama='kata', bool=True,
               kasus=[('katak', None, True), ('budi', None, False), ('a', None, True), ('abca', None, False),
                     ('toot', None, True)]),
    "B4": dict(judul='Kode Kentang Prima', jenis='bool', fungsi='isPrima', nama='n',
               kasus=[(7, True), (1, False), (2, True), (4, False), (49, False)]),
    "B5": dict(judul='Antrean Kentang Dibalik', jenis='urut', fungsi='balikArray', nama='antrean',
               kasus=[([1, 2, 3, 4, 5], 5, [5, 4, 3, 2, 1]), ([7], 1, [7]), ([1, 2, 3, 4], 4, [4, 3, 2, 1]),
                     ([-1, 0, 5], 3, [5, 0, -1]), ([9, 8, 7, 6, 5, 4], 4, [6, 7, 8, 9, 5, 4])]),
    "B6": dict(judul='Vokal di Pesan Pak Dengklek', jenis='huruf', fungsi='hitungVokal', nama='kalimat',
               kasus=[('Pak Dengklek', None, 3), ('Halo Dunia', None, 5), ('xyz bcd', None, 0),
                     ('AIUEO aiueo', None, 10), ('Belajar C++ itu seru', None, 7)]),
    "C1": dict(judul='Antrean Nilai Ujian', jenis='urut', fungsi='urutkan', nama='nilai',
               kasus=[([70, 85, 60, 90, 75], 5, [60, 70, 75, 85, 90]), ([5], 1, [5]),
                     ([80, 80, 60, 80], 4, [60, 80, 80, 80]), ([-3, 10, 0, -8], 4, [-8, -3, 0, 10]),
                     ([4, 3, 2, 1, 0, -5], 4, [1, 2, 3, 4, 0, -5])]),
    "C2": dict(judul='Memutar Kebun', jenis='matriks', fungsi='transpose', nama='matriks',
               kasus=[([[1, 2, 3], [4, 5, 6], [7, 8, 9]], [[1, 4, 7], [2, 5, 8], [3, 6, 9]]),
                     ([[1, 2, 3], [2, 4, 5], [3, 5, 6]], [[1, 2, 3], [2, 4, 5], [3, 5, 6]]),
                     ([[0, 1, 0], [0, 0, 1], [1, 0, 0]], [[0, 0, 1], [1, 0, 0], [0, 1, 0]]),
                     ([[2, 7, 1], [9, 4, 6], [3, 8, 5]], [[2, 9, 3], [7, 4, 8], [1, 6, 5]]),
                     ([[-1, -2, -3], [-4, -5, -6], [-7, -8, -9]],
                      [[-1, -4, -7], [-2, -5, -8], [-3, -6, -9]])]),
    "C3": dict(judul='Nomor Kentang Terpopuler', jenis='angka', fungsi='cariModus', nama='angka',
               kasus=[([1, 2, 2, 3], 2), ([5, 5, 4, 4], 4), ([7], 7), ([3, 1, 3, 1, 2], 1),
                     ([9, 8, 8, 9, 9], 9)]),
    "C4": dict(judul='Juara Kedua Lomba Lari', jenis='angka', fungsi='cariKeduaTerbesar', nama='nilai',
               kasus=[([3, 8, 1, 6], 6), ([10, 10, 7], 7), ([-5, -2, -9], -5), ([2, 1], 1),
                     ([5, 9, 9, 5, 9, 3], 5)]),
    "C5": dict(judul='Barisan Kentang Berputar', jenis='urut', fungsi='rotasiKanan', nama='deret',
               kasus=[([1, 2, 3, 4, 5], 5, [5, 1, 2, 3, 4]), ([7], 1, [7]), ([1, 2], 2, [2, 1]),
                     ([-1, 0, 5, 8], 4, [8, -1, 0, 5]), ([9, 8, 7, 6, 5, 4], 4, [6, 9, 8, 7, 5, 4])]),
    "C6": dict(judul='Menghitung Kata Pesan', jenis='huruf', fungsi='hitungKata', nama='kalimat',
               kasus=[('Saya suka makan nasi', None, 4), ('Kentang', None, 1), ('   ', None, 0),
                     ('  Halo   Dunia  ', None, 2), (' satu dua  tiga   empat ', None, 4)]),
    "C7": dict(judul='Jenis Kentang di Gudang', jenis='angka', fungsi='hitungUnik', nama='kode',
               kasus=[([4, 1, 4, 1, 4], 2), ([7], 1), ([1, 2, 3, 4], 4), ([5, 5, 5, 5], 1),
                     ([3, -1, 3, 2, -1], 3)]),
    "C8": dict(judul='Kardus Dua Kentang', jenis='angka', fungsi='hitungPasangan', nama='berat', ekstra='target',
               kasus=[([1, 2, 3, 4, 5], 2, 6), ([3, 3, 3], 3, 6), ([5], 0, 10), ([1, -1, 2, -2, 0], 2, 0),
                     ([4, 4, 2, 2, 6], 3, 8)]),
    "C9": dict(judul='Harga Kentang Naik Terus', jenis='angka', fungsi='panjangDeretNaik', nama='harga',
               kasus=[([2, 3, 4, 1, 5, 6], 3), ([5, 4, 3, 2, 1], 1), ([1, 2], 2), ([2, 2, 2], 1),
                     ([3, 1, 2, 3, 4], 4)]),
}

JUDUL = {k: f"Soal {k}: {v['judul']}" for k, v in SOAL.items()}

# ---------------------------------------------------------------------------
# Pembuat kode test C++ (otomatis dari daftar di atas)
# Catatan: sengaja tidak memakai std::to_string supaya jalan di MinGW lama.
# ---------------------------------------------------------------------------
_KEPALA_HASIL = r"""#include <string>
void cek(int no, std::string input, int hasil, int harapan) {
    std::cout << "\n@@T|" << no << "|" << (hasil == harapan ? 1 : 0) << "|" << input << "|" << hasil << "|" << harapan << std::endl;
}
void cekB(int no, std::string input, bool hasil, bool harapan) {
    std::cout << "\n@@T|" << no << "|" << (hasil == harapan ? 1 : 0) << "|" << input << "|" << (hasil ? "true" : "false") << "|" << (harapan ? "true" : "false") << std::endl;
}
"""

_KEPALA_URUT = r"""#include <string>
#include <sstream>
std::string I(int x) { std::ostringstream o; o << x; return o.str(); }
std::string S(int a[], int n) {
    std::string r = "[";
    for (int i = 0; i < n; i++) r += I(a[i]) + (i < n - 1 ? ", " : "");
    return r + "]";
}
void cek(int no, int data[], int harapan[], int n, int urut) {
    std::string input = "NAMA = " + S(data, n) + ", jumlah = " + I(urut);
    FUNGSI(data, urut);
    bool ok = true;
    for (int i = 0; i < n; i++) if (data[i] != harapan[i]) ok = false;
    std::cout << "\n@@T|" << no << "|" << (ok ? 1 : 0) << "|" << input << "|" << S(data, n) << "|" << S(harapan, n) << std::endl;
}
"""

_KEPALA_MATRIKS = r"""#include <string>
#include <sstream>
std::string I(int x) { std::ostringstream o; o << x; return o.str(); }
std::string SM(int m[3][3]) {
    std::string r = "[";
    for (int i = 0; i < 3; i++) {
        r += "[";
        for (int j = 0; j < 3; j++) r += I(m[i][j]) + (j < 2 ? ", " : "");
        r += "]";
        if (i < 2) r += ", ";
    }
    return r + "]";
}
void cek(int no, int data[3][3], int harapan[3][3]) {
    std::string input = "matriks = " + SM(data);
    FUNGSI(data);
    bool ok = true;
    for (int i = 0; i < 3; i++) for (int j = 0; j < 3; j++) if (data[i][j] != harapan[i][j]) ok = false;
    std::cout << "\n@@T|" << no << "|" << (ok ? 1 : 0) << "|" << input << "|" << SM(data) << "|" << SM(harapan) << std::endl;
}
"""


def _daftar(arr):
    return ", ".join(str(x) for x in arr)


def _mat(m):
    return "{" + ", ".join("{" + _daftar(b) + "}" for b in m) + "}"


def _c(teks):
    return teks.replace("\\", "\\\\").replace('"', '\\"')


def _buat_kode(s):
    f, jenis, kasus, nama = s["fungsi"], s["jenis"], s["kasus"], s["nama"]
    deklarasi, panggilan = [], []
    bol = lambda b: "true" if b else "false"
    if jenis == "bool":
        kepala = _KEPALA_HASIL
        for i, (n, hasil) in enumerate(kasus, 1):
            panggilan.append(f'    cekB({i}, "{nama} = {n}", {f}({n}), {bol(hasil)});')
    elif jenis == "angka":
        kepala = _KEPALA_HASIL
        for i, kas in enumerate(kasus, 1):
            arr, hasil = kas[0], kas[1]
            ekstra = kas[2] if len(kas) > 2 else None   # parameter tambahan (opsional), mis. target
            # array kosong: isi sengaja 99 (bukan 0), supaya jawaban yang salah membaca elemen pertama ketahuan
            deklarasi.append(f"    int a{i}[] = {{{_daftar(arr)}}};" if arr else f"    int a{i}[1] = {{99}};")
            label = f"{nama} = [{_daftar(arr)}], jumlah = {len(arr)}"
            argumen = f"a{i}, {len(arr)}"
            if ekstra is not None:
                label += f", {s.get('ekstra', 'target')} = {ekstra}"
                argumen += f", {ekstra}"
            panggilan.append(f'    cek({i}, "{label}", {f}({argumen}), {hasil});')
    elif jenis == "huruf":
        kepala = _KEPALA_HASIL
        for i, (teks, cari, hasil) in enumerate(kasus, 1):
            deklarasi.append("    char h%d[] = {%s};" % (i, ", ".join("'%s'" % c for c in teks)))
            label = f'{nama} = "{teks}", panjang = {len(teks)}'
            argumen = f"h{i}, {len(teks)}"
            if cari is not None:
                label += f", dicari = '{cari}'"
                argumen += f", '{cari}'"
            label = _c(label)
            if s.get("bool"):
                panggilan.append(f'    cekB({i}, "{label}", {f}({argumen}), {bol(hasil)});')
            else:
                panggilan.append(f'    cek({i}, "{label}", {f}({argumen}), {hasil});')
    elif jenis == "urut":
        kepala = _KEPALA_URUT.replace("FUNGSI", f).replace("NAMA", nama)
        for i, (arr, urut, hasil) in enumerate(kasus, 1):
            deklarasi.append(f"    int d{i}[] = {{{_daftar(arr)}}};  int e{i}[] = {{{_daftar(hasil)}}};")
            panggilan.append(f"    cek({i}, d{i}, e{i}, {len(arr)}, {urut});")
    elif jenis == "matriks":
        kepala = _KEPALA_MATRIKS.replace("FUNGSI", f)
        for i, (m, hasil) in enumerate(kasus, 1):
            deklarasi.append(f"    int m{i}[3][3] = {_mat(m)};  int h{i}[3][3] = {_mat(hasil)};")
            panggilan.append(f"    cek({i}, m{i}, h{i});")
    else:
        raise ValueError(jenis)
    return kepala + "\nint main() {\n" + "\n".join(deklarasi + panggilan) + "\n    return 0;\n}\n"


TESTS = {k: _buat_kode(v) for k, v in SOAL.items()}
TOTAL = {k: len(v["kasus"]) for k, v in SOAL.items()}

# ---------------------------------------------------------------------------
# Tampilan hasil
# ---------------------------------------------------------------------------
# warna: (hex, rgb untuk latar transparan). Latar transparan supaya enak di mode terang dan gelap.
WARNA = {
    "ok":    ("#16a34a", "22,163,74"),
    "gagal": ("#dc2626", "220,38,38"),
    "warn":  ("#d97706", "217,119,6"),
}
FONT = "font-family:'Segoe UI',system-ui,-apple-system,Arial,sans-serif;"
MONO = "font-family:Consolas,'Courier New',monospace;"
GARIS = "rgba(128,128,128,.35)"


def _e(teks):
    return _html.escape(str(teks))


def _tampilkan(isi):
    display(HTML(f'<div style="{FONT}max-width:760px;line-height:1.5">{isi}</div>'))


def _kotak(jenis, isi):
    hx, rgb = WARNA[jenis]
    return (f'<div style="border-left:6px solid {hx};background-color:rgba({rgb},.12);'
            f'border-radius:6px;padding:10px 14px;margin:8px 0">{isi}</div>')


def _pre(teks):
    return (f'<pre style="{MONO}font-size:12.5px;white-space:pre-wrap;margin:8px 0 6px;'
            f'background-color:rgba(128,128,128,.14);padding:8px 10px;border-radius:4px">{_e(teks)}</pre>')


def _baris(nama, nilai, warna=""):
    gaya = f"color:{warna};font-weight:600;" if warna else ""
    return (f'<div style="margin:2px 0"><span style="display:inline-block;width:96px;opacity:.65">{nama}</span>'
            f'<span style="{MONO}white-space:pre-wrap;{gaya}">{_e(nilai)}</span></div>')


def _kompilasi(kode):
    d = tempfile.mkdtemp()
    src = os.path.join(d, "a.cpp")
    exe = os.path.join(d, "a.exe" if os.name == "nt" else "a")
    with open(src, "w", encoding="utf-8") as f:
        f.write(kode)
    flags = ["-static"] if os.name == "nt" else []
    opsi = dict(capture_output=True, encoding="utf-8", errors="replace")
    try:
        c = subprocess.run([GPP, src, "-o", exe] + flags, **opsi)
        if c.returncode and flags:
            c = subprocess.run([GPP, src, "-o", exe], **opsi)
    except FileNotFoundError:
        _tampilkan(_kotak("gagal",
            "<b>Compiler g++ tidak ditemukan</b>"
            "<div>Pastikan g++ (misalnya MinGW) sudah terpasang dan masuk ke PATH, "
            "lalu restart kernel. Kalau masih bingung, panggil asisten.</div>"))
        return None
    if c.returncode:
        pesan = c.stderr.replace(src, "kode")
        # Baris "return ;" yang belum diisi: tampilkan pesan Indonesia yang jelas
        # (pesan asli g++: "return-statement with no value", teksnya sama di GCC lama dan baru).
        RETURN_KOSONG = "return-statement with no value"
        if RETURN_KOSONG in pesan:
            lain = [b for b in pesan.splitlines() if "error:" in b and RETURN_KOSONG not in b]
            if not lain:
                _tampilkan(_kotak("warn",
                    "<b>Lengkapi juga baris return: tulis nilai yang dikembalikan</b>"
                    "<div>Ada baris <code>return ;</code> yang masih kosong. "
                    "Tulis nilai yang mau dikembalikan setelah kata <code>return</code>, sebelum tanda titik koma.</div>"))
                return None
            pesan = pesan.replace(RETURN_KOSONG, "baris return belum diisi nilainya")
        baris = pesan.splitlines()
        if len(baris) > 30:
            pesan = "\n".join(baris[:30]) + "\n..."
        _tampilkan(_kotak("gagal",
            "<b>Kode kamu belum bisa dikompilasi</b>" + _pre(pesan) +
            "<div>Periksa tanda titik koma dan kurung kurawal, serta nama fungsi, tipe, dan urutan parameternya.</div>"))
        return None
    return exe


def _jalan(exe, masukan=""):
    try:
        return subprocess.run([exe], input=masukan, capture_output=True,
                              encoding="utf-8", errors="replace", timeout=5)
    except subprocess.TimeoutExpired:
        _tampilkan(_kotak("warn",
            "<b>Program berjalan terlalu lama</b>"
            "<div>Cek apakah ada perulangan yang tidak pernah berhenti, atau program sedang menunggu input cin.</div>"))
        return None


def jalankan(line, cell):
    """Jalankan program C++ biasa (punya main). Teks setelah %jalankan jadi input cin."""
    exe = _kompilasi(cell)
    if not exe:
        return
    r = _jalan(exe, line.strip() + "\n" if line.strip() else "")
    if r is None:
        return
    print(r.stdout, end="")
    if r.returncode:
        _tampilkan(_kotak("gagal",
            f"<b>Program berhenti dengan kode keluar {r.returncode}</b> (kemungkinan crash)" +
            (_pre(r.stderr) if r.stderr.strip() else "")))


def uji(line, cell):
    no = line.strip().upper()
    if no not in TESTS:
        _tampilkan(_kotak("gagal", f"<b>Soal {_e(no)} tidak ada.</b> Cek lagi baris %%uji di atas kode."))
        return
    exe = _kompilasi(cell + "\n" + TESTS[no])
    if not exe:
        return
    r = _jalan(exe)
    if r is None:
        return

    segs = r.stdout.split(MARK)
    hasil, teks = [], [segs[0].strip()]
    for s in segs[1:]:
        baris, _, sisa = s.partition("\n")
        hasil.append(baris.split("|"))
        teks.append(sisa.strip())

    total = TOTAL[no]
    lolos = sum(1 for h in hasil if h[1] == "1")
    persen = round(lolos * 100 / total)
    jenis = "ok" if lolos == total else ("gagal" if lolos == 0 else "warn")
    hx = WARNA[jenis][0]

    out = [f'<div style="font-size:18px;font-weight:700">Hasil test untuk {_e(JUDUL[no])}</div>',
           f'<div style="margin-top:6px"><span style="font-size:30px;font-weight:700;color:{hx}">{lolos}/{total}</span>'
           f' <span style="opacity:.8">test berhasil</span></div>',
           f'<div style="background-color:rgba(128,128,128,.25);border-radius:999px;height:10px;margin:6px 0 12px;overflow:hidden">'
           f'<div style="width:{persen}%;height:10px;background-color:{hx}"></div></div>']

    for i, (n, ok, inp, got, exp) in enumerate(hasil):
        if int(n) > TAMPIL:
            continue
        ok = ok == "1"
        hk = WARNA["ok" if ok else "gagal"][0]
        ikon = "✔" if ok else "✘"
        isi = (f'<div style="font-weight:700;color:{hk}">{ikon} Test {n}: {"berhasil" if ok else "belum tepat"}</div>'
               + _baris("masukan", inp) + _baris("harapan", exp) + _baris("hasilmu", got, hk))
        if teks[i]:
            isi += _baris("cout kamu", teks[i][:200])
        out.append(f'<div style="border:1px solid {GARIS};border-left:6px solid {hk};'
                   f'border-radius:6px;padding:8px 14px;margin:8px 0">{isi}</div>')

    tersembunyi = [h for h in hasil if int(h[0]) > TAMPIL]
    if tersembunyi:
        chip = ""
        for n, ok, *_ in tersembunyi:
            ok = ok == "1"
            hk, rgb = WARNA["ok" if ok else "gagal"]
            chip += (f'<span style="display:inline-block;margin:4px 8px 0 0;padding:3px 12px;border-radius:999px;'
                     f'border:1px solid {hk};background-color:rgba({rgb},.14);color:{hk};font-weight:600">'
                     f'🔒 Test {n} {"✔" if ok else "✘"}</span>')
        out.append(f'<div style="margin:12px 0 4px;opacity:.75">Kasus tersembunyi</div><div>{chip}</div>')

    if len(hasil) < total:
        isi = "<b>Program berhenti sebelum semua test selesai</b> (kemungkinan crash)"
        isi += f'<div style="opacity:.8">kode keluar: {r.returncode}</div>'
        if teks[len(hasil)]:
            isi += _baris("output", teks[len(hasil)][:200])
        if r.stderr.strip():
            isi += _pre(r.stderr)
        isi += "<div>Biasanya karena perulangan melewati batas array. Cek batas perulanganmu.</div>"
        out.append(_kotak("gagal", isi))
    elif lolos == total:
        out.append(_kotak("ok", "<b>Semua test berhasil. Mantap!</b>"))
    elif all(h[1] == "1" for h in hasil if int(h[0]) <= TAMPIL):
        out.append(_kotak("warn", "<b>Contoh yang tampil sudah benar, tapi ada kasus tersembunyi yang belum lolos.</b>"
                                  "<div>Coba pikirkan kasus lain di luar contoh soal.</div>"))
    else:
        out.append(_kotak("warn", "<b>Masih ada test yang belum tepat.</b>"
                                  "<div>Bandingkan harapan dengan hasilmu, lalu perbaiki kodenya dan Run lagi.</div>"))
    _tampilkan("".join(out))


def _otomatis(lines):
    """Cell yang diawali #include dianggap program C++ biasa, tanpa perlu %%jalankan."""
    isi = "".join(lines)
    if not isi.lstrip().startswith("#include"):
        return lines
    masukan = ""
    for l in isi.splitlines():
        if l.strip().lower().startswith("// input:"):
            masukan = l.split(":", 1)[1].strip()
    return [f"get_ipython().run_cell_magic('jalankan', {masukan!r}, {isi!r})\n"]


def load_ipython_extension(ip):
    ip.register_magic_function(uji, "cell", "uji")
    ip.register_magic_function(jalankan, "cell", "jalankan")
    if _otomatis not in ip.input_transformers_cleanup:
        ip.input_transformers_cleanup.append(_otomatis)
