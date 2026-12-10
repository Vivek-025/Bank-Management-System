# =====================================================================
#                          CUSTOM ERRORS
# =====================================================================
# Bank ke saare errors BankException ke bachche hain.
# Isse menu mein ek hi `except BankException` se saare bank errors pakad sakte hain.

class BankException(Exception):
    pass


class TransactionTypeError(BankException):      # Transaction ka type galat ho
    pass


class InvalidAmountError(BankException):        # Amount / balance galat ho
    pass


class InvalidNameError(BankException):          # Holder ka naam galat ho
    pass


class InvalidPinError(BankException):           # Pin ka FORMAT galat ho (4 digit nahi)
    pass


class WrongPinError(BankException):             # Pin ki VALUE galat ho (match nahi hui)
    pass


class InsufficientBalanceError(BankException):  # Withdraw ke baad balance limit se neeche jaata ho
    pass


class InvalidAccountError(BankException):       # Account type galat ho (savings/current ke alawa)
    pass


class AccountNotFoundError(BankException):      # Account number se account nahi mila
    pass


class InvalidTransferError(BankException):      # Transfer galat ho (jaise same account mein)
    pass


class InterestAlreadyAddedError(BankException):  # Is saal ka byaaj pehle hi jud chuka hai
    pass

class AccountLockedError(BankException):         # Account 3 galat pin ke baad lock ho gaya
    pass

class WrongAdminPasswordError(BankException):    # Admin password galat hai
    pass
