import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import json
import uuid
import os
from datetime import datetime, date
from collections import defaultdict

try:
    import matplotlib.pyplot as plt
    from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
    import matplotlib
    matplotlib.use("TkAgg")
    # Apply dark theme
    plt.style.use('dark_background')
except ImportError:
    plt = None

try:
    from reportlab.lib.pagesizes import letter
    from reportlab.pdfgen import canvas
    from reportlab.lib import colors
    from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, Image
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
except ImportError:
    SimpleDocTemplate = None

try:
    from tkcalendar import DateEntry
except ImportError:
    DateEntry = None

DATA_FILE = "expenses.json"

CATEGORIES = [
    "Food", "Transport", "Housing", "Entertainment", 
    "Health", "Shopping", "Education", "Utilities", "Other"
]

# Theme Colors
BG_COLOR = "#0f0f1a"
FG_COLOR = "#ffffff"
ACCENT_COLOR = "#7c3aed"
SECONDARY_BG = "#1e1e2e"
SUCCESS_COLOR = "#10b981"
WARNING_COLOR = "#f59e0b"
DANGER_COLOR = "#ef4444"


class ExpenseTrackerData:
    def __init__(self):
        self.data = {
            "expenses": [],
            "budgets": {
                "monthly_global": 0,
                "categories": {cat: 0 for cat in CATEGORIES},
                "savings_goal": 0,
                "alert_threshold": 80
            }
        }
        self.load_data()

    def load_data(self):
        if os.path.exists(DATA_FILE):
            try:
                with open(DATA_FILE, 'r') as f:
                    file_data = json.load(f)
                    self.data["expenses"] = file_data.get("expenses", [])
                    budgets = file_data.get("budgets", {})
                    self.data["budgets"].update(budgets)
            except Exception as e:
                print(f"Error loading data: {e}")

    def save_data(self):
        try:
            with open(DATA_FILE, 'w') as f:
                json.dump(self.data, f, indent=4)
        except Exception as e:
            print(f"Error saving data: {e}")

    def add_expense(self, amount, category, description, exp_date):
        expense = {
            "id": str(uuid.uuid4()),
            "amount": amount,
            "category": category,
            "description": description,
            "date": exp_date
        }
        self.data["expenses"].append(expense)
        self.save_data()
        return expense

    def delete_expense(self, exp_id):
        self.data["expenses"] = [e for e in self.data["expenses"] if e["id"] != exp_id]
        self.save_data()

    def get_expenses(self, month=None, year=None, category=None):
        filtered = self.data["expenses"]
        if month and year:
            filtered = [e for e in filtered if e["date"].startswith(f"{year}-{month:02d}")]
        if category and category != "All":
            filtered = [e for e in filtered if e["category"] == category]
        return sorted(filtered, key=lambda x: x["date"], reverse=True)

    def get_monthly_total(self, month, year):
        expenses = self.get_expenses(month, year)
        return sum(e["amount"] for e in expenses)

    def get_category_totals(self, month, year):
        expenses = self.get_expenses(month, year)
        totals = defaultdict(float)
        for e in expenses:
            totals[e["category"]] += e["amount"]
        return totals

    def get_last_6_months_totals(self):
        totals = {}
        today = date.today()
        for i in range(5, -1, -1):
            m = today.month - i
            y = today.year
            if m <= 0:
                m += 12
                y -= 1
            totals[f"{y}-{m:02d}"] = self.get_monthly_total(m, y)
        return totals

class ModernApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Smart Expense Tracker")
        self.geometry("900x700")
        self.configure(bg=BG_COLOR)
        
        # Setup Data
        self.db = ExpenseTrackerData()

        # UI Setup
        self.setup_styles()
        self.create_header()
        
        # Tab Control
        self.notebook = ttk.Notebook(self)
        self.notebook.pack(fill='both', expand=True, padx=20, pady=10)

        # Tabs
        self.tab_dashboard = ttk.Frame(self.notebook, style="Dark.TFrame")
        self.tab_add = ttk.Frame(self.notebook, style="Dark.TFrame")
        self.tab_history = ttk.Frame(self.notebook, style="Dark.TFrame")
        self.tab_budget = ttk.Frame(self.notebook, style="Dark.TFrame")
        self.tab_report = ttk.Frame(self.notebook, style="Dark.TFrame")

        self.notebook.add(self.tab_dashboard, text="Dashboard")
        self.notebook.add(self.tab_add, text="Add Expense")
        self.notebook.add(self.tab_history, text="History")
        self.notebook.add(self.tab_budget, text="Budget")
        self.notebook.add(self.tab_report, text="Reports")

        self.notebook.bind("<<NotebookTabChanged>>", self.on_tab_change)

        self.build_dashboard()
        self.build_add_expense()
        self.build_history()
        self.build_budget()
        self.build_reports()

        self.refresh_dashboard()

    def setup_styles(self):
        style = ttk.Style(self)
        style.theme_use('clam')
        
        # Configure frames
        style.configure("Dark.TFrame", background=BG_COLOR)
        style.configure("Card.TFrame", background=SECONDARY_BG, relief="flat")
        
        # Configure labels
        style.configure("Dark.TLabel", background=BG_COLOR, foreground=FG_COLOR, font=("Segoe UI", 10))
        style.configure("Header.TLabel", background=BG_COLOR, foreground=ACCENT_COLOR, font=("Segoe UI", 16, "bold"))
        style.configure("CardTitle.TLabel", background=SECONDARY_BG, foreground=FG_COLOR, font=("Segoe UI", 12))
        style.configure("CardValue.TLabel", background=SECONDARY_BG, foreground=ACCENT_COLOR, font=("Segoe UI", 18, "bold"))
        
        # Configure buttons
        style.configure("Accent.TButton", background=ACCENT_COLOR, foreground=FG_COLOR, font=("Segoe UI", 10, "bold"), padding=5)
        style.map("Accent.TButton", background=[("active", "#6d28d9")])

        # Notebook (Tabs)
        style.configure("TNotebook", background=BG_COLOR, borderwidth=0)
        style.configure("TNotebook.Tab", background=SECONDARY_BG, foreground=FG_COLOR, padding=[15, 5], font=("Segoe UI", 10))
        style.map("TNotebook.Tab", background=[("selected", ACCENT_COLOR)], foreground=[("selected", FG_COLOR)])

        # Treeview (Table)
        style.configure("Treeview", background=SECONDARY_BG, foreground=FG_COLOR, fieldbackground=SECONDARY_BG, rowheight=30)
        style.map("Treeview", background=[("selected", ACCENT_COLOR)])
        style.configure("Treeview.Heading", background=BG_COLOR, foreground=FG_COLOR, font=("Segoe UI", 10, "bold"))

    def create_header(self):
        header = ttk.Frame(self, style="Dark.TFrame")
        header.pack(fill='x', padx=20, pady=(20, 0))
        title = ttk.Label(header, text="💸 Smart Expense Tracker", style="Header.TLabel")
        title.pack(side='left')

    def on_tab_change(self, event):
        tab = self.notebook.index(self.notebook.select())
        if tab == 0:
            self.refresh_dashboard()
        elif tab == 2:
            self.refresh_history()

    # --- DASHBOARD TAB ---
    def build_dashboard(self):
        # Cards Frame
        self.cards_frame = ttk.Frame(self.tab_dashboard, style="Dark.TFrame")
        self.cards_frame.pack(fill='x', pady=10)

        self.lbl_total = self.create_card(self.cards_frame, "Total Spent (This Month)", "₹0", 0)
        self.lbl_budget = self.create_card(self.cards_frame, "Monthly Budget", "₹0", 1)
        self.lbl_remaining = self.create_card(self.cards_frame, "Remaining", "₹0", 2)

        # Charts Frame
        self.charts_frame = ttk.Frame(self.tab_dashboard, style="Dark.TFrame")
        self.charts_frame.pack(fill='both', expand=True, pady=10)

        if not plt:
            ttk.Label(self.charts_frame, text="Matplotlib is not installed. Charts unavailable.", style="Dark.TLabel").pack()
            self.fig = None
        else:
            self.fig = plt.Figure(figsize=(8, 4), dpi=100)
            self.fig.patch.set_facecolor(BG_COLOR)
            self.canvas = FigureCanvasTkAgg(self.fig, master=self.charts_frame)
            self.canvas.get_tk_widget().pack(fill='both', expand=True)

    def create_card(self, parent, title, value, column):
        card = tk.Frame(parent, bg=SECONDARY_BG, padx=20, pady=15)
        card.grid(row=0, column=column, padx=10, sticky="ew")
        parent.columnconfigure(column, weight=1)
        
        ttk.Label(card, text=title, style="CardTitle.TLabel").pack(anchor='w')
        lbl_val = ttk.Label(card, text=value, style="CardValue.TLabel")
        lbl_val.pack(anchor='w', pady=(5,0))
        return lbl_val

    def refresh_dashboard(self):
        today = date.today()
        total_spent = self.db.get_monthly_total(today.month, today.year)
        budget = self.db.data["budgets"]["monthly_global"]
        remaining = budget - total_spent

        self.lbl_total.config(text=f"₹{total_spent:,.2f}")
        self.lbl_budget.config(text=f"₹{budget:,.2f}" if budget > 0 else "Not set")
        
        rem_color = SUCCESS_COLOR
        if budget > 0:
            usage = (total_spent / budget) * 100
            if usage >= self.db.data["budgets"]["alert_threshold"]:
                rem_color = DANGER_COLOR
            elif usage >= 50:
                rem_color = WARNING_COLOR
        
        self.lbl_remaining.config(text=f"₹{remaining:,.2f}", foreground=rem_color if budget > 0 else ACCENT_COLOR)

        if self.fig:
            self.fig.clear()
            
            # Pie Chart
            ax1 = self.fig.add_subplot(121)
            ax1.set_facecolor(BG_COLOR)
            totals = self.db.get_category_totals(today.month, today.year)
            if totals:
                labels = list(totals.keys())
                sizes = list(totals.values())
                ax1.pie(sizes, labels=labels, autopct='%1.1f%%', startangle=90, textprops={'color': FG_COLOR})
                ax1.set_title("Spending by Category", color=FG_COLOR)
            else:
                ax1.text(0.5, 0.5, "No data this month", ha='center', va='center', color=FG_COLOR)

            # Bar Chart
            ax2 = self.fig.add_subplot(122)
            ax2.set_facecolor(BG_COLOR)
            last_6 = self.db.get_last_6_months_totals()
            months = list(last_6.keys())
            amounts = list(last_6.values())
            
            ax2.bar(months, amounts, color=ACCENT_COLOR)
            ax2.set_title("Last 6 Months", color=FG_COLOR)
            ax2.tick_params(axis='x', rotation=45, colors=FG_COLOR)
            ax2.tick_params(axis='y', colors=FG_COLOR)
            
            for spine in ax2.spines.values():
                spine.set_color(SECONDARY_BG)

            self.fig.tight_layout()
            self.canvas.draw()

    # --- ADD EXPENSE TAB ---
    def build_add_expense(self):
        frame = ttk.Frame(self.tab_add, style="Card.TFrame", padding=30)
        frame.pack(pady=40, padx=40, fill='x')

        ttk.Label(frame, text="Add New Expense", style="Header.TLabel", background=SECONDARY_BG).grid(row=0, column=0, columnspan=2, pady=(0, 20), sticky='w')

        ttk.Label(frame, text="Amount (₹):", style="CardTitle.TLabel").grid(row=1, column=0, sticky='w', pady=10)
        self.entry_amount = ttk.Entry(frame, font=("Segoe UI", 12))
        self.entry_amount.grid(row=1, column=1, sticky='ew', pady=10)

        ttk.Label(frame, text="Category:", style="CardTitle.TLabel").grid(row=2, column=0, sticky='w', pady=10)
        self.combo_category = ttk.Combobox(frame, values=CATEGORIES, font=("Segoe UI", 12), state="readonly")
        self.combo_category.set(CATEGORIES[0])
        self.combo_category.grid(row=2, column=1, sticky='ew', pady=10)

        ttk.Label(frame, text="Description:", style="CardTitle.TLabel").grid(row=3, column=0, sticky='w', pady=10)
        self.entry_desc = ttk.Entry(frame, font=("Segoe UI", 12))
        self.entry_desc.grid(row=3, column=1, sticky='ew', pady=10)

        ttk.Label(frame, text="Date:", style="CardTitle.TLabel").grid(row=4, column=0, sticky='w', pady=10)
        if DateEntry:
            self.entry_date = DateEntry(frame, width=12, background=ACCENT_COLOR, foreground='white', borderwidth=2, date_pattern='y-mm-dd')
        else:
            self.entry_date = ttk.Entry(frame, font=("Segoe UI", 12))
            self.entry_date.insert(0, date.today().strftime('%Y-%m-%d'))
        self.entry_date.grid(row=4, column=1, sticky='ew', pady=10)

        btn_save = ttk.Button(frame, text="Save Expense", style="Accent.TButton", command=self.save_expense)
        btn_save.grid(row=5, column=0, columnspan=2, pady=20, sticky='ew')

        frame.columnconfigure(1, weight=1)

    def save_expense(self):
        try:
            amount = float(self.entry_amount.get())
            if amount <= 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Error", "Please enter a valid positive amount.")
            return

        category = self.combo_category.get()
        desc = self.entry_desc.get()
        
        if DateEntry:
            exp_date = self.entry_date.get_date().strftime('%Y-%m-%d')
        else:
            exp_date = self.entry_date.get()
            try:
                datetime.strptime(exp_date, '%Y-%m-%d')
            except ValueError:
                messagebox.showerror("Error", "Date must be in YYYY-MM-DD format.")
                return

        self.db.add_expense(amount, category, desc, exp_date)
        
        # Check Budget Alert
        today = date.today()
        if exp_date.startswith(f"{today.year}-{today.month:02d}"):
            total_spent = self.db.get_monthly_total(today.month, today.year)
            budget = self.db.data["budgets"]["monthly_global"]
            if budget > 0:
                threshold = self.db.data["budgets"]["alert_threshold"]
                usage = (total_spent / budget) * 100
                if usage >= 100:
                    messagebox.showwarning("Budget Exceeded!", f"You have exceeded your monthly budget of ₹{budget}!")
                elif usage >= threshold:
                    messagebox.showinfo("Budget Alert", f"You have used {usage:.1f}% of your monthly budget.")

        self.entry_amount.delete(0, 'end')
        self.entry_desc.delete(0, 'end')
        messagebox.showinfo("Success", "Expense added successfully!")

    # --- HISTORY TAB ---
    def build_history(self):
        filter_frame = ttk.Frame(self.tab_history, style="Dark.TFrame")
        filter_frame.pack(fill='x', pady=10)

        ttk.Label(filter_frame, text="Category Filter:", style="Dark.TLabel").pack(side='left', padx=5)
        self.filter_cat = ttk.Combobox(filter_frame, values=["All"] + CATEGORIES, state="readonly", width=15)
        self.filter_cat.set("All")
        self.filter_cat.pack(side='left', padx=5)
        self.filter_cat.bind("<<ComboboxSelected>>", lambda e: self.refresh_history())

        btn_del = ttk.Button(filter_frame, text="Delete Selected", command=self.delete_selected, style="Accent.TButton")
        btn_del.pack(side='right', padx=5)

        columns = ("date", "category", "desc", "amount", "id")
        self.tree = ttk.Treeview(self.tab_history, columns=columns, show="headings")
        self.tree.heading("date", text="Date")
        self.tree.heading("category", text="Category")
        self.tree.heading("desc", text="Description")
        self.tree.heading("amount", text="Amount (₹)")
        self.tree.heading("id", text="ID")
        
        self.tree.column("date", width=100)
        self.tree.column("category", width=150)
        self.tree.column("desc", width=300)
        self.tree.column("amount", width=100)
        self.tree.column("id", width=0, stretch=tk.NO)

        scrollbar = ttk.Scrollbar(self.tab_history, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscroll=scrollbar.set)

        self.tree.pack(fill='both', expand=True, side='left')
        scrollbar.pack(fill='y', side='right')

    def refresh_history(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
            
        cat = self.filter_cat.get()
        expenses = self.db.get_expenses(category=cat)
        
        for e in expenses:
            self.tree.insert("", "end", values=(e["date"], e["category"], e["description"], f"₹{e['amount']:.2f}", e["id"]))

    def delete_selected(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showinfo("Select", "Please select an expense to delete.")
            return
        
        if messagebox.askyesno("Confirm", "Are you sure you want to delete this expense?"):
            for item in selected:
                values = self.tree.item(item, 'values')
                exp_id = values[4]
                self.db.delete_expense(exp_id)
            self.refresh_history()

    # --- BUDGET TAB ---
    def build_budget(self):
        frame = ttk.Frame(self.tab_budget, style="Card.TFrame", padding=30)
        frame.pack(pady=40, padx=40, fill='x')

        ttk.Label(frame, text="Budget Settings", style="Header.TLabel", background=SECONDARY_BG).grid(row=0, column=0, columnspan=2, pady=(0, 20), sticky='w')

        ttk.Label(frame, text="Global Monthly Budget (₹):", style="CardTitle.TLabel").grid(row=1, column=0, sticky='w', pady=10)
        self.entry_budget = ttk.Entry(frame, font=("Segoe UI", 12))
        self.entry_budget.insert(0, str(self.db.data["budgets"]["monthly_global"]))
        self.entry_budget.grid(row=1, column=1, sticky='ew', pady=10)

        ttk.Label(frame, text="Alert Threshold (%):", style="CardTitle.TLabel").grid(row=2, column=0, sticky='w', pady=10)
        self.entry_threshold = ttk.Entry(frame, font=("Segoe UI", 12))
        self.entry_threshold.insert(0, str(self.db.data["budgets"]["alert_threshold"]))
        self.entry_threshold.grid(row=2, column=1, sticky='ew', pady=10)

        btn_save = ttk.Button(frame, text="Save Settings", style="Accent.TButton", command=self.save_budget)
        btn_save.grid(row=3, column=0, columnspan=2, pady=20, sticky='ew')
        
        frame.columnconfigure(1, weight=1)

    def save_budget(self):
        try:
            budget = float(self.entry_budget.get())
            threshold = float(self.entry_threshold.get())
            if budget < 0 or threshold < 0 or threshold > 100:
                raise ValueError
            
            self.db.data["budgets"]["monthly_global"] = budget
            self.db.data["budgets"]["alert_threshold"] = threshold
            self.db.save_data()
            messagebox.showinfo("Success", "Budget settings saved successfully!")
            
        except ValueError:
            messagebox.showerror("Error", "Please enter valid numbers (Threshold between 0-100).")

    # --- REPORTS TAB ---
    def build_reports(self):
        frame = ttk.Frame(self.tab_report, style="Card.TFrame", padding=30)
        frame.pack(pady=40, padx=40, fill='x')

        ttk.Label(frame, text="Export PDF Report", style="Header.TLabel", background=SECONDARY_BG).pack(anchor='w', pady=(0, 20))
        
        ttk.Label(frame, text="Generate a detailed report for the current month.", style="CardTitle.TLabel").pack(anchor='w', pady=10)

        if SimpleDocTemplate is None:
            ttk.Label(frame, text="ReportLab is not installed. PDF generation unavailable.", foreground=DANGER_COLOR, background=SECONDARY_BG).pack(anchor='w', pady=10)
            return

        btn_export = ttk.Button(frame, text="Generate PDF", style="Accent.TButton", command=self.generate_pdf)
        btn_export.pack(anchor='w', pady=20)

    def generate_pdf(self):
        file_path = filedialog.asksaveasfilename(defaultextension=".pdf", filetypes=[("PDF files", "*.pdf")], initialfile=f"Expense_Report_{date.today().strftime('%Y_%m')}.pdf")
        if not file_path:
            return

        today = date.today()
        expenses = self.db.get_expenses(today.month, today.year)
        total_spent = self.db.get_monthly_total(today.month, today.year)
        budget = self.db.data["budgets"]["monthly_global"]

        doc = SimpleDocTemplate(file_path, pagesize=letter)
        styles = getSampleStyleSheet()
        elements = []

        # Title
        elements.append(Paragraph(f"Expense Report - {today.strftime('%B %Y')}", styles['Title']))
        elements.append(Spacer(1, 20))

        # Summary
        summary = f"Total Spent: ₹{total_spent:,.2f}<br/>"
        if budget > 0:
            summary += f"Monthly Budget: ₹{budget:,.2f}<br/>"
            summary += f"Remaining Budget: ₹{budget - total_spent:,.2f}"
        
        elements.append(Paragraph(summary, styles['Normal']))
        elements.append(Spacer(1, 20))

        # Chart (Temporary Image)
        if self.fig:
            temp_img = "temp_chart.png"
            self.fig.savefig(temp_img, facecolor=self.fig.get_facecolor(), bbox_inches='tight')
            img = Image(temp_img, width=400, height=200)
            elements.append(img)
            elements.append(Spacer(1, 20))

        # Table
        if expenses:
            data = [["Date", "Category", "Description", "Amount (₹)"]]
            for e in expenses:
                data.append([e["date"], e["category"], e["description"], f"{e['amount']:.2f}"])

            t = Table(data, colWidths=[80, 100, 200, 80])
            t.setStyle(TableStyle([
                ('BACKGROUND', (0,0), (-1,0), colors.HexColor(ACCENT_COLOR)),
                ('TEXTCOLOR', (0,0), (-1,0), colors.whitesmoke),
                ('ALIGN', (0,0), (-1,-1), 'CENTER'),
                ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
                ('BOTTOMPADDING', (0,0), (-1,0), 12),
                ('BACKGROUND', (0,1), (-1,-1), colors.beige),
                ('GRID', (0,0), (-1,-1), 1, colors.black)
            ]))
            elements.append(t)
        else:
            elements.append(Paragraph("No expenses recorded for this month.", styles['Normal']))

        try:
            doc.build(elements)
            if self.fig and os.path.exists("temp_chart.png"):
                os.remove("temp_chart.png")
            messagebox.showinfo("Success", f"Report saved successfully at:\n{file_path}")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to generate PDF: {e}")

if __name__ == "__main__":
    try:
        app = ModernApp()
        app.mainloop()
    except KeyboardInterrupt:
        pass
