import sys
import sqlite3
import requests
import json
import hashlib
import secrets
import time
from datetime import datetime, timedelta
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, 
                             QHBoxLayout, QLabel, QLineEdit, QPushButton, 
                             QComboBox, QListWidget, QListWidgetItem, QMessageBox,
                             QTabWidget, QGroupBox, QFormLayout, QDateEdit, 
                             QSpinBox, QProgressBar, QTextEdit, QCheckBox,
                             QStackedWidget, QDialog, QDialogButtonBox)
from PyQt5.QtCore import Qt, QDate, QTimer, QSettings
from PyQt5.QtGui import QFont, QIcon, QPalette, QColor
import threading

class LoginWindow(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Login - Savings Automation")
        self.setModal(True)
        self.setFixedSize(400, 300)
        
        self.initUI()
        
    def initUI(self):
        layout = QVBoxLayout()
        
        # Title
        title = QLabel("Savings Automation")
        title.setFont(QFont("Arial", 18, QFont.Bold))
        title.setAlignment(Qt.AlignCenter)
        layout.addWidget(title)
        
        # Subtitle
        subtitle = QLabel("Secure Login")
        subtitle.setFont(QFont("Arial", 12))
        subtitle.setAlignment(Qt.AlignCenter)
        layout.addWidget(subtitle)
        
        layout.addSpacing(20)
        
        # Form
        form_layout = QFormLayout()
        
        self.username_input = QLineEdit()
        self.username_input.setPlaceholderText("Enter your username")
        form_layout.addRow("Username:", self.username_input)
        
        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText("Enter your password")
        self.password_input.setEchoMode(QLineEdit.Password)
        form_layout.addRow("Password:", self.password_input)
        
        self.remember_me = QCheckBox("Remember me")
        form_layout.addRow("", self.remember_me)
        
        layout.addLayout(form_layout)
        
        # Buttons
        button_layout = QVBoxLayout()
        
        login_btn = QPushButton("Login")
        login_btn.clicked.connect(self.attempt_login)
        button_layout.addWidget(login_btn)
        
        register_btn = QPushButton("Create New Account")
        register_btn.clicked.connect(self.show_registration)
        button_layout.addWidget(register_btn)
        
        layout.addLayout(button_layout)
        
        # Status label
        self.status_label = QLabel("")
        self.status_label.setStyleSheet("color: red;")
        layout.addWidget(self.status_label)
        
        self.setLayout(layout)
        
    def attempt_login(self):
        username = self.username_input.text()
        password = self.password_input.text()
        
        if not username or not password:
            self.status_label.setText("Please enter both username and password")
            return
            
        # Verify credentials
        if self.parent().verify_login(username, password):
            if self.remember_me.isChecked():
                self.parent().settings.setValue("remember_username", username)
            self.accept()
        else:
            self.status_label.setText("Invalid username or password")
            
    def show_registration(self):
        self.parent().show_registration_dialog()

class RegistrationWindow(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Create Account - Savings Automation")
        self.setModal(True)
        self.setFixedSize(450, 400)
        
        self.initUI()
        
    def initUI(self):
        layout = QVBoxLayout()
        
        # Title
        title = QLabel("Create New Account")
        title.setFont(QFont("Arial", 18, QFont.Bold))
        title.setAlignment(Qt.AlignCenter)
        layout.addWidget(title)
        
        layout.addSpacing(20)
        
        # Form
        form_layout = QFormLayout()
        
        self.username_input = QLineEdit()
        self.username_input.setPlaceholderText("Choose a username")
        form_layout.addRow("Username:", self.username_input)
        
        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText("Create a strong password")
        self.password_input.setEchoMode(QLineEdit.Password)
        form_layout.addRow("Password:", self.password_input)
        
        self.confirm_password_input = QLineEdit()
        self.confirm_password_input.setPlaceholderText("Confirm your password")
        self.confirm_password_input.setEchoMode(QLineEdit.Password)
        form_layout.addRow("Confirm Password:", self.confirm_password_input)
        
        self.email_input = QLineEdit()
        self.email_input.setPlaceholderText("your.email@example.com")
        form_layout.addRow("Email:", self.email_input)
        
        self.phone_input = QLineEdit()
        self.phone_input.setPlaceholderText("Optional phone number")
        form_layout.addRow("Phone:", self.phone_input)
        
        layout.addLayout(form_layout)
        
        # Buttons
        button_layout = QHBoxLayout()
        
        register_btn = QPushButton("Create Account")
        register_btn.clicked.connect(self.attempt_registration)
        button_layout.addWidget(register_btn)
        
        cancel_btn = QPushButton("Cancel")
        cancel_btn.clicked.connect(self.reject)
        button_layout.addWidget(cancel_btn)
        
        layout.addLayout(button_layout)
        
        # Status label
        self.status_label = QLabel("")
        self.status_label.setStyleSheet("color: red;")
        layout.addWidget(self.status_label)
        
        self.setLayout(layout)
        
    def attempt_registration(self):
        username = self.username_input.text()
        password = self.password_input.text()
        confirm_password = self.confirm_password_input.text()
        email = self.email_input.text()
        phone = self.phone_input.text()
        
        if not username or not password or not confirm_password:
            self.status_label.setText("Please fill all required fields")
            return
            
        if password != confirm_password:
            self.status_label.setText("Passwords do not match")
            return
            
        if len(password) < 6:
            self.status_label.setText("Password must be at least 6 characters")
            return
            
        # Check if username already exists
        if self.parent().user_exists(username):
            self.status_label.setText("Username already exists")
            return
            
        # Create the user
        if self.parent().create_user(username, password, email, phone):
            self.status_label.setText("Account created successfully! You can now login.")
            QTimer.singleShot(2000, self.accept)
        else:
            self.status_label.setText("Error creating account")

class BankAPI:
    """Simulated bank API class for demonstration purposes"""
    
    @staticmethod
    def get_account_balance(account_id, api_key):
        """Get current account balance"""
        # In a real implementation, this would call the actual bank API
        # For demo, we return a simulated balance
        return Decimal('1500.00')
    
    @staticmethod
    def get_transactions(account_id, api_key, since_date):
        """Get recent transactions"""
        # Simulated transaction data
        transactions = [
            {'id': '1', 'date': '2023-10-05', 'amount': '2000.00', 'type': 'credit', 'description': 'Salary'},
            {'id': '2', 'date': '2023-10-03', 'amount': '150.00', 'type': 'debit', 'description': 'Electricity Bill'},
            {'id': '3', 'date': '2023-10-01', 'amount': '500.00', 'type': 'credit', 'description': 'Freelance Work'},
        ]
        return transactions
    
    @staticmethod
    def initiate_transfer(account_from, account_to, amount, api_key):
        """Initiate a transfer between accounts"""
        # In a real implementation, this would call the actual bank API
        # For demo, we simulate a successful transfer
        return {'status': 'success', 'transaction_id': 'T123456789'}
    
    @staticmethod
    def get_exchange_rate(from_currency, to_currency):
        """Get current exchange rate"""
        # Simulated exchange rate - in real implementation, use a financial API
        rates = {
            'USD': {'EUR': 0.85, 'GBP': 0.73, 'NGN': 410.50, 'KES': 110.75, 'GHS': 5.80},
            'EUR': {'USD': 1.18, 'GBP': 0.86, 'NGN': 483.20, 'KES': 130.25, 'GHS': 6.82},
            'GBP': {'USD': 1.37, 'EUR': 1.16, 'NGN': 562.30, 'KES': 151.50, 'GHS': 7.95},
            'NGN': {'USD': 0.0024, 'EUR': 0.0021, 'GBP': 0.0018, 'KES': 0.27, 'GHS': 0.014},
            'KES': {'USD': 0.0090, 'EUR': 0.0077, 'GBP': 0.0066, 'NGN': 3.70, 'GHS': 0.052},
            'GHS': {'USD': 0.172, 'EUR': 0.147, 'GBP': 0.126, 'NGN': 71.20, 'KES': 19.25},
        }
        
        if from_currency in rates and to_currency in rates[from_currency]:
            return Decimal(str(rates[from_currency][to_currency]))
        return Decimal('1.0')  # Default to 1:1 if not found

class SavingsApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.settings = QSettings("SavingsApp", "SavingsAutomation")
        self.current_user_id = None
        self.logged_in = False
        
        self.initDatabase()
        self.initUI()
        
    def initUI(self):
        self.setWindowTitle('Savings Automation Assistant with Auto-Deduction')
        self.setGeometry(100, 100, 900, 700)
        
        # Apply a modern style
        self.setStyleSheet("""
            QMainWindow {
                background-color: #f5f5f5;
            }
            QGroupBox {
                font-weight: bold;
                border: 2px solid #cccccc;
                border-radius: 5px;
                margin-top: 1ex;
                padding-top: 10px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 5px 0 5px;
            }
            QPushButton {
                background-color: #4CAF50;
                border: none;
                color: white;
                padding: 8px 16px;
                text-align: center;
                text-decoration: none;
                font-size: 14px;
                margin: 4px 2px;
                border-radius: 4px;
            }
            QPushButton:hover {
                background-color: #45a049;
            }
            QPushButton:disabled {
                background-color: #cccccc;
            }
            QListWidget {
                border: 1px solid #cccccc;
                border-radius: 4px;
                background-color: white;
            }
            QLineEdit, QComboBox, QDateEdit {
                padding: 6px;
                border: 1px solid #cccccc;
                border-radius: 4px;
                background-color: white;
            }
        """)
        
        # Create stacked widget for login/main app
        self.stacked_widget = QStackedWidget()
        self.setCentralWidget(self.stacked_widget)
        
        # Login page
        self.login_widget = QWidget()
        self.login_layout = QVBoxLayout(self.login_widget)
        
        # Main app page
        self.main_widget = QWidget()
        self.main_layout = QVBoxLayout(self.main_widget)
        
        # Add widgets to stack
        self.stacked_widget.addWidget(self.login_widget)
        self.stacked_widget.addWidget(self.main_widget)
        
        # Show login initially
        self.stacked_widget.setCurrentIndex(0)
        
        # Setup login UI
        self.setupLoginUI()
        
    def setupLoginUI(self):
        # Welcome message
        welcome_label = QLabel("Welcome to Savings Automation")
        welcome_label.setFont(QFont("Arial", 20, QFont.Bold))
        welcome_label.setAlignment(Qt.AlignCenter)
        self.login_layout.addWidget(welcome_label)
        
        # Description
        desc_label = QLabel("Automate your savings and achieve your financial goals")
        desc_label.setFont(QFont("Arial", 12))
        desc_label.setAlignment(Qt.AlignCenter)
        self.login_layout.addWidget(desc_label)
        
        self.login_layout.addStretch()
        
        # Login button
        login_btn = QPushButton("Login to Your Account")
        login_btn.clicked.connect(self.show_login_dialog)
        self.login_layout.addWidget(login_btn)
        
        # Register button
        register_btn = QPushButton("Create New Account")
        register_btn.clicked.connect(self.show_registration_dialog)
        self.login_layout.addWidget(register_btn)
        
        self.login_layout.addStretch()
        
        # Footer
        footer_label = QLabel("Secure • Private • Encrypted")
        footer_label.setFont(QFont("Arial", 10))
        footer_label.setAlignment(Qt.AlignCenter)
        self.login_layout.addWidget(footer_label)
        
    def setupMainUI(self):
        # Clear any existing layout
        for i in reversed(range(self.main_layout.count())): 
            self.main_layout.itemAt(i).widget().setParent(None)
        
        # Create tabs for the main application
        tabs = QTabWidget()
        self.main_layout.addWidget(tabs)
        
        # Add user info bar
        user_bar = QWidget()
        user_layout = QHBoxLayout(user_bar)
        user_layout.addWidget(QLabel(f"Welcome, {self.get_username()}!"))
        
        logout_btn = QPushButton("Logout")
        logout_btn.clicked.connect(self.logout)
        logout_btn.setFixedWidth(100)
        user_layout.addWidget(logout_btn)
        
        self.main_layout.addWidget(user_bar)
        
        # Setup tabs
        self.setup_accounts_tab(tabs)
        self.setup_transfer_tab(tabs)
        self.setup_goals_tab(tabs)
        self.setup_history_tab(tabs)
        self.setup_dashboard_tab(tabs)
        
        # Status bar
        self.statusBar().showMessage('Ready')
        
    def initDatabase(self):
        self.conn = sqlite3.connect('savings.db')
        self.cursor = self.conn.cursor()
        
        # Create users table if it doesn't exist
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE,
                password_hash TEXT,
                salt TEXT,
                email TEXT,
                phone TEXT,
                created_date TEXT,
                last_login TEXT
            )
        ''')
        
        # Create tables if they don't exist (with user_id foreign key)
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS accounts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                name TEXT,
                type TEXT,
                account_id TEXT,
                api_key TEXT,
                currency TEXT,
                is_active INTEGER DEFAULT 1,
                auto_deduct INTEGER DEFAULT 1,
                FOREIGN KEY(user_id) REFERENCES users(id)
            )
        ''')
        
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS transfers (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                amount REAL,
                frequency TEXT,
                next_date TEXT,
                account_from TEXT,
                account_to TEXT,
                FOREIGN KEY(user_id) REFERENCES users(id)
            )
        ''')
        
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS goals (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                name TEXT,
                target_amount REAL,
                current_amount REAL,
                target_date TEXT,
                FOREIGN KEY(user_id) REFERENCES users(id)
            )
        ''')
        
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                date TEXT,
                amount REAL,
                description TEXT,
                currency TEXT,
                FOREIGN KEY(user_id) REFERENCES users(id)
            )
        ''')
        
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS savings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                total_amount REAL DEFAULT 0,
                currency TEXT DEFAULT 'USD',
                FOREIGN KEY(user_id) REFERENCES users(id)
            )
        ''')
        
        self.conn.commit()
        
    def hash_password(self, password, salt=None):
        """Hash a password with a salt"""
        if salt is None:
            salt = secrets.token_hex(16)
        return hashlib.pbkdf2_hmac('sha256', password.encode(), salt.encode(), 100000).hex(), salt
        
    def verify_password(self, stored_hash, salt, provided_password):
        """Verify a password against stored hash and salt"""
        password_hash, _ = self.hash_password(provided_password, salt)
        return password_hash == stored_hash
        
    def user_exists(self, username):
        """Check if a username already exists"""
        self.cursor.execute("SELECT COUNT(*) FROM users WHERE username = ?", (username,))
        return self.cursor.fetchone()[0] > 0
        
    def create_user(self, username, password, email, phone):
        """Create a new user account"""
        try:
            password_hash, salt = self.hash_password(password)
            created_date = datetime.now().isoformat()
            
            self.cursor.execute(
                "INSERT INTO users (username, password_hash, salt, email, phone, created_date) VALUES (?, ?, ?, ?, ?, ?)",
                (username, password_hash, salt, email, phone, created_date)
            )
            
            # Create savings record for the user
            user_id = self.cursor.lastrowid
            self.cursor.execute(
                "INSERT INTO savings (user_id, total_amount, currency) VALUES (?, 0, 'USD')",
                (user_id,)
            )
            
            self.conn.commit()
            return True
        except Exception as e:
            print(f"Error creating user: {e}")
            return False
            
    def verify_login(self, username, password):
        """Verify user login credentials"""
        try:
            self.cursor.execute(
                "SELECT id, password_hash, salt FROM users WHERE username = ?", 
                (username,)
            )
            result = self.cursor.fetchone()
            
            if result and self.verify_password(result[1], result[2], password):
                self.current_user_id = result[0]
                
                # Update last login
                self.cursor.execute(
                    "UPDATE users SET last_login = ? WHERE id = ?",
                    (datetime.now().isoformat(), self.current_user_id)
                )
                self.conn.commit()
                
                self.logged_in = True
                self.loadData()
                self.setupMainUI()
                self.stacked_widget.setCurrentIndex(1)  # Switch to main app
                return True
                
            return False
        except Exception as e:
            print(f"Login error: {e}")
            return False
            
    def get_username(self):
        """Get the current username"""
        if not self.current_user_id:
            return "Guest"
            
        self.cursor.execute(
            "SELECT username FROM users WHERE id = ?", 
            (self.current_user_id,)
        )
        result = self.cursor.fetchone()
        return result[0] if result else "Guest"
        
    def show_login_dialog(self):
        """Show the login dialog"""
        login_dialog = LoginWindow(self)
        if login_dialog.exec_() == QDialog.Accepted:
            # Login successful
            pass
            
    def show_registration_dialog(self):
        """Show the registration dialog"""
        registration_dialog = RegistrationWindow(self)
        registration_dialog.exec_()
        
    def logout(self):
        """Log out the current user"""
        self.current_user_id = None
        self.logged_in = False
        self.stacked_widget.setCurrentIndex(0)  # Switch to login screen
        
    def loadData(self):
        if not self.current_user_id:
            return
            
        # Load accounts
        if hasattr(self, 'accounts_list'):
            self.accounts_list.clear()
            self.cursor.execute("SELECT * FROM accounts WHERE user_id = ? AND is_active = 1", (self.current_user_id,))
            accounts = self.cursor.fetchall()
            for account in accounts:
                item = QListWidgetItem(f"{account[2]} ({account[3]}) - {account[6]}")
                item.setData(Qt.UserRole, account[0])
                self.accounts_list.addItem(item)
                
        # Load transfers
        if hasattr(self, 'transfers_list'):
            self.transfers_list.clear()
            self.cursor.execute("SELECT * FROM transfers WHERE user_id = ?", (self.current_user_id,))
            transfers = self.cursor.fetchall()
            for transfer in transfers:
                item = QListWidgetItem(f"{transfer[2]} {transfer[6]} - {transfer[3]} - Next: {transfer[4]}")
                item.setData(Qt.UserRole, transfer[0])
                self.transfers_list.addItem(item)
                
        # Load goals
        if hasattr(self, 'goals_list'):
            self.goals_list.clear()
            self.cursor.execute("SELECT * FROM goals WHERE user_id = ?", (self.current_user_id,))
            goals = self.cursor.fetchall()
            for goal in goals:
                progress = (goal[4] / goal[3]) * 100 if goal[3] > 0 else 0
                item = QListWidgetItem(f"{goal[2]} - ${goal[4]:.2f} / ${goal[3]:.2f} ({progress:.1f}%) - Due: {goal[5]}")
                item.setData(Qt.UserRole, goal[0])
                self.goals_list.addItem(item)
                
        # Load history
        if hasattr(self, 'history_list'):
            self.history_list.clear()
            self.cursor.execute("SELECT * FROM history WHERE user_id = ? ORDER BY date DESC LIMIT 20", (self.current_user_id,))
            history = self.cursor.fetchall()
            for record in history:
                self.history_list.addItem(f"{record[2]} - {record[5]} {record[3]:.2f} - {record[4]}")
                
        # Update dashboard
        if hasattr(self, 'updateDashboard'):
            self.updateDashboard()
        
    def setup_accounts_tab(self, tabs):
        accounts_tab = QWidget()
        layout = QVBoxLayout(accounts_tab)
        
        # Form for adding accounts
        form_group = QGroupBox("Connect Bank Account or Mobile Money")
        form_layout = QFormLayout(form_group)
        
        self.account_name_input = QLineEdit()
        self.account_name_input.setPlaceholderText("e.g., My Bank Account")
        form_layout.addRow("Account Name:", self.account_name_input)
        
        self.account_type_combo = QComboBox()
        self.account_type_combo.addItems(["Bank Account", "Mobile Money"])
        form_layout.addRow("Account Type:", self.account_type_combo)
        
        self.account_id_input = QLineEdit()
        self.account_id_input.setPlaceholderText("Account ID or Phone Number")
        form_layout.addRow("Account ID:", self.account_id_input)
        
        self.api_key_input = QLineEdit()
        self.api_key_input.setPlaceholderText("API Key or Access Token")
        self.api_key_input.setEchoMode(QLineEdit.Password)
        form_layout.addRow("API Key:", self.api_key_input)
        
        self.currency_combo = QComboBox()
        self.currency_combo.addItems(["USD", "EUR", "GBP", "NGN", "KES", "GHS"])
        form_layout.addRow("Currency:", self.currency_combo)
        
        self.auto_deduct_check = QCheckBox("Automatically deduct 20% of incoming funds")
        self.auto_deduct_check.setChecked(True)
        form_layout.addRow(self.auto_deduct_check)
        
        add_button = QPushButton("Connect Account")
        add_button.clicked.connect(self.addAccount)
        form_layout.addRow(add_button)
        
        layout.addWidget(form_group)
        
        # List of connected accounts
        self.accounts_list = QListWidget()
        layout.addWidget(QLabel("Connected Accounts:"))
        layout.addWidget(self.accounts_list)
        
        # Buttons for managing accounts
        button_layout = QHBoxLayout()
        remove_button = QPushButton("Remove Account")
        remove_button.clicked.connect(self.removeAccount)
        refresh_button = QPushButton("Refresh Balances")
        refresh_button.clicked.connect(self.refreshBalances)
        button_layout.addWidget(remove_button)
        button_layout.addWidget(refresh_button)
        layout.addLayout(button_layout)
        
        tabs.addTab(accounts_tab, "Accounts")
        
    def setup_transfer_tab(self, tabs):
        transfer_tab = QWidget()
        layout = QVBoxLayout(transfer_tab)
        
        # Form for new transfers
        form_group = QGroupBox("Set Up Automatic Transfer")
        form_layout = QFormLayout(form_group)
        
        self.amount_input = QLineEdit()
        self.amount_input.setPlaceholderText("Enter amount")
        form_layout.addRow("Amount:", self.amount_input)
        
        self.frequency_combo = QComboBox()
        self.frequency_combo.addItems(["Weekly", "Biweekly", "Monthly"])
        form_layout.addRow("Frequency:", self.frequency_combo)
        
        self.next_date_edit = QDateEdit()
        self.next_date_edit.setDate(QDate.currentDate())
        self.next_date_edit.setCalendarPopup(True)
        form_layout.addRow("Next Transfer Date:", self.next_date_edit)
        
        self.account_from_input = QLineEdit()
        self.account_from_input.setPlaceholderText("e.g., Checking Account")
        form_layout.addRow("From Account:", self.account_from_input)
        
        self.account_to_input = QLineEdit()
        self.account_to_input.setPlaceholderText("e.g., Savings Account")
        form_layout.addRow("To Account:", self.account_to_input)
        
        add_button = QPushButton("Add Transfer")
        add_button.clicked.connect(self.addTransfer)
        form_layout.addRow(add_button)
        
        layout.addWidget(form_group)
        
        # List of scheduled transfers
        self.transfers_list = QListWidget()
        layout.addWidget(QLabel("Scheduled Transfers:"))
        layout.addWidget(self.transfers_list)
        
        # Buttons for managing transfers
        button_layout = QHBoxLayout()
        remove_button = QPushButton("Remove Selected")
        remove_button.clicked.connect(self.removeTransfer)
        simulate_button = QPushButton("Simulate Transfer")
        simulate_button.clicked.connect(self.simulateTransfer)
        button_layout.addWidget(remove_button)
        button_layout.addWidget(simulate_button)
        layout.addLayout(button_layout)
        
        tabs.addTab(transfer_tab, "Automatic Transfers")
        
    def setup_goals_tab(self, tabs):
        goals_tab = QWidget()
        layout = QVBoxLayout(goals_tab)
        
        # Form for new goals
        form_group = QGroupBox("Set Savings Goal")
        form_layout = QFormLayout(form_group)
        
        self.goal_name_input = QLineEdit()
        self.goal_name_input.setPlaceholderText("e.g., Emergency Fund")
        form_layout.addRow("Goal Name:", self.goal_name_input)
        
        self.target_amount_input = QLineEdit()
        self.target_amount_input.setPlaceholderText("Enter target amount")
        form_layout.addRow("Target Amount:", self.target_amount_input)
        
        self.target_date_edit = QDateEdit()
        self.target_date_edit.setDate(QDate.currentDate().addMonths(6))
        self.target_date_edit.setCalendarPopup(True)
        form_layout.addRow("Target Date:", self.target_date_edit)
        
        add_goal_button = QPushButton("Add Goal")
        add_goal_button.clicked.connect(self.addGoal)
        form_layout.addRow(add_goal_button)
        
        layout.addWidget(form_group)
        
        # List of goals
        self.goals_list = QListWidget()
        layout.addWidget(QLabel("Your Savings Goals:"))
        layout.addWidget(self.goals_list)
        
        # Buttons for managing goals
        button_layout = QHBoxLayout()
        add_to_goal_button = QPushButton("Add to Selected Goal")
        add_to_goal_button.clicked.connect(self.addToGoal)
        remove_goal_button = QPushButton("Remove Goal")
        remove_goal_button.clicked.connect(self.removeGoal)
        button_layout.addWidget(add_to_goal_button)
        button_layout.addWidget(remove_goal_button)
        layout.addLayout(button_layout)
        
        tabs.addTab(goals_tab, "Savings Goals")
        
    def setup_history_tab(self, tabs):
        history_tab = QWidget()
        layout = QVBoxLayout(history_tab)
        
        self.history_list = QListWidget()
        layout.addWidget(QLabel("Recent Transfer History:"))
        layout.addWidget(self.history_list)
        
        clear_button = QPushButton("Clear History")
        clear_button.clicked.connect(self.clearHistory)
        layout.addWidget(clear_button)
        
        tabs.addTab(history_tab, "History")
        
    def setup_dashboard_tab(self, tabs):
        dashboard_tab = QWidget()
        layout = QVBoxLayout(dashboard_tab)
        
        # Total savings display
        savings_group = QGroupBox("Total Savings")
        savings_layout = QVBoxLayout(savings_group)
        
        self.total_savings_label = QLabel("$0.00 USD")
        self.total_savings_label.setFont(QFont("Arial", 24, QFont.Bold))
        self.total_savings_label.setAlignment(Qt.AlignCenter)
        savings_layout.addWidget(self.total_savings_label)
        
        layout.addWidget(savings_group)
        
        # Recent activity
        activity_group = QGroupBox("Recent Activity")
        activity_layout = QVBoxLayout(activity_group)
        
        self.activity_log = QTextEdit()
        self.activity_log.setReadOnly(True)
        activity_layout.addWidget(self.activity_log)
        
        layout.addWidget(activity_group)
        
        # Settings
        settings_group = QGroupBox("Auto-Deduction Settings")
        settings_layout = QFormLayout(settings_group)
        
        self.deduction_percent = QSpinBox()
        self.deduction_percent.setRange(5, 50)
        self.deduction_percent.setValue(20)
        self.deduction_percent.setSuffix("%")
        settings_layout.addRow("Deduction Percentage:", self.deduction_percent)
        
        self.monitoring_frequency = QComboBox()
        self.monitoring_frequency.addItems(["Every 5 minutes", "Every 15 minutes", "Every 30 minutes", "Every hour"])
        settings_layout.addRow("Monitoring Frequency:", self.monitoring_frequency)
        
        save_settings_btn = QPushButton("Save Settings")
        save_settings_btn.clicked.connect(self.saveSettings)
        settings_layout.addRow(save_settings_btn)
        
        layout.addWidget(settings_group)
        
        tabs.addTab(dashboard_tab, "Dashboard")
        
    def addAccount(self):
        if not self.logged_in:
            QMessageBox.warning(self, "Authentication Error", "Please login to add accounts.")
            return
            
        name = self.account_name_input.text()
        acc_type = self.account_type_combo.currentText()
        acc_id = self.account_id_input.text()
        api_key = self.api_key_input.text()
        currency = self.currency_combo.currentText()
        auto_deduct = 1 if self.auto_deduct_check.isChecked() else 0
        
        if not name or not acc_id or not api_key:
            QMessageBox.warning(self, "Input Error", "Please fill all required fields.")
            return
            
        # Test connection (simulated)
        try:
            # In a real implementation, this would test the API connection
            balance = BankAPI.get_account_balance(acc_id, api_key)
            self.logActivity(f"Successfully connected to {name}. Current balance: {balance} {currency}")
            
            self.cursor.execute(
                "INSERT INTO accounts (user_id, name, type, account_id, api_key, currency, auto_deduct) VALUES (?, ?, ?, ?, ?, ?, ?)",
                (self.current_user_id, name, acc_type, acc_id, api_key, currency, auto_deduct)
            )
            self.conn.commit()
            
            self.loadData()
            self.clearAccountForm()
            self.statusBar().showMessage("Account connected successfully!")
            
        except Exception as e:
            QMessageBox.warning(self, "Connection Error", f"Failed to connect to account: {str(e)}")
            
    def addTransfer(self):
        if not self.logged_in:
            QMessageBox.warning(self, "Authentication Error", "Please login to add transfers.")
            return
            
        try:
            amount = float(self.amount_input.text())
            frequency = self.frequency_combo.currentText()
            next_date = self.next_date_edit.date().toString("yyyy-MM-dd")
            account_from = self.account_from_input.text()
            account_to = self.account_to_input.text()
            
            if not account_from or not account_to:
                QMessageBox.warning(self, "Input Error", "Please specify both accounts.")
                return
                
            self.cursor.execute(
                "INSERT INTO transfers (user_id, amount, frequency, next_date, account_from, account_to) VALUES (?, ?, ?, ?, ?, ?)",
                (self.current_user_id, amount, frequency, next_date, account_from, account_to)
            )
            self.conn.commit()
            
            self.loadData()
            self.clearTransferForm()
            self.statusBar().showMessage("Transfer scheduled successfully!")
            
        except ValueError:
            QMessageBox.warning(self, "Input Error", "Please enter a valid amount.")
            
    def addGoal(self):
        if not self.logged_in:
            QMessageBox.warning(self, "Authentication Error", "Please login to add goals.")
            return
            
        try:
            name = self.goal_name_input.text()
            target_amount = float(self.target_amount_input.text())
            target_date = self.target_date_edit.date().toString("yyyy-MM-dd")
            
            if not name:
                QMessageBox.warning(self, "Input Error", "Please enter a goal name.")
                return
                
            self.cursor.execute(
                "INSERT INTO goals (user_id, name, target_amount, current_amount, target_date) VALUES (?, ?, ?, 0, ?)",
                (self.current_user_id, name, target_amount, target_date)
            )
            self.conn.commit()
            
            self.loadData()
            self.clearGoalForm()
            self.statusBar().showMessage("Goal added successfully!")
            
        except ValueError:
            QMessageBox.warning(self, "Input Error", "Please enter a valid target amount.")
            
    def simulateTransfer(self):
        if not self.logged_in:
            QMessageBox.warning(self, "Authentication Error", "Please login to simulate transfers.")
            return
            
        selected_items = self.transfers_list.selectedItems()
        if not selected_items:
            QMessageBox.warning(self, "Selection Error", "Please select a transfer to simulate.")
            return
            
        item = selected_items[0]
        transfer_id = item.data(Qt.UserRole)
        
        self.cursor.execute("SELECT * FROM transfers WHERE id=? AND user_id=?", (transfer_id, self.current_user_id))
        transfer = self.cursor.fetchone()
        
        if not transfer:
            QMessageBox.warning(self, "Error", "Transfer not found.")
            return
        
        # Add to history
        self.cursor.execute(
            "INSERT INTO history (user_id, date, amount, description, currency) VALUES (?, ?, ?, ?, ?)",
            (self.current_user_id, QDate.currentDate().toString("yyyy-MM-dd"), transfer[2], 
             f"Simulated transfer from {transfer[5]} to {transfer[6]}", "USD")
        )
        
        # Update next transfer date based on frequency
        next_date = QDate.fromString(transfer[4], "yyyy-MM-dd")
        if transfer[3] == "Weekly":
            next_date = next_date.addDays(7)
        elif transfer[3] == "Biweekly":
            next_date = next_date.addDays(14)
        else:  # Monthly
            next_date = next_date.addMonths(1)
            
        self.cursor.execute(
            "UPDATE transfers SET next_date=? WHERE id=? AND user_id=?",
            (next_date.toString("yyyy-MM-dd"), transfer_id, self.current_user_id)
        )
        
        self.conn.commit()
        self.loadData()
        self.statusBar().showMessage("Transfer simulated successfully!")
        
    def addToGoal(self):
        if not self.logged_in:
            QMessageBox.warning(self, "Authentication Error", "Please login to contribute to goals.")
            return
            
        selected_items = self.goals_list.selectedItems()
        if not selected_items:
            QMessageBox.warning(self, "Selection Error", "Please select a goal to contribute to.")
            return
            
        item = selected_items[0]
        goal_id = item.data(Qt.UserRole)
        
        amount, ok = QInputDialog.getDouble(self, "Contribute to Goal", "Enter amount to contribute:", 0, 0, 10000, 2)
        if ok:
            self.cursor.execute("SELECT current_amount FROM goals WHERE id=? AND user_id=?", (goal_id, self.current_user_id))
            result = self.cursor.fetchone()
            if not result:
                QMessageBox.warning(self, "Error", "Goal not found.")
                return
                
            current = result[0]
            
            self.cursor.execute(
                "UPDATE goals SET current_amount=? WHERE id=? AND user_id=?",
                (current + amount, goal_id, self.current_user_id)
            )
            
            # Add to history
            self.cursor.execute(
                "INSERT INTO history (user_id, date, amount, description, currency) VALUES (?, ?, ?, ?, ?)",
                (self.current_user_id, QDate.currentDate().toString("yyyy-MM-dd"), amount, "Manual contribution to goal", "USD")
            )
            
            self.conn.commit()
            self.loadData()
            self.statusBar().showMessage("Contribution added successfully!")
            
    def removeAccount(self):
        if not self.logged_in:
            QMessageBox.warning(self, "Authentication Error", "Please login to remove accounts.")
            return
            
        selected_items = self.accounts_list.selectedItems()
        if not selected_items:
            QMessageBox.warning(self, "Selection Error", "Please select an account to remove.")
            return
            
        item = selected_items[0]
        account_id = item.data(Qt.UserRole)
        
        reply = QMessageBox.question(self, "Confirm Removal", 
                                    "Are you sure you want to remove this account?",
                                    QMessageBox.Yes | QMessageBox.No)
        
        if reply == QMessageBox.Yes:
            self.cursor.execute("UPDATE accounts SET is_active = 0 WHERE id=? AND user_id=?", (account_id, self.current_user_id))
            self.conn.commit()
            self.loadData()
            self.statusBar().showMessage("Account removed successfully!")
            
    def removeTransfer(self):
        if not self.logged_in:
            QMessageBox.warning(self, "Authentication Error", "Please login to remove transfers.")
            return
            
        selected_items = self.transfers_list.selectedItems()
        if not selected_items:
            QMessageBox.warning(self, "Selection Error", "Please select a transfer to remove.")
            return
            
        item = selected_items[0]
        transfer_id = item.data(Qt.UserRole)
        
        reply = QMessageBox.question(self, "Confirm Removal", 
                                    "Are you sure you want to remove this transfer?",
                                    QMessageBox.Yes | QMessageBox.No)
        
        if reply == QMessageBox.Yes:
            self.cursor.execute("DELETE FROM transfers WHERE id=? AND user_id=?", (transfer_id, self.current_user_id))
            self.conn.commit()
            self.loadData()
            self.statusBar().showMessage("Transfer removed successfully!")
            
    def removeGoal(self):
        if not self.logged_in:
            QMessageBox.warning(self, "Authentication Error", "Please login to remove goals.")
            return
            
        selected_items = self.goals_list.selectedItems()
        if not selected_items:
            QMessageBox.warning(self, "Selection Error", "Please select a goal to remove.")
            return
            
        item = selected_items[0]
        goal_id = item.data(Qt.UserRole)
        
        reply = QMessageBox.question(self, "Confirm Removal", 
                                    "Are you sure you want to remove this goal?",
                                    QMessageBox.Yes | QMessageBox.No)
        
        if reply == QMessageBox.Yes:
            self.cursor.execute("DELETE FROM goals WHERE id=? AND user_id=?", (goal_id, self.current_user_id))
            self.conn.commit()
            self.loadData()
            self.statusBar().showMessage("Goal removed successfully!")
            
    def refreshBalances(self):
        if not self.logged_in:
            QMessageBox.warning(self, "Authentication Error", "Please login to refresh balances.")
            return
            
        self.logActivity("Refreshing account balances...")
        # In a real implementation, this would fetch current balances from APIs
        self.statusBar().showMessage("Balances refreshed!")
        
    def clearHistory(self):
        if not self.logged_in:
            QMessageBox.warning(self, "Authentication Error", "Please login to clear history.")
            return
            
        reply = QMessageBox.question(self, "Confirm Clear", 
                                    "Are you sure you want to clear all history?",
                                    QMessageBox.Yes | QMessageBox.No)
        
        if reply == QMessageBox.Yes:
            self.cursor.execute("DELETE FROM history WHERE user_id=?", (self.current_user_id,))
            self.conn.commit()
            self.loadData()
            self.statusBar().showMessage("History cleared successfully!")
            
    def clearAccountForm(self):
        self.account_name_input.clear()
        self.account_id_input.clear()
        self.api_key_input.clear()
        
    def clearTransferForm(self):
        self.amount_input.clear()
        self.account_from_input.clear()
        self.account_to_input.clear()
        self.next_date_edit.setDate(QDate.currentDate())
        
    def clearGoalForm(self):
        self.goal_name_input.clear()
        self.target_amount_input.clear()
        self.target_date_edit.setDate(QDate.currentDate().addMonths(6))
        
    def updateDashboard(self):
        if not self.logged_in:
            return
            
        # Update total savings
        self.cursor.execute("SELECT total_amount FROM savings WHERE user_id=?", (self.current_user_id,))
        result = self.cursor.fetchone()
        if result:
            total_savings = result[0]
            self.total_savings_label.setText(f"${total_savings:.2f} USD")
        
    def logActivity(self, message):
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.activity_log.append(f"[{timestamp}] {message}")
        
    def saveSettings(self):
        if not self.logged_in:
            QMessageBox.warning(self, "Authentication Error", "Please login to save settings.")
            return
            
        percent = self.deduction_percent.value()
        frequency = self.monitoring_frequency.currentText()
        
        self.settings.setValue("deduction_percent", percent)
        self.settings.setValue("monitoring_frequency", frequency)
        
        self.logActivity(f"Settings saved: {percent}% deduction, monitoring {frequency}")
        self.statusBar().showMessage("Settings saved successfully!")
        
    def startMonitoring(self):
        # Start a thread to monitor accounts for incoming funds
        self.monitor_thread = threading.Thread(target=self.monitorAccounts, daemon=True)
        self.monitor_thread.start()
        
    def monitorAccounts(self):
        """Monitor connected accounts for incoming funds and auto-deduct"""
        while True:
            try:
                if not self.logged_in:
                    time.sleep(60)  # Wait 1 minute if not logged in
                    continue
                    
                # Get all active accounts with auto-deduct enabled
                self.cursor.execute("SELECT * FROM accounts WHERE user_id = ? AND is_active = 1 AND auto_deduct = 1", (self.current_user_id,))
                accounts = self.cursor.fetchall()
                
                for account in accounts:
                    acc_id, user_id, name, acc_type, account_id, api_key, currency, is_active, auto_deduct = account
                    
                    # Get recent transactions (simulated)
                    transactions = BankAPI.get_transactions(account_id, api_key, 
                                                           (datetime.now() - timedelta(hours=1)).strftime("%Y-%m-%d %H:%M:%S"))
                    
                    for transaction in transactions:
                        if transaction['type'] == 'credit':  # Incoming funds
                            amount = Decimal(transaction['amount'])
                            deduction_percent = self.settings.value("deduction_percent", 20, type=int)
                            deduction_amount = amount * (Decimal(deduction_percent) / Decimal(100))
                            
                            # Convert to USD
                            exchange_rate = BankAPI.get_exchange_rate(currency, 'USD')
                            usd_amount = deduction_amount * exchange_rate
                            
                            # Update savings
                            self.cursor.execute("SELECT total_amount FROM savings WHERE user_id=?", (self.current_user_id,))
                            result = self.cursor.fetchone()
                            if result:
                                current_savings = Decimal(result[0])
                                new_savings = current_savings + usd_amount
                                
                                self.cursor.execute("UPDATE savings SET total_amount = ? WHERE user_id=?", (float(new_savings), self.current_user_id))
                                
                                # Record transaction
                                self.cursor.execute(
                                    "INSERT INTO history (user_id, date, amount, description, currency) VALUES (?, ?, ?, ?, ?)",
                                    (self.current_user_id, transaction['date'], float(usd_amount), 
                                     f"Auto-deduction from {name} ({transaction['description']})", "USD")
                                )
                                
                                self.conn.commit()
                                
                                # Log activity
                                self.logActivity(f"Auto-deducted ${usd_amount:.2f} from {name} ({amount} {currency})")
                
                # Wait before checking again (5 minutes default)
                wait_time = 300  # 5 minutes in seconds
                frequency = self.settings.value("monitoring_frequency", "Every 5 minutes", type=str)
                
                if frequency == "Every 15 minutes":
                    wait_time = 900
                elif frequency == "Every 30 minutes":
                    wait_time = 1800
                elif frequency == "Every hour":
                    wait_time = 3600
                    
                time.sleep(wait_time)
                
            except Exception as e:
                self.logActivity(f"Error in monitoring: {str(e)}")
                time.sleep(300)  # Wait 5 minutes before retrying on error
        
    def closeEvent(self, event):
        self.conn.close()
        event.accept()

# For QInputDialog which we need to import
from PyQt5.QtWidgets import QInputDialog
from decimal import Decimal

if __name__ == '__main__':
    app = QApplication(sys.argv)
    window = SavingsApp()
    window.show()
    sys.exit(app.exec_())