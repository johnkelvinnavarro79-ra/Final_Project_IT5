import tkinter as tk
from tkinter import messagebox, ttk
import mysql.connector
import datetime

PRIMARY_COLOR = "#6F4E37"   # coffee brown
HOVER_COLOR   = "#5C4033"   # darker roasted brown
TEXT_COLOR    = "#F5F5DC"   # beige (soft on the eyes)
BG_COLOR      = "#2B2B2B"   # very dark background for contrast
ENTRY_BORDER  = "#A0522D"   # sienna accent border

def create_button(master, text, command=None):
    return tk.Button(
        master, text=text, command=command,
        width=25, font=("Arial", 12, "bold"),
        bg=PRIMARY_COLOR, fg=TEXT_COLOR,
        activebackground=HOVER_COLOR, activeforeground=TEXT_COLOR,
        relief="flat", bd=0, cursor="hand2"
    )

def add_placeholder(entry, placeholder, is_password=False):
    entry.insert(0, placeholder)
    entry.config(fg="grey")

    def on_focus_in(event):
        if entry.get() == placeholder:
            entry.delete(0, "end")
            entry.config(fg="black")
            if is_password:
                entry.config(show="*")

    def on_focus_out(event):
        if entry.get() == "":
            entry.insert(0, placeholder)
            entry.config(fg="grey")
            if is_password:
                entry.config(show="")

    entry.bind("<FocusIn>", on_focus_in)
    entry.bind("<FocusOut>", on_focus_out)


def center_window(win, width, height):
    win.update_idletasks()
    screen_width = win.winfo_screenwidth()
    screen_height = win.winfo_screenheight()
    x = (screen_width // 2) - (width // 2)
    y = (screen_height // 2) - (height // 2)
    win.geometry(f"{width}x{height}+{x}+{y}")
    win.resizable(True, True)

# Database connection
def get_db_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",       # default XAMPP user
        password="",       # update if you set a password
        database="library_db"
    )

# Login & Sign up
class LoginWindow:
    def __init__(self, master):
        self.master = master
        self.master.title("Library Login")
        center_window(self.master, 700, 500)

        tk.Label(master, text="📚 Library System",
            font=("Arial", 22, 'bold'),
            fg=PRIMARY_COLOR
        ).pack(pady=20)

        self.username_entry = tk.Entry(
            master, width=30, font=("Arial", 12),
            bg="white", fg="black", relief="flat",
            highlightthickness=1, highlightbackground=ENTRY_BORDER
        )
        add_placeholder(self.username_entry, "Username")
        self.username_entry.pack(pady=10, ipady=7)

        self.password_entry = tk.Entry(
            master, width=30, font=("Arial", 12),
            bg="white", fg="black", relief="flat",
            highlightthickness=1, highlightbackground=ENTRY_BORDER
        )
        add_placeholder(self.password_entry, "Password", is_password=True)
        self.password_entry.pack(pady=10, ipady=7)

        self.login_user_btn = create_button(master, "Login as User", command=lambda: self.login("user"))
        self.login_user_btn.pack(pady=10, ipady=6)

        self.login_admin_btn = create_button(master, "Login as Admin", command=lambda: self.login("admin"))
        self.login_admin_btn.pack(pady=8, ipady=6)

        self.signup_btn = create_button(master, "Sign Up", command=lambda: self.signup_window())
        self.signup_btn.pack(pady=8, ipady=6)

    def login(self, role):
        username = self.username_entry.get()
        password = self.password_entry.get()

        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM users WHERE username=%s AND password=%s AND role=%s",
                       (username, password, role))
        user = cursor.fetchone()
        conn.close()

        if user:
            self.app_win = LibrarySystem(self.master, user["username"], user["role"])
            self.master.withdraw()
        else:
            messagebox.showerror("Error", f"Invalid {role} login")

    def signup_window(self):
        # Create a new window for signup
        win = tk.Toplevel(self.master)
        win.title("Signup")
        win.geometry("400x250")
        center_window(win, 400, 250)

        tk.Label(
            win, text="Create Account",
            font=("Arial", 16, "bold"),
            fg=PRIMARY_COLOR
        ).pack(pady=15)

        username_entry = tk.Entry(
            win, width=30, font=("Arial", 12),
            bg="white", fg="black", relief="flat",
            highlightthickness=1, highlightbackground=ENTRY_BORDER
        )
        add_placeholder(username_entry, "Username")
        username_entry.pack(pady=10, ipady=6)

        password_entry = tk.Entry(
            win, width=30, font=("Arial", 12),
            bg="white", fg="black", relief="flat",
            highlightthickness=1, highlightbackground=ENTRY_BORDER
        )
        add_placeholder(password_entry, "Password", is_password=True)
        password_entry.pack(pady=10, ipady=6)
        password_entry.pack()

        def do_signup():
            username = username_entry.get()
            password = password_entry.get()
            role = "user"  # always user for signup

            if not username or not password:
                messagebox.showerror("Error", "All fields are required")
                return

            conn = get_db_connection()
            cursor = conn.cursor()
            try:
                cursor.execute("INSERT INTO users (username, password, role) VALUES (%s, %s, %s)",
                               (username, password, role))
                conn.commit()
                messagebox.showinfo("Success", "User account created! Please login.")
                win.destroy()
            except mysql.connector.IntegrityError:
                messagebox.showerror("Error", "Username already exists")
            finally:
                conn.close()

        create_btn = tk.Button(
            win, text="Create Account", command = do_signup,
            width=25, font=("Arial", 12, "bold"),
            bg=PRIMARY_COLOR, fg=TEXT_COLOR,
            activebackground=HOVER_COLOR, activeforeground=TEXT_COLOR,
            relief="flat", bd=0, cursor="hand2"
        )
        create_btn.pack(pady=15, ipady=6)




