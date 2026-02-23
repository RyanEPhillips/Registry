# Check Registry App

A simple keyboard-friendly check register application built using Kivy.

This app allows you to:

- Add deposits
- Add withdrawals
- Automatically calculate running balance
- Persist transactions to a JSON file
- Navigate using keyboard (Tab, Enter, +, - keys)

---

## Features

### Transaction Entry
- Enter a description
- Enter an amount
- Press:
  - `Enter` to deposit
  - `+` to deposit
  - `-` to withdraw

### Keyboard Navigation
- `Tab` cycles through:
  - Description
  - Amount
  - Deposit Button
  - Withdraw Button
- `Enter` activates the selected button
- Numpad supported

### Running Balance
Each transaction automatically updates a running balance displayed:
- In the transaction grid
- At the top of the application

### Data Persistence
Transactions are automatically saved to:

```
registry.json
```

When the app restarts, previous transactions are loaded automatically.

---

## Project Structure

```
main.py
registry.json (auto-created)
README.md
```

---

## Requirements

- Python 3.8+
- Kivy

Install Kivy:

```bash
pip install kivy
```

---

## How to Run

```bash
python main.py
```

---

## How It Works

- Transactions are stored in a list of dictionaries
- Each transaction contains:
  - description
  - amount
  - running balance
- Data is saved using JSON serialization
- UI updates dynamically using Kivy layouts

---

## Future Improvements

- Edit/Delete transactions
- Export to CSV
- Date column
- Dark mode
- Mobile APK build
- SQLite database support

---

## License

Free for personal and educational use.
