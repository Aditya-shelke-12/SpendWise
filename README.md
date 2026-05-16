# 💸 Smart Expense Tracker

![Smart Expense Tracker](https://img.shields.io/badge/Status-Active-success.svg) ![Python Version](https://img.shields.io/badge/Python-3.x-blue.svg) ![License](https://img.shields.io/badge/License-MIT-purple.svg)

A modern, fast, and feature-rich desktop application built with Python and Tkinter to help you track your expenses, manage your budgets, and visualize your spending habits. Designed with a sleek dark-mode interface, it offers a premium user experience without the need for complex database setups.

---

## ✨ Features

- **📊 Dynamic Dashboard:** Get a real-time overview of your finances with beautiful pie charts (spending by category) and bar charts (6-month history) powered by Matplotlib.
- **💰 Budget Management:** Set a global monthly budget and configure custom alert thresholds (e.g., get warned when you reach 80% of your budget).
- **📝 Easy Expense Logging:** Quickly log expenses with categories, descriptions, amounts, and dates. Includes a calendar widget for intuitive date selection.
- **🔍 History & Filtering:** View your complete expense history. Filter transactions by category and easily delete erroneous entries.
- **📄 PDF Report Export:** Generate and download professional, tabular PDF reports of your monthly expenses using ReportLab.
- **🌙 Modern Dark Theme:** Enjoy a carefully crafted, eye-friendly dark UI using custom `ttk` styling.
- **💾 Local Data Storage:** No database required! All your data is safely and efficiently stored locally in a lightweight JSON format.

---

## 🛠️ Technology Stack

- **Python 3.x**: Core programming language.
- **Tkinter & ttk**: For building the native desktop Graphical User Interface.
- **Matplotlib**: For rendering high-quality, interactive data visualizations.
- **ReportLab**: For generating styled, professional PDF reports.
- **tkcalendar**: For an enhanced date-picking experience.

---

## 🚀 Getting Started

### Prerequisites

Make sure you have Python 3 installed on your system. You will also need to install the required third-party libraries.

### Installation

1. **Clone the repository** (or download the source code):
   ```bash
   git clone https://github.com/yourusername/smart-expense-tracker.git
   cd smart-expense-tracker
   ```

2. **Install the dependencies**:
   ```bash
   pip install matplotlib reportlab tkcalendar
   ```
   *(Note: The app will still run if these aren't installed, but charts, PDF exports, and the calendar widget will be gracefully disabled).*

3. **Run the application**:
   ```bash
   python expense_tracker.py
   ```

---

## 💡 How to Use

1. **Set Your Budget**: Go to the **Budget** tab to define your monthly limit and set your alert threshold.
2. **Add Expenses**: Navigate to the **Add Expense** tab. Enter the amount, select a category, write a quick description, pick a date, and save. If you exceed your threshold, the app will instantly alert you!
3. **View Dashboard**: Check the **Dashboard** tab to see your remaining budget and visualize your spending trends.
4. **Export Reports**: Need a hard copy or something for your records? Head over to the **Reports** tab and generate a beautifully formatted PDF for the current month.

---

## 📂 Project Structure

```text
📁 smart-expense-tracker
├── 📄 expense_tracker.py    # Main application source code
├── 📄 expenses.json         # Auto-generated local database file
└── 📄 README.md             # Project documentation
```

---

## 🤝 Contributing

Contributions, issues, and feature requests are welcome! Feel free to check the [issues page](../../issues) if you want to contribute.

1. Fork the Project
2. Create your Feature Branch (`git checkout -b feature/AmazingFeature`)
3. Commit your Changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the Branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

---

## 📜 License

Distributed under the MIT License. See `LICENSE` for more information.

---

*Built with ❤️ for better financial management.*