# ---------------- Main System ----------------
class LibrarySystem:
    def __init__(self, master, username, role):
        self.master = tk.Toplevel(master)
        self.master.title("Library System")
        self.master.configure(bg=BG_COLOR)   # coffee theme background
        center_window(self.master, 1200, 700)

        self.username = username
        self.role = role

        # Welcome Label
        tk.Label(
            self.master,
            text=f"Welcome {self.username} ",
            font=("Arial", 14, "bold"),
            bg=BG_COLOR,
            fg=TEXT_COLOR
        ).pack(pady=10)

        # Layout frames
        container = tk.Frame(self.master, bg=BG_COLOR)
        container.pack(fill="both", expand=True, padx=10, pady=10)

        self.left_frame = tk.Frame(container, width=300, bg=BG_COLOR)
        self.left_frame.pack(side="left", fill="y", padx=5)

        self.right_frame = tk.Frame(container, bg=BG_COLOR)
        self.right_frame.pack(side="right", fill="both", expand=True, padx=5)

        # 🎨 Style Treeview
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Treeview",
                        background="#3E2C23",
                        foreground=TEXT_COLOR,
                        rowheight=28,
                        fieldbackground="#3E2C23",
                        font=("Segoe UI", 10))
        style.configure("Treeview.Heading",
                        background=PRIMARY_COLOR,
                        foreground=TEXT_COLOR,
                        font=("Segoe UI", 11, "bold"))
        style.map("Treeview",
                  background=[("selected", HOVER_COLOR)],
                  foreground=[("selected", TEXT_COLOR)])

        # Scrollable book list
        self.tree = ttk.Treeview(
            self.right_frame,
            columns=("Title", "Author", "ISBN", "Status"),
            show="headings"
        )
        self.tree.heading("Title", text="Title")
        self.tree.heading("Author", text="Author")
        self.tree.heading("ISBN", text="ISBN")
        self.tree.heading("Status", text="Status")

        self.tree.column("Title", width=200)
        self.tree.column("Author", width=150)
        self.tree.column("ISBN", width=100)
        self.tree.column("Status", width=120)

        vsb = ttk.Scrollbar(self.right_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=vsb.set)
        vsb.pack(side="right", fill="y")
        self.tree.pack(fill="both", expand=True)

        # Dashboard (admin or user)
        if self.role == "admin":
            self.admin_dashboard()
        else:
            self.user_dashboard()

        # Logout Button (using coffee-style button)
        self.logout_btn = create_button(self.master, "Logout", command=self.logout)
        self.logout_btn.pack(pady=10, ipady=6)

        self.refresh_books()


    # --------- Admin Controls ---------
    def admin_dashboard(self):
        frame = tk.LabelFrame(
            self.left_frame,
            text="☕ Admin Controls",
            padx=10, pady=10,
            bg=BG_COLOR, fg=TEXT_COLOR,
            font=("Georgia", 13, "bold")
        )
        frame.pack(fill="both", expand=True, pady=5)

        # Title
        tk.Label(frame, text="Title",
                 bg=BG_COLOR, fg=TEXT_COLOR,
                 font=("Georgia", 11)).grid(row=0, column=0, sticky="w", pady=3)
        self.title_entry = tk.Entry(
            frame, width=25, font=("Georgia", 11),
            bg="white", fg="black", relief="flat",
            highlightthickness=1, highlightbackground=ENTRY_BORDER
        )
        self.title_entry.grid(row=0, column=1, pady=3)

        # Author
        tk.Label(frame, text="Author",
                 bg=BG_COLOR, fg=TEXT_COLOR,
                 font=("Georgia", 11)).grid(row=1, column=0, sticky="w", pady=3)
        self.author_entry = tk.Entry(
            frame, width=25, font=("Georgia", 11),
            bg="white", fg="black", relief="flat",
            highlightthickness=1, highlightbackground=ENTRY_BORDER
        )
        self.author_entry.grid(row=1, column=1, pady=3)

        # ISBN
        tk.Label(frame, text="ISBN",
                 bg=BG_COLOR, fg=TEXT_COLOR,
                 font=("Georgia", 11)).grid(row=2, column=0, sticky="w", pady=3)
        self.isbn_entry = tk.Entry(
            frame, width=25, font=("Georgia", 11),
            bg="white", fg="black", relief="flat",
            highlightthickness=1, highlightbackground=ENTRY_BORDER
        )
        self.isbn_entry.grid(row=2, column=1, pady=3)

        # Add Book button
        add_btn = create_button(frame, "➕ Add Book", command=self.add_book)
        add_btn.grid(row=3, column=0, columnspan=2, pady=8, ipady=4)

        #Search book
        tk.Label(frame, text="Search ISBN/Title/Author",
                 bg=BG_COLOR, fg=TEXT_COLOR,
                 font=("Arial", 11, "bold")).grid(row=4, column=0, sticky="w", pady=(0, 5))

        self.search_entry = tk.Entry(
            frame, width=25, font=("Arial", 11),
            bg="white", fg="black",
            relief="flat", highlightthickness=1,
            highlightbackground=ENTRY_BORDER
        )
        self.search_entry.grid(row=5, column=0, columnspan=2, pady=3)

        search_btn = create_button(frame, "Search", command=self.search_book)
        search_btn.grid(row=6, column=0, columnspan=2, pady=8, ipady=4)

        # Delete
        tk.Label(frame, text="Delete ISBN",
                 bg=BG_COLOR, fg=TEXT_COLOR,
                 font=("Georgia", 11)).grid(row=7, column=0, sticky="w", pady=3)
        self.del_isbn_entry = tk.Entry(
            frame, width=25, font=("Georgia", 11),
            bg="white", fg="black", relief="flat",
            highlightthickness=1, highlightbackground=ENTRY_BORDER
        )
        self.del_isbn_entry.grid(row=8, column=0, columnspan=2, pady=3)

        del_btn = create_button(frame, "🗑️ Delete Book", command=self.delete_book)
        del_btn.grid(row=9, column=0, columnspan=2, pady=8, ipady=4)

        # View Borrowed Books
        borrowed_btn = create_button(frame, "📖 View Borrowed Books", command=self.view_borrowed)
        borrowed_btn.grid(row=10, column=0, columnspan=2, pady=8, ipady=4)

    # --------- User Controls ---------
    def user_dashboard(self):
        frame = tk.LabelFrame(
            self.left_frame,
            text="User Controls",
            padx=10, pady=10,
            bg=BG_COLOR, fg=TEXT_COLOR,
            font=("Georgia", 13, "bold")
        )
        frame.pack(fill="both", expand=True)

        # Search
        tk.Label(frame, text="Search ISBN/Title/Author",
                 bg=BG_COLOR, fg=TEXT_COLOR,
                 font=("Arial", 11, "bold")).grid(row=0, column=0, sticky="w", pady=(0, 5))

        self.search_entry = tk.Entry(
            frame, width=25, font=("Arial", 11),
            bg="white", fg="black",
            relief="flat", highlightthickness=1,
            highlightbackground=ENTRY_BORDER
        )
        self.search_entry.grid(row=1, column=0, columnspan=2, pady=3)

        search_btn = create_button(frame, "Search", command=self.search_book)
        search_btn.grid(row=2, column=0, columnspan=2, pady=8, ipady=4)

        # Borrow
        tk.Label(frame, text="Borrow ISBN",
                 bg=BG_COLOR, fg=TEXT_COLOR,
                 font=("Arial", 11, "bold")).grid(row=3, column=0, sticky="w", pady=(10, 5))

        self.borrow_entry = tk.Entry(
            frame, width=25, font=("Arial", 11),
            bg="white", fg="black",
            relief="flat", highlightthickness=1,
            highlightbackground=ENTRY_BORDER
        )
        self.borrow_entry.grid(row=4, column=0, columnspan=2, pady=3)

        borrow_btn = create_button(frame, "Borrow", command=self.borrow_book)
        borrow_btn.grid(row=5, column=0, columnspan=2, pady=8, ipady=4)

        # Return
        tk.Label(frame, text="Return ISBN",
                 bg=BG_COLOR, fg=TEXT_COLOR,
                 font=("Arial", 11, "bold")).grid(row=6, column=0, sticky="w", pady=(10, 5))

        self.return_entry = tk.Entry(
            frame, width=25, font=("Arial", 11),
            bg="white", fg="black",
            relief="flat", highlightthickness=1,
            highlightbackground=ENTRY_BORDER
        )
        self.return_entry.grid(row=7, column=0, columnspan=2, pady=3)

        return_btn = create_button(frame, "Return", command=self.return_book)
        return_btn.grid(row=8, column=0, columnspan=2, pady=8, ipady=4)

        borrowed_btn = create_button(frame, "📖 View Borrowed Books", command=self.view_borrowed)
        borrowed_btn.grid(row=9, column=0, columnspan=2, pady=8, ipady=4)

    # --------- DB Operations ---------
    def refresh_books(self):
        for row in self.tree.get_children():
            self.tree.delete(row)

        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM books")
        books = cursor.fetchall()
        conn.close()

        for b in books:
            status = "Available" if b["available"] else f"Borrowed by {b['borrowed_by']}"
            self.tree.insert("", "end", values=(b["title"], b["author"], b["isbn"], status))

    def add_book(self):
        title, author, isbn = self.title_entry.get(), self.author_entry.get(), self.isbn_entry.get()
        if not title or not author or not isbn:
            messagebox.showerror("Error", "All fields required")
            return

        conn = get_db_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("INSERT INTO books (title, author, isbn) VALUES (%s, %s, %s)", (title, author, isbn))
            conn.commit()
            messagebox.showinfo("Success", f"Book '{title}' added!")
            self.refresh_books()
        except mysql.connector.IntegrityError:
            messagebox.showerror("Error", "ISBN already exists")
        finally:
            conn.close()

    def delete_book(self):
        isbn = self.del_isbn_entry.get()
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM books WHERE isbn=%s", (isbn,))
        conn.commit()
        conn.close()
        messagebox.showinfo("Deleted", "Book deleted successfully")
        self.refresh_books()

    def view_borrowed(self):
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM books WHERE available=FALSE")
        borrowed = cursor.fetchall()
        conn.close()

        if not borrowed:
            messagebox.showinfo("Borrowed Books", "No borrowed books")
            return

        # Create a modern window
        window = tk.Toplevel()
        window.title("Borrowed Books")
        window.geometry("700x400")
        window.configure(bg="#2B2B2B")  # Coffee Brown BG

        # Title label
        title_label = tk.Label(
            window,
            text="📚 Borrowed Books",
            font=("Segoe UI", 16, "bold"),
            bg="#2B2B2B",
            fg="#F5F5DC"  # beige text
        )
        title_label.pack(pady=10)

        # Define columns
        columns = ("Title", "ISBN", "Borrowed By", "Due Date")
        tree = ttk.Treeview(window, columns=columns, show="headings", height=12)

        # Coffee Brown Style
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Treeview",
                        background="#3E2C23",  # lighter brown rows
                        foreground="#F5F5DC",  # beige text
                        rowheight=28,
                        fieldbackground="#3E2C23",
                        font=("Segoe UI", 10))
        style.configure("Treeview.Heading",
                        background="#6F4E37",  # coffee brown header
                        foreground="#F5F5DC",  # beige text
                        font=("Segoe UI", 11, "bold"))
        style.map("Treeview",
                  foreground=[("selected", "#FFFDD0")])  # cream text on select

        # Setup column headings
        tree.heading("Title", text="Title")
        tree.heading("ISBN", text="ISBN")
        tree.heading("Borrowed By", text="Borrowed By")
        tree.heading("Due Date", text="Due Date")

        # Adjust column sizes
        tree.column("Title", width=220, anchor="w")
        tree.column("ISBN", width=120, anchor="center")
        tree.column("Borrowed By", width=160, anchor="center")
        tree.column("Due Date", width=120, anchor="center")

        # Insert data
        for b in borrowed:
            tree.insert("", tk.END, values=(b["title"], b["isbn"], b["borrowed_by"], b["due_date"]))

        # Add scrollbar
        scrollbar = ttk.Scrollbar(window, orient="vertical", command=tree.yview)
        tree.configure(yscroll=scrollbar.set)

        tree.pack(side="left", fill="both", expand=True, padx=(15, 0), pady=10)
        scrollbar.pack(side="right", fill="y", pady=10)

    def search_book(self):
        term = self.search_entry.get()
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM books WHERE isbn LIKE %s OR title LIKE %s OR author LIKE %s",
                       (f"%{term}%", f"%{term}%", f"%{term}%"))
        books = cursor.fetchall()
        conn.close()

        self.tree.delete(*self.tree.get_children())
        if books:
            for b in books:
                status = "Available" if b["available"] else f"Borrowed by {b['borrowed_by']}"
                self.tree.insert("", "end", values=(b["title"], b["author"], b["isbn"], status))
        else:
            messagebox.showerror("Error", "No books found")

    def borrow_book(self):
        isbn = self.borrow_entry.get()
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM books WHERE isbn=%s", (isbn,))
        book = cursor.fetchone()

        if book and book["available"]:
            due_date = (datetime.date.today() + datetime.timedelta(days=7))
            cursor.execute("UPDATE books SET available=FALSE, borrowed_by=%s, due_date=%s WHERE isbn=%s",
                           (self.username, due_date, isbn))
            conn.commit()
            messagebox.showinfo("Success", f"Borrowed {book['title']}, due on {due_date}")
            self.refresh_books()
        else:
            messagebox.showerror("Error", "Book not available")
        conn.close()

    def return_book(self):
        isbn = self.return_entry.get()
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM books WHERE isbn=%s AND borrowed_by=%s", (isbn, self.username))
        book = cursor.fetchone()

        if book:
            cursor.execute("UPDATE books SET available=TRUE, borrowed_by=NULL, due_date=NULL WHERE isbn=%s", (isbn,))
            conn.commit()
            messagebox.showinfo("Success", f"Returned {book['title']}")
            self.refresh_books()
        else:
            messagebox.showerror("Error", "This book is not borrowed by you")
        conn.close()

    def logout(self):
        self.master.destroy()
        root.deiconify()

# ---------------- Run Program ----------------
if __name__ == "__main__":
    root = tk.Tk()
    app = LoginWindow(root)
    root.mainloop()
