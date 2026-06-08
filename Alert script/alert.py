import serial
import serial.tools.list_ports
import tkinter as tk
from tkinter import messagebox
import threading
import time

class ArduinoMonitorApp:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("System Status")
        
        # 1. Setup Status Window (Top Right)
        window_w, window_h = 250, 150 # Increased height for new button
        scr_w = self.root.winfo_screenwidth()
        self.root.geometry(f"{window_w}x{window_h}+{scr_w - window_w - 10}+40")
        self.root.attributes("-topmost", True)
        self.root.resizable(False, False)

        # State variables
        self.ser = None
        self.is_connected = False
        self.alerts_enabled = True # The toggle state

        # UI Elements
        self.status_label = tk.Label(self.root, text="Arduino: Searching...", font=("Arial", 10, "bold"), fg="orange")
        self.status_label.pack(pady=5)

        # Toggle Button (Enable/Disable Alerts)
        self.toggle_btn = tk.Button(self.root, text="ALERTS: ENABLED", command=self.toggle_alerts, 
                                   bg="#4CAF50", fg="white", width=20, font=("Arial", 9, "bold"))
        self.toggle_btn.pack(pady=5)

        # Calibrate Button
        self.calib_btn = tk.Button(self.root, text="CALIBRATE SYSTEM", command=self.reboot_arduino, 
                                  bg="#e1e1e1", width=20)
        self.calib_btn.pack(pady=5)

        # Start the background listener thread
        self.listener_thread = threading.Thread(target=self.monitor_serial, daemon=True)
        self.listener_thread.start()

        self.root.mainloop()

    def toggle_alerts(self):
        """Switches the alert gate on or off."""
        self.alerts_enabled = not self.alerts_enabled
        if self.alerts_enabled:
            self.toggle_btn.config(text="ALERTS: ENABLED", bg="#4CAF50")
        else:
            self.toggle_btn.config(text="ALERTS: DISABLED", bg="#F44336")

    def find_arduino(self):
        ports = serial.tools.list_ports.comports()
        for p in ports:
            if "Arduino" in p.description or "USB-SERIAL" in p.description:
                return p.device
        return None

    def reboot_arduino(self):
        if self.ser and self.ser.is_open:
            self.ser.setDTR(False)
            time.sleep(0.1)
            self.ser.setDTR(True)
        else:
            messagebox.showwarning("Connection", "Cannot calibrate: Arduino not connected.")

    def trigger_alert(self):
        """Only called if alerts_enabled is True."""
        alert = tk.Toplevel(self.root)
        alert.title("CRITICAL ALERT")
        alert.attributes("-topmost", True)
        alert.geometry("800x400")
        alert.configure(bg="red")
        
        alert.update_idletasks()
        x = (alert.winfo_screenwidth() // 2) - 400
        y = (alert.winfo_screenheight() // 2) - 200
        alert.geometry(f"800x400+{x}+{y}")

        tk.Label(alert, text="⚠️ JOINT DETECTED ⚠️", font=("Arial", 35, "bold"), bg="red", fg="white").pack(pady=60)
        tk.Button(alert, text="DISMISS", font=("Arial", 20), command=alert.destroy, width=15).pack(pady=20)
        
        alert.focus_force()

    def monitor_serial(self):
        while True:
            if not self.is_connected:
                port = self.find_arduino()
                if port:
                    try:
                        self.ser = serial.Serial(port, 115200, timeout=1)
                        self.is_connected = True
                        self.status_label.config(text="Arduino: CONNECTED", fg="green")
                        time.sleep(2)
                    except:
                        self.is_connected = False
                else:
                    self.status_label.config(text="Arduino: DISCONNECTED", fg="red")
            
            else:
                try:
                    if self.ser.in_waiting > 0:
                        line = self.ser.readline().decode('utf-8', errors='ignore').strip()
                        if line == "CRITICAL_TRIGGER":
                            # Check the toggle state before showing the popup
                            if self.alerts_enabled:
                                self.root.after(0, self.trigger_alert)
                            else:
                                print("Alert blocked: System is disabled.")
                except:
                    self.is_connected = False
                    if self.ser: self.ser.close()
            
            time.sleep(0.1)

if __name__ == "__main__":
    ArduinoMonitorApp()