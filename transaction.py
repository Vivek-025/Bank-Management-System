import datetime
import math
from exceptions import TransactionTypeError, InvalidAmountError



# =====================================================================
#                            TRANSACTION
# =====================================================================
# Ek transaction ka record: kab hui, kya type thi, kitne paise, aur uske baad balance kitna bacha.
# Ye record Account ki private list (__transactions) mein jama hota hai.

class Transaction:
    def __init__(self, transaction_type, amount, balance_after):
        # Sirf ye types allowed hain, typo (jaise 'Depsit') par error aayega
        if transaction_type not in ('Deposit', 'Withdraw', 'Transfer Out', 'Transfer In', 'Opening Balance', 'Interest'):
            raise TransactionTypeError("Transaction type allowed is Deposit, Withdraw, Transfer Out, Transfer In, Opening Balance, Interest.")
        # int/float hona chahiye, aur nan / inf nahi (math.isfinite unhe reject karta hai)
        if type(amount) not in (int, float) or not math.isfinite(amount):
            raise InvalidAmountError('Amount can only be int or float')
        if type(balance_after) not in (int, float) or not math.isfinite(balance_after):
            raise InvalidAmountError('Balance after can only be int or float')
        # Amount 0 allowed hai (Current account 0 se khul sakta hai), negative nahi
        if amount < 0:
            raise InvalidAmountError('Amount cannot be negative')
        # balance_after negative ho sakta hai (Current account ka overdraft), isliye uspar sign ka check nahi
        self.__transaction_type = transaction_type
        self.__amount = amount
        self.__balance_after = balance_after
        self.__datetime = datetime.datetime.now().strftime('%d/%m/%Y %H:%M')

    # print(transaction) karne par ye text dikhega (2 decimal places ke saath)
    def __str__(self):
        return f'{self.__datetime} | {self.__transaction_type} | ₹{self.__amount:.2f} | Balance : ₹{self.__balance_after:.2f}'

    # NAYA: Transaction ko dictionary banata hai (file mein save ke liye)
    def to_dict(self):
        return {
            'transaction_type': self.__transaction_type,    # keys underscore wali (from_dict se match)
            'amount': self.__amount,
            'balance_after': self.__balance_after,
            'datetime': self.__datetime
        }

    # NAYA: Dictionary se Transaction wapas banata hai (file se load ke liye)
    @classmethod
    def from_dict(cls, data):
        t = cls(data['transaction_type'], data['amount'], data['balance_after'])
        t.__datetime = data['datetime']                     # purana time wapas (naya time nahi)
        return t
