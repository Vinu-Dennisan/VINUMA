"""
VINUMA - First Desktop Interface
This is the first UI prototype. It works offline and does not send messages
to an online AI service yet. Online AI, voice, and memory will be added later.
"""

import tkinter as tk
from tkinter import scrolledtext
from datetime import datetime


class VinumaApp:
    def __init__(self, root):
        self.root = root
        self.root.title("VINUMA - Personal AI Assistant")
        self.root.geometry("1000x680")
        self.root.minsize(760, 520)
        self.root.configure(bg="#10131b")

        self.bg = "#10131b"
        self.panel = "#181e2a"
        self.panel_light = "#202838"
        self.text = "#edf2ff"
        self.muted = "#9aa8bd"
        self.accent = "#8b7cff"
        self.user_color = "#b9aaff"

        self.build_layout()
        self.add_message(
            "VINUMA",
            "Hello! I'm VINUMA, your personal AI assistant. "
            "My desktop interface is ready. My online AI brain and voice "
            "will be connected in later steps.",
        )

    def build_layout(self):
        # Main two-column layout
        self.sidebar = tk.Frame(self.root, bg=self.panel, width=230)
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)

        self.main = tk.Frame(self.root, bg=self.bg)
        self.main.pack(side="right", fill="both", expand=True)

        # Sidebar
        logo = tk.Label(
            self.sidebar, text="VINUMA", bg=self.panel, fg=self.text,
            font=("Segoe UI", 20, "bold")
        )
        logo.pack(anchor="w", padx=22, pady=(28, 4))

        tagline = tk.Label(
            self.sidebar, text="PERSONAL AI ASSISTANT",
            bg=self.panel, fg=self.muted, font=("Segoe UI", 8, "bold")
        )
        tagline.pack(anchor="w", padx=24, pady=(0, 28))

        self.sidebar_button("＋  New conversation", self.new_conversation)
        self.sidebar_button("◷  Conversation history", self.show_history)
        self.sidebar_button("⚙  Settings", self.show_settings)

        status = tk.Frame(self.sidebar, bg=self.panel_light)
        status.pack(side="bottom", fill="x", padx=14, pady=16)

        tk.Label(
            status, text="●  Interface ready", bg=self.panel_light,
            fg="#72d6a0", font=("Segoe UI", 10)
        ).pack(anchor="w", padx=12, pady=(10, 2))
        tk.Label(
            status, text="Online AI: not connected yet",
            bg=self.panel_light, fg=self.muted,
            font=("Segoe UI", 8)
        ).pack(anchor="w", padx=12, pady=(0, 10))

        # Main header
        header = tk.Frame(self.main, bg=self.bg)
        header.pack(fill="x", padx=28, pady=(24, 12))

        tk.Label(
            header, text="Chat with VINUMA", bg=self.bg, fg=self.text,
            font=("Segoe UI", 19, "bold")
        ).pack(side="left")

        tk.Label(
            header, text="●  READY", bg=self.bg, fg="#72d6a0",
            font=("Segoe UI", 9, "bold")
        ).pack(side="right", pady=8)

        # Chat area
        self.chat = scrolledtext.ScrolledText(
            self.main, wrap=tk.WORD, state="disabled",
            bg=self.panel, fg=self.text, insertbackground=self.text,
            relief="flat", borderwidth=0, padx=20, pady=18,
            font=("Segoe UI", 11), spacing1=4, spacing3=10
        )
        self.chat.pack(fill="both", expand=True, padx=28, pady=(4, 14))
        self.chat.tag_config("name", foreground=self.accent,
                             font=("Segoe UI", 10, "bold"))
        self.chat.tag_config("user", foreground=self.user_color,
                             font=("Segoe UI", 10, "bold"))
        self.chat.tag_config("body", foreground=self.text,
                             font=("Segoe UI", 11))

        # Message composer
        composer = tk.Frame(self.main, bg=self.panel_light)
        composer.pack(fill="x", padx=28, pady=(0, 24))

        self.entry = tk.Entry(
            composer, bg=self.panel_light, fg=self.text,
            insertbackground=self.text, relief="flat",
            font=("Segoe UI", 11)
        )
        self.entry.pack(side="left", fill="x", expand=True,
                        padx=(16, 8), pady=16)
        self.entry.insert(0, "Type a message to VINUMA...")
        self.entry.bind("<FocusIn>", self.clear_placeholder)
        self.entry.bind("<Return>", self.send_message)

        send = tk.Button(
            composer, text="Send", command=self.send_message,
            bg=self.accent, fg="white", activebackground="#7566e8",
            activeforeground="white", relief="flat", borderwidth=0,
            font=("Segoe UI", 10, "bold"), padx=20, pady=9, cursor="hand2"
        )
        send.pack(side="right", padx=10, pady=8)

    def sidebar_button(self, label, command):
        button = tk.Button(
            self.sidebar, text=label, command=command,
            anchor="w", bg=self.panel, fg=self.muted,
            activebackground=self.panel_light, activeforeground=self.text,
            relief="flat", borderwidth=0, font=("Segoe UI", 10),
            padx=20, pady=12, cursor="hand2"
        )
        button.pack(fill="x", padx=8, pady=2)

    def clear_placeholder(self, _event):
        if self.entry.get() == "Type a message to VINUMA...":
            self.entry.delete(0, tk.END)

    def add_message(self, speaker, message):
        self.chat.configure(state="normal")
        tag = "user" if speaker == "You" else "name"
        stamp = datetime.now().strftime("%H:%M")
        self.chat.insert(tk.END, f"{speaker}  ·  {stamp}\n", tag)
        self.chat.insert(tk.END, message + "\n\n", "body")
        self.chat.configure(state="disabled")
        self.chat.see(tk.END)

    def send_message(self, _event=None):
        message = self.entry.get().strip()
        if not message or message == "Type a message to VINUMA...":
            return

        self.add_message("You", message)
        self.entry.delete(0, tk.END)

        # Temporary local response. Online AI will replace this in a later step.
        self.add_message(
            "VINUMA",
            "I received your message. My online AI connection is not set up yet. "
            "We'll connect it after testing this desktop interface.",
        )

    def new_conversation(self):
        self.chat.configure(state="normal")
        self.chat.delete("1.0", tk.END)
        self.chat.configure(state="disabled")
        self.add_message("VINUMA", "New conversation started. How can I help?")

    def show_history(self):
        self.add_message(
            "VINUMA",
            "Conversation history is planned for a future development step.",
        )

    def show_settings(self):
        self.add_message(
            "VINUMA",
            "Settings will be added in a future development step.",
        )


def main():
    root = tk.Tk()
    VinumaApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
