# Bank Management System

A bank management system written in Python, built to practise **Object-Oriented Programming (OOP)** and clean input validation.

You can open Savings and Current accounts, deposit, withdraw, transfer money, view transaction history, change your PIN, and earn yearly interest.

It has two interfaces that use the same classes: a **terminal menu** (`main.py`) and a **Streamlit web app** (`app.py`).

🔗 **Live Demo:** https://python-oop-bank-system.streamlit.app

> This is a learning project. Please do not enter real money, real PINs or real personal details in the live demo. The demo may reset its data when the app restarts.

## Features

- Open a **Savings** or **Current** account with a name, 4-digit PIN and opening balance
- Deposit and withdraw money (PIN required for both)
- Check balance and view full transaction history (PIN required)
- Transfer money between accounts (shows as `Transfer Out` / `Transfer In` in the history)
- Change PIN (new PIN must be different from the old one)
- Add yearly interest to Savings accounts (once per year)
- **Account lock:** 3 wrong PIN attempts lock the account, even the correct PIN is rejected after that
- **Admin unlock:** a locked account can only be unlocked with the admin password
- **Show all accounts:** view every account (number, holder, type) without exposing PINs or balances
- **Data saving:** all accounts are saved to a JSON file and loaded again on the next start
- Friendly error messages instead of crashes, for every wrong input

### Web app extras

- **Dashboard:** greeting, today's date, total / savings / current account counts, a bar chart, account rules and a quick guide
- Transaction history and account list shown as tables
- Black and gold theme

## Account types

| | Savings | Current |
|---|---|---|
| Minimum opening balance | ₹1,000 | ₹0 |
| Minimum balance rule | Balance can never go below ₹1,000 | Overdraft allowed up to ₹5,000 (balance can go to -₹5,000) |
| Interest | 4% per year, added once a year | None |

## Validation rules

- Names: letters and spaces only (extra spaces are cleaned up)
- PIN: exactly 4 digits
- Amounts: a real number (no `nan` / `inf`), at most 2 decimal places, and at most ₹1,00,00,000 (1 crore) per transaction
- Account numbers start at 1001 and are never skipped when an account creation fails

## OOP concepts used

| Concept | Where |
|---|---|
| **Abstraction** | `Account` is an abstract class (`ABC`) with an abstract `get_min_balance()` |
| **Inheritance** | `SavingsAccount` and `CurrentAccount` inherit from `Account` |
| **Polymorphism** | `withdraw()` calls `self.get_min_balance()`, and each account type answers differently |
| **Encapsulation** | PIN, balance, holder name and transactions are private (`__name`), accessed only through methods |
| **Data hiding on output** | `get_accounts_summary()` returns new dictionaries with only immutable values (`int`, `str`), so the private account objects (PIN, balance) never leave `Bank` |
| **Composition** | `Bank` has accounts, and each `Account` has `Transaction` records |
| **Class / static methods** | `from_dict()` (classmethod) rebuilds objects from saved data, `is_valid_pin()` and `set_counter()` are static methods |
| **Custom exceptions** | All errors inherit from `BankException`, so the menu and the web app catch them in one place |

The classes never use `input()` or `print()`. They only `return` values or `raise` errors, and only the menu in `bank.py` (or the Streamlit app) talks to the user. This is why the web UI could be added without rewriting the logic.

## Project structure

```
bank_management_system/
├── exceptions.py      # all custom exception classes
├── transaction.py     # Transaction class (one record in the history)
├── account.py         # Account (abstract), SavingsAccount, CurrentAccount
├── bank.py            # Bank class (accounts list, transfer, save/load, terminal menu)
├── main.py            # terminal entry point (loads data at start, saves on exit)
├── app.py             # Streamlit web app
├── requirements.txt   # Python libraries needed for the web app
├── .streamlit/
│   └── config.toml    # web app theme (black and gold)
├── bank_data.json     # saved accounts (created automatically, not uploaded to GitHub)
└── README.md
```

## How to run

### Terminal version

Requires Python 3.8 or newer. No external libraries are needed.

```bash
python main.py
```

You will see this menu:

```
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
```

### Web version (locally)

Requires the `streamlit` library. Recent Streamlit versions need Python 3.11 or newer.

```bash
pip install -r requirements.txt
streamlit run app.py
```

The app opens in your browser (usually at `http://localhost:8501`) with a sidebar menu for every operation.

## Deployment

The web app is deployed on **Streamlit Community Cloud** directly from this GitHub repository. Every `git push` to the `main` branch updates the live app automatically.

Because the app saves data to a local JSON file, the live demo starts with an empty bank and its data can reset when the app restarts. A real application would use a database instead.

## Saving data and PIN lock

- Each class has `to_dict()` / `from_dict()`, so objects can be written to JSON and rebuilt exactly (same account number, balance and history).
- In the terminal version, data is saved when you exit with option `0`. In the web app, data is saved automatically after every operation.
- On the very first run there is no saved file, so a new empty bank starts.
- After loading, the account number counter continues from the biggest saved number, so numbers are never repeated.
- Wrong PIN attempts and the locked state are saved too, so restarting the program does not reset the lock.
- The admin password is stored in `account.py`. This is only for learning, a real bank would never keep it in code. PINs are also saved as plain text in the JSON file, so this project is not meant for real money.

## Sample transaction history

```
08/12/2026 12:56 | Opening Balance | ₹5000.00 | Balance : ₹5000.00
08/12/2026 12:57 | Deposit         | ₹250.50  | Balance : ₹5250.50
08/12/2026 12:58 | Transfer Out    | ₹500.00  | Balance : ₹4750.50
```

## Author

Vivek Sharma · [GitHub](https://github.com/Vivek-025)
