# GameVault Kasir (web) - hanya karyawan terdaftar yang bisa memproses penjualan
# Jalankan: python kasir.py  ->  buka http://localhost:8000
# Tampilan ada di folder templates/ (HTML) dan static/ (CSS & JS)
from http.server import BaseHTTPRequestHandler, HTTPServer
from http.cookies import SimpleCookie
from urllib.parse import parse_qs, urlparse
from html import escape
import secrets, time
from models import Transaction, Employee, Inventory, Finance, HRM, Production
from sorting import insertion_sort, selection_sort, bubble_sort, merge_sort


# ---------- Data ----------
produk = {
    "Mobile Legends": {"86 Diamonds": 20000, "172 Diamonds": 40000, "706 Diamonds": 160000},
    "Free Fire": {"70 Diamonds": 10000, "140 Diamonds": 20000, "720 Diamonds": 100000},
    "PUBG Mobile": {"60 UC": 15000, "325 UC": 75000, "1800 UC": 400000},
}
metode = ["Tunai", "QRIS", "GoPay", "DANA", "Transfer BCA"]
inventory = Inventory()
for g in produk:
    for item in produk[g]:
        inventory.update_stock(g + "|" + item, 20)
karyawan = [
    Employee("Rina", 160, "dibayar", "1111"),
    Employee("Budi", 120, "belum dibayar", "2222"),
    Employee("Dimas", 140, "belum dibayar", "3333"),
    Employee("Sinta", 175, "dibayar", "4444"),
]  # database karyawan (nama + PIN)
MANAGER = {"Sinta"}  # (d) hanya nama ini yang boleh buka laporan
supplier = [("Digi Voucher", 18500), ("TopSupply", 17900), ("GameDistro", 19200)]
penjualan = [("Sen", 850000), ("Sel", 620000), ("Rab", 940000)]
cabang = [("Jakarta", 35), ("Bandung", 12), ("Medan", 8)]
akun = [  # status: ada / dipesan / terjual
    {"game": "Mobile Legends", "desk": "Mythic Glory, 85 skin", "harga": 1500000, "status": "ada"},
    {"game": "Free Fire", "desk": "Heroic level 70", "harga": 650000, "status": "ada"},
    {"game": "PUBG Mobile", "desk": "Conqueror, outfit mythic", "harga": 2300000, "status": "ada"},
]
transaksi = []
info = {}       # kode transaksi -> (jenis, nilai) untuk update stok setelah lunas
sesi = {}       # token login -> nama karyawan
gagal = [0, 0]  # [jumlah salah, waktu kunci sampai]



# ---------- Template ----------
def render(nama, **data):
    isi = open("templates/" + nama + ".html", encoding="utf-8").read()
    for k, v in data.items():
        isi = isi.replace("{{" + k + "}}", str(v))
    return isi



def page(nama, kasir="", **data):
    nav = ""
    if kasir:
        laporan = '<a href="/laporan">Laporan</a>' if kasir in MANAGER else ""  # (d)
        nav = f'Kasir: {escape(kasir)} <a href="/">Menu</a><a href="/riwayat">Riwayat</a>{laporan}<a href="/logout">Keluar</a>'
    return render("base", nav=nav, isi=render(nama, **data))



def opsi(daftar):
    return "".join(f"<option value='{escape(str(v))}'>{escape(str(teks))}</option>" for v, teks in daftar)



METODE = opsi([(m, m) for m in metode])



# ---------- Halaman ----------
def halaman_topup(kasir, pesan=""):
    pilihan = [(g + "|" + i, f"{g} - {i} - Rp{h}") for g in produk for i, h in produk[g].items()]
    return page("topup", kasir, pesan=pesan, paket=opsi(pilihan), metode=METODE)



