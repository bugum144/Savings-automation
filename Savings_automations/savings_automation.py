import sys
import sqlite3
import requests
import json
from datetime import datetime, timedelta
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, 
                             QHBoxLayout, QLabel, QLineEdit, QPushButton, 
                             QComboBox, QListWidget, QListWidgetItem, QMessageBox,
                             QTabWidget, QGroupBox, QFormLayout, QDateEdit, 
                             QSpinBox, QProgressBar, QTextEdit, QCheckBox)
from PyQt5.QtCore import Qt, QDate, QTimer, QSettings
from PyQt5.QtGui import QFont, QIcon, QPalette, QColor
import threading
import time
from decimal import Decimal, ROUND_DOWN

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
        self.initUI()
        self.initDatabase()
        self.loadData()
        self.startMonitoring()
        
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
        
        # Create central widget and tabs
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        layout = QVBoxLayout(central_widget)
        
        tabs = QTabWidget()
        layout.addWidget(tabs)
        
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
        
        # Create tables if they don't exist
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS accounts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT,
                type TEXT,
                account_id TEXT,
                api_key TEXT,
                currency TEXT,
                is_active INTEGER DEFAULT 1,
                auto_deduct INTEGER DEFAULT 1
            )
        ''')
        
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS transfers (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                amount REAL,
                frequency TEXT,
                next_date TEXT,
                account_from TEXT,
                account_to TEXT
            )
        ''')
        
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS goals (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT,
                target_amount REAL,
                current_amount REAL,
                target_date TEXT
            )
        ''')
        
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                date TEXT,
                amount REAL,
                description TEXT,
                currency TEXT
            )
        ''')
        
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS savings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                total_amount REAL DEFAULT 0,
                currency TEXT DEFAULT 'USD'
            )
        ''')
        
        # Initialize savings if empty
        self.cursor.execute("SELECT COUNT(*) FROM savings")
        if self.cursor.fetchone()[0] == 0:
            self.cursor.execute("INSERT INTO savings (total_amount, currency) VALUES (0, 'USD')")
        
        self.conn.commit()
        
    def loadData(self):
        # Load accounts
        self.accounts_list.clear()
        self.cursor.execute("SELECT * FROM accounts WHERE is_active = 1")
        accounts = self.cursor.fetchall()
        for account in accounts:
            item = QListWidgetItem(f"{account[1]} ({account[2]}) - {account[5]}")
            item.setData(Qt.UserRole, account[0])
            self.accounts_list.addItem(item)
            
        # Load transfers
        self.transfers_list.clear()
        self.cursor.execute("SELECT * FROM transfers")
        transfers = self.cursor.fetchall()
        for transfer in transfers:
            item = QListWidgetItem(f"{transfer[1]} {transfer[5]} - {transfer[2]} - Next: {transfer[3]}")
            item.setData(Qt.UserRole, transfer[0])
            self.transfers_list.addItem(item)
            
        # Load goals
        self.goals_list.clear()
        self.cursor.execute("SELECT * FROM goals")
        goals = self.cursor.fetchall()
        for goal in goals:
            progress = (goal[3] / goal[2]) * 100 if goal[2] > 0 else 0
            item = QListWidgetItem(f"{goal[1]} - ${goal[3]:.2f} / ${goal[2]:.2f} ({progress:.1f}%) - Due: {goal[4]}")
            item.setData(Qt.UserRole, goal[0])
            self.goals_list.addItem(item)
            
        # Load history
        self.history_list.clear()
        self.cursor.execute("SELECT * FROM history ORDER BY date DESC LIMIT 20")
        history = self.cursor.fetchall()
        for record in history:
            self.history_list.addItem(f"{record[1]} - {record[4]} {record[2]:.2f} - {record[3]}")
            
        # Update dashboard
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
                "INSERT INTO accounts (name, type, account_id, api_key, currency, auto_deduct) VALUES (?, ?, ?, ?, ?, ?)",
                (name, acc_type, acc_id, api_key, currency, auto_deduct)
            )
            self.conn.commit()
            
            self.loadData()
            self.clearAccountForm()
            self.statusBar().showMessage("Account connected successfully!")
            
        except Exception as e:
            QMessageBox.warning(self, "Connection Error", f"Failed to connect to account: {str(e)}")
            
    def addTransfer(self):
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
                "INSERT INTO transfers (amount, frequency, next_date, account_from, account_to) VALUES (?, ?, ?, ?, ?)",
                (amount, frequency, next_date, account_from, account_to)
            )
            self.conn.commit()
            
            self.loadData()
            self.clearTransferForm()
            self.statusBar().showMessage("Transfer scheduled successfully!")
            
        except ValueError:
            QMessageBox.warning(self, "Input Error", "Please enter a valid amount.")
            
    def addGoal(self):
        try:
            name = self.goal_name_input.text()
            target_amount = float(self.target_amount_input.text())
            target_date = self.target_date_edit.date().toString("yyyy-MM-dd")
            
            if not name:
                QMessageBox.warning(self, "Input Error", "Please enter a goal name.")
                return
                
            self.cursor.execute(
                "INSERT INTO goals (name, target_amount, current_amount, target_date) VALUES (?, ?, 0, ?)",
                (name, target_amount, target_date)
            )
            self.conn.commit()
            
            self.loadData()
            self.clearGoalForm()
            self.statusBar().showMessage("Goal added successfully!")
            
        except ValueError:
            QMessageBox.warning(self, "Input Error", "Please enter a valid target amount.")
            
    def simulateTransfer(self):
        selected_items = self.transfers_list.selectedItems()
        if not selected_items:
            QMessageBox.warning(self, "Selection Error", "Please select a transfer to simulate.")
            return
            
        item = selected_items[0]
        transfer_id = item.data(Qt.UserRole)
        
        self.cursor.execute("SELECT * FROM transfers WHERE id=?", (transfer_id,))
        transfer = self.cursor.fetchone()
        
        # Add to history
        self.cursor.execute(
            "INSERT INTO history (date, amount, description, currency) VALUES (?, ?, ?, ?)",
            (QDate.currentDate().toString("yyyy-MM-dd"), transfer[1], 
             f"Simulated transfer from {transfer[4]} to {transfer[5]}", "USD")
        )
        
        # Update next transfer date based on frequency
        next_date = QDate.fromString(transfer[3], "yyyy-MM-dd")
        if transfer[2] == "Weekly":
            next_date = next_date.addDays(7)
        elif transfer[2] == "Biweekly":
            next_date = next_date.addDays(14)
        else:  # Monthly
            next_date = next_date.addMonths(1)
            
        self.cursor.execute(
            "UPDATE transfers SET next_date=? WHERE id=?",
            (next_date.toString("yyyy-MM-dd"), transfer_id)
        )
        
        self.conn.commit()
        self.loadData()
        self.statusBar().showMessage("Transfer simulated successfully!")
        
    def addToGoal(self):
        selected_items = self.goals_list.selectedItems()
        if not selected_items:
            QMessageBox.warning(self, "Selection Error", "Please select a goal to contribute to.")
            return
            
        item = selected_items[0]
        goal_id = item.data(Qt.UserRole)
        
        amount, ok = QInputDialog.getDouble(self, "Contribute to Goal", "Enter amount to contribute:", 0, 0, 10000, 2)
        if ok:
            self.cursor.execute("SELECT current_amount FROM goals WHERE id=?", (goal_id,))
            current = self.cursor.fetchone()[0]
            
            self.cursor.execute(
                "UPDATE goals SET current_amount=? WHERE id=?",
                (current + amount, goal_id)
            )
            
            # Add to history
            self.cursor.execute(
                "INSERT INTO history (date, amount, description, currency) VALUES (?, ?, ?, ?)",
                (QDate.currentDate().toString("yyyy-MM-dd"), amount, "Manual contribution to goal", "USD")
            )
            
            self.conn.commit()
            self.loadData()
            self.statusBar().showMessage("Contribution added successfully!")
            
    def removeAccount(self):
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
            self.cursor.execute("UPDATE accounts SET is_active = 0 WHERE id=?", (account_id,))
            self.conn.commit()
            self.loadData()
            self.statusBar().showMessage("Account removed successfully!")
            
    def removeTransfer(self):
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
            self.cursor.execute("DELETE FROM transfers WHERE id=?", (transfer_id,))
            self.conn.commit()
            self.loadData()
            self.statusBar().showMessage("Transfer removed successfully!")
            
    def removeGoal(self):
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
            self.cursor.execute("DELETE FROM goals WHERE id=?", (goal_id,))
            self.conn.commit()
            self.loadData()
            self.statusBar().showMessage("Goal removed successfully!")
            
    def refreshBalances(self):
        self.logActivity("Refreshing account balances...")
        # In a real implementation, this would fetch current balances from APIs
        self.statusBar().showMessage("Balances refreshed!")
        
    def clearHistory(self):
        reply = QMessageBox.question(self, "Confirm Clear", 
                                    "Are you sure you want to clear all history?",
                                    QMessageBox.Yes | QMessageBox.No)
        
        if reply == QMessageBox.Yes:
            self.cursor.execute("DELETE FROM history")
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
        # Update total savings
        self.cursor.execute("SELECT total_amount FROM savings")
        total_savings = self.cursor.fetchone()[0]
        self.total_savings_label.setText(f"${total_savings:.2f} USD")
        
    def logActivity(self, message):
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.activity_log.append(f"[{timestamp}] {message}")
        
    def saveSettings(self):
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
                # Get all active accounts with auto-deduct enabled
                self.cursor.execute("SELECT * FROM accounts WHERE is_active = 1 AND auto_deduct = 1")
                accounts = self.cursor.fetchall()
                
                for account in accounts:
                    acc_id, name, acc_type, account_id, api_key, currency, is_active, auto_deduct = account
                    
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
                            self.cursor.execute("SELECT total_amount FROM savings")
                            current_savings = Decimal(self.cursor.fetchone()[0])
                            new_savings = current_savings + usd_amount
                            
                            self.cursor.execute("UPDATE savings SET total_amount = ?", (float(new_savings),))
                            
                            # Record transaction
                            self.cursor.execute(
                                "INSERT INTO history (date, amount, description, currency) VALUES (?, ?, ?, ?)",
                                (transaction['date'], float(usd_amount), 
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

if __name__ == '__main__':
    app = QApplication(sys.argv)
    window = SavingsApp()
    window.show()
    sys.exit(app.exec_())