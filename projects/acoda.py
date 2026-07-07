import tkinter as tk
from tkinter import ttk, messagebox
import re
import datetime
import random

# --- DATA MODELS ---

class Hotel:
    def __init__(self, hotel_id, name, location, rating, price, rooms, description):
        self.id = hotel_id
        self.name = name
        self.location = location  # formatted as "City, Area"
        self.rating = float(rating)
        self.price = float(price)
        self.rooms = int(rooms)
        self.description = description

class Booking:
    def __init__(self, booking_id, customer_username, hotel_id, hotel_name, check_in, check_out, guests, rooms, total_cost, status="Confirmed"):
        self.id = booking_id
        self.customer_username = customer_username
        self.hotel_id = hotel_id
        self.hotel_name = hotel_name
        self.check_in = check_in  # string format YYYY-MM-DD
        self.check_out = check_out
        self.guests = int(guests)
        self.rooms = int(rooms)
        self.total_cost = float(total_cost)
        self.status = status  # "Confirmed" or "Cancelled"

class User:
    def __init__(self, username, password, full_name, role, phone="", email=""):
        self.username = username
        self.password = password
        self.full_name = full_name
        self.role = role  # "admin" or "customer"
        self.phone = phone
        self.email = email

# --- CENTRALIZED STATE DATA ENGINE (In-Memory Database) ---

class DataEngine:
    def __init__(self):
        self.users = {}
        self.hotels = {}
        self.bookings = {}
        self.booking_counter = 1000
        self.hotel_counter = 1
        
        self.seed_initial_data()

    def seed_initial_data(self):
        # Seed core target accounts
        self.users["admin"] = User("admin", "admin123", "System Admin", "admin")
        self.users["customer"] = User("customer", "customer123", "John Doe", "customer", "555-0199", "john@example.com")
        
        # Seed 15 diverse realistic hotels across multiple cities
        sample_hotels = [
            ("Grand Plaza Resort", "Miami, Beachfront", 4.8, 250.0, 15, "Luxurious ocean views with complete spa amenities and private pools."),
            ("Metropolitan Suites", "New York, Midtown", 4.5, 380.0, 22, "Sleek metropolitan high-rise suites right in the heart of theater district."),
            ("Alpine Timber Lodge", "Denver, Aspen Hills", 4.7, 190.0, 8, "Cozy, rustic timber wood cabins optimized for ski access and fireplace comforts."),
            ("Pacific Horizon Inn", "San Francisco, Marina", 4.2, 165.0, 30, "Quaint, highly accessible waterfront location looking over the Golden Gate Bridge."),
            ("The Neon Mirage", "Las Vegas, Strip", 4.6, 140.0, 150, "Massive dynamic casino resort containing world class fine dining buffets."),
            ("Southern Charm Manor", "Savannah, Historic", 4.4, 115.0, 12, "Classic antebellum brick styling complete with broad live oaks and southern hosting."),
            ("Urban Tech Hub Stay", "Seattle, Downtown", 4.1, 155.0, 45, "Minimalist smart-rooms with hyper-fast networking frames and workspace access."),
            ("Lone Star Luxury", "Austin, Downtown", 4.3, 175.0, 25, "Bustling lifestyle hub focusing heavily on rooftop live performance lounges."),
            ("The Golden Oasis", "Los Angeles, Hollywood", 4.5, 290.0, 18, "Secluded prestige villas optimized for celebrity privacy and absolute comfort."),
            ("Windy City Boutique", "Chicago, Loop", 4.3, 210.0, 35, "Art-deco inspired boutique spaces close to world class museums and deep dishes."),
            ("Ocean Breeze Villa", "Miami, Key Biscayne", 4.6, 230.0, 10, "Quiet tropical escape ideal for families looking for peaceful water experiences."),
            ("Empire View Rooms", "New York, Downtown", 4.0, 195.0, 40, "Value conscious minimalist hotel with magnificent rooftop skyscraper skylines."),
            ("Rocky Mountain Base", "Denver, Foothills", 4.2, 110.0, 50, "Standard double beds ideal for hiking groups requiring fast trail head setups."),
            ("Silicon Valley Suites", "San Francisco, San Jose", 4.3, 220.0, 28, "Corporate optimized business layout with integrated multi-line displays."),
            ("Vegas Budget Oasis", "Las Vegas, Off-Strip", 3.9, 65.0, 80, "Extremely affordable clean lodging layout featuring zero hidden venue fees.")
        ]
        
        for name, loc, rating, price, rooms, desc in sample_hotels:
            h_id = f"H{self.hotel_counter:03d}"
            self.hotels[h_id] = Hotel(h_id, name, loc, rating, price, rooms, desc)
            self.hotel_counter += 1

        # Seed initial historical booking records for telemetry statistics simulations
        self.add_historical_booking("customer", "H001", "2026-07-10", "2026-07-15", 2, 1)
        self.add_historical_booking("customer", "H002", "2026-08-01", "2026-08-03", 1, 1)
        self.add_historical_booking("customer", "H005", "2026-09-20", "2026-09-21", 4, 2)

    def add_historical_booking(self, username, hotel_id, check_in, check_out, guests, rooms_count):
        b_id = f"B{self.booking_counter}"
        self.booking_counter += 1
        hotel = self.hotels[hotel_id]
        
        d1 = datetime.datetime.strptime(check_in, "%Y-%m-%d")
        d2 = datetime.datetime.strptime(check_out, "%Y-%m-%d")
        nights = max(1, (d2 - d1).days)
        cost = hotel.price * rooms_count * nights
        
        self.bookings[b_id] = Booking(b_id, username, hotel_id, hotel.name, check_in, check_out, guests, rooms_count, cost)
        hotel.rooms = max(0, hotel.rooms - rooms_count)

# --- STYLE AND PALETTE CONFIGURATIONS ---

class StylePalette:
    BG_DARK      = "#1e293b"  # Slate 800
    BG_LIGHT     = "#f8fafc"  # Slate 50
    PRIMARY      = "#0f172a"  # Slate 900
    ACCENT       = "#0284c7"  # Sky 600
    ACCENT_HOVER = "#0369a1"  # Sky 700
    CARD_BG      = "#ffffff"
    BORDER       = "#e2e8f0"  # Slate 200
    TEXT_MAIN    = "#334155"  # Slate 700
    TEXT_MUTED   = "#64748b"  # Slate 500
    SUCCESS      = "#16a34a"  # Green 600
    DANGER       = "#dc2626"  # Red 600
    GOLD         = "#eab308"  # Amber 500

# --- MAIN APPLICATION FRAMEWORK OVERLORD ---

class HotelBookingApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Prestige Stay - Luxury Hotel Booking Engine")
        self.geometry("1100x700")
        self.minimum_size_w = 1000
        self.minimum_size_h = 650
        self.minsize(self.minimum_size_w, self.minimum_size_h)
        
        # Initialize Database Backend Container
        self.db = DataEngine()
        self.current_user = None

        # Base Active Window View Tracker Frame
        self.container = tk.Frame(self)
        self.container.pack(side="top", fill="both", expand=True)
        self.container.grid_rowconfigure(0, weight=1)
        self.container.grid_columnconfigure(0, weight=1)

        # Style layout configuration mappings
        self.configure_styles()

        # Render Core Operating State Frame Templates
        self.frames = {}
        for PageClass in (LoginPage, RegisterPage, AdminDashboard, CustomerDashboard):
            page_name = PageClass.__name__
            frame = PageClass(parent=self.container, controller=self)
            self.frames[page_name] = frame
            frame.grid(row=0, column=0, sticky="nsew")

        self.show_page("LoginPage")

    def configure_styles(self):
        style = ttk.Style()
        style.theme_use("clam")
        
        # Treeview styling Overrides
        style.configure("Treeview", background="#ffffff", foreground=StylePalette.TEXT_MAIN, 
                        rowheight=26, fieldbackground="#ffffff", borderwidth=1, bordercolor=StylePalette.BORDER)
        style.map("Treeview", background=[("selected", StylePalette.ACCENT)], foreground=[("selected", "#ffffff")])
        style.configure("Treeview.Heading", background=StylePalette.PRIMARY, foreground="#ffffff", relief="flat", font=("Arial", 10, "bold"))
        
        # Notebook styling configuration overrides
        style.configure("TNotebook", background=StylePalette.BG_LIGHT, borderwidth=0)
        style.configure("TNotebook.Tab", background=StylePalette.BORDER, foreground=StylePalette.TEXT_MAIN, padding=[12, 6], font=("Arial", 10))
        style.map("TNotebook.Tab", background=[("selected", StylePalette.ACCENT)], foreground=[("selected", "#ffffff")])

    def show_page(self, page_name):
        frame = self.frames[page_name]
        frame.tkraise()
        if hasattr(frame, "on_page_focus"):
            frame.on_page_focus()

