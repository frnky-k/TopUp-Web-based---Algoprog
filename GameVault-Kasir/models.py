# Poin 4 - OOP


# 4a. Encapsulation: atribut private + method akses
class Transaction:
    def __init__(self, kode, pesanan, harga):
        self.__kode = kode
        self.__pesanan = pesanan
        self.__total = harga + 1000  # +1000 biaya admin
        self.__status = "BELUM DIBAYAR"

    def get_kode(self):
        return self.__kode

    def get_pesanan(self):
        return self.__pesanan

    def get_total(self):
        return self.__total

    def get_status(self):
        return self.__status

    def bayar(self):
        self.__status = "LUNAS"



# 4b. Class & Object
class Employee:
    def __init__(self, nama, jam_kerja, status_gaji, pin):
        self.nama = nama
        self.jam_kerja = jam_kerja
        self.status_gaji = status_gaji
        self.__pin = pin  # private, tidak bisa dibaca dari luar class

    def cek_pin(self, pin):
        return self.__pin == pin



# 4c. Method update_stock() dan check_availability()
class Inventory:
    def __init__(self, stok=None):  # boleh dipanggil Inventory() atau Inventory(data)
        self.stok = stok if stok is not None else {}

    def update_stock(self, item, jumlah):
        self.stok[item] = self.stok.get(item, 0) + jumlah

    def check_availability(self, item):
        return self.stok.get(item, 0) > 0



# 4d. Inheritance: User -> Manager, Cashier
class User:
    def __init__(self, nama):
        self.nama = nama

    def boleh_lihat_laporan(self):
        return False


class Manager(User):
    def boleh_lihat_laporan(self):
        return True


class Cashier(User):
    pass



# 4e. Polymorphism: generate_report() beda di tiap class
class Finance:
    def __init__(self, transaksi):
        self.transaksi = transaksi

    def generate_report(self):
        total = 0
        for t in self.transaksi:
            if t.get_status() == "LUNAS":
                total += t.get_total()
        return "Finance: pendapatan Rp" + str(total)


class HRM:
    def __init__(self, karyawan):
        self.karyawan = karyawan

    def generate_report(self):
        belum = [e.nama for e in self.karyawan if e.status_gaji == "belum dibayar"]
        return "HRM: belum digaji -> " + ", ".join(belum)


class Production:
    def __init__(self, inventory):
        self.inventory = inventory

    def generate_report(self):
        menipis = [i for i, jml in self.inventory.stok.items() if jml < 10]
        return "Production: stok menipis -> " + ", ".join(menipis)