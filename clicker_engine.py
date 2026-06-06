import time
import threading
import random
from pynput import mouse, keyboard

class ProEngine:
    def __init__(self):
        self.clicking = False
        self.mouse_controller = mouse.Controller()
        self.keyboard_controller = keyboard.Controller()
        
        # Settings
        self.cadence_val = 14
        self.cadence_mode = "Per Second" 
        self.cadence_type = "Rate"        
        self.humanize_on = False
        self.humanize_percent = 35
        self.target_type = "Mouse"        
        self.target_key = "a"
        
        # --- NEW FEATURES ---
        self.double_click = False
        self.use_limit = False
        self.click_limit = 1000
        self.clicks_done = 0
        
    def start_loop(self):
        threading.Thread(target=self._run, daemon=True).start()

    def _calculate_sleep(self):
        if self.cadence_mode == "Per Second":
            base = 1.0 / max(0.1, self.cadence_val)
        else: 
            base = self.cadence_val / 1000.0
            
        if self.humanize_on:
            offset = base * (self.humanize_percent / 100.0)
            base += random.uniform(-offset, offset)
            
        return max(0.001, base)

    def _run(self):
        while True:
            if self.clicking:
                # Check Limit
                if self.use_limit and self.clicks_done >= self.click_limit:
                    self.clicking = False
                    print("--- Click Limit Reached ---")
                    continue

                # Execute Click
                if self.target_type == "Mouse":
                    clicks = 2 if self.double_click else 1
                    self.mouse_controller.click(mouse.Button.left, clicks)
                else:
                    self.keyboard_controller.press(self.target_key)
                    self.keyboard_controller.release(self.target_key)
                    if self.double_click:
                        time.sleep(0.05) # Tiny pause for double keyboard press
                        self.keyboard_controller.press(self.target_key)
                        self.keyboard_controller.release(self.target_key)
                
                self.clicks_done += 1
                time.sleep(self._calculate_sleep())
            else:
                self.clicks_done = 0 # Reset counter when stopped
                time.sleep(0.1)