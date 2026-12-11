import json
import os
from models import Transaction, Employee, Inventory, Manager, Cashier, Finance, HRM, Production
from sorting import insertion_sort, selection_sort, bubble_sort, merge_sort



def load_file(filename, default):
    if os.path.exists(filename) == False:
        return default
    f = open(filename, "r")
    data = json.load(f)
    f.close()
    return data



def save_to_file(filename, data):
    f = open(filename, "w")
    json.dump(data, f, indent=2)
    f.close()



def save_all():
    save_to_file("users.json", users)
    save_to_file("games.json", games)
    save_to_file("stock.json", inventory.stok)  # (b) stok, bukan stock
    save_to_file("accounts.json", accounts)
    save_to_file("history.json", history)



def choose(title, items):
    print(title)
    for i in range(len(items)):
        print(i + 1, items[i])
    choice = input("Choose number: ")
    if choice.isdigit() == False:
        return -1
    choice = int(choice)
    if choice < 1 or choice > len(items):
        return -1
    return choice - 1



def login(users):
    for i in range(3):
        name = input("Employee name: ")
        pin = input("PIN: ")
        for user in users:
            if user["name"].lower() == name.lower() and user["pin"] == pin:
                return user
        print("Wrong name or PIN")
    return None



def print_receipt(t, money):
    print("--- RECEIPT", t.get_kode(), "---")       # (b)
    print(t.get_pesanan())                           # (b)
    print("Total (with admin fee): Rp", t.get_total())
    print("Money received: Rp", money)
    if t.get_status() == "LUNAS":                    # (b)
        print("Status: LUNAS | Change: Rp", money - t.get_total())
    else:
        print("Status: BELUM DIBAYAR | Missing: Rp", t.get_total() - money)



def top_up(cashier):
    name = input("Customer name: ")
    if name == "":
        return
    player_id = input("Player ID: ")
    if player_id.isdigit() == False:
        return
    server = input("Server/Zone ID (empty if none): ")


    game_list = list(games)
    g = choose("Choose game:", game_list)
    if g == -1:
        return
    game = game_list[g]


    item_list = list(games[game])
    i = choose("Choose amount:", item_list)
    if i == -1:
        return
    item = item_list[i]


    key = game + "|" + item
    if inventory.check_availability(key) == False:
        print("Out of stock")
        return


    m = choose("Payment method:", methods)
    if m == -1:
        return
    money = input("Money received (0 if not paid yet): ")
    if money.isdigit() == False:
        return
    money = int(money)


    id = "TRX" + str(len(history) + 1)
    description = name + " top up " + game + " " + item + ", ID " + player_id + " " + server + ", " + methods[m] + ", cashier " + cashier
    t = Transaction(id, description, games[game][item])
    if money >= t.get_total():
        t.bayar()                                    # (b) bayar(), bukan pay()
        inventory.update_stock(key, -1)
    print_receipt(t, money)
    history.append({"id": id, "description": description, "total": t.get_total(),
                    "status": t.get_status(), "type": "topup", "ref": key})
    save_all()



def check_accounts():
    for i in range(len(accounts)):
        a = accounts[i]
        print(i + 1, "[" + a["status"] + "]", a["game"], "-", a["description"], "- Rp", a["price"])



def buy_account(cashier):
    check_accounts()
    number = input("Account number to buy (0 to cancel): ")
    if number.isdigit() == False:
        return
    number = int(number) - 1
    if number < 0 or number >= len(accounts):
        return
    if accounts[number]["status"] != "available":
        print("Account is not available")
        return
    name = input("Customer name: ")
    if name == "":
        return
    m = choose("Payment method:", methods)
    if m == -1:
        return
    money = input("Money received (0 if not paid yet): ")
    if money.isdigit() == False:
        return
    money = int(money)


    a = accounts[number]
    id = "TRX" + str(len(history) + 1)
    description = name + " buy account " + a["game"] + " (" + a["description"] + "), " + methods[m] + ", cashier " + cashier
    t = Transaction(id, description, a["price"])
    a["status"] = "booked"
    if money >= t.get_total():
        t.bayar()                                    # (b)
        a["status"] = "sold"
    print_receipt(t, money)
    history.append({"id": id, "description": description, "total": t.get_total(),
                    "status": t.get_status(), "type": "account", "ref": number})
    save_all()



def add_account():
    game_list = list(games)
    g = choose("Choose game:", game_list)
    if g == -1:
        return
    description = input("Account description (rank, skin, level): ")
    price = input("Price (Rp): ")
    if description == "" or price.isdigit() == False:
        return
    accounts.append({"game": game_list[g], "description": description, "price": int(price), "status": "available"})
    save_all()
    print("Account added")



