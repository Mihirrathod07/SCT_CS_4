#!/usr/bin/env python3
import tkinter as tk
from tkinter import filedialog, messagebox
import time
import json
import os

class TypingLoggerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Typing Logger (Consent-based)")
        self.log = []
        self.logging = False
        self.create_widgets()

    def create_widgets(self):
        # Instruction label
        instr = ("This is a consent-based typing logger for educational/demo use.\n"
                 "Click 'Start Logging', type inside the box below, then click 'Stop Logging' to save.")
        self.label = tk.Label(self.root, text=instr, justify='left')
        self.label.pack(padx=10, pady=(10,0))

        # Buttons
        btn_frame = tk.Frame(self.root)
        btn_frame.pack(padx=10, pady=8, anchor='w')

        self.start_btn = tk.Button(btn_frame, text="Start Logging", command=self.start_logging)
        self.start_btn.grid(row=0, column=0, padx=(0,8))

        self.stop_btn = tk.Button(btn_frame, text="Stop Logging", command=self.stop_logging, state='disabled')
        self.stop_btn.grid(row=0, column=1, padx=(0,8))

        self.save_btn = tk.Button(btn_frame, text="Save Log", command=self.save_log, state='disabled')
        self.save_btn.grid(row=0, column=2, padx=(0,8))

        self.clear_btn = tk.Button(btn_frame, text="Clear Log", command=self.clear_log)
        self.clear_btn.grid(row=0, column=3)

        # Text area where user types (only here events are captured)
        self.text = tk.Text(self.root, width=80, height=15, wrap='word')
        self.text.pack(padx=10, pady=(0,10))
        # Bind key events on the text widget
        self.text.bind("<Key>", self.on_key)

        # Log preview (small)
        self.preview_label = tk.Label(self.root, text="Log preview (most recent 10 events):")
        self.preview_label.pack(anchor='w', padx=10)
        self.preview = tk.Text(self.root, width=80, height=8, wrap='word', state='disabled')
        self.preview.pack(padx=10, pady=(0,10))

    def start_logging(self):
        if not self.logging:
            if messagebox.askyesno("Consent", "Do you consent to logging keys typed inside this application window?"):
                self.logging = True
                self.log = []
                self.start_btn.config(state='disabled')
                self.stop_btn.config(state='normal')
                self.save_btn.config(state='disabled')
                self.text.focus_set()
                self.append_preview("Logging started at: " + time.ctime())
            else:
                self.append_preview("Logging not started: consent denied.")
        else:
            self.append_preview("Already logging.")

    def stop_logging(self):
        if self.logging:
            self.logging = False
            self.start_btn.config(state='normal')
            self.stop_btn.config(state='disabled')
            self.save_btn.config(state='normal')
            self.append_preview("Logging stopped at: " + time.ctime())
        else:
            self.append_preview("Not currently logging.")

    def clear_log(self):
        self.log = []
        self.append_preview("Log cleared.")
        # clear preview text widget
        self.preview.config(state='normal')
        self.preview.delete('1.0', tk.END)
        self.preview.config(state='disabled')

    def on_key(self, event):
        # Only record when logging is active
        if not self.logging:
            return
        # event.keysym is user-friendly (e.g., 'a', 'Return', 'BackSpace')
        entry = {
            "time": time.time(),
            "timestr": time.ctime(),
            "keysym": event.keysym,
            "char": event.char,  # may be empty for special keys
            "state": event.state  # modifier mask
        }
        self.log.append(entry)
        # update preview (keep last 10)
        self.update_preview()

    def update_preview(self):
        last = self.log[-10:]
        lines = []
        for e in last:
            ch = e["char"] if e["char"] else f"<{e['keysym']}>"
            lines.append(f"{e['timestr']}  {ch}")
        text = "\n".join(lines)
        self.preview.config(state='normal')
        self.preview.delete('1.0', tk.END)
        self.preview.insert(tk.END, text)
        self.preview.config(state='disabled')

    def append_preview(self, msg):
        self.preview.config(state='normal')
        prev = self.preview.get('1.0', tk.END).strip()
        new = (prev + "\n" + msg) if prev else msg
        self.preview.delete('1.0', tk.END)
        self.preview.insert(tk.END, new)
        self.preview.config(state='disabled')

    def save_log(self):
        if not self.log:
            messagebox.showinfo("No Data", "No events to save.")
            return
        # Ask for filename
        default_name = f"typing_log_{int(time.time())}.json"
        path = filedialog.asksaveasfilename(defaultextension=".json",
                                            initialfile=default_name,
                                            filetypes=[("JSON files","*.json"),("All files","*.*")])
        if not path:
            return
        try:
            with open(path, 'w', encoding='utf-8') as fh:
                json.dump(self.log, fh, ensure_ascii=False, indent=2)
            messagebox.showinfo("Saved", f"Log saved to: {os.path.abspath(path)}")
            self.append_preview(f"Log saved: {path}")
            self.save_btn.config(state='disabled')
        except Exception as e:
            messagebox.showerror("Error", f"Could not save file: {e}")

def main():
    root = tk.Tk()
    app = TypingLoggerApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()
