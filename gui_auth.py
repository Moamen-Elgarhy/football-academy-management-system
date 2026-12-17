import os
import tkinter as tk
from tkinter import messagebox
import backend_users_players as users_api
import backend_subscriptions_finance as finance_api
import backend_attendance_analytics as att_api

BG, FG, PURPLE, BTN1, BTN2 = "#f3edf7", "#33263d", "#593b70", "#76549a", "#e5d9ee"

def configure_root(root):
    root.title("Football Academy"); root.geometry("820x660"); root.configure(bg=BG)
    ico = os.path.join(os.path.dirname(os.path.abspath(__file__)), "football_academy.ico")
    if os.path.exists(ico):
        try: root.iconbitmap(ico)
        except Exception: pass

def clear_container(container):
    for w in container.winfo_children(): w.destroy()
    f = tk.Frame(container, bg=BG); f.pack(fill="both", expand=True, padx=24, pady=20)
    return f

def lbl(p, t): return tk.Label(p, text=t, bg=BG, fg=FG, font=("Arial", 11))
def ent(p, show=None): return tk.Entry(p, font=("Arial", 11), width=30, show=show)

def build_register_view(container, on_open_login):
    f = clear_container(container)
    tk.Label(f, text="Create Account", bg=BG, fg=PURPLE, font=("Arial", 23, "bold")).pack(pady=15)
    lbl(f, "Username").pack(pady=(12, 4)); u = ent(f); u.pack()
    lbl(f, "Password").pack(pady=(12, 4)); p = ent(f, "*"); p.pack()
    lbl(f, "Confirm Password").pack(pady=(12, 4)); c = ent(f, "*"); c.pack()
    def reg():
        ok, m = users_api.register_user(u.get(), p.get(), c.get())
        if ok: messagebox.showinfo("Register", m); on_open_login()
        else: messagebox.showerror("Register", m)
    tk.Button(f, text="Register", command=reg, bg=BTN1, fg="white", font=("Arial", 11, "bold"), width=22).pack(pady=20)
    tk.Button(f, text="Already have an account? Login", command=on_open_login, bg=BTN2, fg=FG, width=28).pack()

def build_login_view(container, on_login_success, on_open_register):
    f = clear_container(container)
    tk.Label(f, text="Football Academy", bg=BG, fg=PURPLE, font=("Arial", 23, "bold")).pack(pady=(35, 8))
    tk.Label(f, text="Login", bg=BG, fg=FG, font=("Arial", 15)).pack(pady=10)
    lbl(f, "Username").pack(pady=(15, 4)); u = ent(f); u.pack()
    lbl(f, "Password").pack(pady=(15, 4)); p = ent(f, "*"); p.pack()
    def do_login():
        if users_api.login_user(u.get(), p.get()): on_login_success()
        else: messagebox.showerror("Login", "Incorrect username or password")
    tk.Button(f, text="Login", command=do_login, bg=BTN1, fg="white", font=("Arial", 11, "bold"), width=22).pack(pady=20)
    tk.Button(f, text="Create a new account", command=on_open_register, bg=BTN2, fg=FG, width=28).pack()

def show_edit_dialog(parent, pid, name, age, on_done):
    w = tk.Toplevel(parent); w.title("Edit Player"); w.geometry("320x180"); w.configure(bg=BG)
    lbl(w, "Name").pack(pady=(12, 2)); en = ent(w); en.insert(0, name); en.pack()
    lbl(w, "Age").pack(pady=(8, 2)); ea = ent(w); ea.insert(0, age); ea.pack()
    def save():
        ok, m = users_api.update_player_info(pid, en.get(), ea.get())
        if ok: messagebox.showinfo("Updated", m); w.destroy(); on_done()
        else: messagebox.showerror("Error", m)
    tk.Button(w, text="Save", command=save, bg=BTN1, fg="white", width=15).pack(pady=14)

def show_paid_dialog(parent):
    rows = finance_api.get_paid_players()
    w = tk.Toplevel(parent); w.title("Paid Players"); w.geometry("540x320"); w.configure(bg=BG)
    tk.Label(w, text="Paid Subscriptions", bg=BG, fg=PURPLE, font=("Arial", 15, "bold")).pack(pady=10)
    box = tk.Listbox(w, width=68, height=13, font=("Arial", 10)); box.pack(padx=12, pady=8, fill="both", expand=True)
    if not rows: box.insert(tk.END, "No paid subscriptions found.")
    for pid, pn, pa, mo, amt in rows:
        box.insert(tk.END, f"ID: {pid} | {pn} (Age {pa}) | Month: {mo} | Paid: {amt}")

def show_report_dialog(parent, pid=None):
    st = att_api.get_academy_dashboard_stats(); fin = st["finance"]
    w = tk.Toplevel(parent); w.title("Report & Analytics"); w.geometry("460x350"); w.configure(bg=BG)
    tk.Label(w, text="Academy Report & Analytics", bg=BG, fg=PURPLE, font=("Arial", 14, "bold")).pack(pady=10)
    lines = [f"Total Players: {st['total_players']} | Average Age: {st['average_age']}",
             f"Subscriptions: {fin['total_records']} (Paid: {fin['paid_count']}, Unpaid: {fin['unpaid_count']})",
             f"Collected: {fin['collected_amount']} | Pending: {fin['pending_amount']} | Rate: {fin['collection_rate']}%",
             "", "Age Groups:"] + [f"  - {g}: {c}" for g, c in st["age_groups"].items()]
    if pid is not None:
        a = att_api.get_player_attendance_summary(pid)
        lines += ["", f"Player #{pid} Attendance: {a['present']} Present / {a['absent']} Absent ({a['attendance_rate']}%)"]
    txt = tk.Text(w, width=54, height=14, font=("Arial", 10), bg="white", fg=FG, padx=8, pady=8); txt.pack(padx=12, pady=6)
    txt.insert(tk.END, "\n".join(lines)); txt.configure(state="disabled")
