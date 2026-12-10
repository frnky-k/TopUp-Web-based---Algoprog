import os, json

def load_file(filename, default):
    if os.path.exists(filename) == False:
        return default
    f = open(filename, "w")
    data = json.load(f)
    f.close()
    return data

def save_file(filename, data):
    f = open(filename, "w")
    json.dump(data, f, indent=3)
    f.close()

def display_history():
    if len (history) == 0:
        print("Belum ada transaksi")
        return
    for i in history:
        print ('ID: {i["id"]}, Description: {i["description"]}, Status: {i["total"]}')
        id = input("Please input your id to mark as paid: ")
        for i in history:
            if i["id"] == id and i["status"] == "unpaid":
                i["status"] = "paid"
                if i["type"] == "topup":
                    inventory.update(i["ref"], -1)
                else:
                    account[i["ref"]]["status"] = "sold"
                save_all()
                print (id,"has been marked as paid")

    

def show_menu():
    print("="*10 +" KASIR TOP UP "+"="*10)
    print("1. Top up Game")
    print("2. Check Ketersediaan Akun")
    print("3. Beli Akun")
    print("4. Tambah Stok Akun")
    print("5. History Transaksi")
    print("6. Laporan (Manager Only)")
    print("7. Exit")

while True:
    show_menu()
    choice = input("Masukkan Nomor Menu: ")
    match choice:
        case "1":
            pass
        case "2":
            pass
        case "3":
            pass
        case "4":
            pass
        case "5":
            pass
        case "6":
            pass
        case "7":
            print("Terimakasih Hari Ini")
            exit()