# --- AUTHENTICATION MODULE PAGES ---

class LoginPage(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent, bg=StylePalette.BG_DARK)
        self.controller = controller

        # Layout structural configuration panels
        main_box = tk.Frame(self, bg=StylePalette.CARD_BG, bd=0, relief="flat")
        main_box.place(relx=0.5, rely=0.5, anchor="center", width=420, height=480)

        # Brand header typography layout
        lbl_brand = tk.Label(main_box, text="PRESTIGE STAY", font=("Impact", 28), fg=StylePalette.ACCENT, bg=StylePalette.CARD_BG)
        lbl_brand.pack(pady=(40, 5))
        lbl_sub = tk.Label(main_box, text="Luxury Hospitality Portal Engine", font=("Arial", 10, "italic"), fg=StylePalette.TEXT_MUTED, bg=StylePalette.CARD_BG)
        lbl_sub.pack(pady=(0, 30))

        # Forms entries configurations layout lines
        f_container = tk.Frame(main_box, bg=StylePalette.CARD_BG)
        f_container.pack(fill="x", padx=45)

        tk.Label(f_container, text="Username ID String", font=("Arial", 10, "bold"), fg=StylePalette.TEXT_MAIN, bg=StylePalette.CARD_BG).pack(anchor="w")
        self.ent_username = tk.Entry(f_container, font=("Arial", 11), bg=StylePalette.BG_LIGHT, bd=1, relief="solid", highlightthickness=0)
        self.ent_username.pack(fill="x", pady=(5, 15), ipady=6)

        tk.Label(f_container, text="Password Token", font=("Arial", 10, "bold"), fg=StylePalette.TEXT_MAIN, bg=StylePalette.CARD_BG).pack(anchor="w")
        self.ent_password = tk.Entry(f_container, show="*", font=("Arial", 11), bg=StylePalette.BG_LIGHT, bd=1, relief="solid", highlightthickness=0)
        self.ent_password.pack(fill="x", pady=(5, 25), ipady=6)

        # Interface Controls buttons layouts
        btn_login = tk.Button(f_container, text="AUTHENTICATE SYSTEM ACCESS", font=("Arial", 10, "bold"), bg=StylePalette.ACCENT, 
                              fg="#ffffff", bd=0, activebackground=StylePalette.ACCENT_HOVER, activeforeground="#ffffff", cursor="hand2", command=self.execute_login)
        btn_login.pack(fill="x", ipady=8, pady=(0, 10))

        btn_register = tk.Button(f_container, text="Register New Customer Account", font=("Arial", 10), bg=StylePalette.CARD_BG, 
                                 fg=StylePalette.ACCENT, bd=0, activebackground=StylePalette.CARD_BG, activeforeground=StylePalette.ACCENT_HOVER, cursor="hand2", command=lambda: self.controller.show_page("RegisterPage"))
        btn_register.pack(fill="x", pady=5)

        btn_exit = tk.Button(f_container, text="Shutdown App", font=("Arial", 9), bg=StylePalette.CARD_BG, 
                             fg=StylePalette.DANGER, bd=0, cursor="hand2", command=self.quit)
        btn_exit.pack(anchor="center", pady=(15, 0))

    def on_page_focus(self):
        self.ent_username.delete(0, tk.END)
        self.ent_password.delete(0, tk.END)

    def execute_login(self):
        uid = self.ent_username.get().strip()
        pwd = self.ent_password.get().strip()

        if not uid or not pwd:
            messagebox.showerror("Validation Breach", "Authentication credentials string input entries cannot remain empty.")
            return

        users_map = self.controller.db.users
        if uid in users_map and users_map[uid].password == pwd:
            user_obj = users_map[uid]
            self.controller.current_user = user_obj
            if user_obj.role == "admin":
                self.controller.show_page("AdminDashboard")
            else:
                self.controller.show_page("CustomerDashboard")
        else:
            messagebox.showerror("Access Denied", "Invalid identification credentials supplied to authentication dispatcher engine.")

class RegisterPage(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent, bg=StylePalette.BG_DARK)
        self.controller = controller

        main_box = tk.Frame(self, bg=StylePalette.CARD_BG, bd=0, relief="flat")
        main_box.place(relx=0.5, rely=0.5, anchor="center", width=480, height=580)

        tk.Label(main_box, text="CREATE PROFILES ACCOUNT", font=("Arial", 18, "bold"), fg=StylePalette.PRIMARY, bg=StylePalette.CARD_BG).pack(pady=(25, 20))

        # Dynamic Form Entries Build Matrix layout lines
        self.form_container = tk.Frame(main_box, bg=StylePalette.CARD_BG)
        self.form_container.pack(fill="both", expand=True, padx=40)

        self.entries = {}
        fields_manifest = [
            ("username", "System Account Username ID"),
            ("full_name", "Full Identity Legal Name"),
            ("email", "Electronic Mail Contact Address"),
            ("phone", "Telephone Telephony Connectivity Line"),
            ("password", "Security Access Cryptographic Password"),
            ("confirm_password", "Re-Verify Password String Alignment")
        ]

        for k, label_text in fields_manifest:
            is_pwd = "password" in k
            tk.Label(self.form_container, text=label_text, font=("Arial", 9, "bold"), fg=StylePalette.TEXT_MAIN, bg=StylePalette.CARD_BG).pack(anchor="w", pady=(4, 0))
            ent = tk.Entry(self.form_container, font=("Arial", 10), bg=StylePalette.BG_LIGHT, bd=1, relief="solid", show="*" if is_pwd else "")
            ent.pack(fill="x", pady=(2, 6), ipady=4)
            self.entries[k] = ent

        btn_submit = tk.Button(self.form_container, text="COMMIT SYSTEM REGISTRATION", font=("Arial", 10, "bold"), bg=StylePalette.SUCCESS, 
                               fg="#ffffff", bd=0, activebackground="#15803d", cursor="hand2", command=self.execute_registration)
        btn_submit.pack(fill="x", ipady=8, pady=(15, 5))

        btn_cancel = tk.Button(self.form_container, text="Return back onto Login Page Screen", font=("Arial", 10), bg=StylePalette.CARD_BG, 
                               fg=StylePalette.TEXT_MUTED, bd=0, cursor="hand2", command=lambda: self.controller.show_page("LoginPage"))
        btn_cancel.pack(fill="x", pady=2)

    def on_page_focus(self):
        for e in self.entries.values():
            e.delete(0, tk.END)

    def execute_registration(self):
        data = {k: e.get().strip() for k, e in self.entries.items()}
        
        # Validation checks
        if any(not v for v in data.values()):
            messagebox.showerror("Validation Deficit", "All field data insertion strings are mandatory requirements.")
            return

        if data["username"] in self.controller.db.users:
            messagebox.showerror("Validation Deficit", "Username entry parameter string already taken by alternate node account profile.")
            return

        if data["password"] != data["confirm_password"]:
            messagebox.showerror("Validation Deficit", "Password mismatch observed across confirmation checkpoints vector lines.")
            return

        if not re.match(r"[^@]+@[^@]+\.[^@]+", data["email"]):
            messagebox.showerror("Validation Deficit", "Invalid structural format architecture validation layout matching email patterns.")
            return

        # Commit user node onto system structures maps arrays
        new_user = User(data["username"], data["password"], data["full_name"], "customer", data["phone"], data["email"])
        self.controller.db.users[data["username"]] = new_user
        
        messagebox.showinfo("Operation Complete", "Customer account registered safely. Proceed to authenticate profiles frame interface.")
        self.controller.show_page("LoginPage")

# --- ADMINISTRATOR SIDE DASHBOARD MODULES ---

