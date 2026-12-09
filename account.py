from abc import ABC, abstractmethod
import datetime
import math
from exceptions import (InvalidNameError, InvalidPinError, InvalidAmountError,
                        WrongPinError, InsufficientBalanceError, InterestAlreadyAddedError)
from transaction import Transaction


# =====================================================================
#                       ACCOUNT (ABSTRACT PARENT)
# =====================================================================
# Savings aur Current account ki common cheezein yahan hain.
# Abstract hai, isliye Account() seedha nahi ban sakta, SavingsAccount ya CurrentAccount hi banenge.
# Har child ko get_min_balance() dena padega (nahi diya to object hi nahi banega).
class Account(ABC):
    __counter = 1001        # Class variable: har naye account ko agla number dene ke liye
    __MAX_AMOUNT = 10000000 # Ek transaction / opening balance ki max limit (1 crore)

    # NAYA: Counter ko agla number set karta hai (load ke baad duplicate number rokne ke liye)
    @staticmethod
    def set_counter(next_number):
        Account.__counter = next_number     # hamesha Account ka asli counter badalta hai

    # Pin sahi format mein hai ya nahi: string ho, sirf (ASCII) digits ho, aur 4 character ka ho
    @staticmethod
    def is_valid_pin(pin):
        return type(pin) == str and pin.isascii() and pin.isdigit() and len(pin) == 4

    # Amount ki saari checks ek jagah: type, nan/inf, max 2 decimal, negative/zero, max limit
    # Sahi ho to amount wapas deta hai, galat ho to InvalidAmountError
    # allow_zero=True sirf opening balance ke liye (Current account 0 se khul sakta hai)
    @staticmethod
    def validate_amount(amount, allow_zero=False):
        if type(amount) not in (int, float) or not math.isfinite(amount):
            raise InvalidAmountError('Amount can only be a valid int or float')
        if round(amount, 2) != amount:
            raise InvalidAmountError('Amount can have maximum 2 decimal places')
        if amount < 0:
            raise InvalidAmountError('Amount cannot be negative')
        if amount == 0 and not allow_zero:
            raise InvalidAmountError('Amount must be greater than zero')
        if amount > Account.__MAX_AMOUNT:
            raise InvalidAmountError(f'Amount cannot be more than {Account.__MAX_AMOUNT}')
        return amount

    # Constructor: pehle saari validation, sabse aakhir mein counter badhta hai
    # (taaki galat data par account number skip na ho)
    def __init__(self, holder_name, pin, balance=0):
        if type(holder_name) != str:
            raise InvalidNameError('Name must be a string')
        name = ' '.join(holder_name.split())        # strip + beech ke extra spaces ek kar deta hai
        if name == '':
            raise InvalidNameError('Name cannot be empty')
        if not name.replace(' ', '').isalpha():     # spaces hata ke sab letters hone chahiye
            raise InvalidNameError('Name can only have letters and spaces')
        if not Account.is_valid_pin(pin):
            raise InvalidPinError('Pin can only be numeric string and should have 4 digits')
        balance = Account.validate_amount(balance, allow_zero=True)     # opening balance 0 ho sakta hai
        self.__account_number = Account.__counter
        self.__holder_name = name
        self.__pin = pin
        self.__balance = balance
        self.__transactions = []
        # Opening balance ko bhi history mein record karte hain (0 se khule account ke liye bhi)
        self.__transactions.append(Transaction('Opening Balance', balance, balance))
        Account.__counter += 1

    # Diya hua pin sahi hai ya nahi (True / False)
    def verify_pin(self, pin):
        return pin == self.__pin

    # Account number private hai, isliye bahar se padhne ke liye getter
    def get_account_number(self):
        return self.__account_number

    # Holder ka naam private hai, isliye bahar se padhne ke liye getter
    def get_holder_name(self):
        return self.__holder_name

    # Balance dekhna (pin zaroori, galat pin par error)
    def check_balance(self, pin):
        if not self.verify_pin(pin):
            raise WrongPinError('Cannot show balance as pin is wrong')
        return self.__balance

    # Pin badalna: pehle purana pin match karo, phir naye pin ka format check karo
    def change_pin(self, old_pin, new_pin):
        if not self.verify_pin(old_pin):
            raise WrongPinError('Cannot change pin as pin is wrong')
        if not Account.is_valid_pin(new_pin):
            raise InvalidPinError('Pin can only be numeric string and should have 4 digits')
        if new_pin == old_pin:
            raise InvalidPinError('New pin cannot be same as old pin')
        self.__pin = new_pin
        return 'Pin changed successfully'

    # Paise jodna. transaction_type se history mein 'Deposit' ya 'Interest' jaisa label jaata hai
    def deposit(self, amount, transaction_type='Deposit'):
        amount = Account.validate_amount(amount)    # type, nan/inf, 2 decimal, zero, max limit
        new_balance = round(self.__balance + amount, 2)
        # Pehle Transaction banao: wo fail hua to balance nahi badlega (paisa aur record sath rahein)
        t = Transaction(transaction_type, amount, new_balance)
        self.__balance = new_balance
        self.__transactions.append(t)
        return f'{amount:.2f} deposited. New Balance = {self.__balance:.2f}'

    # Har child apna minimum balance batayega (Savings: 1000, Current: -5000)
    @abstractmethod
    def get_min_balance(self):
        pass

    # Paise nikalna. Rule child se aata hai (self.get_min_balance()), isliye ye ek hi baar likha hai
    # Order: pehle pin, phir amount, phir minimum balance rule
    def withdraw(self, amount, pin, transaction_type='Withdraw'):
        if not self.verify_pin(pin):
            raise WrongPinError('Cannot withdraw as pin is wrong')
        amount = Account.validate_amount(amount)    # type, nan/inf, 2 decimal, zero, max limit
        new_balance = round(self.__balance - amount, 2)
        if new_balance < self.get_min_balance():
            raise InsufficientBalanceError('Cannot withdraw as account will be below minimum balance')
        t = Transaction(transaction_type, amount, new_balance)
        self.__balance = new_balance
        self.__transactions.append(t)
        return f'{amount:.2f} withdrawn. Remaining balance = {self.__balance:.2f}'

    # Saari transactions ek text mein (har transaction ek line). Pin zaroori
    def show_history(self, pin):
        if not self.verify_pin(pin):
            raise WrongPinError('Cannot show history as pin is wrong')
        if len(self.__transactions) == 0:
            return 'No transaction yet'
        result = ''
        for i in self.__transactions:
            result = result + str(i) + '\n'     # har Transaction object ko text banake jodte hain
        return result.rstrip('\n')              # aakhri extra naya line hata dete hain

    # print(account) karne par account ki ek line ki jaankari (pin aur balance nahi dikhate)
    def __str__(self):
        return f'Account No : {self.__account_number} | Holder : {self.__holder_name} | Type : {type(self).__name__}'

    # NAYA: Account ko dictionary banata hai (file mein save ke liye)
    def to_dict(self):
        transactions_list = []
        for t in self.__transactions:
            transactions_list.append(t.to_dict())       # har Transaction ki dictionary
        return {
            'account_type': type(self).__name__,        # Savings ya Current, load mein kaam aayega
            'account_number': self.__account_number,
            'holder_name': self.__holder_name,
            'pin': self.__pin,
            'balance': self.__balance,
            'transactions': transactions_list
        }

    # NAYA: Dictionary se purana account wapas banata hai (__init__ chalaye bina)
    @classmethod
    def from_dict(cls, data):
        acc = cls.__new__(cls)                          # khaali object, __init__ nahi chalta
        acc.__account_number = data['account_number']   # purana number hi rakho
        acc.__holder_name = data['holder_name']
        acc.__pin = data['pin']
        acc.__balance = data['balance']
        acc.__transactions = []                         # khaali list, ab bharenge
        for item in data['transactions']:
            acc.__transactions.append(Transaction.from_dict(item))  # dict se Transaction object
        return acc



