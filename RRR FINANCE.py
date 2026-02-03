import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime, timedelta
import json
import pandas as pd
import re

DATA_FILE = "rrr_financier_customers.json"

# ---------- DATA HANDLING ----------
def load_data():
    try:
        with open(DATA_FILE, "r") as f:
            return json.load(f)
    except FileNotFoundError:
        return []

def save_data(data):
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=4)

def calculate_days_remaining(start_date, duration_months):
    try:
        start = datetime.strptime(start_date, "%Y-%m-%d")
        end = start + timedelta(days=duration_months * 30)
        return (end - datetime.now()).days
    except Exception:
        return 0

def calculate_interest_rate(loan_amount, interest_amount, duration_months):
    try:
        return (interest_amount / (loan_amount * duration_months)) * 100
    except ZeroDivisionError:
        return 0

# ---------- MAIN DASHBOARD ----------
def open_dashboard():
    login_window.destroy()
    root = tk.Tk()
    root.title("RRR FINANCIER - Customer Management")
    root.geometry("1500x700")
    root.configure(bg="#f4f4f4")

    # ---- Title ----
    tk.Label(root, text="RRR FINANCIER", font=("Arial Black", 24), fg="#004080", bg="#f4f4f4").pack()
    tk.Label(root, text="Trusted Partner for Your Financial Needs", font=("Arial", 12), bg="#f4f4f4").pack(pady=2)

    # ---- Entry Frame ----
    entry_frame = tk.Frame(root, bg="#e6f2ff", padx=10, pady=10, relief="groove", bd=2)
    entry_frame.pack(pady=10, fill="x")

    labels = ["Name", "Phone", "Address", "Loan Amount", "Interest Value", "Duration (Months)", "Reason", "Date (YYYY-MM-DD)"]
    entries = []
    for i, lbl in enumerate(labels):
        tk.Label(entry_frame, text=lbl, font=("Arial", 10), bg="#e6f2ff").grid(row=i, column=0, sticky="w", pady=3)
        entry = tk.Entry(entry_frame, width=30)
        entry.grid(row=i, column=1, pady=3, padx=5)
        entries.append(entry)

    name_entry, phone_entry, address_entry, loan_entry, interest_entry, duration_entry, reason_entry, date_entry = entries
    date_entry.insert(0, datetime.now().strftime("%Y-%m-%d"))

    # Interest Type dropdown
    tk.Label(entry_frame, text="Interest Type", font=("Arial", 10), bg="#e6f2ff").grid(row=len(labels), column=0, sticky="w", pady=3)
    interest_type_var = tk.StringVar(value="Amount")
    ttk.Combobox(entry_frame, textvariable=interest_type_var, values=["Amount", "Percentage"], state="readonly", width=28).grid(row=len(labels), column=1, pady=3, padx=5)

    # ---- BUTTON FUNCTIONS ----
    def add_customer():
        name = name_entry.get().strip()
        phone = phone_entry.get().strip()
        address = address_entry.get().strip()
        loan_amount = loan_entry.get().strip()
        interest_value = interest_entry.get().strip()
        duration = duration_entry.get().strip()
        reason = reason_entry.get().strip()
        loan_date = date_entry.get().strip()

        # Validation
        if not re.fullmatch(r"[A-Za-z ]+", name):
            messagebox.showerror("Error", "Name must contain only letters")
            return
        if not re.fullmatch(r"\d{10}", phone):
            messagebox.showerror("Error", "Phone must be exactly 10 digits")
            return
        try:
            loan_amount = float(loan_amount)
            interest_value = float(interest_value)
            duration = int(duration)
            datetime.strptime(loan_date, "%Y-%m-%d")
        except ValueError:
            messagebox.showerror("Error", "Enter valid numbers and date format (YYYY-MM-DD)")
            return

        # Calculate based on interest type
        if interest_type_var.get() == "Amount":
            interest_amount = interest_value
            interest_rate = calculate_interest_rate(loan_amount, interest_amount, duration)
        else:
            interest_rate = interest_value
            interest_amount = (loan_amount * interest_rate * duration) / 100

        days_remaining = calculate_days_remaining(loan_date, duration)
        total_payable = loan_amount + interest_amount

        customer = {
            "Name": name,
            "Phone": phone,
            "Address": address,
            "Loan Amount": loan_amount,
            "Interest Amount": round(interest_amount,2),
            "Interest Rate (%)": round(interest_rate,2),
            "Duration (Months)": duration,
            "Reason": reason,
            "Date": loan_date,
            "Days Remaining": days_remaining,
            "Total Payable": round(total_payable,2),
            "Payments": []
        }

        data = load_data()
        data.append(customer)
        save_data(data)
        load_customers_into_table()
        messagebox.showinfo("Success", f"Customer {name} added successfully!")

        for entry in entries:
            entry.delete(0, tk.END)
        date_entry.insert(0, datetime.now().strftime("%Y-%m-%d"))

    def delete_customer():
        selected = tree.selection()
        if not selected:
            messagebox.showwarning("Select Customer", "Please select a customer to delete")
            return
        if not messagebox.askyesno("Confirm Delete", "Are you sure you want to delete this customer?"):
            return
        item = tree.item(selected)
        phone_to_delete = str(item["values"][1])
        data = load_data()
        new_data = [c for c in data if str(c["Phone"]) != phone_to_delete]
        save_data(new_data)
        load_customers_into_table()
        messagebox.showinfo("Deleted", "Customer deleted successfully!")

    def edit_customer():
        selected = tree.selection()
        if not selected:
            messagebox.showwarning("Select Customer", "Please select a customer to edit")
            return
        item = tree.item(selected)
        phone_to_edit = str(item["values"][1])
        data = load_data()
        customer = next((c for c in data if str(c["Phone"]) == phone_to_edit), None)
        if not customer:
            messagebox.showerror("Error", "Customer not found")
            return

        # Fill entries
        name_entry.delete(0, tk.END); name_entry.insert(0, customer["Name"])
        phone_entry.delete(0, tk.END); phone_entry.insert(0, customer["Phone"])
        address_entry.delete(0, tk.END); address_entry.insert(0, customer["Address"])
        loan_entry.delete(0, tk.END); loan_entry.insert(0, customer["Loan Amount"])
        interest_entry.delete(0, tk.END); interest_entry.insert(0, customer["Interest Amount"])
        duration_entry.delete(0, tk.END); duration_entry.insert(0, customer["Duration (Months)"])
        reason_entry.delete(0, tk.END); reason_entry.insert(0, customer["Reason"])
        date_entry.delete(0, tk.END); date_entry.insert(0, customer["Date"])
        interest_type_var.set("Amount")

        def save_changes():
            try:
                customer["Name"] = name_entry.get().strip()
                customer["Phone"] = phone_entry.get().strip()
                customer["Address"] = address_entry.get().strip()
                customer["Loan Amount"] = float(loan_entry.get().strip())
                customer["Interest Amount"] = float(interest_entry.get().strip())
                customer["Duration (Months)"] = int(duration_entry.get().strip())
                customer["Reason"] = reason_entry.get().strip()
                customer["Date"] = date_entry.get().strip()
                customer["Days Remaining"] = calculate_days_remaining(customer["Date"], customer["Duration (Months)"])
                customer["Total Payable"] = customer["Loan Amount"] + customer["Interest Amount"]
                customer["Interest Rate (%)"] = calculate_interest_rate(customer["Loan Amount"], customer["Interest Amount"], customer["Duration (Months)"])
            except ValueError:
                messagebox.showerror("Error", "Enter valid data")
                return
            save_data(data)
            load_customers_into_table()
            messagebox.showinfo("Success", "Customer updated successfully!")
            add_btn.config(text="➕ Add Customer", command=add_customer)
            for entry in entries: entry.delete(0, tk.END)
            date_entry.insert(0, datetime.now().strftime("%Y-%m-%d"))

        add_btn.config(text="💾 Save Changes", command=save_changes)

    def record_payment():
        selected = tree.selection()
        if not selected:
            messagebox.showwarning("Select Customer", "Please select a customer")
            return
        item = tree.item(selected)
        phone = str(item["values"][1])
        data = load_data()
        customer = next((c for c in data if str(c["Phone"]) == phone), None)
        if not customer:
            messagebox.showerror("Error", "Customer not found")
            return

        pay_win = tk.Toplevel(root)
        pay_win.title(f"Record Payment - {customer['Name']}")
        pay_win.geometry("300x200")
        tk.Label(pay_win, text="Payment Date (YYYY-MM-DD):").pack(pady=5)
        date_entry_pay = tk.Entry(pay_win); date_entry_pay.pack(); date_entry_pay.insert(0, datetime.now().strftime("%Y-%m-%d"))
        tk.Label(pay_win, text="Payment Amount:").pack(pady=5)
        amount_entry = tk.Entry(pay_win); amount_entry.pack()

        def save_payment():
            try:
                pay_date = date_entry_pay.get().strip()
                pay_amount = float(amount_entry.get().strip())
                datetime.strptime(pay_date, "%Y-%m-%d")
            except ValueError:
                messagebox.showerror("Error", "Enter valid date and amount")
                return
            customer["Payments"].append({"Date": pay_date, "Amount": round(pay_amount,2)})
            customer["Total Payable"] -= pay_amount
            if customer["Total Payable"] < 0: customer["Total Payable"] = 0
            save_data(data)
            load_customers_into_table()
            messagebox.showinfo("Saved", "Payment recorded successfully!")
            pay_win.destroy()

        tk.Button(pay_win, text="💾 Save Payment", command=save_payment, bg="#004080", fg="white").pack(pady=20)

    def export_to_excel():
        data = load_data()
        if not data:
            messagebox.showwarning("No Data", "No customers to export")
            return
        df = pd.DataFrame(data)
        df.to_excel("rrr_financier_customers.xlsx", index=False)
        messagebox.showinfo("Exported", "Data exported to rrr_financier_customers.xlsx")

    def search_customer():
        query = search_entry.get().strip().lower()
        if not query:
            load_customers_into_table()
            return
        for row in tree.get_children(): tree.delete(row)
        data = load_data()
        for cust in data:
            if query in cust["Name"].lower() or query in str(cust["Phone"]):
                total_paid = sum(p["Amount"] for p in cust.get("Payments",[]))
                payments_history = ", ".join([f"{p['Date']}: {p['Amount']}" for p in cust.get("Payments",[])])
                tree.insert("", "end", values=(
                    cust["Name"], cust["Phone"], cust["Loan Amount"], cust["Interest Amount"], cust["Interest Rate (%)"],
                    cust["Duration (Months)"], cust["Reason"], cust["Date"], cust["Total Payable"], cust["Days Remaining"],
                    total_paid, payments_history
                ))

    # ---- Buttons ----
    add_btn = tk.Button(entry_frame, text="➕ Add Customer", command=add_customer, bg="#004080", fg="white", font=("Arial", 10, "bold"))
    add_btn.grid(row=len(labels)+1, columnspan=2, pady=10)

    btn_frame = tk.Frame(root, bg="#f4f4f4"); btn_frame.pack(pady=5)
    tk.Button(btn_frame, text="❌ Delete Customer", command=delete_customer, bg="red", fg="white").grid(row=0, column=0, padx=5)
    tk.Button(btn_frame, text="✏️ Edit Customer", command=edit_customer, bg="#FFA500", fg="white").grid(row=0, column=1, padx=5)
    tk.Button(btn_frame, text="💵 Record Payment", command=record_payment, bg="#008000", fg="white").grid(row=0, column=2, padx=5)
    tk.Button(btn_frame, text="📂 Export to Excel", command=export_to_excel, bg="green", fg="white").grid(row=0, column=3, padx=5)
    tk.Label(btn_frame, text="🔍 Search:", bg="#f4f4f4").grid(row=0, column=4, padx=5)
    search_entry = tk.Entry(btn_frame, width=25); search_entry.grid(row=0, column=5, padx=5)
    tk.Button(btn_frame, text="Go", command=search_customer, bg="#004080", fg="white").grid(row=0, column=6, padx=5)
    tk.Button(btn_frame, text="📋 View All Customers", command=lambda: load_customers_into_table(), bg="#808080", fg="white").grid(row=0, column=7, padx=5)

    # ---- Table ----
    table_frame = tk.Frame(root); table_frame.pack(fill="both", expand=True, padx=10, pady=10)
    columns = ("Name","Phone","Loan Amount","Interest Amount","Interest Rate (%)","Duration","Reason","Date","Total Payable","Days Remaining","Total Paid","Payments History")
    global tree; tree = ttk.Treeview(table_frame, columns=columns, show="headings", height=15)
    for col in columns: tree.heading(col, text=col); tree.column(col, width=120)
    tree.pack(fill="both", expand=True)

    # ---- Load Table ----
    def load_customers_into_table():
        for row in tree.get_children(): tree.delete(row)
        data = load_data()
        total_loan=total_interest=total_payable=total_paid_sum=0
        for c in data:
            c["Days Remaining"] = calculate_days_remaining(c["Date"], c["Duration (Months)"])
            total_loan += c["Loan Amount"]
            total_interest += c["Interest Amount"]
            total_payable += c["Total Payable"]
            total_paid = sum(p["Amount"] for p in c.get("Payments",[]))
            c["Total Paid"] = total_paid
            total_paid_sum += total_paid
            payments_history = ", ".join([f"{p['Date']}: {p['Amount']}" for p in c.get("Payments",[])])
            tree.insert("", "end", values=(c["Name"],c["Phone"],c["Loan Amount"],c["Interest Amount"],c["Interest Rate (%)"],
                                           c["Duration (Months)"],c["Reason"],c["Date"],c["Total Payable"],c["Days Remaining"],c["Total Paid"],payments_history))
        tree.insert("", "end", values=("💰 TOTAL","",round(total_loan,2),round(total_interest,2),"","","","",
                                       round(total_payable,2),"",round(total_paid_sum,2), ""), tags=("total",))
        tree.tag_configure("total", background="#d9ead3", font=("Arial",10,"bold"))

    load_customers_into_table()
    root.mainloop()

# ---------- LOGIN WINDOW ----------
def check_login():
    user = username_entry.get().strip()
    pwd = password_entry.get().strip()
    if user == "raj2023" and pwd == "reddy47621@":
        open_dashboard()
    else:
        messagebox.showerror("Login Failed", "Invalid Username or Password")

login_window = tk.Tk()
login_window.title("RRR Financier - Login")
login_window.geometry("400x250")
login_window.configure(bg="#f4f4f4")
tk.Label(login_window, text="🔒 RRR FINANCIER LOGIN", font=("Arial Black", 14), bg="#f4f4f4", fg="#004080").pack(pady=15)
tk.Label(login_window, text="Username:", bg="#f4f4f4").pack(pady=5)
username_entry = tk.Entry(login_window, width=25); username_entry.pack()
tk.Label(login_window, text="Password:", bg="#f4f4f4").pack(pady=5)
password_entry = tk.Entry(login_window, width=25, show="*"); password_entry.pack()
tk.Button(login_window, text="Login", command=check_login, bg="#004080", fg="white", font=("Arial",10,"bold")).pack(pady=20)
login_window.mainloop()
