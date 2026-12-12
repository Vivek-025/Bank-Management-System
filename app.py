import streamlit as st
import datetime
from bank import Bank # bank.py se Bank class laa rhe hai 
from exceptions import BankException
from account import SavingsAccount
#    └ file: account.py   └ us file ki class

st.set_page_config(page_title='Bank',page_icon='🏦',layout='wide')

DATA_FILE = 'bank_data.json'

if 'bank' not in st.session_state:
    st.session_state.bank=Bank()
    try:
        st.session_state.bank.load_from_file(DATA_FILE)
    except FileNotFoundError:
        pass

bank = st.session_state.bank

def save_file():
    bank.save_to_file(DATA_FILE)

st.sidebar.title("Bank Menu")

option = st.sidebar.radio(
    "Menu",
    [
        "📊 Dashboard",
        "👤 Open Account",
        "💰 Deposit",
        "💸 Withdraw",
        "💳 Check Balance",
        "📜 Transaction History",
        "🔐 Change PIN",
        "💱 Transfer Money",
        "📈 Add Interest",
        "🔓 Unlock Account",
        "👥 Show All Accounts"
    ],
    label_visibility="collapsed"
)

st.sidebar.divider()
st.sidebar.caption("Built with Python OOP + Streamlit")

if option == "📊 Dashboard":
    now = datetime.datetime.now()
    if now.hour < 12:
        greeting = 'Good Morning'
    elif now.hour < 17:
        greeting = 'Good Afternoon'
    else:
        greeting = 'Good Evening'

    st.title("🏦 Welcome to Python Bank")
    st.header(f"{greeting}! Manage your banking operations from one place.")
    st.subheader(f"📅 {now.strftime('%A, %d %B %Y')}")

    stats = bank.get_dashboard_stats()
    col1,col2,col3=st.columns(3)
    col1.metric('Total Accounts', stats['Total Accounts'],border=True)
    col2.metric('Savings Accounts', stats['Savings'],border=True)
    col3.metric('Current Accounts', stats['Current'],border=True)

    st.divider()
    st.subheader('Account Types')
    st.bar_chart(
        {'Type': ['Savings', 'Current'], 'Count': [stats['Savings'], stats['Current']]},
        x='Type',
        y='Count'
    )
    st.divider()
    st.subheader('Account Rules')
    rule1, rule2 = st.columns(2)

    with rule1:
        with st.container(border=True):
            st.markdown('''
**💰 Savings Account**
- Minimum opening balance: ₹1,000
- Balance kabhi ₹1,000 se neeche nahi jaa sakta
- Saal mein ek baar 4% interest milta hai
''')

    with rule2:
        with st.container(border=True):
            st.markdown('''
**💳 Current Account**
- ₹0 se khul sakta hai
- Overdraft: balance ₹-5,000 tak ja sakta hai
- Interest nahi milta
''')
            
    st.divider()
    with st.expander('📖 Quick Guide: har option kya karta hai'):
        st.markdown('''
| Option | Kya karta hai | Kya chahiye |
|---|---|---|
| 👤 Open Account | Naya Savings ya Current account kholta hai | Naam, 4 digit PIN, opening balance |
| 💰 Deposit | Account mein paise jama karta hai | Account number, amount, PIN |
| 💸 Withdraw | Account se paise nikalta hai | Account number, amount, PIN |
| 💳 Check Balance | Balance dikhata hai | Account number, PIN |
| 📜 Transaction History | Saari transactions dikhata hai | Account number, PIN |
| 🔐 Change PIN | PIN badalta hai | Account number, purana PIN, naya PIN |
| 💱 Transfer Money | Ek account se doosre mein paise bhejta hai | Dono account number, amount, sender ka PIN |
| 📈 Add Interest | 4% saalana interest jodta hai (sirf Savings, saal mein ek baar) | Account number, PIN |
| 🔓 Unlock Account | 3 galat PIN se lock hue account ko kholta hai | Account number, Admin password |
| 👥 Show All Accounts | Saare accounts ki list dikhata hai | Kuch nahi |
''')
        
elif option == "👤 Open Account":
    st.title("👤 Open Account")

    with st.form('Open Account Form'):
        account_type = st.selectbox('Account Type',['Savings','Current'])
        holder_name =  st.text_input('Account Holder Name')
        pin = st.text_input('Create 4 Digit Pin',type='password')
        balance = st.number_input('Opening Balance (₹)',min_value=0.0,step=500.0,max_value=10000000.0)
        submitted=st.form_submit_button('Open Account')         

    if submitted:
        try:
            acc=bank.create_account(account_type,holder_name,pin,balance) 
            save_file()
            st.success("Account created successfully!")
            col1,col2=st.columns(2)
            with col1:
                st.header("Your Account Number")
                st.subheader(acc.get_account_number())
            with col2:
                st.header("Account Holder")
                st.subheader(acc.get_holder_name())
        except BankException as e:
            st.error(str(e))
        except ValueError:
            st.error("Please enter a valid number")

elif option == "💰 Deposit":
    st.title("💰 Deposit Money")

    with st.form('Deposit Form'):
        account_number = st.number_input('Account Number',min_value=1001,step=1)
        amount = st.number_input("Deposit Amount (₹)",min_value=0.01,step=100.0)
        pin = st.text_input('Pin',type='password')
        submitted = st.form_submit_button('Deposit')

    if submitted:
        try:
            acc=bank.find_account(account_number)
            if acc is None:
                st.error('Account not found')
            else:
                message=acc.deposit(amount,pin)
                save_file()
                st.success(message)
        except BankException as e:
            save_file()
            st.error(str(e))
        except ValueError:
            st.error("Please enter a valid number")

