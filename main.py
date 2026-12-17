import tkinter as tk
from tkinter import messagebox
import backend_users_players as users_api
import gui_auth
import gui_academy


def main():
    ok, msg = users_api.init_app()
    if not ok:
        messagebox.showerror("Database Error", str(msg))
        return

    root = tk.Tk()
    gui_auth.configure_root(root)

    container = tk.Frame(root, bg=gui_auth.BG)
    container.pack(fill="both", expand=True)

    def open_login():
        gui_auth.build_login_view(container, open_academy, open_register)

    def open_register():
        gui_auth.build_register_view(container, open_login)

    def open_academy():
        gui_academy.build_academy_view(container, open_login)

    open_login()
    root.mainloop()


if __name__ == "__main__":
    main()
