# -*- coding: utf-8 -*-
"""
NOVA BANK — Secure Personal Banking
University OOP project demonstrating Encapsulation with a BankAccount class.

Dependency:
    pip install customtkinter

Run:
    python bank_account_app.py
"""

from __future__ import annotations

from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from datetime import datetime
import random
import sys

try:
    import customtkinter as ctk
except ImportError:
    print(
        "CustomTkinter is not installed.\n\n"
        "Install it with:\n"
        "    pip install customtkinter\n\n"
        "Then run this program again."
    )
    sys.exit(1)


# ============================================================
# 1. CONFIGURATION
# ============================================================

APP_TITLE = "NOVA BANK — Secure Personal Banking"
DEFAULT_HOLDER = "Ibrahim"
DEFAULT_BALANCE = Decimal("1250.00")
CURRENCY = "$"

BG = "#0B1220"
SIDEBAR = "#101A2D"
CARD = "#121E33"
CARD_2 = "#16243C"
BORDER = "#243552"
TEXT = "#F5F7FA"
MUTED = "#91A0B8"
ACCENT = "#5B8DEF"
ACCENT_HOVER = "#4A79D8"
SUCCESS = "#37C98B"
DANGER = "#F26B6B"
WARNING = "#F2B84B"
WHITE = "#FFFFFF"


def money(value: Decimal) -> str:
    """Return a consistent two-decimal currency string."""
    value = Decimal(value).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    return f"{CURRENCY}{value:,.2f}"


def parse_amount(raw: str) -> Decimal:
    """Validate and convert user-entered monetary input."""
    value = raw.strip().replace(",", "")
    if not value:
        raise ValueError("Please enter an amount.")
    try:
        amount = Decimal(value)
    except InvalidOperation:
        raise ValueError("Please enter a valid numeric amount.")
    if not amount.is_finite():
        raise ValueError("Please enter a valid finite amount.")
    if amount <= 0:
        raise ValueError("Amount must be greater than zero.")
    if amount.as_tuple().exponent < -2:
        raise ValueError("Amount may contain at most two decimal places.")
    if amount > Decimal("999999999.99"):
        raise ValueError("Amount is too large.")
    return amount.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


# ============================================================
# 2. BANKACCOUNT CLASS — ENCAPSULATION
# ============================================================

class BankAccount:
    """
    Encapsulated bank account model.

    The balance is private (__balance). The GUI never changes it
    directly; all balance changes happen through deposit() and
    withdraw(), and the GUI reads it through get_balance().
    """

    def __init__(
        self,
        account_holder: str,
        account_number: str,
        initial_balance: Decimal = Decimal("0.00"),
    ):
        if not account_holder.strip():
            raise ValueError("Account holder is required.")
        if initial_balance < 0:
            raise ValueError("Initial balance cannot be negative.")

        self.__account_holder = account_holder.strip()
        self.__account_number = account_number
        self.__balance = Decimal(initial_balance).quantize(Decimal("0.01"))
        self.__transactions: list[dict] = []
        self.__created_at = datetime.now()

    def deposit(self, amount: Decimal) -> Decimal:
        """Deposit money and record the transaction."""
        amount = self.__validate_amount(amount)
        self.__balance += amount
        self.__record_transaction("Deposit", amount)
        return self.__balance

    def withdraw(self, amount: Decimal) -> Decimal:
        """Withdraw money if sufficient funds are available."""
        amount = self.__validate_amount(amount)
        if amount > self.__balance:
            raise ValueError("Insufficient funds.")
        self.__balance -= amount
        self.__record_transaction("Withdrawal", amount)
        return self.__balance

    def get_balance(self) -> Decimal:
        """Safely expose the current balance without exposing the private field."""
        return self.__balance

    def get_account_holder(self) -> str:
        return self.__account_holder

    def get_account_number(self) -> str:
        return self.__account_number

    def get_created_at(self) -> datetime:
        return self.__created_at

    def get_transactions(self) -> list[dict]:
        """Return a copy so outside code cannot modify the internal list."""
        return [item.copy() for item in self.__transactions]

    def get_total_deposits(self) -> Decimal:
        return sum(
            (t["amount"] for t in self.__transactions if t["type"] == "Deposit"),
            Decimal("0.00"),
        )

    def get_total_withdrawals(self) -> Decimal:
        return sum(
            (t["amount"] for t in self.__transactions if t["type"] == "Withdrawal"),
            Decimal("0.00"),
        )

    def reset(self) -> None:
        """Reset account state through the model, not through the GUI."""
        self.__balance = Decimal("0.00")
        self.__transactions.clear()

    @staticmethod
    def __validate_amount(amount: Decimal) -> Decimal:
        if not isinstance(amount, Decimal):
            try:
                amount = Decimal(str(amount))
            except InvalidOperation:
                raise ValueError("Invalid amount.")
        if not amount.is_finite() or amount <= 0:
            raise ValueError("Amount must be greater than zero.")
        return amount.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

    def __record_transaction(self, transaction_type: str, amount: Decimal) -> None:
        now = datetime.now()
        signed = amount if transaction_type == "Deposit" else -amount
        self.__transactions.insert(
            0,
            {
                "type": transaction_type,
                "amount": amount,
                "signed": signed,
                "datetime": now,
                "balance": self.__balance,
            },
        )


