import customtkinter as ctk
from pynput import keyboard

# --- ANIMATED SWITCH COMPONENT ---
class AnimatedSwitch(ctk.CTkFrame):
    def __init__(self, master, command=None, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        self.command = command
        self.is_on = False
        
        self.track = ctk.CTkFrame(self, width=46, height=24, corner_radius=12, fg_color="#333", cursor="hand2")
        self.track.pack(side="left", padx=(0, 10))
        self.track.pack_propagate(False)
        
        self.puck = ctk.CTkFrame(self.track, width=18, height=18, corner_radius=9, fg_color="#aaa", cursor="hand2")
        self.current_relx = 0.25
        self.puck.place(relx=self.current_relx, rely=0.5, anchor="center")
        
        self.label = ctk.CTkLabel(self, text="OFF", font=("Urbanist", 14, "bold"), text_color="#aaa")
        self.label.pack(side="left")
        
        self.track.bind("<Button-1>", self.toggle)
        self.puck.bind("<Button-1>", self.toggle)
        self.label.bind("<Button-1>", self.toggle)

    def toggle(self, event=None):
        self.is_on = not self.is_on
        self.label.configure(text="ON" if self.is_on else "OFF", text_color="#00FF88" if self.is_on else "#aaa")
        self.track.configure(fg_color="#00FF88" if self.is_on else "#333")
        self.puck.configure(fg_color="#222" if self.is_on else "#aaa")
        self.animate()
        if self.command:
            self.command()

    def animate(self):
        target_x = 0.75 if self.is_on else 0.25
        def step():
            diff = target_x - self.current_relx
            if abs(diff) > 0.01:
                self.current_relx += diff * 0.3  
                self.puck.place(relx=self.current_relx, rely=0.5, anchor="center")
                self.after(16, step)
            else:
                self.current_relx = target_x
                self.puck.place(relx=self.current_relx, rely=0.5, anchor="center")
        step()
        
    def get(self):
        return self.is_on


# --- MAIN UI APPLICATION ---
class ProApp(ctk.CTk):
    def __init__(self, engine):
        super().__init__()
        self.engine = engine
        
        self.title("Ultimate Clicker v2.0")
        self.geometry("900x650")
        ctk.set_appearance_mode("dark")
        
        self.grid_columnconfigure(0, weight=1) 
        self.grid_columnconfigure(1, weight=1) 
        self.grid_rowconfigure(0, weight=1)

        # Left Panel (Scrollable)
        self.left_frame = ctk.CTkScrollableFrame(self, fg_color="transparent")
        self.left_frame.grid(row=0, column=0, sticky="nsew", padx=10, pady=20)
        
        # Build Cards
        self.create_cadence_card()
        self.create_hotkey_card()
        self.create_humanizer_card()
        self.create_limits_card()        
        self.create_double_click_card()  
        
        # Right Panel (Sequence Clicking)
        self.create_sequence_panel()
        
        # Default Hotkey Listener
        self.listener = None
        self.apply_hotkey() 

    # --- UI CARD CREATORS ---

    def create_cadence_card(self):
        card = ctk.CTkFrame(self.left_frame, corner_radius=12, border_width=1, border_color="#333")
        card.pack(fill="x", pady=5)
        
        ctk.CTkLabel(card, text="Cadence", font=("Urbanist", 16, "bold"), text_color="#00FF88").grid(row=0, column=0, padx=20, pady=10, sticky="w")
        
        self.cad_entry = ctk.CTkEntry(card, width=60)
        self.cad_entry.insert(0, "14")
        self.cad_entry.grid(row=1, column=0, padx=20, pady=10)
        
        self.mode_switch = ctk.CTkSegmentedButton(card, values=["Second", "ms"], command=self.update_engine)
        self.mode_switch.set("Second")
        self.mode_switch.grid(row=1, column=1, padx=10)

    def create_hotkey_card(self):
        card = ctk.CTkFrame(self.left_frame, corner_radius=12, border_width=1, border_color="#333")
        card.pack(fill="x", pady=5)
        
        ctk.CTkLabel(card, text="Hotkey Control", font=("Urbanist", 16, "bold")).grid(row=0, column=0, padx=20, pady=10, sticky="w")
        
        # Custom Hotkey Entry & Apply Button
        bind_frame = ctk.CTkFrame(card, fg_color="transparent")
        bind_frame.grid(row=1, column=0, columnspan=2, padx=20, pady=10, sticky="w")
        
        self.hotkey_entry = ctk.CTkEntry(bind_frame, width=100)
        self.hotkey_entry.insert(0, "<ctrl>+\\")
        self.hotkey_entry.pack(side="left", padx=(0, 10))
        
        ctk.CTkButton(bind_frame, text="Apply Bind", width=80, fg_color="#333", border_width=1, command=self.apply_hotkey).pack(side="left")

    def create_humanizer_card(self):
        card = ctk.CTkFrame(self.left_frame, corner_radius=12, border_width=1, border_color="#333")
        card.pack(fill="x", pady=5)
        card.grid_columnconfigure(1, weight=1)
        
        ctk.CTkLabel(card, text="Speed Variation", font=("Urbanist", 16, "bold")).grid(row=0, column=0, padx=20, pady=15, sticky="w")
        
        # Removed Slider, Replaced with Entry
        control_frame = ctk.CTkFrame(card, fg_color="transparent")
        control_frame.grid(row=0, column=1, sticky="e", padx=20)
        
        self.hum_entry = ctk.CTkEntry(control_frame, width=50)
        self.hum_entry.insert(0, "35")
        self.hum_entry.pack(side="left", padx=5)
        
        ctk.CTkLabel(control_frame, text="%").pack(side="left", padx=(0, 15))
        
        self.hum_switch = AnimatedSwitch(control_frame, command=self.update_engine)
        self.hum_switch.pack(side="left")

    def create_limits_card(self):
        card = ctk.CTkFrame(self.left_frame, corner_radius=12, border_width=1, border_color="#333")
        card.pack(fill="x", pady=5)
        card.grid_columnconfigure(1, weight=1)
        
        ctk.CTkLabel(card, text="Limits", font=("Urbanist", 16, "bold")).grid(row=0, column=0, padx=20, pady=10, sticky="w")
        
        self.lim_switch = AnimatedSwitch(card, command=self.update_engine)
        self.lim_switch.grid(row=0, column=1, padx=20, sticky="e")
        
        self.lim_entry = ctk.CTkEntry(card, width=80, placeholder_text="1000")
        self.lim_entry.insert(0, "1000")
        self.lim_entry.grid(row=1, column=0, padx=20, pady=10, sticky="w")
        ctk.CTkLabel(card, text="clicks").grid(row=1, column=1, sticky="w")

    def create_double_click_card(self):
        card = ctk.CTkFrame(self.left_frame, corner_radius=12, border_width=1, border_color="#333")
        card.pack(fill="x", pady=5)
        card.grid_columnconfigure(1, weight=1)
        
        ctk.CTkLabel(card, text="Double Click", font=("Urbanist", 16, "bold")).grid(row=0, column=0, padx=20, pady=10, sticky="w")
        
        self.dbl_switch = AnimatedSwitch(card, command=self.update_engine)
        self.dbl_switch.grid(row=0, column=1, padx=20, sticky="e")

    def create_sequence_panel(self):
        self.right_frame = ctk.CTkFrame(self, corner_radius=15, border_width=1, border_color="#222")
        self.right_frame.grid(row=0, column=1, sticky="nsew", padx=10, pady=20)
        
        # Header with Switch
        header = ctk.CTkFrame(self.right_frame, fg_color="transparent")
        header.pack(fill="x", padx=20, pady=20)
        
        ctk.CTkLabel(header, text="Sequence Clicking", font=("Urbanist", 18, "bold")).pack(side="left")
        self.seq_main_switch = AnimatedSwitch(header)
        self.seq_main_switch.pack(side="right")
        
        # Action Button
        self.seq_btn = ctk.CTkButton(self.right_frame, text="Start Picking", fg_color="#333", border_width=1, height=40)
        self.seq_btn.pack(pady=(0, 10), padx=20, fill="x")
        
        # Coordinates List Area
        self.seq_list = ctk.CTkScrollableFrame(self.right_frame, fg_color="transparent")
        self.seq_list.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Mocking the first sequence item you designed
        self.add_sequence_item("1", "-1076", "931", "1")

    def add_sequence_item(self, index, x_val, y_val, clicks):
        item = ctk.CTkFrame(self.seq_list, corner_radius=8, fg_color="#1e1e1e", border_width=1, border_color="#333")
        item.pack(fill="x", pady=5)
        
        ctk.CTkLabel(item, text=index, font=("Arial", 12, "bold"), text_color="#777").pack(side="left", padx=15)
        
        ctk.CTkLabel(item, text="X", text_color="#666").pack(side="left", padx=(5, 2))
        x_entry = ctk.CTkEntry(item, width=55, height=28)
        x_entry.insert(0, x_val)
        x_entry.pack(side="left")
        
        ctk.CTkLabel(item, text="Y", text_color="#666").pack(side="left", padx=(10, 2))
        y_entry = ctk.CTkEntry(item, width=55, height=28)
        y_entry.insert(0, y_val)
        y_entry.pack(side="left")
        
        ctk.CTkLabel(item, text="clicks", text_color="#666").pack(side="left", padx=(10, 2))
        c_entry = ctk.CTkEntry(item, width=45, height=28)
        c_entry.insert(0, clicks)
        c_entry.pack(side="left")
        
        # Trash Button
        del_btn = ctk.CTkButton(item, text="🗑", width=30, height=28, fg_color="transparent", hover_color="#441111", text_color="#aaa")
        del_btn.pack(side="right", padx=10, pady=10)

    # --- LOGIC & BINDINGS ---

    def apply_hotkey(self):
        new_bind = self.hotkey_entry.get().lower()
        try:
            if self.listener:
                self.listener.stop()
            self.listener = keyboard.GlobalHotKeys({new_bind: self.toggle_engine})
            self.listener.start()
            self.hotkey_entry.configure(border_color="#00FF88") # Green border on success
        except Exception as e:
            self.hotkey_entry.configure(border_color="#ff4444") # Red border on failure
            print(f"Hotkey Error: {e}")

    def update_engine(self, _=None):
        try:
            self.engine.cadence_val = float(self.cad_entry.get())
            self.engine.click_limit = int(self.lim_entry.get())
            self.engine.humanize_percent = float(self.hum_entry.get()) # Reads from new entry box
        except: pass
        
        self.engine.cadence_mode = "Per Second" if self.mode_switch.get() == "Second" else "Milliseconds"
        self.engine.humanize_on = self.hum_switch.get()
        self.engine.use_limit = self.lim_switch.get()
        self.engine.double_click = self.dbl_switch.get()

    def toggle_engine(self):
        self.engine.clicking = not self.engine.clicking
        print(f"Clicking Status: {self.engine.clicking}")