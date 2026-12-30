import tkinter as tk
from tkinter import messagebox
from datetime import datetime

APP_BG = "#0f1118"
SIDEBAR_BG = "#171b27"
PANEL_BG = "#1a1f2b"
TEXT = "#e8eaf0"
MUTED = "#9aa3b2"
ACCENT = "#8b7cff"
GREEN = "#70d6a8"


class VinumaApp:
    def __init__(self, root):
        self.root = root
        self.root.title("VINUMA - Personal AI Assistant")
        self.root.geometry("1000x650")
        self.root.minsize(760, 500)
        self.root.configure(bg=APP_BG)

        self.build_layout()
        self.add_message("VINUMA", "Hello! I'm VINUMA. My desktop interface is ready. My online AI connection is not set up yet.")

    def build_layout(self):
        self.sidebar = tk.Frame(self.root, bg=SIDEBAR_BG, width=230)
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)

        tk.Label(self.sidebar, text="VINUMA", bg=SIDEBAR_BG, fg=TEXT,
                 font=("Segoe UI", 23, "bold")).pack(anchor="w", padx=24, pady=(28, 2))
        tk.Label(self.sidebar, text="PERSONAL AI ASSISTANT", bg=SIDEBAR_BG,
                 fg=MUTED, font=("Segoe UI", 8, "bold")).pack(anchor="w", padx=26, pady=(0, 35))

        self.sidebar_button("＋  New conversation", self.new_conversation)
        self.sidebar_button("◷  Conversation history", self.show_history)
        self.sidebar_button("⚙  Settings", self.show_settings)

        status = tk.Frame(self.sidebar, bg="#202838")
        status.pack(side="bottom", fill="x", padx=14, pady=16)
        tk.Label(status, text="●  Interface ready", bg="#202838", fg=GREEN,
                 font=("Segoe UI", 9, "bold")).pack(anchor="w", padx=14, pady=(12, 4))
        tk.Label(status, text="Online AI: not connected yet", bg="#202838", fg=MUTED,
                 font=("Segoe UI", 8)).pack(anchor="w", padx=14, pady=(0, 12))

        main = tk.Frame(self.root, bg=APP_BG)
        main.pack(side="left", fill="both", expand=True)

        header = tk.Frame(main, bg=APP_BG)
        header.pack(fill="x", padx=28, pady=(24, 16))
        tk.Label(header, text="Chat with VINUMA", bg=APP_BG, fg=TEXT,
                 font=("Segoe UI", 19, "bold")).pack(side="left")
        tk.Label(header, text="● READY", bg=APP_BG, fg=GREEN,
                 font=("Segoe UI", 9, "bold")).pack(side="right", pady=8)

        self.chat = tk.Text(main, bg=PANEL_BG, fg=TEXT, insertbackground=TEXT,
                            relief="flat", wrap="word", padx=22, pady=20,
                            font=("Segoe UI", 10), state="disabled")
        self.chat.pack(fill="both", expand=True, padx=22, pady=(0, 14))
        self.chat.tag_configure("name", foreground=ACCENT, font=("Segoe UI", 9, "bold"))
        self.chat.tag_configure("body", foreground=TEXT, spacing3=16)

        composer = tk.Frame(main, bg=APP_BG)
        composer.pack(fill="x", padx=22, pady=(0, 20))
        self.entry = tk.Entry(composer, bg=PANEL_BG, fg=TEXT, insertbackground=TEXT,
                              relief="flat", font=("Segoe UI", 11))
        self.entry.pack(side="left", fill="x", expand=True, ipady=14, padx=(0, 10))
        self.entry.insert(0, "Type a message to VINUMA...")
        self.entry.bind("<FocusIn>", self.clear_placeholder)
        self.entry.bind("<Return>", lambda event: self.send_message())
        tk.Button(composer, text="Send", command=self.send_message, bg=ACCENT,
                  fg="white", activebackground="#7667e8", activeforeground="white",
                  relief="flat", padx=22, pady=10, font=("Segoe UI", 10, "bold"),
                  cursor="hand2").pack(side="right")

    def sidebar_button(self, label, command):
        tk.Button(self.sidebar, text=label, command=command, anchor="w",
                  bg=SIDEBAR_BG, fg="#b8c0cf", activebackground="#252c3b",
                  activeforeground=TEXT, relief="flat", bd=0,
                  font=("Segoe UI", 10), padx=22, pady=13,
                  cursor="hand2").pack(fill="x", padx=8)

    def add_message(self, speaker, message):
        self.chat.configure(state="normal")
        timestamp = datetime.now().strftime("%H:%M")
        self.chat.insert("end", f"{speaker}  ·  {timestamp}\n", "name")
        self.chat.insert("end", message + "\n\n", "body")
        self.chat.configure(state="disabled")
        self.chat.see("end")

    def clear_placeholder(self, _event):
        if self.entry.get() == "Type a message to VINUMA...":
            self.entry.delete(0, "end")

    def send_message(self):
        message = self.entry.get().strip()
        if not message or message == "Type a message to VINUMA...":
            return
        self.entry.delete(0, "end")
        self.add_message("You", message)
        self.add_message("VINUMA", "I'm currently running in interface-only mode. My online AI brain will be connected in a later development step.")

    def new_conversation(self):
        self.chat.configure(state="normal")
        self.chat.delete("1.0", "end")
        self.chat.configure(state="disabled")
        self.add_message("VINUMA", "New conversation started. How can I help?")

    def show_history(self):
        messagebox.showinfo("Conversation history", "Conversation history will be added in a future update.")

    def show_settings(self):
        messagebox.showinfo("Settings", "Voice, AI connection, and personalization settings will be added in future updates.")


if __name__ == "__main__":
    window = tk.Tk()
    app = VinumaApp(window)
    window.mainloop()