def halaman_akun(kasir, filter_game="", pesan=""):
    baris, pilihan = "", []
    for n, a in enumerate(akun):
        if filter_game and a["game"] != filter_game:
            continue
        baris += f"<tr><td>{a['game']}</td><td>{escape(a['desk'])}</td><td>Rp{a['harga']}</td><td>{a['status']}</td></tr>"
        if a["status"] == "ada":
            pilihan.append((n, f"{a['game']} - {a['desk']} - Rp{a['harga']}"))
    game = opsi([("", "Semua game")] + [(g, g) for g in produk])
    return page("akun", kasir, game=game, baris=baris, pesan=pesan,
                akun=opsi(pilihan), metode=METODE)   # (b) form beli ada di akun.html



def halaman_struk(kasir, t, uang):
    if t.get_status() == "LUNAS":
        ket = f"<span class='ok'>LUNAS</span><br>Uang diterima: Rp{uang}<br>Kembalian: Rp{uang - t.get_total()}"
    else:
        ket = f"<span class='bad'>BELUM DIBAYAR</span><br>Uang diterima: Rp{uang}<br>Kurang: Rp{t.get_total() - uang}"
    return page("struk", kasir, kode=t.get_kode(), pesanan=escape(t.get_pesanan()), total=t.get_total(), keterangan=ket)



def halaman_riwayat(kasir):
    baris = ""
    for t in transaksi:
        tombol = ""
        if t.get_status() != "LUNAS":
            tombol = f"<form method='post' action='/lunasi'><input type='hidden' name='kode' value='{t.get_kode()}'><button>Tandai lunas</button></form>"
        baris += f"<tr><td>{t.get_kode()}</td><td>{escape(t.get_pesanan())}</td><td>Rp{t.get_total()}</td><td>{t.get_status()}{tombol}</td></tr>"
    return page("riwayat", kasir, baris=baris)



def baris(rows):  # (e) ubah list python jadi <tr><td>...</td></tr>
    return "".join("<tr>" + "".join(f"<td>{escape(str(c))}</td>" for c in r) + "</tr>" for r in rows)



def halaman_laporan(kasir):
    isi = "".join(f"<p>{r.generate_report()}</p>" for r in [Finance(transaksi), HRM(karyawan), Production(inventory)])
    insertion_sort(penjualan)
    selection_sort(supplier)
    bubble_sort(karyawan)
    return page("laporan", kasir, laporan=isi, penjualan=baris(penjualan), supplier=baris(supplier),
                karyawan=baris([(e.nama, e.jam_kerja) for e in karyawan]), cabang=baris(merge_sort(cabang)))



# ---------- Proses transaksi ----------
def lunas(kode):
    jenis, nilai = info[kode]
    if jenis == "topup":
        inventory.update_stock(nilai, -1)
    else:
        akun[nilai]["status"] = "terjual"



def proses_topup(kasir, f):
    game, item = f["paket"].split("|")
    if not inventory.check_availability(f["paket"]):
        return halaman_topup(kasir, "Stok nominal ini habis.")
    kode = "TRX" + str(len(transaksi) + 1)
    server = " / " + f["server"] if f["server"] else ""
    pesanan = f"{f['nama']} top up {game} {item}, ID {f['uid']}{server}, via {f['metode']}, kasir {kasir}"
    t = Transaction(kode, pesanan, produk[game][item])
    transaksi.append(t)
    info[kode] = ("topup", f["paket"])
    uang = int(f["uang"])
    if uang >= t.get_total():
        t.bayar()
        lunas(kode)
    return halaman_struk(kasir, t, uang)



def proses_akun(kasir, f):
    n = int(f["akun"])
    if akun[n]["status"] != "ada":
        return halaman_akun(kasir, "", "Akun sudah tidak tersedia.")
    kode = "TRX" + str(len(transaksi) + 1)
    pesanan = f"{f['nama']} beli akun {akun[n]['game']} ({akun[n]['desk']}), via {f['metode']}, kasir {kasir}"
    t = Transaction(kode, pesanan, akun[n]["harga"])
    transaksi.append(t)
    info[kode] = ("akun", n)
    akun[n]["status"] = "dipesan"  # supaya tidak terjual dua kali
    uang = int(f["uang"])
    if uang >= t.get_total():
        t.bayar()
        lunas(kode)
    return halaman_struk(kasir, t, uang)