elif option == "💸 Withdraw":
    st.title("💸 Withdraw Money")

    with st.form('Withdraw Form'):
        account_number = st.number_input('Account Number',min_value=1001,step=1)
        amount = st.number_input("Withdraw Amount (₹)",min_value=0.01,step=100.0)
        pin = st.text_input('Pin',type='password')
        submitted = st.form_submit_button('Withdraw')

    if submitted:
        try:
            acc=bank.find_account(account_number)
            if acc is None:
                st.error('Account not found')
            else:
                message=acc.withdraw(amount,pin)
                save_file()
                st.success(message)
        except BankException as e:
            save_file()
            st.error(str(e))
        except ValueError:
            st.error("Please enter a valid number")


elif option == "💳 Check Balance":
    st.title("💳 Check Account Balance")

    with st.form("Balance Form"):
        account_number = st.number_input("Account Number", min_value=1001, step=1)
        pin = st.text_input("PIN", type="password")
        submitted = st.form_submit_button("Check Balance",)
    
    if submitted:
        try:
            acc = bank.find_account(account_number)
            if acc is None:
                st.error('Account not found')
            else:
                message = acc.check_balance(pin)
                save_file()
                st.metric('Available Balance',f'{message:,.2f}')
        except BankException as e:
                save_file()
                st.error(str(e))
        except ValueError:
                st.error("Please enter a valid number")
            
        
elif option == "📜 Transaction History":
    st.title("📜 Transaction History")

    with st.form('Transaction History Form'):
        account_number = st.number_input('Account Number',min_value=1001,step=1)
        pin = st.text_input('Pin',type='password')
        submitted=st.form_submit_button('Show Transaction History')

    if submitted:
        try:
            acc = bank.find_account(account_number)
            if acc is None:
                st.error('Account not found')
            else:
                history=acc.get_history_table(pin)
                save_file()
                st.dataframe(history, hide_index=True)
        except BankException as e:
            save_file()
            st.error(str(e))
        except ValueError:
            st.error('Please enter a valid number')

elif option == "🔐 Change PIN":
    st.title("🔐 Change Your PIN")

    with st.form('Change Pin Form'):
        account_number = st.number_input('Account Number',min_value=1001,step=1)
        old_pin = st.text_input('Old Pin',type='password')
        new_pin = st.text_input('New Pin',type='password')
        submitted = st.form_submit_button('Change Pin')

    if submitted:
        try:
            acc = bank.find_account(account_number)
            if acc is None:
                st.error('Account not found')
            else:
                result = acc.change_pin(old_pin,new_pin)
                save_file()
                st.success(result)
        except BankException as e:
                save_file()
                st.error(str(e))
        except ValueError:
                st.error('Please enter a valid number')
        

elif option == "💱 Transfer Money":
    st.title("💱 Transfer Money")

    with st.form('Transfer Form'):
        from_account_no = st.number_input('Sender Account Number',min_value=1001,step=1)
        to_account_no = st.number_input('Receiver Account Number',min_value=1001,step=1)
        amount = st.number_input('Amount',min_value=0.01,step=100.0)
        pin = st.text_input('Sender Pin',type='password')
        submitted = st.form_submit_button('Send Money')

    if submitted:
        try:
           message = bank.transfer(from_account_no,to_account_no,amount,pin)
           save_file()
           st.success(message)
        except BankException as e:
            save_file()
            st.error(str(e))
        except ValueError:
            st.error('Please enter a valid number')

elif option == "📈 Add Interest":
    st.title("📈 Add Yearly Interest")
    st.info("This service is available only for Savings Accounts.")

    with st.form('Add Interest Form'):
        account_number = st.number_input('Account Number',min_value=1001,step=1)
        pin = st.text_input('Pin',type='password')
        submitted = st.form_submit_button('Add Interest')

    if submitted:
        try:
            acc = bank.find_account(account_number)
            if acc is None:
                st.error('Account not found')
            elif not isinstance(acc,SavingsAccount):
                st.error('Interest is only for Savings Account')
            else:
                Interest=acc.add_interest(pin)
                save_file()
                st.success(Interest)
        except BankException as e:
            save_file()
            st.error(str(e))
        except ValueError:
            st.error('Please enter a valid number')

elif option == "🔓 Unlock Account":
    st.title("🔓 Unlock Account")
    st.warning("Admin password is required for this operation.")

    with st.form('Unlock Account Form'):
        account_number = st.number_input('Account Number',min_value=1001,step=1)
        admin_password = st.text_input('Admin Password',type='password')
        submitted = st.form_submit_button('Unlock Account')

    if submitted:
        try:
            acc=bank.find_account(account_number)
            if acc is None:
                st.error("Account Not Found")
            elif admin_password == '':
                st.error('Admin password cannot be empty')
            elif not acc.is_admin_password(admin_password):
                st.error('Admin Password is Incorrect')
            elif not acc.is_locked():
                st.info(f'Account Number {account_number} is not locked')
            else:
                acc.unlock()
                save_file()
                st.success(f'Account Number {account_number} Unlocked Successfully')
        except BankException as e:
                save_file()
                st.error(str(e))
        except ValueError:
            st.error('Please enter a valid number')

elif option == "👥 Show All Accounts":
    st.title("👥 All Accounts")

    try:
        accounts=bank.get_accounts_summary()
        if len(accounts) == 0:
            st.info('No Accounts Available')
        else:
            st.dataframe(accounts,hide_index=True)
            st.success(f'Total Accounts : {len(accounts)}')
    except BankException as e:
        st.error(str(e))