class AdminDashboard(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent, bg=StylePalette.BG_LIGHT)
        self.controller = controller

        # Master Sidebar Navigation Infrastructure
        self.sidebar = tk.Frame(self, bg=StylePalette.PRIMARY, width=220)
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)

        lbl_logo = tk.Label(self.sidebar, text="PRESTIGE ADMIN", font=("Impact", 18), fg=StylePalette.ACCENT, bg=StylePalette.PRIMARY)
        lbl_logo.pack(pady=25, padx=10)

        # Main Workspace Switching Terminal Frame Frame
        self.workspace = tk.Frame(self, bg=StylePalette.BG_LIGHT)
        self.workspace.pack(side="right", fill="both", expand=True)

        # Dynamic tab content initialization trackers
        self.tabs = {}
        self.tab_classes = {
            "Home": AdminHomeView,
            "Hotels": AdminHotelsView,
            "Bookings": AdminBookingsView,
            "Customers": AdminCustomersView,
            "Analytics": AdminAnalyticsView
        }

        self.build_navigation_sidebar()
        self.switch_tab("Home")

    def build_navigation_sidebar(self):
        for name in ["Home", "Hotels", "Bookings", "Customers", "Analytics"]:
            btn = tk.Button(self.sidebar, text=f"  {name} Management Panel" if name != "Home" and name != "Analytics" else f"  {name} Dashboard Overview",
                            font=("Arial", 10, "bold"), anchor="w", bg=StylePalette.PRIMARY, fg="#ffffff", bd=0, 
                            activebackground=StylePalette.BG_DARK, activeforeground=StylePalette.ACCENT, cursor="hand2", command=lambda n=name: self.switch_tab(n))
            btn.pack(fill="x", ipady=12, padx=5, pady=2)

        tk.Frame(self.sidebar, bg=StylePalette.BG_DARK, height=2).pack(fill="x", pady=20)
        
        btn_logout = tk.Button(self.sidebar, text="  LOGOUT CONSOLE", font=("Arial", 10, "bold"), anchor="w", bg=StylePalette.PRIMARY, fg=StylePalette.DANGER, 
                               bd=0, activebackground=StylePalette.BG_DARK, cursor="hand2", command=lambda: self.controller.show_page("LoginPage"))
        btn_logout.pack(side="bottom", fill="x", ipady=12, padx=5, pady=15)

    def switch_tab(self, name):
        for t in self.workspace.winfo_children():
            t.pack_forget()

        if name not in self.tabs:
            self.tabs[name] = self.tab_classes[name](parent=self.workspace, controller=self.controller)
        
        self.tabs[name].pack(fill="both", expand=True)
        if hasattr(self.tabs[name], "refresh_view"):
            self.tabs[name].refresh_view()

    def on_page_focus(self):
        self.switch_tab("Home")

# --- ADMIN PANEL DETAIL VIEWS SUBMODULES ---

class AdminHomeView(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent, bg=StylePalette.BG_LIGHT)
        self.controller = controller

        # Title block
        tk.Label(self, text="Administrative Operational Deck Overview", font=("Arial", 18, "bold"), fg=StylePalette.PRIMARY, bg=StylePalette.BG_LIGHT).pack(anchor="w", padx=30, pady=(25, 20))

        # Core Indicators Summary Grid Matrices layout line configurations
        self.card_container = tk.Frame(self, bg=StylePalette.BG_LIGHT)
        self.card_container.pack(fill="x", padx=30)
        self.cards = {}

    def refresh_view(self):
        for widget in self.card_container.winfo_children():
            widget.destroy()

        # Gather metrics maps live telemetry snapshots
        db = self.controller.db
        total_hotels = len(db.hotels)
        total_rooms = sum(h.rooms for h in db.hotels.values())
        total_users = sum(1 for u in db.users.values() if u.role == "customer")
        total_bookings = len(db.bookings)

        metrics = [
            ("Total Registered Hotels Properties", str(total_hotels), StylePalette.ACCENT),
            ("Available Vacant Rooms Globally", str(total_rooms), StylePalette.SUCCESS),
            ("Active Verified Customers Profiles", str(total_users), StylePalette.PRIMARY),
            ("Consolidated System Bookings Processed", str(total_bookings), StylePalette.GOLD)
        ]

        # Dynamically build responsive summary layout matrices blocks
        for i, (title, value, color) in enumerate(metrics):
            card = tk.Frame(self.card_container, bg=StylePalette.CARD_BG, bd=1, relief="solid", highlightbackground=StylePalette.BORDER)
            card.grid(row=0, column=i, padx=10, pady=10, sticky="nsew")
            self.card_container.grid_columnconfigure(i, weight=1)

            # Left strip status line indicator accent highlight blocks mapping tracking line paths
            strip = tk.Frame(card, bg=color, width=5)
            strip.pack(side="left", fill="y")

            c_content = tk.Frame(card, bg=StylePalette.CARD_BG, padx=15, pady=15)
            c_content.pack(side="right", fill="both", expand=True)

            tk.Label(c_content, text=title, font=("Arial", 9, "bold"), fg=StylePalette.TEXT_MUTED, bg=StylePalette.CARD_BG).pack(anchor="w")
            tk.Label(c_content, text=value, font=("Arial", 22, "bold"), fg=StylePalette.PRIMARY, bg=StylePalette.CARD_BG).pack(anchor="w", pady=(5, 0))

