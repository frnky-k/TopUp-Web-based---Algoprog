import os, json
from classs import transaction,employee,inventory,manager,cashier,finance,HRM,production
from sorting_updated import insertion_sort, selection_sort, bubble_sort, merge_sort

#print receipt

def show_menu():
    print("="*10 +" KASIR TOP UP "+"="*10)
    print("1. Top up Game")
    print("2. Check Ketersediaan Akun")
    print("3. Beli Akun")
    print("4. Tambah Stok Akun")
    print("5. History Transaksi")
    print("6. Laporan (Manager Only)")
    print("7. Exit")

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

def save_all():
    save_file("users.json", users)
    save_file("games.json", games)
    save_file("account.json", account)
    save_file("stock.json", Inventory.stock)
    save_file("history.json", history)


users = load_file("users.json", [
    {"name": "manager", "password": "manager123", "role":"manager", "hours": 160, "salary_status":"paid"},
    {"name": "Andi", "password": "cashier1", "role":"cashier", "hours": 120, "salary_status":"unpaid"},
    {"name": "Budi", "password": "cashier2", "role":"cashier", "hours": 150, "salary_status":"paid"},
])
games = load_file("games.json", {
    "Mobile Legends":{"90 diamonds":30000, "250 diamonds":75000, "750 diamonds":100000},
    "Free Fire":{"70 diamonds":15000, "150 diamonds":45000, "500 diamonds":75000},
    "PUBG Mobile":{"150 UC":65000, "450 UC":120000, "789 UC":250000}
})

account = load_file("accounts.json", [
    {"game":"Mobile Legends", "description":"Mythic Glory, 85 skin", "price":1500000, "status":"available"},
    {"game":"Free Fire", "description":"Heroic, level 70", "price":650000, "status":"available"},
    {"game":"PUBG Mobile", "description":"Conqueror, outfit mythic", "price":2300000, "status":"available"},
])


stock = load_file("stocks.json",{})
if stock == {}:
    for game in games:
        for item in games[game]:
            stock[game + " | " + item] = 30

Inventory = inventory(stock=stock)

history = load_file("history.json", [])
methods = ["Cash", "Qris", "GoPay", "OVO", "DANA", "Bank Transfer"]


def choose(title, items):
    print(title)
    for i in range(len(items)):
        print(i + 1, items[i])
    choice = input("Choose Number: ")
    if choice.isdigit() == False:
        return -1
    choice = int(choice)
    if choice < 1 or choice > len(items):
        return -1
    return choice - 1

def login(users):
    for i in range(3):
        name = input("Employee Name: ")
        password = input("Password: ")
        for user in users:
            if user["name"] == name and user["password"] == password:
                return user
        print("Wrong name or password")
    return None

def print_receipt(transaction, money):
    print("-"*5 + " RECEIPT ", transaction.get_id() + "-"*5)
    print(transaction.get_description())
    print("Total (with admin fee): Rp. ", transaction.get_total())
    print("Money Received: Rp. ", money)
    if transaction.get_status() == "PAID":
        print("Status: PAID | Change: Rp. ", money - transaction.get_total())
    else:
        print("Status: UNPAID | Missing: Rp. ", transaction.get_total() - money)


def top_up(cashier):
    name = input("Customer name:")
    if name == "":
        return
    player_id = input("Player ID: ")
    if player_id.isdigit() == False:
        return
    server = input("Server/Zone ID [Empty if none]: ")

    game_list = list(games)
    g = choose("Choose Games: ", game_list)
    if g == -1:
        return
    game = game_list[g]

    item_list = list(games[game])
    i =choose("Choose amount: ", item_list)
    if i == -1:
        return
    item = item_list[i]

    key = game + "|" + item
    if Inventory.check_availability(key) == False:
        print("out of stock")
        return

    m = choose("Payment Method: ", methods)
    if m == -1:
        return
    money = input("Money received (0 if not paid yet): ")
    if money.isdigit() == False:
        return
    money = int(money)

    id = "RTX" + str(len(history) + 1)
    description = name + "top up" + game + " " + item + ", ID" + player_id + " " + server + ", " + methods[m] + ", cashier " + cashier
    t = transaction(id, description, games[game][item])
    if money > t.get_total():
        t.pay()
        Inventory.update(key, -1)
    print_receipt(t, money=money)
    history.append({"id":id, "description":description, "total":t.get_total(), "status":t.get_status(), "type": "topup", "ref":key})
    save_all()

def check_accounts():
    for i in range(len(account)):
        a = account[i]
        print(i+1, "["+ a["status"]+"]", a["game"], "-", a["description"], "- Rp.", a["price"])

def buy_account(cashier):
    check_accounts()
    number = input("Account number to buy (0 to cancel): ")
    if number.isdigit() == False:
        return
    number = int(number) - 1
    if number < 0 or number >= len(account):
        return
    if account[number]["status"] != "available":
        print("Account is not available")
        return

    name = input("customer name: ")
    if name == "":
        return
    m = choose("Payment method: ", methods)
    if m ==-1:
        return
    money = input("Money received (0 if not paid yet): ")
    if money.isdigit() == False:
        return
    money = int(money)

    a = account[number]
    id = "RTX" + str(len(history) + 1)
    description = name + "buy account" + a["game"] + " (" + a["description"] + ") " + methods[m] + ", " + methods[m] + ", cashier " + cashier
    t = transaction(id, description, a["price"])
    a["status"] = "booked"
    if money > t.get_total():
        t.pay()
    print_receipt(t, money=money)
    history.append({"id":id, "description":description, "total":t.get_total(), "status":t.get_status(), "type": "account", "ref":number})
    save_all()

def add_account():
    game_list = list(games)
    g = choose("Choose game: ", game_list)
    if g == -1:
        return
    description = input("Account description [rank, skin, level]:")
    price = input("Account Price (Rp.): ")
    if description == "" or price.isdigit() == False:
        return
    account.append({"game":game_list[g], "descripton":description, "price":int(price), "status":"available"})
    save_all()
    print("Account added")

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
    for i in users:
        employee.append(employee(i["name"],i["hours"],i["salary_status"]))

    report = [finance(history),HRM(employee),production(inventory)]
    for i in report:
        print (i.get_report())

    daily_sales = [("monday",250000),("Tue",670000),("Wed",760000)]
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
        print ("Branch Stock:",merge_sort(outlet))
    
    
def main():
    user = login(users)
    if user == None:
        print("Access denied, you are not registered")
    else:
        if user["role"] == "manager":
            person = manager(name=user["name"])
        else:
            person = cashier(user["name"])
        print("WELCOME", person.name)
    while True:
        show_menu()
        choice = input("Masukkan Nomor Menu: ")
        match choice:
            case "1":
                top_up(person.name)
            case "2":
                check_accounts()
            case "3":
                buy_account()
            case "4":
                add_account()
            case "5":
                display_history()
            case "6":
                if person.see_report():
                    show_report()
                else:
                    print("Only manager can see the report")
            case "7":
                print("GOOD JOB, Thank You for Today")
                break

main()