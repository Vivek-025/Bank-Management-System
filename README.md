# Bank Management System

A terminal-based bank management system written in Python, built to practise **Object-Oriented Programming (OOP)** and clean input validation.

You can open Savings and Current accounts, deposit, withdraw, transfer money, view transaction history, change your PIN, and earn yearly interest, all from a simple menu.

## Features

- Open a **Savings** or **Current** account with a name, 4-digit PIN and opening balance
- Deposit and withdraw money (PIN required for withdraw)
- Check balance and view full transaction history (PIN required)
- Transfer money between accounts (shows as `Transfer Out` / `Transfer In` in the history)
- Change PIN (new PIN must be different from the old one)
- Add yearly interest to Savings accounts (once per year)
- Friendly error messages instead of crashes, for every wrong input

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
| **Composition** | `Bank` has accounts, and each `Account` has `Transaction` records |
| **Custom exceptions** | All errors inherit from `BankException`, so the menu catches them in one place |

The classes never use `input()` or `print()`. They only `return` values or `raise` errors, and only the menu in `bank.py` talks to the user. This keeps the logic reusable (for example, for a web UI later).

## Project structure

```
bank_management_system/
├── exceptions.py    # all custom exception classes
├── transaction.py   # Transaction class (one record in the history)
├── account.py       # Account (abstract), SavingsAccount, CurrentAccount
├── bank.py          # Bank class (accounts list, transfer, terminal menu)
├── main.py          # entry point
└── README.md
```

## How to run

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
0. Exit
```

## Sample transaction history

```
08/12/2026 12:56 | Opening Balance | ₹5000.00 | Balance : ₹5000.00
08/12/2026 12:57 | Deposit         | ₹250.50  | Balance : ₹5250.50
08/12/2026 12:58 | Transfer Out    | ₹500.00  | Balance : ₹4750.50
```


## Author

Your Name · [GitHub](https://github.com/your-username)
