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
    self.stcok[item]=self.stock.get(item,0)+amount

def check(self,item):
    return slef.stock.get(item,0)

    