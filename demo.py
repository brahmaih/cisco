class BankAccount:
    def __init__(self,name,balance):
        self.name=name
        self.balance=balance
    def showBalance(self):
        print(self.name,"has balance",self.balance)
    def deposit(self,depositAmount):
        if depositAmount<0:
            print("enter amount greater than 0")
        else:
            self.balance+=depositAmount
            print("deposit successfully")
    def withdraw(self,withdrawAmount):
        if withdrawAmount<0:
            print("enter valid amount")
        elif withdrawAmount>self.balance:
            print("amount is greater than balance")
        else:
            self.balance-=withdrawAmount
            print("withdraw successfully")
acc1= BankAccount("dileep",50000)
while True:
    print("\n bank menu")
    print("1.Check Balance")
    print("2.Deposit Amount")
    print("3.WithDraw Amount")
    print("4.Exit")
    choice=input("enter choice")
    if choice=="1":
        acc1.showBalance()
    elif choice=="2":
        amount=int(input("enter a amount"))
        acc1.deposit(amount)
    elif choice=="3":
        amount=int(input("enter a amount"))
        acc1.withdraw(amount)
    else:
        print("thanks for banking")

        