# =====================================================================
#                          SAVINGS ACCOUNT
# =====================================================================
# Minimum opening balance 1000, balance kabhi 1000 se neeche nahi, aur byaaj (4%) milta hai.
class SavingsAccount(Account):
    def __init__(self, holder_name, pin, balance):
        self.__interest_rate = 0.04         # saal ka 4%
        self.__last_interest_year = None    # kis saal byaaj juda tha (None = abhi tak nahi)
        # Ye check parent ke constructor se PEHLE (taaki galat balance par account number skip na ho)
        Account.validate_amount(balance, allow_zero=True)   # type, nan/inf, 2 decimal, max limit
        if balance < 1000:
            raise InvalidAmountError('Minimum opening balance is 1000')
        super().__init__(holder_name, pin, balance)     # baaki validation aur setup parent karega

    # Savings ka rule: balance 1000 se neeche nahi jaana chahiye
    def get_min_balance(self):
        return 1000

    # Balance ka 4% byaaj nikaal ke account mein jodta hai (history mein 'Interest' ke naam se)
    def add_interest(self, pin):
        balance = self.check_balance(pin)       # galat pin par yahin WrongPinError aa jaata hai
        this_year = datetime.date.today().year
        if self.__last_interest_year == this_year:
            raise InterestAlreadyAddedError('Interest for this year is already added')
        interest = round(balance * self.__interest_rate, 2)
        self.deposit(interest, 'Interest')
        self.__last_interest_year = this_year       # deposit safal hone ke BAAD hi saal save karo
        return f'Interest {interest:.2f} added. New balance is {self.check_balance(pin):.2f}'

    # NAYA: Parent ki dictionary mein last_interest_year bhi jodta hai (save ke liye)
    def to_dict(self):
        data = super().to_dict()                                # Account wali dictionary pehle le li
        data['last_interest_year'] = self.__last_interest_year  # nayi key jodi
        return data

    # NAYA: File ki dictionary se Savings account wapas banata hai
    @classmethod
    def from_dict(cls, data):
        acc = super().from_dict(data)                           # Account wala hissa parent bhar deta hai
        acc.__interest_rate = 0.04                              # fixed rule, file se nahi, seedha set
        acc.__last_interest_year = data['last_interest_year']   # ye file se bharo
        return acc


# =====================================================================
#                          CURRENT ACCOUNT
# =====================================================================
# 0 balance se khul sakta hai, aur overdraft milta hai (balance -5000 tak ja sakta hai). Byaaj nahi.

class CurrentAccount(Account):
    def __init__(self, holder_name, pin, balance=0):
        self.__overdraft_limit = 5000
        super().__init__(holder_name, pin, balance)

    # Current ka rule: balance -5000 se neeche nahi jaana chahiye
    def get_min_balance(self):
        return -self.__overdraft_limit

    # NAYA: File ki dictionary se Current account wapas banata hai
    @classmethod
    def from_dict(cls, data):
        acc = super().from_dict(data)       # Account wala hissa parent bhar deta hai
        acc.__overdraft_limit = 5000        # fixed rule, file se nahi, seedha set
        return acc
