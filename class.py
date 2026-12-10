admin_fee = 2500

class transaction:
    def __init__(self,id,price,description):
        self.__id = id
        self._description = description
        self.__total = price + admin_fee
        self.__status = "unpaid"

    def get_id(self):
        return self.__id

    def get_description(self):
        return self._description

    def get_total(self):
        return self.__total

    def get_status(self):
        return self.__status

    def pay(self):
        self.__status = "paid"

class employee:
    def __init__(self,name,hours,salary_status):
        self.__name = name
        self.__hours = hours
        self.__salary_status = salary_status

class inventory:
    def __init__(self,stock):
        self.stock = stock 

    def update(self,item,amount):
        self.stock[item]=self.stock.get(item,0)+amount

    def check(self,item):
        return self.stock.get(item,0)

class user:
    def __init__(self,name):
        self.name=name

    def see_report(self):
        return False

class manager(user):
    def see_report(self):
        return True

class cashier(user):
    pass


class finance:
    def __init__(self,history):
        self.history = history

    def generate_report(self):
        total = 0
        for i in self.history:
            if i["status"] =="paid":
                total = total + i["total"]
                return "Finance Report: Total Paid Transactions = " + str(total)

class HRM:
    def __init__(self,employees):
        self.employees = employees

    def generate_report(self):
        name = "" 
        for i in self.employees:
            if i.__salary_status == "unpaid":
                name = name + i.__name + ""
                return "HRM Report: Unpaid Employees = " + name

class production:
    def __init__(self,inventory):
        self.inventory = inventory

    def generate_report(self):
        low =""
        for item in self.inventory.stock:
            if self.inventory.stock[item] < 10:
                low = low + item + ", "
        return "Production Report: Low Stock Items = " + low
    