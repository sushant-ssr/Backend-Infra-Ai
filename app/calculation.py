def add(x: int,y: int):
    return x+y

def subtract(x :int, y : int):
    return x-y

def multiply (x :int, y: int):
    return x*y

def divide(x :int, y :int):
    return x/y


class Insufficient_funds(Exception):
    pass

class Bankacc():
    def __init__(self, starting_balance=0):
        self.balance= starting_balance
    def deposit(self, amount):
        self.balance+=amount
    def withdraw(self, amount):
        if amount>self.balance:
            raise Insufficient_funds("Insufficient funds in accounts")
        self.balance-=amount
    def collect_interest(self):
        self.balance*=1.1