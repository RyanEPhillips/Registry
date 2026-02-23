# Import built-in module for reading/writing JSON files
import json  

# Import built-in module to interact with the operating system
import os    

# Import the base App class from Kivy (every Kivy app inherits from this)
from kivy.app import App

# Layout that arranges widgets vertically or horizontally
from kivy.uix.boxlayout import BoxLayout      

# Widget used to display text on the screen
from kivy.uix.label import Label              

# Clickable button widget
from kivy.uix.button import Button            

# Text input field widget
from kivy.uix.textinput import TextInput      

# Makes content scrollable when it exceeds screen height
from kivy.uix.scrollview import ScrollView    

# Layout that arranges widgets in rows and columns
from kivy.uix.gridlayout import GridLayout    

# Gives access to keyboard events
from kivy.core.window import Window           

# Used to schedule delayed events (like auto-scroll)
from kivy.clock import Clock                  

# Adds keyboard focus behavior to widgets (like buttons)
from kivy.uix.behaviors import FocusBehavior

from kivy.graphics import Color, Rectangle


# Custom button class that supports keyboard focus (Tab navigation)
class FocusButton(FocusBehavior, Button):
    pass  # No extra code needed — inherits everything


# Name of the file where transactions are saved
DATA_FILE = "registry.json"


# Main application class
class CheckRegistryApp(App):

    # This method builds and returns the UI layout
    def build(self):

        # List that holds all transaction dictionaries in memory
        self.transactions = []

        # Load saved transactions from file (if it exists)
        self.load_data()

        # Main vertical layout for the entire app
        self.main_layout = BoxLayout(
            orientation='vertical',  # Stack children top-to-bottom
            padding=10,              # Space inside layout borders
            spacing=10,              # Space between widgets
        )

        # Label at the top showing current balance
        self.balance_label = Label(
            text=f"Balance: ${self.calculate_balance():.2f}",  # Format to 2 decimals
            size_hint=(1, 0.1),  # Take full width, 10% height
            font_size=30,        # Larger font size for visibility
            color=(0, 3, 0, 1)  # Green color for balance text
        )

        # Add balance label to main layout
        self.main_layout.add_widget(self.balance_label)

        # Create scrollable area for transactions
        self.scroll = ScrollView(size_hint=(1, 0.5))

        # Create grid layout with 3 columns
        self.grid = GridLayout(
            cols=3,                 # 3 columns (Description, Amount, Balance)
            size_hint_y=None,       # Height will grow manually
            spacing=10,             
            padding=5,
            row_default_height=35,  # Fixed row height
            row_force_default=True  # Enforce row height
        )

        # Allow grid height to grow as rows are added
        self.grid.bind(minimum_height=self.grid.setter('height'))

        # Add grid inside scroll view
        self.scroll.add_widget(self.grid)

        # Add scroll view to main layout
        self.main_layout.add_widget(self.scroll)

        # Row for input fields
        input_row = BoxLayout(size_hint=(1, 0.1), spacing=10)

        # Text field for description
        self.description_input = TextInput(
            hint_text="Description",  # Grey placeholder text
            multiline=False           # Enter key submits instead of new line
        )

        # Pressing Enter moves focus to amount field
        self.description_input.bind(on_text_validate=self.focus_amount)

        # Text field for amount
        self.amount_input = TextInput(
            hint_text="Amount",
            multiline=False,
            input_filter="float"  # Only allow numbers/decimals
        )

        # Pressing Enter in amount field triggers deposit
        self.amount_input.bind(on_text_validate=self.enter_pressed)

        # Add input fields to row
        input_row.add_widget(self.description_input)
        input_row.add_widget(self.amount_input)

        # Add input row to main layout
        self.main_layout.add_widget(input_row)

        # Row for deposit and withdraw buttons
        button_layout = BoxLayout(size_hint=(1, 0.1), spacing=10)

        # Deposit button
        self.add_button = FocusButton(text="Deposit (+)")
        self.add_button.bind(on_press=self.add_deposit)

        # Withdraw button
        self.subtract_button = FocusButton(text="Withdraw (-)")
        self.subtract_button.bind(on_press=self.add_withdrawal)

        # Add buttons to layout
        button_layout.add_widget(self.add_button)
        button_layout.add_widget(self.subtract_button)

        # Add button row to main layout
        self.main_layout.add_widget(button_layout)

        # Bind keyboard events globally
        Window.bind(on_key_down=self.on_key_down)

        # Draw existing transactions
        self.update_display()

        # Return the root layout
        return self.main_layout

    # Handle keyboard key presses
    def on_key_down(self, window, key, scancode, codepoint, modifiers):

        # TAB key cycles focus
        if key == 9:

            if self.description_input.focus:
                self.amount_input.focus = True
            elif self.amount_input.focus:
                self.add_button.focus = True
            elif self.add_button.focus:
                self.subtract_button.focus = True
            else:
                self.description_input.focus = True

            return True  # Stop further handling

        # ENTER key (regular + numpad)
        if key in (13, 271):

            if self.add_button.focus:
                self.add_deposit(None)
            elif self.subtract_button.focus:
                self.add_withdrawal(None)
            elif self.amount_input.focus:
                self.add_deposit(None)

            return True

        # Plus key triggers deposit
        if key in (43, 270) or codepoint == "+":
            self.add_deposit(None)
            return True

        # Minus key triggers withdrawal
        if key in (45, 269) or codepoint == "-":
            self.add_withdrawal(None)
            return True

        return False  # Let other keys function normally

    # Move focus to amount field
    def focus_amount(self, instance):
        self.amount_input.focus = True

    # Pressing Enter in amount adds deposit
    def enter_pressed(self, instance):
        self.add_deposit(None)

    # Calculate running balance
    def calculate_balance(self):
        balance = 0

        for t in self.transactions:
            balance += t["amount"]
            t["balance"] = balance  # Store running total

        return balance

    # Wrapper for deposit
    def add_deposit(self, instance):
        self.add_transaction(is_deposit=True)

    # Wrapper for withdrawal
    def add_withdrawal(self, instance):
        self.add_transaction(is_deposit=False)

    # Core transaction logic
    def add_transaction(self, is_deposit):

        description = self.description_input.text.strip()
        amount_text = self.amount_input.text.strip()

        # Prevent empty inputs
        if not description or not amount_text:
            return

        try:
            amount = float(amount_text)
        except ValueError:
            return

        # Make deposit positive, withdrawal negative
        amount = abs(amount) if is_deposit else -abs(amount)

        # Add to transactions list
        self.transactions.append({
            "description": description,
            "amount": amount,
            "balance": 0
        })

        # Save data to file
        self.save_data()

        # Clear inputs
        self.description_input.text = ""
        self.amount_input.text = ""

        # Refresh UI
        self.update_display()

        # Scroll to newest entry
        Clock.schedule_once(self.scroll_to_bottom, 0.1)

        # Return focus to description
        self.description_input.focus = True

    # Update transaction grid display
    def update_display(self):

        self.grid.clear_widgets()

        # Add header row
        self.grid.add_widget(Label(text="[b]Description[/b]", markup=True))
        self.grid.add_widget(Label(text="[b]Amount[/b]", markup=True))
        self.grid.add_widget(Label(text="[b]Balance[/b]", markup=True))

        balance = self.calculate_balance()

        for t in self.transactions:

            self.grid.add_widget(Label(text=t["description"]))

            if t["amount"] >= 0:
                amount_label = Label(
                    text=f"+${t['amount']:.2f}",
                    color=(0, 1, 0, 1)
                )
            else:
                amount_label = Label(
                    text=f"-${abs(t['amount']):.2f}",
                    color=(1, 0, 0, 1)
                )

            self.grid.add_widget(amount_label)
            self.grid.add_widget(Label(text=f"${t['balance']:.2f}"))

        self.balance_label.text = f"Balance: ${balance:.2f}"

    # Scroll to bottom of list
    def scroll_to_bottom(self, *args):
        self.scroll.scroll_y = 0

    # Save transactions to JSON file
    def save_data(self):
        with open(DATA_FILE, "w") as f:
            json.dump(self.transactions, f)

    # Load transactions from file
    def load_data(self):
        if os.path.exists(DATA_FILE):
            try:
                with open(DATA_FILE, "r") as f:
                    self.transactions = json.load(f)
            except json.JSONDecodeError:
                self.transactions = []
        else:
            self.transactions = []


# Run the application
if __name__ == "__main__":
    CheckRegistryApp().run()
