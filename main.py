import os, json
from classs import Transaction,employee,inventory,manage,cashier,finance,HRM,production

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

def show_report():
    employee = []
    for i in user:
        employee.append(employee(i["name"],i["hours"],i["salary_status"]))

    report = [finance(history),HRM(employee),production(inventory)]
    for i in report:
        print (i.get_report())

    daily_sales = [("monday",250000)("Tue",670000),("Wed",760000)]
    supplier = [("Digi voucher",5000),("Top Supply",100),("Game Store",6700)]
    outlet = [("Jakarta",10),("Bandung",2),("Bekasi",1)]

    insertion_sort(daily_sales)
    print ("Daily Sales Report",daily_sales)
    selection_sort(supplier)
    print ("Cheapest Supplier: ",supplier)
    bubble_sort(employee)
    print ("employee hours (bubble sort):")
    for i in employee:
        print (" ",i.name,i.hours,"hours")
        print ("Branch Stock:",merge_sort(branches))
    
    
    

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
            display_history()
        case "6":
            pass
        case "7":
            print("Terimakasih Hari Ini")
            exit()

