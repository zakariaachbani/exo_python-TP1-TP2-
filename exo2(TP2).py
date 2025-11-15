from datetime import datetime
class InsufficientFundsError(Exception):
    pass

class NegativeAmountError(Exception):
    pass
from datetime import datetime

class Account:
    def __init__(self, owner, balance=0.0):
        self.owner = owner
        self.balance = balance
        self.created_at = datetime.now()

    def deposit(self, amount):
        if amount <= 0:
            raise NegativeAmountError("Le montant déposé doit être positif.")
        self.balance += amount

    def withdraw(self, amount):
        if amount <= 0:
            raise NegativeAmountError("Le montant à retirer doit être positif.")
        if amount > self.balance:
            raise InsufficientFundsError("Solde insuffisant.")
        self.balance -= amount

    def transfer(self, other_account, amount):
        self.withdraw(amount)
        other_account.deposit(amount)

    def __str__(self):
        return f"{self.__class__.__name__}({self.owner}, Solde={self.balance:.2f}, Créé le={self.created_at})"
class CheckingAccount(Account):
    pass
class SavingsAccount(Account):
    def __init__(self, owner, balance=0.0, interest_rate=0.02):
        super().__init__(owner, balance)
        self.interest_rate = interest_rate   # 2% par défaut

    def apply_monthly_interest(self):
        interest = self.balance * self.interest_rate
        self.balance += interest
        return interest
if __name__ == "__main__":
    c1 = CheckingAccount("Alice", 500)
    c2 = SavingsAccount("Bob", 1000, interest_rate=0.03)

    c1.deposit(200)
    c1.withdraw(100)

    c1.transfer(c2, 250)

    print("Avant intérêts :", c2)

    gains = c2.apply_monthly_interest()
    print(f"Intérêts ajoutés : {gains:.2f}")

    print("Après intérêts :", c2)

    print("\n---- Résumé ----")
    print(c1)
    print(c2)
