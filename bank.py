import json
from exceptions import (InvalidAccountError, AccountNotFoundError, InvalidTransferError,
                        BankException, WrongAdminPasswordError)
from account import Account, SavingsAccount, CurrentAccount


# =====================================================================
#                               BANK
# =====================================================================
# Bank saare accounts ki list rakhta hai (HAS-A), account banata/dhundta hai, aur transfer karwata hai.
# Niche ke menu wale methods (open_account, deposit...) user se input() lete hain aur print() karte hain,
# aur asli kaam upar ke logic wale methods / Account ke methods se karwate hain.

class Bank:
    def __init__(self):
        self.__accounts = []        # saare account objects yahan jama hote hain

    # ---------------------- LOGIC WALE METHODS (input/print nahi) ----------------------

    # Type ke hisaab se Savings ya Current account banata hai aur list mein daalta hai

    def get_accounts_summary(self):
        summary = []
        for acc in self.__accounts:
            if isinstance(acc, SavingsAccount):
                account_type = '💰 Savings'
            else:
                account_type = '💳 Current'
            summary.append({
                'Account No': acc.get_account_number(),
                'Holder': acc.get_holder_name(),
                'Type': account_type
            })
        return summary

    def get_dashboard_stats(self):
        savings=0
        current=0
        for acc in self.__accounts:
            if isinstance(acc,SavingsAccount):
                savings+=1
            else:
                current+=1
        return{
            'Total Accounts':len(self.__accounts),
            'Savings':savings,
            'Current':current
        }

    def create_account(self, account_type, holder_name, pin, balance=0):
        if type(account_type) != str:
            raise InvalidAccountError("Account type can only be either savings or current")
        account_type = account_type.strip().lower()
        if account_type == 'savings':
            acc = SavingsAccount(holder_name, pin, balance)
        elif account_type == 'current':
            acc = CurrentAccount(holder_name, pin, balance)
        else:
            raise InvalidAccountError("Account type can only be either savings or current")
        self.__accounts.append(acc)     # object ban jaane ke BAAD append (galat data par list mein nahi jaata)
        return acc

    # Account number se account object dhundta hai, nahi mila to None
    def find_account(self, account_number):
        for acc in self.__accounts:
            if acc.get_account_number() == account_number:
                return acc              # mil gaya to turant wapas
        return None                     # poori list dekh li, nahi mila

    # Ek account se doosre mein paise bhejta hai
    # Pehle dono accounts check, phir sender se withdraw, phir receiver mein deposit
    # (withdraw fail hua to error aa jaata hai aur deposit chalta hi nahi)
    def transfer(self, from_account_no, to_account_no, amount, pin):
        sender = self.find_account(from_account_no)
        receiver = self.find_account(to_account_no)

        if sender is None:
            raise AccountNotFoundError('Sender account not found')
        if receiver is None:
            raise AccountNotFoundError('Receiver account not found')
        if from_account_no == to_account_no:
            raise InvalidTransferError('Sender and receiver account cannot be same. Use Deposit to add money to your own account.') 
        sender.transfer_out(amount, pin)        # CHANGE: withdraw ki jagah transfer_out ('Transfer Out' label fixed)
        receiver.transfer_in(amount)            # CHANGE: deposit ki jagah transfer_in (receiver ka pin nahi maangta)
        return f'{round(amount, 2):.2f} transferred from account {from_account_no} to account {to_account_no}'


    def save_to_file(self, filename='bank_data.json'):
        data=[]
        for acc in self.__accounts:
            data.append(acc.to_dict())
        with open(filename,'w',encoding='utf-8') as f:
            json.dump(data,f,indent=4)

        # JSON file se saare accounts wapas load karta hai
    def load_from_file(self, filename='bank_data.json'):
        with open(filename, 'r', encoding='utf-8') as f:   # 'r' = padhne ke liye
            data = json.load(f)                            # list of dictionaries
        self.__accounts = []                               # purani list saaf, fir se bharenge
        for item in data:
            if item['account_type'] == 'SavingsAccount':
                acc = SavingsAccount.from_dict(item)       # Savings ka object
            else:
                acc = CurrentAccount.from_dict(item)       # Current ka object
            self.__accounts.append(acc)
        # Sabse bada account number + 1, taaki naya account duplicate na ho
        if len(self.__accounts) > 0:
            biggest = max(acc.get_account_number() for acc in self.__accounts)
            Account.set_counter(biggest + 1)
            
            

    # ---------------------- MENU WALE METHODS (input/print yahin hain) ----------------------

    # User se account number maangta hai aur account object wapas deta hai (nahi mila to error)
    def __ask_account(self):
        account_no = int(input('Enter account number : '))
        result = self.find_account(account_no)
        if result is None:
            raise AccountNotFoundError('Account does not exist')
        return result

    # Option 1: naya account kholna
    def open_account(self):
        account_type = input('Enter Account type (savings / current) : ')
        holder_name = input('Holder name : ')
        pin = input('Enter 4 digit pin : ')
        balance = float(input('Enter opening balance : '))
        acc = self.create_account(account_type, holder_name, pin, balance)
        print(f'Account created! Your account number is {acc.get_account_number()}')

    # Option 2: paise jama karna
    def deposit(self):
        result = self.__ask_account()
        amount = float(input('Enter amount to deposit : '))
        pin = input('Enter Pin : ')
        print(result.deposit(amount,pin))

    # Option 3: paise nikalna
    def withdraw(self):
        result = self.__ask_account()
        pin = input('Enter Pin : ')
        amount = float(input('Enter amount to withdraw : '))
        print(result.withdraw(amount, pin))

    # Option 4: balance dekhna
    def check_balance(self):
        result = self.__ask_account()
        pin = input('Enter Pin : ')
        print(f'Balance is : Rs {result.check_balance(pin):.2f}')

    # Option 5: transaction history dekhna
    def transaction_history(self):
        result = self.__ask_account()
        pin = input('Enter Pin : ')
        print(result.show_history(pin))

    # Option 6: pin badalna
    def change_pin(self):
        result = self.__ask_account()
        old_pin = input('Enter old pin : ')
        new_pin = input('Enter new pin : ')
        print(result.change_pin(old_pin, new_pin))

    # Option 7: ek account se doosre mein paise bhejna
    def send_money(self):
        from_no = int(input('Sender account number : '))
        to_no = int(input('Receiver account number : '))
        amount = float(input('Enter amount : '))
        pin = input('Enter sender pin : ')
        print(self.transfer(from_no, to_no, amount, pin))

    # Option 8: byaaj jodna (sirf Savings account ke liye)
    def add_interest(self):
        result = self.__ask_account()
        if isinstance(result, SavingsAccount):      # Savings ka object hai to hi byaaj
            pin = input('Enter Pin : ')
            print(result.add_interest(pin))
        else:
            print('Interest is only for savings Account !')

      # Option 9: Account Unlock krna
    def unlock_account(self):
        result = self.__ask_account()
        admin_password = input('Enter Admin Password : ')
        if admin_password == '':
            raise WrongAdminPasswordError('Admin password cannot be empty')
        if not Account.is_admin_password(admin_password):
            raise WrongAdminPasswordError('Admin password is wrong')
        print(result.unlock())

       # Option 10: Saare Accounts Dikhana
    def show_all_accounts(self):
        if len(self.__accounts) == 0:
            print('No accounts available')
            return 
        print(f'{"Account No":^20}{"Holder":^15}{"Type":^15}')
        for acc in self.__accounts:
            print(acc)
        print('Total Accounts : ',len(self.__accounts))
        
        
    # Main menu: loop baar-baar menu dikhata hai jab tak user 0 (Exit) na dabaye
    # Option ka method khatam hote hi loop wapas upar aata hai (recursion nahi, isliye stack nahi badhta)
    def menu(self):
        while True:
            choice = input('''
            === BANK MENU ===
            1. Open Account
            2. Deposit
            3. Withdraw
            4. Check Balance
            5. Transaction History
            6. Change Pin
            7. Send Money
            8. Add Interest (Savings Only)
            9. Unlock Account
            10. Show All Accounts
            0. Exit
            Enter choice : ''').strip()

            try:
                if choice == '0':
                    print('Thank you for banking with us. Goodbye!')
                    break
                elif choice == '1':
                    self.open_account()
                elif choice == '2':
                    self.deposit()
                elif choice == '3':
                    self.withdraw()
                elif choice == '4':
                    self.check_balance()
                elif choice == '5':
                    self.transaction_history()
                elif choice == '6':
                    self.change_pin()
                elif choice == '7':
                    self.send_money()
                elif choice == '8':
                    self.add_interest()
                elif choice == '9':
                    self.unlock_account()
                elif choice == '10':
                    self.show_all_accounts()
                else:
                    print('Invalid choice')
            except BankException as e:      # classes ke raise kiye hue saare bank errors
                print('Error :', e)
            except ValueError:              # int() / float() mein galat cheez (jaise 'abc')
                print('Please Enter a valid Number !')
