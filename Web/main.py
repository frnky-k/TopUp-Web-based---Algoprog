from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs, urlparse
from html import escape
import os, json
from classs import transaction,employee,inventory,manager,cashier,finance,HRM,production
from sorting_updated import insertion_sort, selection_sort, bubble_sort, merge_sort
from datetime import date

def load_file(filename, default):
    if os.path.exists(filename) == False:
        return default
    f = open(filename, "r")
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
    save_file("accounts.json", account)
    save_file("stocks.json", Inventory.stock)
    save_file("history.json", history)

person = None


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

Inventory = inventory(stock)

history = load_file("history.json", [])
methods = ["Cash", "Qris", "GoPay", "OVO", "DANA", "Bank Transfer"]


def read_file(path):
    f = open(path, "r")
    text = f.read()
    f.close()
    return text

def fill(filename, values):
    html = read_file("templates/" + filename)
    for key in values:
        html = html.replace("{{" + key + "}}", str(values[key]))
    return html

def page(filename, values):
    nav = ""
    if person != None:
        nav = "Cashier: " + escape(person.name) + ' <a href="/">Menu</a> <a href="/riwayat">History</a> '
        if person.see_report():
            nav += ' <a href="/laporan">Report</a> '
        nav += '<a href="/logout">Log out</a>'
    return fill('base.html', {'nav':nav, 'isi':fill(filename, values)})

def option(value, text):
    return '<option value="'+ escape(str(value))+ '">' + escape(str(text)) + '</option>'

def method_option():
    result = ""
    for m in methods:
        result += option(m, m)
    return result

def game_option():
    result = ""
    for g in games:
        result += option(g, g)
    return result

def table_row(cells):
    row = '<tr>'
    for cell in cells:
        row += "<td>" + escape(str(cell)) + "</td>"
    return row + "</tr>"



def topup_page(message):
    package = "" 
    for game in games:
        for item in games[game]:
            text = game + "-" + item + "-" + "Rp" + str(games[game][item])
            package += option(game + " | " + item, text)
    return page("topup.html", {"message":message, "package":package, "method": method_option()})

def account_page(chosen_game, message):
    rows =""
    choice = ""
    for number in range(len(account)):
        a = account[number]
        if chosen_game != "" and a["game"] != chosen_game:
            continue
        rows += table_row([a["game"], a["description"], "Rp" + str(a["price"]), a["status"]])
        if a["status"] == "available":
            choice += option(number, a["game"] + " - " + a["description"] + " - " + "Rp" + str(a["price"]))
    return page("akun.html", {"game":option("", "All Games") + game_option(), "row": rows, "message":message, "akun":choice, "method":method_option()})

def receipt_page(t, money):
    if t.get_status() == "paid":
        info = "PAID<br>Money received: Rp" + str(money) + "<br>Change: Rp" + str(money - t.get_total())
    else:
        info = "UNPAID<br>Money received: Rp" + str(money) + "<br>Missing: Rp" + str(t.get_total() - money)
    return page("struk.html", {"kode":t.get_id(), "pesanan":escape(t.get_description()), "total":t.get_total(), "keterangan":info})

def history_page():
    rows = ""
    for i in history:
        status = i["status"]
        if status == "unpaid":
            status += ('<form method="post" action="/lunasi">'
                       '<input type="hidden" name="kode" value="' + i["id"] + '">'
                       '<button>Mark as paid</button></form>')
        rows += ("<tr><td>" + i["id"] + "</td><td>" + escape(i["description"]) + "</td><td>Rp"
                 + str(i["total"]) + "</td><td>" + status + "</td></tr>")
    return page("riwayat.html", {"row":rows})

def report_page():
    employees = []
    for u in users:
        employees.append(employee(u["name"], u["hours"], u["salary_status"]))

    reports = ""
    for r in [finance(history), HRM(employees), production(Inventory)]:
        reports += "<p>" + escape(str(r.generate_report())).replace("\n", "<br>") + "</p>"

    total_per_day = {}
    for i in history:
        if i["status"] == "paid" and "date" in i:
            day = i["date"]
            total_per_day[day] = total_per_day.get(day, 0) + i["total"]
    daily_sales = list(total_per_day.items())

    supplier = [("Digi voucher",5000),("Top Supply",100),("Game Store",6700)]
    outlet = [("Jakarta",10),("Bandung",2),("Bekasi",1)]
    insertion_sort(daily_sales)
    selection_sort(supplier)
    bubble_sort(employees)

    sales_row = ""
    for s in daily_sales:
        sales_row += table_row(s)
    supplier_row = ""
    for s in supplier:
        supplier_row += table_row(s)
    employees_row = ""
    for e in employees:
        employees_row += table_row([e.name, e.hours])
    outlet_row = ""
    for o in merge_sort(outlet):
        outlet_row += table_row(o)
    return page("laporan.html", {"laporan": reports, "penjualan": sales_row, "supplier": supplier_row,
                                 "karyawan": employees_row, "cabang": outlet_row})