class AdminHotelsView(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent, bg=StylePalette.BG_LIGHT)
        self.controller = controller

        # Title Area
        header = tk.Frame(self, bg=StylePalette.BG_LIGHT)
        header.pack(fill="x", padx=30, pady=(20, 10))
        tk.Label(header, text="Property Ledger Resource Management Matrix", font=("Arial", 16, "bold"), fg=StylePalette.PRIMARY, bg=StylePalette.BG_LIGHT).pack(side="left")

        # Action Management Operations buttons control decks configurations layout tracks
        btn_deck = tk.Frame(self, bg=StylePalette.BG_LIGHT)
        btn_deck.pack(fill="x", padx=30, pady=5)

        tk.Button(btn_deck, text="Add Property Node", font=("Arial", 9, "bold"), bg=StylePalette.SUCCESS, fg="#ffffff", bd=0, command=self.open_add_dialog).pack(side="left", padx=5, ipady=5)
        tk.Button(btn_deck, text="Modify Selection", font=("Arial", 9, "bold"), bg=StylePalette.ACCENT, fg="#ffffff", bd=0, command=self.open_edit_dialog).pack(side="left", padx=5, ipady=5)
        tk.Button(btn_deck, text="Decommission Node", font=("Arial", 9, "bold"), bg=StylePalette.DANGER, fg="#ffffff", bd=0, command=self.delete_selected_hotel).pack(side="left", padx=5, ipady=5)

        # Filters Controls Section Layout
        filter_bar = tk.Frame(self, bg=StylePalette.CARD_BG, bd=1, relief="solid")
        filter_bar.pack(fill="x", padx=30, pady=10, ipady=8)

        tk.Label(filter_bar, text="Search string query match line:", font=("Arial", 9, "bold"), fg=StylePalette.TEXT_MAIN, bg=StylePalette.CARD_BG).pack(side="left", padx=(15, 5))
        self.ent_search = tk.Entry(filter_bar, font=("Arial", 10), bg=StylePalette.BG_LIGHT, bd=1, relief="solid")
        self.ent_search.pack(side="left", padx=5, width=180, ipady=2)
        self.ent_search.bind("<KeyRelease>", lambda e: self.refresh_view())

        tk.Label(filter_bar, text="Sort Ordering System Priority Criteria Vector:", font=("Arial", 9, "bold"), fg=StylePalette.TEXT_MAIN, bg=StylePalette.CARD_BG).pack(side="left", padx=(20, 5))
        self.cmb_sort = ttk.Combobox(filter_bar, values=["ID String", "Price Scale Ascending", "Rating Scale Descending", "Alphabetical Structural Sequence"], state="readonly", width=22)
        self.cmb_sort.current(0)
        self.cmb_sort.pack(side="left", padx=5)
        self.cmb_sort.bind("<<ComboboxSelected>>", lambda e: self.refresh_view())

        # Main Table Views Framework Setup Block Area
        self.table_frame = tk.Frame(self, bg=StylePalette.CARD_BG)
        self.table_frame.pack(fill="both", expand=True, padx=30, pady=(5, 20))

        cols = ("ID", "Property Descriptor Identity Name", "City/Location Coordinates", "Rating Value", "Pricing Level/Night", "Available Open Vacancies")
        self.tree = ttk.Treeview(self.table_frame, columns=cols, show="headings")
        
        # Grid sizes widths definitions mappings layout lines configuration metrics
        widths = {"ID": 50, "Property Descriptor Identity Name": 200, "City/Location Coordinates": 150, "Rating Value": 70, "Pricing Level/Night": 100, "Available Open Vacancies": 120}
        for c in cols:
            self.tree.heading(c, text=c, anchor="w")
            self.tree.column(c, width=widths[c], anchor="w")

        scroll = ttk.Scrollbar(self.table_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scroll.set)
        
        scroll.pack(side="right", fill="y")
        self.tree.pack(side="left", fill="both", expand=True)

    def refresh_view(self):
        self.tree.delete(*self.tree.get_children())
        hotels = list(self.controller.db.hotels.values())

        # Process search pattern filter logic constraints mapping
        query = self.ent_search.get().strip().lower()
        if query:
            hotels = [h for h in hotels if query in h.name.lower() or query in h.location.lower()]

        # Process sort options selectors mappings configs
        sort_mode = self.cmb_sort.get()
        if sort_mode == "Price Scale Ascending":
            hotels.sort(key=lambda x: x.price)
        elif sort_mode == "Rating Scale Descending":
            hotels.sort(key=lambda x: x.rating, reverse=True)
        elif sort_mode == "Alphabetical Structural Sequence":
            hotels.sort(key=lambda x: x.name.lower())
        else:
            hotels.sort(key=lambda x: x.id)

        for h in hotels:
            self.tree.insert("", tk.END, iid=h.id, values=(h.id, h.name, h.location, f"★ {h.rating}", f"${h.price:.2f}", f"{h.rooms} Units Left"))

    def open_add_dialog(self):
        HotelFormWindow(self, title="Instantiate Property Asset Profile Node", callback=self.refresh_view)

    def open_edit_dialog(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Target Deficit", "Select properties ledger line coordinate node before triggering modifications updates pipeline operations.")
            return
        h_id = selected[0]
        hotel_obj = self.controller.db.hotels[h_id]
        HotelFormWindow(self, title="Alter Operational Configuration Parameters Profile", hotel_instance=hotel_obj, callback=self.refresh_view)

    def delete_selected_hotel(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Target Deficit", "Select operational node asset target from registry ledger stack array framework.")
            return
        h_id = selected[0]
        if messagebox.askyesno("Destructive Step Validation Checkpoint", f"Are you absolutely certain you wish to purge and wipe hotel resource node configuration ID {h_id} permanently out of current active runtime engine frames database mapping arrays?"):
            del self.controller.db.hotels[h_id]
            self.refresh_view()

class HotelFormWindow(tk.Toplevel):
    def __init__(self, parent, title, hotel_instance=None, callback=None):
        super().__init__(parent)
        self.title(title)
        self.geometry("450, 520")
        self.resizable(False, False)
        self.parent_view = parent
        self.hotel_instance = hotel_instance
        self.callback = callback
        
        self.configure(bg=StylePalette.CARD_BG)
        self.transient(parent)
        self.grab_set()

        # Layout generation pipelines configuration mappings tracking metrics fields definitions list manifest setups
        tk.Label(self, text=title.upper(), font=("Arial", 12, "bold"), fg=StylePalette.PRIMARY, bg=StylePalette.CARD_BG).pack(pady=15)

        self.fields_container = tk.Frame(self, bg=StylePalette.CARD_BG)
        self.fields_container.pack(fill="both", expand=True, padx=35)

        self.entries = {}
        fields_manifest = [
            ("name", "Hotel Asset Name String Descriptor"),
            ("location", "Location Grid Positioning (Format: City, Area String)"),
            ("rating", "Prestige Quality Rating Coefficient (0.0 - 5.0)"),
            ("price", "Financial Baseline Pricing Metric per Night ($)"),
            ("rooms", "Total Operational Guest Room Allotment Spaces")
        ]

        for key, text in fields_manifest:
            tk.Label(self.fields_container, text=text, font=("Arial", 9, "bold"), fg=StylePalette.TEXT_MAIN, bg=StylePalette.CARD_BG).pack(anchor="w", pady=(6, 0))
            ent = tk.Entry(self.fields_container, font=("Arial", 10), bg=StylePalette.BG_LIGHT, bd=1, relief="solid")
            ent.pack(fill="x", pady=2, ipady=4)
            self.entries[key] = ent

        tk.Label(self.fields_container, text="Full Architectural Textual Field Overview Paragraph", font=("Arial", 9, "bold"), fg=StylePalette.TEXT_MAIN, bg=StylePalette.CARD_BG).pack(anchor="w", pady=(6, 0))
        self.txt_desc = tk.Text(self.fields_container, font=("Arial", 10), bg=StylePalette.BG_LIGHT, bd=1, relief="solid", height=4)
        self.txt_desc.pack(fill="x", pady=2)

        # Seed initial modifications states vectors fields value sets definitions map logic parameters checklist triggers overrides updates lines check options
        if self.hotel_instance:
            self.entries["name"].insert(0, self.hotel_instance.name)
            self.entries["location"].insert(0, self.hotel_instance.location)
            self.entries["rating"].insert(0, str(self.hotel_instance.rating))
            self.entries["price"].insert(0, str(self.hotel_instance.price))
            self.entries["rooms"].insert(0, str(self.hotel_instance.rooms))
            self.txt_desc.insert("1.0", self.hotel_instance.description)

        btn_commit = tk.Button(self, text="COMMIT DATA CHANNELS TO DATABASE REGISTRY", font=("Arial", 10, "bold"), bg=StylePalette.SUCCESS, 
                               fg="#ffffff", bd=0, command=self.save_form_data)
        btn_commit.pack(fill="x", padx=35, pady=(15, 25), ipady=8)

    def save_form_data(self):
        vals = {k: e.get().strip() for k, e in self.entries.items()}
        desc = self.txt_desc.get("1.0", tk.END).strip()

        if any(not v for v in vals.values()) or not desc:
            messagebox.showerror("Validation Deficit Breach", "All structured profile data entry block lines must contain non-zero character string lengths.", parent=self)
            return

        try:
            rating = float(vals["rating"])
            price = float(vals["price"])
            rooms = int(vals["rooms"])
            if not (0 <= rating <= 5) or price < 0 or rooms < 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Validation Deficit Breach", "Numerical structural value configuration formats error. Ensure Rating parameters fall strictly bounded within range [0.0 - 5.0] limits.", parent=self)
            return

        db = self.parent_view.controller.db
        if self.hotel_instance:
            # Update existing parameters fields values map configurations blocks tracking profiles data lines mapping arrays positions framework vectors sets bounds checklists
            self.hotel_instance.name = vals["name"]
            self.hotel_instance.location = vals["location"]
            self.hotel_instance.rating = rating
            self.hotel_instance.price = price
            self.hotel_instance.rooms = rooms
            self.hotel_instance.description = desc
        else:
            # Construct novel distinct ledger entries structural vectors tracking sets bounds elements indices parameters configurations mapping array nodes checklist blocks
            h_id = f"H{db.hotel_counter:03d}"
            db.hotel_counter += 1
            db.hotels[h_id] = Hotel(h_id, vals["name"], vals["location"], rating, price, rooms, desc)

        if self.callback:
            self.callback()
        self.destroy()

class AdminBookingsView(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent, bg=StylePalette.BG_LIGHT)
        self.controller = controller

        tk.Label(self, text="Global Central Transactions Bookings Logs Database Stack", font=("Arial", 16, "bold"), fg=StylePalette.PRIMARY, bg=StylePalette.BG_LIGHT).pack(anchor="w", padx=30, pady=(20, 15))

        self.table_frame = tk.Frame(self, bg=StylePalette.CARD_BG)
        self.table_frame.pack(fill="both", expand=True, padx=30, pady=(5, 30))

        cols = ("Booking ID", "Customer Username", "Target Venue Name Description", "Check-In Date", "Check-Out Date", "Rooms Count Line", "Total Price Cost Volume", "Processing Status State")
        self.tree = ttk.Treeview(self.table_frame, columns=cols, show="headings")
        
        for c in cols:
            self.tree.heading(c, text=c, anchor="w")
            self.tree.column(c, width=110, anchor="w")

        scroll = ttk.Scrollbar(self.table_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scroll.set)
        
        scroll.pack(side="right", fill="y")
        self.tree.pack(side="left", fill="both", expand=True)

    def refresh_view(self):
        self.tree.delete(*self.tree.get_children())
        for b in sorted(self.controller.db.bookings.values(), key=lambda x: x.id, reverse=True):
            self.tree.insert("", tk.END, values=(b.id, b.customer_username, b.hotel_name, b.check_in, b.check_out, f"{b.rooms} Rooms", f"${b.total_cost:.2f}", b.status))

class AdminCustomersView(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent, bg=StylePalette.BG_LIGHT)
        self.controller = controller

        tk.Label(self, text="Registered Verified System Customer Base Directory Index Profile Stack", font=("Arial", 16, "bold"), fg=StylePalette.PRIMARY, bg=StylePalette.BG_LIGHT).pack(anchor="w", padx=30, pady=(20, 15))

        self.table_frame = tk.Frame(self, bg=StylePalette.CARD_BG)
        self.table_frame.pack(fill="both", expand=True, padx=30, pady=(5, 30))

        cols = ("Account Username Token ID", "Legal Verified Name String", "Electronic Mail Contact Point", "Telephony Dial Connectivity String Number")
        self.tree = ttk.Treeview(self.table_frame, columns=cols, show="headings")
        
        for c in cols:
            self.tree.heading(c, text=c, anchor="w")
            self.tree.column(c, width=160, anchor="w")

        scroll = ttk.Scrollbar(self.table_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scroll.set)
        
        scroll.pack(side="right", fill="y")
        self.tree.pack(side="left", fill="both", expand=True)

    def refresh_view(self):
        self.tree.delete(*self.tree.get_children())
        for u in self.controller.db.users.values():
            if u.role == "customer":
                self.tree.insert("", tk.END, values=(u.username, u.full_name, u.email, u.phone))

class AdminAnalyticsView(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent, bg=StylePalette.BG_LIGHT)
        self.controller = controller

        tk.Label(self, text="Operational Telemetry Business Reporting Metrics Deck Engine Panel", font=("Arial", 16, "bold"), fg=StylePalette.PRIMARY, bg=StylePalette.BG_LIGHT).pack(anchor="w", padx=30, pady=(20, 10))

        self.canvas_panel = tk.Frame(self, bg=StylePalette.CARD_BG, bd=1, relief="solid")
        self.canvas_panel.pack(fill="both", expand=True, padx=30, pady=(5, 25))

        # Split canvas area to draw simple structural programmatic charts graphs panels vectors
        self.canvas = tk.Canvas(self.canvas_panel, bg="#ffffff", highlightthickness=0)
        self.canvas.pack(fill="both", expand=True, padx=15, pady=15)

    def refresh_view(self):
        self.canvas.delete("all")
        db = self.controller.db
        
        # Guard clause handling bare zero transactional operational history baseline conditions matrices bounds checkpoints arrays setup configs
        if not db.bookings:
            self.canvas.create_text(250, 180, text="Insufficient transactional log database stack files data streams to compute analytical telemetry graphs.", font=("Arial", 11, "italic"), fill=StylePalette.TEXT_MUTED)
            return

        total_rev = sum(b.total_cost for b in db.bookings.values() if b.status == "Confirmed")
        
        # Calculate popularity histograms distribution mapping matrix vectors sequences pipelines loops logic structures arrays track checks
        hotel_counts = {}
        for b in db.bookings.values():
            if b.status == "Confirmed":
                hotel_counts[b.hotel_name] = hotel_counts.get(b.hotel_name, 0) + b.rooms

        most_popular = max(hotel_counts, key=hotel_counts.get) if hotel_counts else "No active transactions data logs stack"
        total_rooms_allotted_globally = sum(h.rooms for h in db.hotels.values())
        total_rooms_booked = sum(b.rooms for b in db.bookings.values() if b.status == "Confirmed")
        occupancy_rate = (total_rooms_booked / (total_rooms_allotted_globally + total_rooms_booked + 1)) * 100

        # Draw left sidebar textual numeric analysis readout lines overlay blocks layout tracking tracks definitions map systems parameters configurations
        self.canvas.create_text(40, 35, text="METRIC PROPERTY SUMMARY INTELLIGENCE REPORT", font=("Arial", 11, "bold"), fill=StylePalette.PRIMARY, anchor="w")
        self.canvas.create_text(40, 75, text=f"• Consolidated Revenue Generated Matrix Flow Volume: ${total_rev:,.2f}", font=("Arial", 10), fill=StylePalette.TEXT_MAIN, anchor="w")
        self.canvas.create_text(40, 105, text=f"• Peak Hospitality Volume Destination Node Vector: {most_popular}", font=("Arial", 10), fill=StylePalette.TEXT_MAIN, anchor="w")
        self.canvas.create_text(40, 135, text=f"• Evaluated Global Occupancy Capacity Coefficients: {occupancy_rate:.1f}% Allocation Density Scale", font=("Arial", 10), fill=StylePalette.TEXT_MAIN, anchor="w")

        # Programmatically render custom Tkinter Canvas bar graphs metrics charts telemetry visuals configurations layouts lines
        self.canvas.create_text(40, 190, text="TOP VENUES PERFORMANCE COMPARATIVE REVENUE RANKINGS MATRIX", font=("Arial", 10, "bold"), fill=StylePalette.PRIMARY, anchor="w")
        
        # Gather top properties data sets sequences map transformations parameters structures arrays lines configs elements loops
        revenue_by_hotel = {}
        for b in db.bookings.values():
            if b.status == "Confirmed":
                revenue_by_hotel[b.hotel_name] = revenue_by_hotel.get(b.hotel_name, 0.0) + b.total_cost

        sorted_revs = sorted(revenue_by_hotel.items(), key=lambda x: x[1], reverse=True)[:4]
        
        max_val = max([x[1] for x in sorted_revs]) if sorted_revs else 1.0
        start_y = 220
        
        for idx, (h_name, h_rev) in enumerate(sorted_revs):
            curr_y = start_y + (idx * 35)
            # Truncate overly verbose strings values descriptors safely down to size layout parameters constraints bounds alignment rules
            display_name = h_name if len(h_name) <= 22 else h_name[:20] + "..."
            
            self.canvas.create_text(40, curr_y + 10, text=display_name, font=("Arial", 9), fill=StylePalette.TEXT_MAIN, anchor="w")
            
            # Map absolute numerical value scalar down onto geometry coordinate space lengths transformations algorithms parameters layouts pixel widths
            bar_max_pixel_length_scale = 260
            pixel_width = int((h_rev / max_val) * bar_max_pixel_length_scale)
            
            # Draw programmatic bar boxes vectors configurations channels paths mappings tracking line steps blocks elements
            self.canvas.create_rect(210, curr_y, 210 + pixel_width, curr_y + 18, fill=StylePalette.ACCENT, outline="")
            self.canvas.create_text(220 + pixel_width, curr_y + 10, text=f"${h_rev:,.0f}", font=("Arial", 9, "bold"), fill=StylePalette.ACCENT, anchor="w")

# --- CUSTOMER SIDE DASHBOARD MODULES ---

class CustomerDashboard(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent, bg=StylePalette.BG_LIGHT)
        self.controller = controller

        # Master Sidebar Navigation Architecture
        self.sidebar = tk.Frame(self, bg=StylePalette.PRIMARY, width=220)
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)

        self.lbl_welcome = tk.Label(self.sidebar, text="WELCOME GUEST", font=("Impact", 16), fg=StylePalette.ACCENT, bg=StylePalette.PRIMARY, justify="center")
        self.lbl_welcome.pack(pady=25, padx=10)

        # Main Workspace Switching Terminal Frame Frame
        self.workspace = tk.Frame(self, bg=StylePalette.BG_LIGHT)
        self.workspace.pack(side="right", fill="both", expand=True)

        self.tabs = {}
        self.tab_classes = {
            "Browse": CustomerBrowseView,
            "My Bookings": CustomerBookingsView,
            "My Profile": CustomerProfileView
        }

        self.build_navigation_sidebar()
        self.switch_tab("Browse")

    def build_navigation_sidebar(self):
        for name in ["Browse Hotels Deck", "My Bookings Registry", "My Profile Account Console"]:
            key = name.split(" ")[0] if "Browse" in name else " ".join(name.split(" ")[:2])
            btn = tk.Button(self.sidebar, text=f"  {name}", font=("Arial", 10, "bold"), anchor="w", bg=StylePalette.PRIMARY, 
                            fg="#ffffff", bd=0, activebackground=StylePalette.BG_DARK, activeforeground=StylePalette.ACCENT, cursor="hand2", command=lambda k=key: self.switch_tab(k))
            btn.pack(fill="x", ipady=12, padx=5, pady=2)

        tk.Frame(self.sidebar, bg=StylePalette.BG_DARK, height=2).pack(fill="x", pady=20)
        
        btn_logout = tk.Button(self.sidebar, text="  LOGOUT TERMINAL", font=("Arial", 10, "bold"), anchor="w", bg=StylePalette.PRIMARY, fg=StylePalette.DANGER, 
                               bd=0, activebackground=StylePalette.BG_DARK, cursor="hand2", command=lambda: self.controller.show_page("LoginPage"))
        btn_logout.pack(side="bottom", fill="x", ipady=12, padx=5, pady=15)

    def switch_tab(self, name):
        for t in self.workspace.winfo_children():
            t.pack_forget()

        if name not in self.tabs:
            self.tabs[name] = self.tab_classes[name](parent=self.workspace, controller=self.controller)
        
        self.tabs[name].pack(fill="both", expand=True)
        if hasattr(self.tabs[name], "refresh_view"):
            self.tabs[name].refresh_view()

    def on_page_focus(self):
        if self.controller.current_user:
            raw_name = self.controller.current_user.full_name.upper().split(" ")
            first_name = raw_name[0] if raw_name else "GUEST"
            self.lbl_welcome.config(text=f"HELLO, {first_name}")
        self.switch_tab("Browse")

# --- CUSTOMER PANEL DETAIL VIEWS SUBMODULES ---

class CustomerBrowseView(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent, bg=StylePalette.BG_LIGHT)
        self.controller = controller

        # Title Block line setup area frame
        tk.Label(self, text="Discover Premium Luxury Destinations Portal", font=("Arial", 16, "bold"), fg=StylePalette.PRIMARY, bg=StylePalette.BG_LIGHT).pack(anchor="w", padx=25, pady=(20, 10))

        # Core Parametric Filtering Search Console Controls Deck layout matrix line block setup
        filter_box = tk.Frame(self, bg=StylePalette.CARD_BG, bd=1, relief="solid")
        filter_box.pack(fill="x", padx=25, pady=5, ipady=10)

        # First line search parameters grid configurations layouts lines
        f_line1 = tk.Frame(filter_box, bg=StylePalette.CARD_BG)
        f_line1.pack(fill="x", padx=15, pady=5)

        tk.Label(f_line1, text="Search string entry match queries (Name or City/Area):", font=("Arial", 9, "bold"), fg=StylePalette.TEXT_MAIN, bg=StylePalette.CARD_BG).pack(side="left")
        self.ent_search = tk.Entry(f_line1, font=("Arial", 10), bg=StylePalette.BG_LIGHT, bd=1, relief="solid", width=38)
        self.ent_search.pack(side="left", padx=10, ipady=2)
        self.ent_search.bind("<KeyRelease>", lambda e: self.execute_filtering_pipeline())

        tk.Label(f_line1, text="Sort Ordering priority:", font=("Arial", 9, "bold"), fg=StylePalette.TEXT_MAIN, bg=StylePalette.CARD_BG).pack(side="left", padx=(15, 5))
        self.cmb_sort = ttk.Combobox(f_line1, values=["Lowest Pricing First", "Highest Quality Rating First", "Alphabetical Sorting (A-Z)"], state="readonly", width=22)
        self.cmb_sort.current(0)
        self.cmb_sort.pack(side="left", padx=5)
        self.cmb_sort.bind("<<ComboboxSelected>>", lambda e: self.execute_filtering_pipeline())

        # Second line filtering controls constraints bounds criteria vectors limits parameters lines configurations
        f_line2 = tk.Frame(filter_box, bg=StylePalette.CARD_BG)
        f_line2.pack(fill="x", padx=15, pady=5)

        tk.Label(f_line2, text="Maximum budget caps limit ($/night):", font=("Arial", 9, "bold"), fg=StylePalette.TEXT_MAIN, bg=StylePalette.CARD_BG).pack(side="left")
        self.cmb_price_cap = ttk.Combobox(f_line2, values=["Any Pricing Level", "$100.00 Max Caps", "$200.00 Max Caps", "$300.00 Max Caps", "$400.00 Max Caps"], state="readonly", width=18)
        self.cmb_price_cap.current(0)
        self.cmb_price_cap.pack(side="left", padx=10)
        self.cmb_price_cap.bind("<<ComboboxSelected>>", lambda e: self.execute_filtering_pipeline())

        tk.Label(f_line2, text="Minimum Quality Floor Filter:", font=("Arial", 9, "bold"), fg=StylePalette.TEXT_MAIN, bg=StylePalette.CARD_BG).pack(side="left", padx=(25, 5))
        self.cmb_rating_floor = ttk.Combobox(f_line2, values=["Show All Ratings", "★ 4.0 Stars Floor & Above", "★ 4.5 Stars Floor & Above"], state="readonly", width=22)
        self.cmb_rating_floor.current(0)
        self.cmb_rating_floor.pack(side="left", padx=5)
        self.cmb_rating_floor.bind("<<ComboboxSelected>>", lambda e: self.execute_filtering_pipeline())

        # Scrollable Active Display Area Container for Property Cards
        self.cards_canvas_frame = tk.Frame(self, bg=StylePalette.BG_LIGHT)
        self.cards_canvas_frame.pack(fill="both", expand=True, padx=25, pady=(10, 20))

        self.canvas = tk.Canvas(self.cards_canvas_frame, bg=StylePalette.BG_LIGHT, highlightthickness=0)
        self.scrollbar = ttk.Scrollbar(self.cards_canvas_frame, orient="vertical", command=self.canvas.yview)
        
        self.scrollable_inner_cards_deck = tk.Frame(self.canvas, bg=StylePalette.BG_LIGHT)
        self.scrollable_inner_cards_deck.bind("<Configure>", lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all")))
        
        self.canvas_window_id = self.canvas.create_window((0, 0), window=self.scrollable_inner_cards_deck, anchor="nw")
        self.canvas.configure(yscrollcommand=self.scrollbar.set)
        
        self.scrollbar.pack(side="right", fill="y")
        self.canvas.pack(side="left", fill="both", expand=True)
        
        self.bind("<Configure>", self.on_window_resize_recalculate_width_bounds_constraints)

    def on_window_resize_recalculate_width_bounds_constraints(self, event):
        # Dynamically calculate width bounds constraint configurations pipelines adjustments layout parameters matrices scaling rules
        canvas_width = self.canvas.winfo_width()
        self.canvas.itemconfig(self.canvas_window_id, width=canvas_width)

    def refresh_view(self):
        self.execute_filtering_pipeline()

    def execute_filtering_pipeline(self):
        # Flush existing interior rows elements before regenerating layout structures cards metrics arrays profiles
        for widget in self.scrollable_inner_cards_deck.winfo_children():
            widget.destroy()

        hotels_pool = list(self.controller.db.hotels.values())

        # Apply search matching constraint algorithms paths
        query = self.ent_search.get().strip().lower()
        if query:
            hotels_pool = [h for h in hotels_pool if query in h.name.lower() or query in h.location.lower()]

        # Apply budget capping evaluation loops logic
        p_cap_selection = self.cmb_price_cap.get()
        if "100" in p_cap_selection: hotels_pool = [h for h in hotels_pool if h.price <= 100.0]
        elif "200" in p_cap_selection: hotels_pool = [h for h in hotels_pool if h.price <= 200.0]
        elif "300" in p_cap_selection: hotels_pool = [h for h in hotels_pool if h.price <= 300.0]
        elif "400" in p_cap_selection: hotels_pool = [h for h in hotels_pool if h.price <= 400.0]

        # Apply rating floors threshold processing
        r_floor_selection = self.cmb_rating_floor.get()
        if "4.0" in r_floor_selection: hotels_pool = [h for h in hotels_pool if h.rating >= 4.0]
        elif "4.5" in r_floor_selection: hotels_pool = [h for h in hotels_pool if h.rating >= 4.5]

        # Apply sorting sequences configuration parameters
        sort_mode = self.cmb_sort.get()
        if sort_mode == "Lowest Pricing First":
            hotels_pool.sort(key=lambda x: x.price)
        elif sort_mode == "Highest Quality Rating First":
            hotels_pool.sort(key=lambda x: x.rating, reverse=True)
        elif sort_mode == "Alphabetical Sorting (A-Z)":
            hotels_pool.sort(key=lambda x: x.name.lower())

        if not hotels_pool:
            tk.Label(self.scrollable_inner_cards_deck, text="Zero matching property asset profiles found matching target criteria definitions constraints lines.", font=("Arial", 11, "italic"), fg=StylePalette.TEXT_MUTED, bg=StylePalette.BG_LIGHT).pack(pady=40)
            return

        # Render custom programmatic card UI elements dynamically
        for h in hotels_pool:
            card = tk.Frame(self.scrollable_inner_cards_deck, bg=StylePalette.CARD_BG, bd=1, relief="solid", highlightbackground=StylePalette.BORDER)
            card.pack(fill="x", padx=10, pady=6, ipady=8)

            # Left layout container info block area block
            info_side = tk.Frame(card, bg=StylePalette.CARD_BG)
            info_side.pack(side="left", fill="both", expand=True, padx=20, pady=10)

            # Title & rating grouping row layer layout tracking
            t_row = tk.Frame(info_side, bg=StylePalette.CARD_BG)
            t_row.pack(fill="x", anchor="w")

            tk.Label(t_row, text=h.name, font=("Arial", 13, "bold"), fg=StylePalette.PRIMARY, bg=StylePalette.CARD_BG).pack(side="left")
            tk.Label(t_row, text=f"  ★ {h.rating:.1f}  ", font=("Arial", 9, "bold"), fg="#ffffff", bg=StylePalette.ACCENT).pack(side="left", padx=15)
            
            # Simulated nearby tag based on shared root locale descriptors
            if self.controller.current_user and h.location.split(",")[0].strip().lower() in "miaminew yorklos angeles":
                tk.Label(t_row, text=" NEARBY HUB VECTORS ", font=("Arial", 8, "bold"), fg=StylePalette.SUCCESS, bg=StylePalette.BORDER).pack(side="left")

            tk.Label(info_side, text=f"Geographic Coordinates Layout Address: {h.location}", font=("Arial", 10, "bold"), fg=StylePalette.TEXT_MUTED, bg=StylePalette.CARD_BG).pack(anchor="w", pady=(4, 6))
            tk.Label(info_side, text=h.description, font=("Arial", 9), fg=StylePalette.TEXT_MAIN, bg=StylePalette.CARD_BG, justify="left", wraplength=550).pack(anchor="w")

            # Right layout interaction transactions execution engine control module subframe panels blocks
            action_side = tk.Frame(card, bg=StylePalette.CARD_BG)
            action_side.pack(side="right", fill="y", padx=25, pady=10)

            tk.Label(action_side, text=f"${h.price:.2f}", font=("Arial", 18, "bold"), fg=StylePalette.PRIMARY, bg=StylePalette.CARD_BG).pack(anchor="e")
            tk.Label(action_side, text="per single lodging night", font=("Arial", 8, "italic"), fg=StylePalette.TEXT_MUTED, bg=StylePalette.CARD_BG).pack(anchor="e", pady=(0, 10))

            vacancies_text_descriptor = f"{h.rooms} units vacant" if h.rooms > 0 else "COMPLETELY BOOKED CAPS"
            vacancies_color_indicator = StylePalette.SUCCESS if h.rooms > 3 else (StylePalette.GOLD if h.rooms > 0 else StylePalette.DANGER)
            
            tk.Label(action_side, text=vacancies_text_descriptor.upper(), font=("Arial", 9, "bold"), fg=vacancies_color_indicator, bg=StylePalette.CARD_BG).pack(anchor="e", pady=(0, 12))

            # Enable transactional button based on structural room limits states records allocations definitions arrays indices parameter bounds checks Triggers
            btn_state = tk.NORMAL if h.rooms > 0 else tk.DISABLED
            btn_color = StylePalette.ACCENT if h.rooms > 0 else StylePalette.BORDER
            
            btn_book = tk.Button(action_side, text="INSTANTIATE BOOKING ENGINE", font=("Arial", 9, "bold"), bg=btn_color, fg="#ffffff", 
                                 bd=0, state=btn_state, cursor="hand2" if h.rooms > 0 else "arrow", command=lambda target_hotel=h: self.trigger_booking_workflow(target_hotel))
            btn_book.pack(fill="x", ipady=6, ipadx=10)

    def trigger_booking_workflow(self, target_hotel):
        BookingWizardWindow(self, target_hotel, self.controller.current_user, callback=self.refresh_view)

class BookingWizardWindow(tk.Toplevel):
    def __init__(self, parent, hotel, user, callback=None):
        super().__init__(parent)
        self.hotel = hotel
        self.user = user
        self.callback = callback
        
        self.title("Hotel Booking Wizard Panel Interface Frame Node Entry Workflow Desk")
        self.geometry("460, 560")
        self.resizable(False, False)
        self.configure(bg=StylePalette.CARD_BG)
        
        self.transient(parent)
        self.grab_set()

        # Dynamic layout definitions configuration matrix line setup mapping tracking parameters tracking structures arrays elements blocks loops lines setup
        tk.Label(self, text="TRANSACTION CONTRACT INITIALIZATION", font=("Arial", 12, "bold"), fg=StylePalette.PRIMARY, bg=StylePalette.CARD_BG).pack(pady=15)

        self.form = tk.Frame(self, bg=StylePalette.CARD_BG)
        self.form.pack(fill="both", expand=True, padx=35)

        # Draw read only identity data matrices configurations layouts lines blocks elements
        self.draw_readonly_row("Target Hotel Venue Resource:", self.hotel.name)
        self.draw_readonly_row("Customer Identity Full Legal Name:", self.user.full_name if self.user else "Anonymous Node Reference")
        self.draw_readonly_row("Base Pricing Metric Scale:", f"${self.hotel.price:.2f} per calendar date space window units")

        tk.Frame(self.form, bg=StylePalette.BORDER, height=1).pack(fill="x", pady=15)

        # Dynamic parameter fields inputs collectors configurations layout lines fields list matrix sequences setup tracking elements channels pipelines
        tk.Label(self.form, text="Check-In Target Date (Format Sequence: YYYY-MM-DD)", font=("Arial", 9, "bold"), fg=StylePalette.TEXT_MAIN, bg=StylePalette.CARD_BG).pack(anchor="w")
        self.ent_in = tk.Entry(self.form, font=("Arial", 10), bg=StylePalette.BG_LIGHT, bd=1, relief="solid")
        self.ent_in.pack(fill="x", pady=2, ipady=4)
        # Default placeholder seeding calculation using current time metrics configurations profiles context transformations frameworks algorithms limits parameter bounds logic line tracks
        tomorrow = datetime.date.today() + datetime.timedelta(days=1)
        self.ent_in.insert(0, tomorrow.strftime("%Y-%m-%d"))

        tk.Label(self.form, text="Check-Out Return Target Date (Format Sequence: YYYY-MM-DD)", font=("Arial", 9, "bold"), fg=StylePalette.TEXT_MAIN, bg=StylePalette.CARD_BG).pack(anchor="w", pady=(8, 0))
        self.ent_out = tk.Entry(self.form, font=("Arial", 10), bg=StylePalette.BG_LIGHT, bd=1, relief="solid")
        self.ent_out.pack(fill="x", pady=2, ipady=4)
        day_after_tomorrow = tomorrow + datetime.timedelta(days=1)
        self.ent_out.insert(0, day_after_tomorrow.strftime("%Y-%m-%d"))

        tk.Label(self.form, text="Total Consolidated Guest Count Headcount Allocation", font=("Arial", 9, "bold"), fg=StylePalette.TEXT_MAIN, bg=StylePalette.CARD_BG).pack(anchor="w", pady=(8, 0))
        self.cmb_guests = ttk.Combobox(self.form, values=["1", "2", "3", "4", "5", "6"], state="readonly")
        self.cmb_guests.current(1)
        self.cmb_guests.pack(fill="x", pady=2)

        tk.Label(self.form, text="Total Dedicated Rooms Spaces Capacity Count Requirements", font=("Arial", 9, "bold"), fg=StylePalette.TEXT_MAIN, bg=StylePalette.CARD_BG).pack(anchor="w", pady=(8, 0))
        self.cmb_rooms = ttk.Combobox(self.form, values=["1", "2", "3", "4"], state="readonly")
        self.cmb_rooms.current(0)
        self.cmb_rooms.pack(fill="x", pady=2)

        btn_evaluate = tk.Button(self, text="RUN PRICING CALCULATIONS ENGINE & VALIDATE CONTRACT", font=("Arial", 9, "bold"), bg=StylePalette.PRIMARY, 
                                 fg="#ffffff", bd=0, command=self.run_pricing_and_contract_validation_pipeline)
        btn_evaluate.pack(fill="x", padx=35, pady=(15, 25), ipady=8)

    def draw_readonly_row(self, title_text, value_text):
        r = tk.Frame(self.form, bg=StylePalette.CARD_BG)
        r.pack(fill="x", pady=3)
        tk.Label(r, text=title_text, font=("Arial", 9, "bold"), fg=StylePalette.TEXT_MUTED, bg=StylePalette.CARD_BG).pack(side="left")
        tk.Label(r, text=value_text, font=("Arial", 9, "bold"), fg=StylePalette.PRIMARY, bg=StylePalette.CARD_BG).pack(side="right")

    def run_pricing_and_contract_validation_pipeline(self):
        in_str = self.ent_in.get().strip()
        out_str = self.ent_out.get().strip()
        
        try:
            d_in = datetime.datetime.strptime(in_str, "%Y-%m-%d").date()
            d_out = datetime.datetime.strptime(out_str, "%Y-%m-%d").date()
            
            if d_in < datetime.date.today():
                raise ValueError("Check-in targets can never exist within real historical elapsed timeline frames backward tracking lines path directions.")
            if d_out <= d_in:
                raise ValueError("Return check out timeline metrics parameters checkpoints must explicitly progress forward past entrance points indicators tracking vector limits configuration parameters lines check options triggers overrides loops arrays lines setup configs bounds.")
        except Exception as err:
            messagebox.showerror("Contract Date Parameter Anomaly Validation Deficit", f"Parsing Error Observed: {str(err) if str(err) else 'Ensure string follows matching structural architecture formats YYYY-MM-DD exactly fields lists.'}", parent=self)
            return

        rooms_requested_volume_count = int(self.cmb_rooms.get())
        guests_count = int(self.cmb_guests.get())

        if rooms_requested_volume_count > self.hotel.rooms:
            messagebox.showerror("Allocation Deficit Overflow Anomaly Checkpoint Error", f"The specific requested rooms volume scale ({rooms_requested_volume_count} Units) exceeds current available physical property vacancy ledger constraints limits capacity boundaries indices allocation matrices fields lists blocks lines tracks elements pools ({self.hotel.rooms} Units).", parent=self)
            return

        nights = (d_out - d_in).days
        total_cost_volume_metric = self.hotel.price * rooms_requested_volume_count * nights

        confirmation_message_paragraph_descriptor_block = (
            f"Please thoroughly review and corroborate the generated transaction contract ledger statements data lines block down below:\n\n"
            f"• Target Property Node Identity: {self.hotel.name}\n"
            f"• Target Location Grid Area Node: {self.hotel.location}\n"
            f"• Explicit Checked Timeline Frame Span Matrix: From [{in_str}] To [{out_str}] ({nights} Continuous Nights Allotment)\n"
            f"• Room Allocation Density Requirements: {rooms_requested_volume_count} Rooms for {guests_count} Registered Guests\n\n"
            f"• TOTAL COMPUTED TRANSACTION COST VOLUME BALANCE DUE: ${total_cost_volume_metric:,.2f} USD\n\n"
            f"Do you formally certify data integrity parameters matches expectations and wish to commit contract execution tracking blocks data streams onto database records ledger maps arrays framework components indices configurations channels loops paths checks arrays?"
        )

        if messagebox.askyesno("Formal Legal Transaction Confirmation Verification Panel", confirmation_message_paragraph_descriptor_block, parent=self):
            db = self.parent_view.controller.db
            b_id = f"B{db.booking_counter}"
            db.booking_counter += 1
            
            # Save booking to memory
            db.bookings[b_id] = Booking(b_id, self.user.username, self.hotel.id, self.hotel.name, in_str, out_str, guests_count, rooms_requested_volume_count, total_cost_volume_metric)
            # Decrease room inventory count parameter updates changes tracker lines check metrics structures elements indices allocation pools map properties fields tracking bounds check options parameters overrides loops arrays lines setup configs elements loops checks arrays channels paths tracking steps elements
            self.hotel.rooms = max(0, self.hotel.rooms - rooms_requested_volume_count)
            
            messagebox.showinfo("Transaction Success", f"Your booking reservation has been officially finalized, logged, and sealed under processing token sequence ID code: {b_id}", parent=self)
            if self.callback:
                self.callback()
            self.destroy()

class CustomerBookingsView(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent, bg=StylePalette.BG_LIGHT)
        self.controller = controller

        header = tk.Frame(self, bg=StylePalette.BG_LIGHT)
        header.pack(fill="x", padx=30, pady=(20, 10))
        tk.Label(header, text="Personal Comprehensive Booking Logs stack Ledger History", font=("Arial", 16, "bold"), fg=StylePalette.PRIMARY, bg=StylePalette.BG_LIGHT).pack(side="left")

        tk.Button(header, text="REQUEST IMMEDIATE TRANSACTION CANCELLATION PROTOCOLS", font=("Arial", 9, "bold"), bg=StylePalette.DANGER, 
                  fg="#ffffff", bd=0, command=self.cancel_selected_booking).pack(side="right", ipady=5, padx=5)

        self.table_frame = tk.Frame(self, bg=StylePalette.CARD_BG)
        self.table_frame.pack(fill="both", expand=True, padx=30, pady=(5, 30))

        cols = ("Booking ID Code", "Target Hotel Property Destination", "Check-In Date", "Check-Out Date", "Guests Headcount Allocation", "Rooms Volume", "Consolidated Balance Paid", "Current Processing State Status")
        self.tree = ttk.Treeview(self.table_frame, columns=cols, show="headings")
        
        for c in cols:
            self.tree.heading(c, text=c, anchor="w")
            self.tree.column(c, width=115, anchor="w")

        scroll = ttk.Scrollbar(self.table_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scroll.set)
        
        scroll.pack(side="right", fill="y")
        self.tree.pack(side="left", fill="both", expand=True)

    def refresh_view(self):
        self.tree.delete(*self.tree.get_children())
        username = self.controller.current_user.username if self.controller.current_user else ""
        
        for b in sorted(self.controller.db.bookings.values(), key=lambda x: x.id, reverse=True):
            if b.customer_username == username:
                self.tree.insert("", tk.END, iid=b.id, values=(b.id, b.hotel_name, b.check_in, b.check_out, f"{b.guests} Guests Allocated", f"{b.rooms} Rooms", f"${b.total_cost:.2f}", b.status.upper()))

    def cancel_selected_booking(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Target Deficit", "Select active historical data log record line row from structured table framework view before attempting cancellation pathways routines.")
            return
        b_id = selected[0]
        booking_obj = self.controller.db.bookings[b_id]

        if booking_obj.status == "Cancelled":
            messagebox.showerror("State Processing Conflict", "The selected transaction entry row node has already transitioned fully into purged cancelled operational lifecycle terminal state frameworks.", parent=self)
            return

        cancellation_clause_warning_paragraph = (
            f"Are you completely certain you authorize deployment of system cancellation routines against transaction ledger ID code target reference {b_id}?\n\n"
            f"This operational loop execution path will systematically restore the reserved [{booking_obj.rooms} Rooms] volume capacity index blocks directly back into the specific baseline active property inventory pools map data records tracking framework configurations grids layout tracks channels paths parameters elements arrays."
        )

        if messagebox.askyesno("Destructive Action Lifecycle Verification Checkpoint Alert Window", cancellation_clause_warning_paragraph, parent=self):
            booking_obj.status = "Cancelled"
            # Return inventory parameters to original baseline maps sources tracking structures
            if booking_obj.hotel_id in self.controller.db.hotels:
                self.controller.db.hotels[booking_obj.hotel_id].rooms += booking_obj.rooms
            
            messagebox.showinfo("Process Cycle Terminated Complete", "The selected reservation row identity sequence trace parameters changes has been completely cancelled and logged.")
            self.refresh_view()

class CustomerProfileView(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent, bg=StylePalette.BG_LIGHT)
        self.controller = controller

        tk.Label(self, text="Personal Accounts Profile Identity Console Panel Deck", font=("Arial", 16, "bold"), fg=StylePalette.PRIMARY, bg=StylePalette.BG_LIGHT).pack(anchor="w", padx=30, pady=(20, 15))

        self.form_box = tk.Frame(self, bg=StylePalette.CARD_BG, bd=1, relief="solid")
        self.form_box.pack(anchor="w", fill="x", padx=30, pady=5, ipady=20)

        self.entries = {}
        fields_manifest = [
            ("full_name", "Legal Identity Full Verified Personal Name String"),
            ("email", "Electronic Mail Contact Point Address Hub String Link"),
            ("phone", "Telephony Communications Line Number Grid Coordinates Identifier String"),
            ("password", "Cryptographic Account Gateway Access Password Token Verification Security String")
        ]

        # Render input forms vectors tracks matrices fields layouts rows
        for key, label_text in fields_manifest:
            row = tk.Frame(self.form_box, bg=StylePalette.CARD_BG)
            row.pack(fill="x", padx=30, pady=6)
            
            tk.Label(row, text=label_text, font=("Arial", 9, "bold"), fg=StylePalette.TEXT_MAIN, bg=StylePalette.CARD_BG, width=32, anchor="w").pack(side="left")
            ent = tk.Entry(row, font=("Arial", 10), bg=StylePalette.BG_LIGHT, bd=1, relief="solid", width=40)
            ent.pack(side="left", padx=10, ipady=4)
            self.entries[key] = ent

        btn_commit = tk.Button(self.form_box, text="SAVE PROFILE CHANGES TO ARCHIVE NODES", font=("Arial", 9, "bold"), bg=StylePalette.SUCCESS, 
                               fg="#ffffff", bd=0, command=self.commit_profile_modifications_changes_updates)
        btn_commit.pack(anchor="w", padx=(250, 0), pady=(20, 0), ipady=8, ipadx=15)

    def refresh_view(self):
        user = self.controller.current_user
        if not user: return
        
        # Flush fields and repopulate data values matrices frames tracking
        for k, e in self.entries.items():
            e.delete(0, tk.END)
            e.insert(0, getattr(user, k))

    def commit_profile_modifications_changes_updates(self):
        user = self.controller.current_user
        if not user: return

        vals = {k: e.get().strip() for k, e in self.entries.items()}

        if any(not v for v in vals.values()):
            messagebox.showerror("Validation Deficit Breach Anomaly", "Data entries mapping files components changes parameters structures lines check metrics paths fields list layout coordinates cannot remain empty strings elements layers.")
            return

        if not re.match(r"[^@]+@[^@]+\.[^@]+", vals["email"]):
            messagebox.showerror("Validation Deficit Breach Anomaly", "Invalid structural format architecture pattern layouts mapping parsing tracking fields check observed inside electronic mail string entries.")
            return

        # Direct memory object mapping reference mutate manipulations updates execution loops pipelines tracking options overrides loops paths configurations parameters setup
        user.full_name = vals["full_name"]
        user.email = vals["email"]
        user.phone = vals["phone"]
        user.password = vals["password"]

        messagebox.showinfo("Operation Accomplished", "Your internal registry customer account data settings properties profiles changes vectors lines has been saved.")
        self.refresh_view()

# --- INITIALIZATION CONSOLE LAUNCH OVERLORD COMMAND ENTRY POINT ENTRY ---

if __name__ == "__main__":
    # Fire up Core Operating Framework Desktop Application Engine
    engine_instance = HotelBookingApp()
    engine_instance.mainloop()