def cek_login(nama, pin):
    """Return nama karyawan kalau terdaftar, atau pesan error."""
    if time.time() < gagal[1]:
        return None, f"Terlalu banyak percobaan. Coba lagi {int(gagal[1] - time.time())} detik."
    for e in karyawan:
        if e.nama.lower() == nama.strip().lower() and e.cek_pin(pin):
            gagal[0] = 0
            return e.nama, ""
    gagal[0] += 1
    if gagal[0] >= 3:
        gagal[0], gagal[1] = 0, time.time() + 30
    return None, "Nama/PIN salah atau bukan karyawan terdaftar."



# ---------- Server ----------
class Handler(BaseHTTPRequestHandler):
    def kasir(self):
        c = SimpleCookie(self.headers.get("Cookie", ""))
        return sesi.get(c["token"].value) if "token" in c else None


    def kirim(self, isi, tipe="text/html"):
        self.send_response(200)
        self.send_header("Content-Type", tipe + "; charset=utf-8")
        self.end_headers()
        self.wfile.write(isi.encode("utf-8"))


    def pindah(self, tujuan, cookie=""):
        self.send_response(303)
        self.send_header("Location", tujuan)
        if cookie:
            self.send_header("Set-Cookie", cookie)
        self.end_headers()


    def do_GET(self):
        u = urlparse(self.path)
        q = {k: v[0] for k, v in parse_qs(u.query).items()}
        if u.path.startswith("/static/"):  # (c) kirim style.css dan script.js
            tipe = "text/css" if u.path.endswith(".css") else "application/javascript"
            return self.kirim(open(u.path[1:], encoding="utf-8").read(), tipe)
        if u.path == "/logout":
            return self.pindah("/login", "token=; Max-Age=0; Path=/")
        kasir = self.kasir()
        if u.path == "/login":
            return self.kirim(page("login", pesan=""))
        if not kasir:  # bukan karyawan -> tidak bisa akses apa pun
            return self.pindah("/login")
        if u.path == "/laporan" and kasir not in MANAGER:  # (d) kasir biasa tidak boleh
            return self.pindah("/")
        if u.path == "/topup":
            self.kirim(halaman_topup(kasir))
        elif u.path == "/akun":
            self.kirim(halaman_akun(kasir, q.get("game", "")))
        elif u.path == "/tambah":
            self.kirim(page("tambah", kasir, game=opsi([(g, g) for g in produk])))
        elif u.path == "/riwayat":
            self.kirim(halaman_riwayat(kasir))
        elif u.path == "/laporan":
            self.kirim(halaman_laporan(kasir))
        else:
            self.kirim(page("menu", kasir))


    def do_POST(self):
        data = self.rfile.read(int(self.headers["Content-Length"])).decode()
        f = {k: v[0] for k, v in parse_qs(data, keep_blank_values=True).items()}
        if self.path == "/login":
            nama, pesan = cek_login(f.get("nama", ""), f.get("pin", ""))
            if not nama:
                return self.kirim(page("login", pesan=pesan))
            token = secrets.token_hex(16)
            sesi[token] = nama
            return self.pindah("/", f"token={token}; Path=/; HttpOnly")
        kasir = self.kasir()
        if not kasir:  # tolak semua proses penjualan kalau belum login
            return self.pindah("/login")
        if self.path == "/topup":
            self.kirim(proses_topup(kasir, f))
        elif self.path == "/akun":
            self.kirim(proses_akun(kasir, f))
        elif self.path == "/tambah":
            akun.append({"game": f["game"], "desk": f["desk"], "harga": int(f["harga"]), "status": "ada"})
            self.kirim(halaman_akun(kasir))
        elif self.path == "/lunasi":
            for t in transaksi:
                if t.get_kode() == f["kode"] and t.get_status() != "LUNAS":
                    t.bayar()
                    lunas(t.get_kode())
            self.kirim(halaman_riwayat(kasir))



if __name__ == "__main__":
    print("Buka http://localhost:8000")
    HTTPServer(("", 8000), Handler).serve_forever()