def login(name, password):
    global person
    for user in users:
        if user["name"] == name and user["password"] == password:
            if user["role"] == "manager":
                person = manager(name=user["name"])
            else:
                person = cashier(name=user["name"])
            return True
    return False

def finished_sales(kind, ref):
    if kind == "topup":
        Inventory.update(ref, -1)
    else:
        account[ref]["status"] = "sold"

def process_sales(description, price, money, kind, ref):
    id = "RTX" + str(len(history) + 1)
    t = transaction(id, price, description)
    if money >= t.get_total():
        t.pay()
        finished_sales(kind, ref)
    history.append({"id":id, "description":description, "total":t.get_total(), "status":t.get_status(), "type": kind, "ref":ref, "date":str(date.today())})
    save_all()
    return receipt_page(t, money=money)
    

def process_topup(form):
    key = form["paket"]
    game, item = key.split(" | ")
    if not form["uid"].isdigit() or not form["uang"].isdigit():
        return topup_page("Player ID must be a number")
    if not Inventory.check(key):
        return topup_page("Out of Stock")
    description = (form["nama"] + " top up " + game + " " + item + ", ID" + form["uid"] + " " + form.get("server", "") + ", " + form["metode"] + ", cashier: " + person.name)
    return  process_sales(description, games[game][item], int(form["uang"]), "topup", key)

def process_account(form):
    if not form.get("akun", "").isdigit() or not form["uang"].isdigit():
        return account_page("", "Choose an account and enter the money as a number")
    number = int(form["akun"])
    a = account[number]
    if a["status"] != "available":
        return account_page("", "account is not available")
    a["status"] = "booked"
    description = (form["nama"] + " buy account " + a["game"] + " (" + a["description"] + "), "
                   + form["metode"] + ", cashier " + person.name)
    return process_sales(description, a["price"], int(form["uang"]), "account", number)

def add_account(form):
    if form["desk"] == "" or not form["harga"].isdigit():
        return account_page("", "fill in a description and a number for the price")
    account.append({
        "game":form["game"], 
        "description":form["desk"],
        "price":int(form["harga"]),
        "status":"available"
    })
    save_all()
    return account_page("", "Account added")

def mark_paid(code):
    for i in history:
        if i["id"] == code and i["status"] == "unpaid":
            i["status"] = "paid"
            finished_sales(i["type"], i["ref"])
            save_all()



class Handler(BaseHTTPRequestHandler):
    def send(self, content, content_Type ="text/html"):
        self.send_response(200)
        self.send_header("Content-Type", content_Type + "; charset=utf-8")
        self.end_headers()
        self.wfile.write(content.encode("utf-8"))

    def redirect(self, address):
        self.send_response(303)
        self.send_header("Location", address)
        self.end_headers()

    def read_form(self):
        length = int(self.headers["Content-Length"])
        body = self.rfile.read(length).decode("utf-8")
        data = parse_qs(body, keep_blank_values=True)
        form = {}
        for key in data:
            form[key] = data[key][0]
        return form

    def do_GET(self):
        global person
        url = urlparse(self.path)

        if url.path == "/static/style.css":
            self.send(read_file("static/style.css"), "text/css")
        elif url.path == "/static/script.js":
            self.send(read_file("static/script.js"), "application/javascript")
        elif url.path == "/login":
            self.send(page("login.html", {"message": ""}))
        elif url.path == "/logout":
            person = None
            self.redirect("/login")
        elif person == None:
            self.redirect("/login")
        elif url.path == "/topup":
            self.send(topup_page(""))
        elif url.path == "/akun":
            query = parse_qs(url.query)
            self.send(account_page(query.get("game", [""])[0], ""))
        elif url.path == "/tambah":
            self.send(page("tambah.html", {"game":game_option()}))
        elif url.path == "/riwayat":
            self.send(history_page())
        elif url.path == "/laporan" and person.see_report():
            self.send(report_page())
        else:
            self.send(page("menu.html", {}))
    def do_POST(self):
        form = self.read_form()

        if self.path == "/login":
            if login(form.get("name", ""), form.get("pin", "")):
                self.redirect("/")
            else:
                self.send(page("login.html", {"message":"Wrong name or password"}))
        elif person == None:
            self.redirect("/login")
        elif self.path == "/topup":
            self.send(process_topup(form))
        elif self.path == "/akun":
            self.send(process_account(form))
        elif self.path == "/tambah":
            self.send(add_account(form))
        elif self.path == "/lunasi":
            mark_paid(form["kode"])
            self.send(history_page())
        else:
            self.redirect("/")

print("Open http://localhost:8000")
HTTPServer(("localhost", 8000), Handler).serve_forever()
        