# ============================================================
# 3. GUI UTILITIES
# ============================================================

class RoundedCard(ctk.CTkFrame):
    def __init__(self, master, **kwargs):
        super().__init__(
            master,
            fg_color=kwargs.pop("fg_color", CARD),
            corner_radius=18,
            border_width=1,
            border_color=BORDER,
            **kwargs,
        )


class Toast(ctk.CTkToplevel):
    def __init__(self, master, message: str, kind: str = "success"):
        super().__init__(master)
        self.overrideredirect(True)
        self.attributes("-topmost", True)
        self.configure(fg_color=CARD)

        symbol = "✓" if kind == "success" else ("⚠" if kind == "warning" else "✕")
        color = SUCCESS if kind == "success" else (WARNING if kind == "warning" else DANGER)

        frame = ctk.CTkFrame(
            self, fg_color=CARD, corner_radius=14,
            border_width=1, border_color=BORDER
        )
        frame.pack(fill="both", expand=True)

        ctk.CTkLabel(
            frame, text=symbol, text_color=color,
            font=ctk.CTkFont(size=18, weight="bold")
        ).pack(side="left", padx=(16, 8), pady=14)

        ctk.CTkLabel(
            frame, text=message, text_color=TEXT,
            font=ctk.CTkFont(size=13, weight="bold")
        ).pack(side="left", padx=(0, 16), pady=14)

        self.update_idletasks()
        x = master.winfo_rootx() + master.winfo_width() - self.winfo_width() - 24
        y = master.winfo_rooty() + 74
        self.geometry(f"+{max(10, x)}+{max(10, y)}")
        self.after(2600, self.destroy)


class Modal(ctk.CTkToplevel):
    def __init__(self, master, title: str):
        super().__init__(master)
        self.transient(master)
        self.grab_set()
        self.title(title)
        self.geometry("460x350")
        self.resizable(False, False)
        self.configure(fg_color=BG)

        self.protocol("WM_DELETE_WINDOW", self.destroy)

        self.container = ctk.CTkFrame(
            self, fg_color=CARD, corner_radius=22,
            border_width=1, border_color=BORDER
        )
        self.container.pack(fill="both", expand=True, padx=16, pady=16)

        ctk.CTkLabel(
            self.container, text=title, text_color=TEXT,
            font=ctk.CTkFont(size=24, weight="bold")
        ).pack(anchor="w", padx=26, pady=(24, 4))


# ============================================================
# 4. MAIN APPLICATION
# ============================================================

class NovaBankApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title(APP_TITLE)
        self.geometry("1200x750")
        self.minsize(1000, 650)
        self.configure(fg_color=BG)

        account_number = f"NB-2026-{random.randint(100, 999):03d}"
        self.account = BankAccount(
            DEFAULT_HOLDER, account_number, DEFAULT_BALANCE
        )

        self.current_page = "Dashboard"
        self.sidebar_buttons: dict[str, ctk.CTkButton] = {}
        self.content: ctk.CTkFrame | None = None
        self.theme_mode = "dark"

        self._center_window()
        self._build_layout()
        self.show_page("Dashboard")

    # --------------------------------------------------------
    # Layout
    # --------------------------------------------------------

    def _center_window(self):
        self.update_idletasks()
        width, height = 1200, 750
        screen_w = self.winfo_screenwidth()
        screen_h = self.winfo_screenheight()
        x = (screen_w - width) // 2
        y = (screen_h - height) // 2
        self.geometry(f"{width}x{height}+{x}+{y}")

    def _build_layout(self):
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self.sidebar = ctk.CTkFrame(
            self, width=235, corner_radius=0,
            fg_color=SIDEBAR
        )
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        self.sidebar.grid_propagate(False)

        self.main = ctk.CTkFrame(self, fg_color=BG, corner_radius=0)
        self.main.grid(row=0, column=1, sticky="nsew")
        self.main.grid_rowconfigure(1, weight=1)
        self.main.grid_columnconfigure(0, weight=1)

        self._build_sidebar()
        self._build_header()

    def _build_sidebar(self):
        logo = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        logo.pack(fill="x", padx=22, pady=(28, 36))

        ctk.CTkLabel(
            logo, text="NOVA", text_color=TEXT,
            font=ctk.CTkFont(size=25, weight="bold")
        ).pack(anchor="w")
        ctk.CTkLabel(
            logo, text="BANK", text_color=ACCENT,
            font=ctk.CTkFont(size=15, weight="bold")
        ).pack(anchor="w")

        ctk.CTkLabel(
            logo, text="Secure Personal Banking",
            text_color=MUTED, font=ctk.CTkFont(size=10)
        ).pack(anchor="w", pady=(7, 0))

        for name, icon in [
            ("Dashboard", "⌂"),
            ("Transactions", "≡"),
            ("Account", "◎"),
            ("About", "i"),
        ]:
            btn = ctk.CTkButton(
                self.sidebar,
                text=f"  {icon}   {name}",
                anchor="w",
                height=45,
                corner_radius=11,
                fg_color="transparent",
                hover_color=CARD_2,
                text_color=MUTED,
                font=ctk.CTkFont(size=13, weight="bold"),
                command=lambda n=name: self.show_page(n),
            )
            btn.pack(fill="x", padx=14, pady=4)
            self.sidebar_buttons[name] = btn

        spacer = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        spacer.pack(fill="both", expand=True)

        settings = ctk.CTkButton(
            self.sidebar, text="  ⚙   Settings",
            anchor="w", height=43, corner_radius=11,
            fg_color="transparent", hover_color=CARD_2,
            text_color=MUTED, font=ctk.CTkFont(size=13, weight="bold"),
            command=lambda: self.show_page("Settings"),
        )
        settings.pack(fill="x", padx=14, pady=4)

        exit_btn = ctk.CTkButton(
            self.sidebar, text="  ↪   Exit",
            anchor="w", height=43, corner_radius=11,
            fg_color="transparent", hover_color="#2A1820",
            text_color=DANGER, font=ctk.CTkFont(size=13, weight="bold"),
            command=self.destroy,
        )
        exit_btn.pack(fill="x", padx=14, pady=(4, 18))

    def _build_header(self):
        self.header = ctk.CTkFrame(
            self.main, height=82, fg_color="transparent"
        )
        self.header.grid(row=0, column=0, sticky="ew", padx=30, pady=(20, 0))
        self.header.grid_columnconfigure(0, weight=1)

        left = ctk.CTkFrame(self.header, fg_color="transparent")
        left.grid(row=0, column=0, sticky="w")

        self.greeting = ctk.CTkLabel(
            left, text="", text_color=TEXT,
            font=ctk.CTkFont(size=23, weight="bold")
        )
        self.greeting.pack(anchor="w")

        self.date_label = ctk.CTkLabel(
            left, text="", text_color=MUTED,
            font=ctk.CTkFont(size=12)
        )
        self.date_label.pack(anchor="w", pady=(3, 0))

        right = ctk.CTkFrame(self.header, fg_color="transparent")
        right.grid(row=0, column=1, sticky="e")

        ctk.CTkLabel(
            right, text="●  Account Active", text_color=SUCCESS,
            font=ctk.CTkFont(size=12, weight="bold")
        ).pack(side="left", padx=16)

        avatar = ctk.CTkFrame(
            right, width=42, height=42, corner_radius=21, fg_color=ACCENT
        )
        avatar.pack(side="left")
        avatar.pack_propagate(False)
        ctk.CTkLabel(
            avatar, text=self.account.get_account_holder()[0].upper(),
            text_color=WHITE, font=ctk.CTkFont(size=17, weight="bold")
        ).place(relx=.5, rely=.5, anchor="center")

        self._update_header()

    def _update_header(self):
        hour = datetime.now().hour
        if hour < 12:
            greeting = "Good Morning"
        elif hour < 18:
            greeting = "Good Afternoon"
        else:
            greeting = "Good Evening"
        self.greeting.configure(
            text=f"{greeting}, {self.account.get_account_holder()}"
        )
        self.date_label.configure(
            text=datetime.now().strftime("%A, %B %d, %Y")
        )

    # --------------------------------------------------------
    # Navigation
    # --------------------------------------------------------

    def show_page(self, page: str):
        self.current_page = page
        for name, button in self.sidebar_buttons.items():
            if name == page:
                button.configure(fg_color=ACCENT, text_color=WHITE)
            else:
                button.configure(fg_color="transparent", text_color=MUTED)

        if self.content is not None:
            self.content.destroy()

        self.content = ctk.CTkFrame(self.main, fg_color="transparent")
        self.content.grid(row=1, column=0, sticky="nsew", padx=30, pady=(0, 25))
        self.content.grid_columnconfigure(0, weight=1)
        self.content.grid_rowconfigure(0, weight=1)

        builders = {
            "Dashboard": self._dashboard_page,
            "Transactions": self._transactions_page,
            "Account": self._account_page,
            "About": self._about_page,
            "Settings": self._settings_page,
        }
        builders.get(page, self._dashboard_page)()
        self._update_header()

    # --------------------------------------------------------
    # Dashboard
    # --------------------------------------------------------

    def _dashboard_page(self):
        outer = ctk.CTkScrollableFrame(
            self.content, fg_color="transparent",
            scrollbar_button_color=BORDER,
            scrollbar_button_hover_color=ACCENT
        )
        outer.grid(row=0, column=0, sticky="nsew")
        outer.grid_columnconfigure((0, 1, 2), weight=1)

        balance = RoundedCard(outer, fg_color=CARD)
        balance.grid(row=0, column=0, columnspan=2, sticky="ew", padx=(0, 9), pady=8)
        balance.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            balance, text="TOTAL BALANCE", text_color=MUTED,
            font=ctk.CTkFont(size=11, weight="bold")
        ).grid(row=0, column=0, sticky="w", padx=25, pady=(23, 4))

        self.balance_value = ctk.CTkLabel(
            balance, text=money(self.account.get_balance()),
            text_color=TEXT, font=ctk.CTkFont(size=34, weight="bold")
        )
        self.balance_value.grid(row=1, column=0, sticky="w", padx=25)

        ctk.CTkLabel(
            balance, text="Available Balance",
            text_color=MUTED, font=ctk.CTkFont(size=12)
        ).grid(row=2, column=0, sticky="w", padx=25, pady=(2, 23))

        actions = RoundedCard(outer)
        actions.grid(row=0, column=2, sticky="nsew", padx=(9, 0), pady=8)

        ctk.CTkLabel(
            actions, text="QUICK ACTIONS", text_color=MUTED,
            font=ctk.CTkFont(size=11, weight="bold")
        ).pack(anchor="w", padx=18, pady=(18, 12))

        self._action_button(actions, "+  Deposit Money", self.open_deposit, ACCENT)
        self._action_button(actions, "−  Withdraw Money", self.open_withdraw, DANGER)
        self._action_button(actions, "≡  View Transactions",
                            lambda: self.show_page("Transactions"), CARD_2)

        stats = [
            ("Total Deposits", money(self.account.get_total_deposits()), SUCCESS),
            ("Total Withdrawals", money(self.account.get_total_withdrawals()), DANGER),
            ("Transactions", str(len(self.account.get_transactions())), ACCENT),
            ("Account Status", "ACTIVE", SUCCESS),
        ]
        for i, (label, value, color) in enumerate(stats):
            card = RoundedCard(outer)
            card.grid(row=1, column=i % 4, sticky="ew", padx=5, pady=8)
            ctk.CTkLabel(
                card, text=label.upper(), text_color=MUTED,
                font=ctk.CTkFont(size=9, weight="bold")
            ).pack(anchor="w", padx=17, pady=(16, 4))
            ctk.CTkLabel(
                card, text=value, text_color=color,
                font=ctk.CTkFont(size=17, weight="bold")
            ).pack(anchor="w", padx=17, pady=(0, 16))

        # Recent transactions
        recent = RoundedCard(outer)
        recent.grid(row=2, column=0, columnspan=3, sticky="ew", pady=(8, 8))
        recent.grid_columnconfigure(0, weight=1)

        header = ctk.CTkFrame(recent, fg_color="transparent")
        header.grid(row=0, column=0, sticky="ew", padx=20, pady=(18, 8))
        header.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            header, text="Recent Transactions", text_color=TEXT,
            font=ctk.CTkFont(size=17, weight="bold")
        ).grid(row=0, column=0, sticky="w")

        ctk.CTkButton(
            header, text="View All", width=90, height=30, corner_radius=8,
            fg_color=CARD_2, hover_color=ACCENT, text_color=TEXT,
            command=lambda: self.show_page("Transactions")
        ).grid(row=0, column=1)

        transactions = self.account.get_transactions()[:5]
        if not transactions:
            ctk.CTkLabel(
                recent, text="No transactions yet.\nYour activity will appear here.",
                text_color=MUTED, justify="center",
                font=ctk.CTkFont(size=12)
            ).grid(row=1, column=0, pady=28)
        else:
            for r, tx in enumerate(transactions, start=1):
                self._transaction_row(recent, tx, r)

    def _action_button(self, parent, text, command, color):
        btn = ctk.CTkButton(
            parent, text=text, command=command, height=37,
            corner_radius=9, fg_color=color, hover_color=ACCENT_HOVER,
            text_color=WHITE, font=ctk.CTkFont(size=11, weight="bold")
        )
        btn.pack(fill="x", padx=16, pady=5)

    def _transaction_row(self, parent, tx, row):
        color = SUCCESS if tx["type"] == "Deposit" else DANGER
        sign = "+" if tx["type"] == "Deposit" else "−"
        dt = tx["datetime"].strftime("%b %d, %Y  %I:%M %p")

        item = ctk.CTkFrame(parent, fg_color="transparent", height=55)
        item.grid(row=row, column=0, sticky="ew", padx=18, pady=2)
        item.grid_columnconfigure(1, weight=1)

        icon = ctk.CTkFrame(item, width=38, height=38, corner_radius=12,
                            fg_color="#173329" if color == SUCCESS else "#341F2A")
        icon.grid(row=0, column=0, padx=(0, 12), pady=7)
        icon.grid_propagate(False)
        ctk.CTkLabel(
            icon, text="↓" if color == SUCCESS else "↑",
            text_color=color, font=ctk.CTkFont(size=16, weight="bold")
        ).place(relx=.5, rely=.5, anchor="center")

        info = ctk.CTkFrame(item, fg_color="transparent")
        info.grid(row=0, column=1, sticky="w")
        ctk.CTkLabel(
            info, text=tx["type"], text_color=TEXT,
            font=ctk.CTkFont(size=12, weight="bold")
        ).pack(anchor="w")
        ctk.CTkLabel(
            info, text=dt, text_color=MUTED,
            font=ctk.CTkFont(size=10)
        ).pack(anchor="w")

        ctk.CTkLabel(
            item, text=f"{sign}{money(tx['amount'])[1:]}",
            text_color=color, font=ctk.CTkFont(size=12, weight="bold")
        ).grid(row=0, column=2, padx=(12, 0), pady=7)

    # --------------------------------------------------------
    # Transactions
    # --------------------------------------------------------

    def _transactions_page(self):
        page = ctk.CTkScrollableFrame(
            self.content, fg_color="transparent",
            scrollbar_button_color=BORDER
        )
        page.grid(row=0, column=0, sticky="nsew")
        page.grid_columnconfigure(0, weight=1)

        title = ctk.CTkFrame(page, fg_color="transparent")
        title.grid(row=0, column=0, sticky="ew", pady=(5, 12))
        title.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            title, text="Transactions", text_color=TEXT,
            font=ctk.CTkFont(size=27, weight="bold")
        ).grid(row=0, column=0, sticky="w")
        ctk.CTkLabel(
            title, text=f"{len(self.account.get_transactions())} recorded transactions",
            text_color=MUTED, font=ctk.CTkFont(size=11)
        ).grid(row=1, column=0, sticky="w")

        filter_frame = RoundedCard(page)
        filter_frame.grid(row=1, column=0, sticky="ew", pady=(0, 10))

        self.filter_var = ctk.StringVar(value="All")
        for value in ("All", "Deposits", "Withdrawals"):
            ctk.CTkRadioButton(
                filter_frame, text=value, variable=self.filter_var,
                value=value, command=lambda: self._refresh_transactions(page),
                fg_color=ACCENT, hover_color=ACCENT_HOVER,
                text_color=TEXT
            ).pack(side="left", padx=16, pady=14)

        self.tx_container = RoundedCard(page)
        self.tx_container.grid(row=2, column=0, sticky="ew", pady=8)
        self.tx_container.grid_columnconfigure(0, weight=1)
        self._populate_transactions(self.tx_container)

    def _refresh_transactions(self, page):
        self.tx_container.destroy()
        self.tx_container = RoundedCard(page)
        self.tx_container.grid(row=2, column=0, sticky="ew", pady=8)
        self.tx_container.grid_columnconfigure(0, weight=1)
        self._populate_transactions(self.tx_container)

    def _populate_transactions(self, container):
        selected = getattr(self, "filter_var", ctk.StringVar(value="All")).get()
        transactions = self.account.get_transactions()
        if selected == "Deposits":
            transactions = [t for t in transactions if t["type"] == "Deposit"]
        elif selected == "Withdrawals":
            transactions = [t for t in transactions if t["type"] == "Withdrawal"]

        headers = ["Type", "Date / Time", "Amount", "Balance After"]
        for i, h in enumerate(headers):
            ctk.CTkLabel(
                container, text=h.upper(), text_color=MUTED,
                font=ctk.CTkFont(size=9, weight="bold")
            ).grid(row=0, column=i, sticky="w", padx=18, pady=(18, 10))

        if not transactions:
            ctk.CTkLabel(
                container, text="No transactions found.",
                text_color=MUTED, font=ctk.CTkFont(size=13)
            ).grid(row=1, column=0, columnspan=4, pady=45)
            return

        for r, tx in enumerate(transactions, start=1):
            color = SUCCESS if tx["type"] == "Deposit" else DANGER
            sign = "+" if tx["type"] == "Deposit" else "−"
            ctk.CTkLabel(
                container, text=tx["type"], text_color=color,
                font=ctk.CTkFont(size=11, weight="bold")
            ).grid(row=r, column=0, sticky="w", padx=18, pady=10)
            ctk.CTkLabel(
                container, text=tx["datetime"].strftime("%b %d, %Y  %I:%M %p"),
                text_color=TEXT, font=ctk.CTkFont(size=11)
            ).grid(row=r, column=1, sticky="w", padx=18)
            ctk.CTkLabel(
                container, text=f"{sign}{money(tx['amount'])[1:]}",
                text_color=color, font=ctk.CTkFont(size=11, weight="bold")
            ).grid(row=r, column=2, sticky="w", padx=18)
            ctk.CTkLabel(
                container, text=money(tx["balance"]),
                text_color=TEXT, font=ctk.CTkFont(size=11)
            ).grid(row=r, column=3, sticky="w", padx=18)

    # --------------------------------------------------------
    # Account
    # --------------------------------------------------------

    def _account_page(self):
        page = ctk.CTkScrollableFrame(self.content, fg_color="transparent")
        page.grid(row=0, column=0, sticky="nsew")
        page.grid_columnconfigure((0, 1), weight=1)

        ctk.CTkLabel(
            page, text="Account", text_color=TEXT,
            font=ctk.CTkFont(size=27, weight="bold")
        ).grid(row=0, column=0, columnspan=2, sticky="w", pady=(5, 18))

        personal = RoundedCard(page)
        personal.grid(row=1, column=0, sticky="nsew", padx=(0, 8), pady=5)

        ctk.CTkLabel(
            personal, text="Personal Information", text_color=TEXT,
            font=ctk.CTkFont(size=17, weight="bold")
        ).pack(anchor="w", padx=22, pady=(22, 16))

        self._info_row(personal, "Account Holder", self.account.get_account_holder())
        self._info_row(personal, "Account Status", "ACTIVE", SUCCESS)

        info = RoundedCard(page)
        info.grid(row=1, column=1, sticky="nsew", padx=(8, 0), pady=5)

        ctk.CTkLabel(
            info, text="Account Information", text_color=TEXT,
            font=ctk.CTkFont(size=17, weight="bold")
        ).pack(anchor="w", padx=22, pady=(22, 16))

        self._info_row(info, "Account Number", self.account.get_account_number())
        self._info_row(info, "Date Created",
                       self.account.get_created_at().strftime("%B %d, %Y"))
        self._info_row(info, "Current Balance", money(self.account.get_balance()))
        self._info_row(info, "Transactions", str(len(self.account.get_transactions())))

    def _info_row(self, parent, label, value, color=TEXT):
        row = ctk.CTkFrame(parent, fg_color="transparent")
        row.pack(fill="x", padx=22, pady=7)
        ctk.CTkLabel(
            row, text=label, text_color=MUTED,
            font=ctk.CTkFont(size=11)
        ).pack(side="left")
        ctk.CTkLabel(
            row, text=value, text_color=color,
            font=ctk.CTkFont(size=11, weight="bold")
        ).pack(side="right")

    # --------------------------------------------------------
    # About
    # --------------------------------------------------------

    def _about_page(self):
        page = ctk.CTkFrame(self.content, fg_color="transparent")
        page.grid(row=0, column=0, sticky="nsew")

        card = RoundedCard(page)
        card.pack(fill="both", expand=True, padx=20, pady=20)

        ctk.CTkLabel(
            card, text="NOVA BANK", text_color=TEXT,
            font=ctk.CTkFont(size=32, weight="bold")
        ).pack(pady=(65, 3))
        ctk.CTkLabel(
            card, text="Secure Personal Banking", text_color=ACCENT,
            font=ctk.CTkFont(size=15, weight="bold")
        ).pack()

        ctk.CTkLabel(
            card,
            text=(
                "This application is a university Object-Oriented Programming "
                "project designed to demonstrate Encapsulation using a "
                "BankAccount class."
            ),
            text_color=MUTED, justify="center", wraplength=650,
            font=ctk.CTkFont(size=13)
        ).pack(pady=(35, 22))

        features = [
            "Object-Oriented Programming",
            "Encapsulation with private attributes",
            "Validated deposits and withdrawals",
            "Safe balance management",
            "Transaction history and statistics",
        ]
        for item in features:
            ctk.CTkLabel(
                card, text=f"•  {item}", text_color=TEXT,
                font=ctk.CTkFont(size=12)
            ).pack(anchor="w", padx=150, pady=5)

        ctk.CTkLabel(
            card, text="Educational / Demonstration Application",
            text_color=WARNING, font=ctk.CTkFont(size=11, weight="bold")
        ).pack(pady=(30, 0))

    # --------------------------------------------------------
    # Settings
    # --------------------------------------------------------

    def _settings_page(self):
        page = ctk.CTkScrollableFrame(self.content, fg_color="transparent")
        page.grid(row=0, column=0, sticky="nsew")
        page.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            page, text="Settings", text_color=TEXT,
            font=ctk.CTkFont(size=27, weight="bold")
        ).grid(row=0, column=0, sticky="w", pady=(5, 18))

        appearance = RoundedCard(page)
        appearance.grid(row=1, column=0, sticky="ew", pady=6)
        ctk.CTkLabel(
            appearance, text="Appearance", text_color=TEXT,
            font=ctk.CTkFont(size=16, weight="bold")
        ).pack(side="left", padx=22, pady=20)
        self.theme_switch = ctk.CTkSwitch(
            appearance, text="Dark Mode",
            command=self.toggle_theme,
            onvalue="dark", offvalue="light",
            progress_color=ACCENT, button_color=WHITE,
            button_hover_color=WHITE
        )
        self.theme_switch.pack(side="right", padx=22, pady=20)
        if self.theme_mode == "dark":
            self.theme_switch.select()

        reset_card = RoundedCard(page)
        reset_card.grid(row=2, column=0, sticky="ew", pady=6)

        ctk.CTkLabel(
            reset_card, text="Reset Account", text_color=TEXT,
            font=ctk.CTkFont(size=16, weight="bold")
        ).pack(anchor="w", padx=22, pady=(20, 4))
        ctk.CTkLabel(
            reset_card,
            text="Reset balance, transaction history, and statistics to zero.",
            text_color=MUTED, font=ctk.CTkFont(size=11)
        ).pack(anchor="w", padx=22)

        ctk.CTkButton(
            reset_card, text="Reset Account", height=38, width=150,
            corner_radius=9, fg_color="#5B2830", hover_color=DANGER,
            text_color=WHITE, command=self.reset_account
        ).pack(anchor="w", padx=22, pady=18)

    def toggle_theme(self):
        self.theme_mode = "light" if self.theme_mode == "dark" else "dark"
        if self.theme_mode == "dark":
            ctk.set_appearance_mode("dark")
        else:
            ctk.set_appearance_mode("light")
        # CustomTkinter's native appearance mode changes widgets consistently.
        self.show_page(self.current_page)

    # --------------------------------------------------------
    # Deposit / Withdrawal dialogs
    # --------------------------------------------------------

    def open_deposit(self):
        modal = Modal(self, "Deposit Money")

        ctk.CTkLabel(
            modal.container,
            text="Enter the amount you want to deposit",
            text_color=MUTED, font=ctk.CTkFont(size=12)
        ).pack(anchor="w", padx=26, pady=(8, 12))

        entry = ctk.CTkEntry(
            modal.container, height=48, placeholder_text="$ 0.00",
            corner_radius=10, border_color=BORDER, fg_color=BG,
            text_color=TEXT, font=ctk.CTkFont(size=14)
        )
        entry.pack(fill="x", padx=26)
        entry.focus_set()

        buttons = ctk.CTkFrame(modal.container, fg_color="transparent")
        buttons.pack(fill="x", padx=26, pady=22)

        ctk.CTkButton(
            buttons, text="Cancel", height=42, corner_radius=9,
            fg_color=CARD_2, hover_color=BORDER, command=modal.destroy
        ).pack(side="left", expand=True, fill="x", padx=(0, 6))

        def confirm():
            try:
                amount = parse_amount(entry.get())
                self.account.deposit(amount)
                modal.destroy()
                self.show_page(self.current_page)
                Toast(self, f"Deposit successful  +{money(amount)}", "success")
            except ValueError as exc:
                Toast(self, str(exc), "error")

        ctk.CTkButton(
            buttons, text="Confirm Deposit", height=42, corner_radius=9,
            fg_color=ACCENT, hover_color=ACCENT_HOVER,
            command=confirm
        ).pack(side="right", expand=True, fill="x", padx=(6, 0))

        entry.bind("<Return>", lambda _e: confirm())

    def open_withdraw(self):
        modal = Modal(self, "Withdraw Money")
        modal.geometry("460x385")

        ctk.CTkLabel(
            modal.container,
            text="Enter the amount you want to withdraw",
            text_color=MUTED, font=ctk.CTkFont(size=12)
        ).pack(anchor="w", padx=26, pady=(8, 12))

        ctk.CTkLabel(
            modal.container, text=f"Available: {money(self.account.get_balance())}",
            text_color=SUCCESS, font=ctk.CTkFont(size=12, weight="bold")
        ).pack(anchor="w", padx=26, pady=(0, 10))

        entry = ctk.CTkEntry(
            modal.container, height=48, placeholder_text="$ 0.00",
            corner_radius=10, border_color=BORDER, fg_color=BG,
            text_color=TEXT, font=ctk.CTkFont(size=14)
        )
        entry.pack(fill="x", padx=26)
        entry.focus_set()

        buttons = ctk.CTkFrame(modal.container, fg_color="transparent")
        buttons.pack(fill="x", padx=26, pady=22)

        ctk.CTkButton(
            buttons, text="Cancel", height=42, corner_radius=9,
            fg_color=CARD_2, hover_color=BORDER, command=modal.destroy
        ).pack(side="left", expand=True, fill="x", padx=(0, 6))

        def confirm():
            try:
                amount = parse_amount(entry.get())
                self.account.withdraw(amount)
                modal.destroy()
                self.show_page(self.current_page)
                Toast(self, f"Withdrawal successful  −{money(amount)}", "success")
            except ValueError as exc:
                if "Insufficient funds" in str(exc):
                    Toast(self, "Insufficient funds — available balance is not enough.", "warning")
                else:
                    Toast(self, str(exc), "error")

        ctk.CTkButton(
            buttons, text="Confirm Withdrawal", height=42, corner_radius=9,
            fg_color=DANGER, hover_color="#D85858",
            command=confirm
        ).pack(side="right", expand=True, fill="x", padx=(6, 0))

        entry.bind("<Return>", lambda _e: confirm())

    # --------------------------------------------------------
    # Reset
    # --------------------------------------------------------

    def reset_account(self):
        dialog = ctk.CTkToplevel(self)
        dialog.title("Confirm Reset")
        dialog.geometry("430x230")
        dialog.resizable(False, False)
        dialog.configure(fg_color=BG)
        dialog.transient(self)
        dialog.grab_set()

        card = RoundedCard(dialog)
        card.pack(fill="both", expand=True, padx=14, pady=14)

        ctk.CTkLabel(
            card, text="Reset Account?", text_color=TEXT,
            font=ctk.CTkFont(size=21, weight="bold")
        ).pack(anchor="w", padx=24, pady=(23, 7))
        ctk.CTkLabel(
            card,
            text="Are you sure you want to reset this account?\n"
                 "Balance, history, and statistics will be cleared.",
            text_color=MUTED, justify="left",
            font=ctk.CTkFont(size=11)
        ).pack(anchor="w", padx=24)

        row = ctk.CTkFrame(card, fg_color="transparent")
        row.pack(fill="x", padx=24, pady=20)

        ctk.CTkButton(
            row, text="Cancel", height=38, corner_radius=9,
            fg_color=CARD_2, hover_color=BORDER,
            command=dialog.destroy
        ).pack(side="left", expand=True, fill="x", padx=(0, 5))

        def confirm():
            self.account.reset()
            dialog.destroy()
            self.show_page("Dashboard")
            Toast(self, "Account reset successfully.", "success")

        ctk.CTkButton(
            row, text="Confirm Reset", height=38, corner_radius=9,
            fg_color=DANGER, hover_color="#D85858",
            command=confirm
        ).pack(side="right", expand=True, fill="x", padx=(5, 0))

    # --------------------------------------------------------
    # Entry point
    # --------------------------------------------------------

if __name__ == "__main__":
    ctk.set_appearance_mode("dark")
    ctk.set_default_color_theme("blue")
    app = NovaBankApp()
    app.mainloop()
