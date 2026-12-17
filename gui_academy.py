from datetime import date
import tkinter as tk
from tkinter import messagebox, ttk
import backend_users_players as users_api, backend_subscriptions_finance as finance_api, backend_attendance_analytics as att_api
from gui_auth import BG, FG, PURPLE, BTN1, BTN2, clear_container, lbl, ent, show_edit_dialog, show_paid_dialog, show_report_dialog

def build_academy_view(container, on_logout):
    f = clear_container(container)
    hdr = tk.Frame(f, bg=BG); hdr.pack(fill="x", pady=(0, 8))
    tk.Label(hdr, text="Football Academy Management", bg=BG, fg=PURPLE, font=("Arial", 19, "bold")).pack(side="left")
    tk.Button(hdr, text="Logout", command=on_logout, bg="#e2d4ee", fg=FG, font=("Arial", 10, "bold"), width=10).pack(side="right")
    frm = tk.LabelFrame(f, text="Player & Subscription Entry", bg=BG, fg=PURPLE, font=("Arial", 10, "bold"), padx=10, pady=8); frm.pack(fill="x")
    specs = [("Player Name", ""), ("Age (4-60)", ""), ("Month (YYYY-MM)", date.today().strftime("%Y-%m")),
             ("Monthly Fee", ""), ("Attendance Date", date.today().isoformat())]
    inp = {}
    for i, (k, dflt) in enumerate(specs):
        lbl(frm, k).grid(row=i // 2, column=(i % 2) * 2, padx=6, pady=4, sticky="w")
        e = ent(frm); e.configure(width=22)
        if dflt: e.insert(0, dflt)
        e.grid(row=i // 2, column=(i % 2) * 2 + 1, padx=6, pady=4); inp[k] = e
    sbar = tk.Frame(f, bg=BG); sbar.pack(fill="x", pady=(8, 4))
    lbl(sbar, "Search Name / ID:").pack(side="left", padx=(0, 6))
    se = ent(sbar); se.configure(width=24); se.pack(side="left", padx=(0, 6))
    tree = ttk.Treeview(f, columns=("ID", "Name", "Age", "Age Group"), show="headings", height=7)
    for col, w in [("ID", 55), ("Name", 240), ("Age", 65), ("Age Group", 150)]:
        tree.heading(col, text=col); tree.column(col, width=w, anchor="center" if col != "Name" else "w")
    tree.pack(fill="x", pady=4)
    def refresh(rows=None):
        for it in tree.get_children(): tree.delete(it)
        for pid, pn, pa in (users_api.get_all_players() if rows is None else rows):
            tree.insert("", tk.END, values=(pid, pn, pa, att_api.age_group(pa)))
    tk.Button(sbar, text="Search", command=lambda: refresh(users_api.search_players(se.get())), bg=BTN1, fg="white", width=10).pack(side="left", padx=3)
    tk.Button(sbar, text="Show All", command=lambda: (se.delete(0, tk.END), refresh()), bg=BTN2, fg=FG, width=10).pack(side="left", padx=3)
    def sel_row():
        s = tree.selection()
        if not s: messagebox.showwarning("Select Player", "Please select a player first."); return None
        return tree.item(s[0], "values")
    def add_act():
        ok, m = users_api.add_player(inp["Player Name"].get(), inp["Age (4-60)"].get(), inp["Month (YYYY-MM)"].get(), inp["Monthly Fee"].get(), inp["Attendance Date"].get())
        if ok:
            messagebox.showinfo("Success", m)
            for k in ("Player Name", "Age (4-60)", "Monthly Fee"): inp[k].delete(0, tk.END)
            refresh()
        else: messagebox.showerror("Error", m)
    def del_act():
        v = sel_row()
        if v and messagebox.askyesno("Confirm", "Delete selected player?"):
            ok, m = users_api.delete_player_profile(int(v[0]))
            if ok: messagebox.showinfo("Info", m); refresh()
            else: messagebox.showerror("Error", m)
    def att_act(st):
        v = sel_row()
        if v:
            ok = att_api.record_attendance(int(v[0]), inp["Attendance Date"].get(), st)
            if ok: messagebox.showinfo("Attendance", f"Recorded: {st}")
            else: messagebox.showerror("Attendance", "Invalid date (YYYY-MM-DD) or already recorded.")
    btns = tk.Frame(f, bg=BG); btns.pack(pady=8)
    grid_btns = [
        ("Add Player", add_act, BTN1, "white", 0, 0),
        ("Edit Player", lambda: sel_row() and show_edit_dialog(f, int(sel_row()[0]), sel_row()[1], sel_row()[2], refresh), BTN2, FG, 0, 1),
        ("Delete Player", del_act, BTN2, FG, 0, 2),
        ("Mark Paid", lambda: sel_row() and (messagebox.showinfo("Subscription", "Marked as Paid.") if finance_api.mark_paid(int(sel_row()[0])) else messagebox.showerror("Subscription", "No subscription found.")), BTN2, FG, 1, 0),
        ("Record Present", lambda: att_act("Present"), BTN2, FG, 1, 1),
        ("Record Absent", lambda: att_act("Absent"), BTN2, FG, 1, 2),
        ("Paid Players", lambda: show_paid_dialog(f), BTN1, "white", 2, 0),
        ("Report & Stats", lambda: show_report_dialog(f, int(tree.item(tree.selection()[0], "values")[0]) if tree.selection() else None), BTN1, "white", 2, 1),
        ("Refresh", lambda: refresh(), BTN2, FG, 2, 2),
    ]
    for t, cmd, bgc, fgc, r, c in grid_btns:
        tk.Button(btns, text=t, command=cmd, bg=bgc, fg=fgc, font=("Arial", 10, "bold"), width=16).grid(row=r, column=c, padx=5, pady=4)
    refresh()