def display_history():
    if len(history) == 0:
        print("No transaction yet")
        return
    for h in history:
        print(h["id"], "|", h["description"], "| Rp", h["total"], "|", h["status"])
    id = input("Enter ID to mark as LUNAS (empty to skip): ")
    for h in history:
        if h["id"] == id and h["status"] == "BELUM DIBAYAR":   # (b)
            h["status"] = "LUNAS"                              # (b)
            if h["type"] == "topup":
                inventory.update_stock(h["ref"], -1)
            else:
                accounts[h["ref"]]["status"] = "sold"
            save_all()
            print(id, "sudah LUNAS")



def show_report():
    employees = []
    for u in users:
        employees.append(Employee(u["name"], u["hours"], u["salary_status"], u["pin"]))  # (b) tambah pin

    # Finance butuh objek Transaction. total di history sudah include admin, jadi dikurangi 1000 dulu
    riwayat = []
    for h in history:
        t = Transaction(h["id"], h["description"], h["total"] - 1000)
        if h["status"] == "LUNAS":
            t.bayar()
        riwayat.append(t)

    reports = [Finance(riwayat), HRM(employees), Production(inventory)]
    for r in reports:
        print(r.generate_report())

    daily_sales = [("Mon", 850000), ("Tue", 620000), ("Wed", 940000)]
    suppliers = [("Digi Voucher", 18500), ("TopSupply", 17900), ("GameDistro", 19200)]
    branches = [("Jakarta", 35), ("Bandung", 12), ("Medan", 8)]

    insertion_sort(daily_sales)
    print("Daily sales (insertion sort):", daily_sales)
    selection_sort(suppliers)
    print("Cheapest supplier (selection sort):", suppliers)
    bubble_sort(employees)
    print("Employee hours (bubble sort):")
    for e in employees:
        print(" ", e.nama, e.jam_kerja, "hours")    # (b) nama, jam_kerja
    print("Branch stock (merge sort):", merge_sort(branches))



# ---------- Data (disimpan ke file JSON) ----------
users = load_file("users.json", [
    {"name": "Rina", "pin": "1111", "role": "Cashier", "hours": 160, "salary_status": "dibayar"},
    {"name": "Budi", "pin": "2222", "role": "Cashier", "hours": 120, "salary_status": "belum dibayar"},
    {"name": "Dimas", "pin": "3333", "role": "Cashier", "hours": 140, "salary_status": "belum dibayar"},
    {"name": "Sinta", "pin": "4444", "role": "Manager", "hours": 175, "salary_status": "dibayar"}])


games = load_file("games.json", {
    "Mobile Legends": {"86 Diamonds": 20000, "172 Diamonds": 40000, "706 Diamonds": 160000},
    "Free Fire": {"70 Diamonds": 10000, "140 Diamonds": 20000, "720 Diamonds": 100000},
    "PUBG Mobile": {"60 UC": 15000, "325 UC": 75000, "1800 UC": 400000}})


stock = load_file("stock.json", {})
if stock == {}:
    for game in games:
        for item in games[game]:
            stock[game + "|" + item] = 20
inventory = Inventory(stock)


accounts = load_file("accounts.json", [
    {"game": "Mobile Legends", "description": "Mythic Glory, 85 skin", "price": 1500000, "status": "available"},
    {"game": "Free Fire", "description": "Heroic level 70", "price": 650000, "status": "available"},
    {"game": "PUBG Mobile", "description": "Conqueror, outfit mythic", "price": 2300000, "status": "available"}])


history = load_file("history.json", [])
methods = ["Cash", "QRIS", "GoPay", "DANA", "Bank Transfer"]


# ---------- Program utama ----------
user = login(users)
if user == None:
    print("Access denied. You are not a registered employee.")
else:
    if user["role"] == "Manager":
        person = Manager(user["name"])
    else:
        person = Cashier(user["name"])
    print("Welcome,", person.nama)              # (b)


    while True:
        print("")
        print("1. Top up game")
        print("2. Check account availability")
        print("3. Buy account")
        print("4. Add account stock")
        print("5. Transaction history")
        print("6. Report (Manager only)")
        print("7. Exit")
        choice = input("please input your choice: ")


        match choice:
            case "1":
                top_up(person.nama)
            case "2":
                check_accounts()
            case "3":
                buy_account(person.nama)
            case "4":
                add_account()
            case "5":
                display_history()
            case "6":
                if person.boleh_lihat_laporan():   # (d) method dari class User
                    show_report()
                else:
                    print("Only Manager can see the report")
            case "7":
                print("okay,bye")
                break