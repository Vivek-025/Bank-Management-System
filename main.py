from bank import Bank

bank = Bank()

# Start par purana data load karo
try:
    bank.load_from_file()
except FileNotFoundError:       # pehli baar file nahi hogi
    print('Koi purani file nahi mili, naya bank shuru ho raha hai')

bank.menu()

# Menu band hone (0 dabane) ke baad save karo
bank.save_to_file()
print('Data save ho gaya')
