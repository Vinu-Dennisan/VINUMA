import tkinter as tk
from tkinter import messagebox
from datetime import datetime
import threading
import json
import re
import os
from pathlib import Path
from openai import OpenAI, APIConnectionError, APITimeoutError, APIStatusError

APP_BG = "#0f1118"
SIDEBAR_BG = "#171b27"
PANEL_BG = "#1a1f2b"
TEXT = "#e8eaf0"
MUTED = "#9aa3b2"
ACCENT = "#8b7cff"
GREEN = "#70d6a8"

MEMORY_FILE = Path(__file__).with_name("maxima_memory.json")
OLLAMA_MODEL = os.environ.get("MAXIMA_OLLAMA_MODEL", "qwen2.5:0.5b").strip()
if not OLLAMA_MODEL:
    OLLAMA_MODEL = "qwen2.5:0.5b"


class MaximaApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Maxima - Personal AI Assistant")
        self.root.geometry("1000x650")
        self.root.minsize(760, 500)
        self.root.configure(bg=APP_BG)

        self.conversation = []
        self.is_waiting = False
        self.conversation_id = 0
        self.active_request = 0
        self.memory = self.load_memory()

        self.build_layout()
        self.add_message(
            "Maxima",
            "Hello! I'm Maxima. I'm ready to assist you. "
            "I can save simple facts in my local memory."
        )

    def load_memory(self):
        try:
            if MEMORY_FILE.exists():
                with MEMORY_FILE.open("r", encoding="utf-8") as file:
                    data = json.load(file)
                if isinstance(data, dict):
                    return data
        except (OSError, json.JSONDecodeError):
            pass
        return {"facts": {}, "notes": []}

    def save_memory(self):
        try:
            with MEMORY_FILE.open("w", encoding="utf-8") as file:
                json.dump(self.memory, file, ensure_ascii=False, indent=2)
        except OSError as error:
            self.add_message("Maxima", f"I couldn't save local memory: {error}")

    def remember_user_fact(self, message):
        text = message.strip()

        patterns = [
            (r"\bmy favourite name is\s+(.+)", "favourite name"),
            (r"\bmy favorite name is\s+(.+)", "favourite name"),
            (r"\bremember this code word:\s*(.+)", "code word"),
            (r"\bremember my code word is\s+(.+)", "code word"),
            (r"\bmy code word is\s+(.+)", "code word"),
        ]

        for pattern, key in patterns:
            match = re.search(pattern, text, flags=re.IGNORECASE)
            if match:
                value = match.group(1).strip().rstrip(".!?")
                if value:
                    self.memory.setdefault("facts", {})[key] = value
                    self.save_memory()
                    return key, value

        generic = re.match(
            r"^(?:please\s+)?remember that\s+(.+)$",
            text,
            flags=re.IGNORECASE
        )
        if generic:
            note = generic.group(1).strip().rstrip(".!?")
            if note:
                self.memory.setdefault("notes", []).append(note)
                self.save_memory()
                return "note", note

        return None

    def find_memory_answer(self, message):
        question = message.lower()
        facts = self.memory.get("facts", {})

        if "code word" in question or "codeword" in question:
            value = facts.get("code word")
            if value:
                return f"Your saved code word is {value}."

        if "favourite name" in question or "favorite name" in question:
            value = facts.get("favourite name")
            if value:
                return f"You told me your favourite name is {value}."

        if "what do you remember" in question or "show my memory" in question:
            items = [f"{key}: {value}" for key, value in facts.items()]
            items.extend(self.memory.get("notes", []))
            if items:
                return "Here is what I have saved:\n" + "\n".join(items)
            return "I don't have any saved facts yet."

        return None

    def build_layout(self):
        self.sidebar = tk.Frame(self.root, bg=SIDEBAR_BG, width=230)
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)

        tk.Label(
            self.sidebar, text="MAXIMA", bg=SIDEBAR_BG, fg=TEXT,
            font=("Segoe UI", 23, "bold")
        ).pack(anchor="w", padx=24, pady=(28, 2))

        tk.Label(
            self.sidebar, text="PERSONAL AI ASSISTANT",
            bg=SIDEBAR_BG, fg=MUTED,
            font=("Segoe UI", 8, "bold")
        ).pack(anchor="w", padx=26, pady=(0, 35))

        self.sidebar_button("＋  New conversation", self.new_conversation)
        self.sidebar_button("◷  Conversation history", self.show_history)
        self.sidebar_button("⚙  Settings", self.show_settings)

        status = tk.Frame(self.sidebar, bg="#202838")
        status.pack(side="bottom", fill="x", padx=14, pady=16)

        tk.Label(
            status, text="●  Local AI ready", bg="#202838", fg=GREEN,
            font=("Segoe UI", 9, "bold")
        ).pack(anchor="w", padx=14, pady=(12, 4))

        tk.Label(
            status, text="Local memory enabled", bg="#202838", fg=MUTED,
            font=("Segoe UI", 8)
        ).pack(anchor="w", padx=14, pady=(0, 12))

        main = tk.Frame(self.root, bg=APP_BG)
        main.pack(side="left", fill="both", expand=True)

        header = tk.Frame(main, bg=APP_BG)
        header.pack(fill="x", padx=28, pady=(24, 16))

        tk.Label(
            header, text="Chat with Maxima", bg=APP_BG, fg=TEXT,
            font=("Segoe UI", 19, "bold")
        ).pack(side="left")

        tk.Label(
            header, text="● READY", bg=APP_BG, fg=GREEN,
            font=("Segoe UI", 9, "bold")
        ).pack(side="right", pady=8)

        self.chat = tk.Text(
            main, bg=PANEL_BG, fg=TEXT, insertbackground=TEXT,
            relief="flat", wrap="word", padx=22, pady=20,
            font=("Segoe UI", 10), state="disabled"
        )
        self.chat.pack(fill="both", expand=True, padx=22, pady=(0, 14))
        self.chat.tag_configure(
            "name", foreground=ACCENT, font=("Segoe UI", 9, "bold")
        )
        self.chat.tag_configure("body", foreground=TEXT, spacing3=16)

        composer = tk.Frame(main, bg=APP_BG)
        composer.pack(fill="x", padx=22, pady=(0, 20))

        self.entry = tk.Entry(
            composer, bg=PANEL_BG, fg=TEXT, insertbackground=TEXT,
            relief="flat", font=("Segoe UI", 11)
        )
        self.entry.pack(
            side="left", fill="x", expand=True, ipady=14, padx=(0, 10)
        )
        self.entry.insert(0, "Type a message to Maxima...")
        self.entry.bind("<FocusIn>", self.clear_placeholder)
        self.entry.bind("<Return>", lambda event: self.send_message())

        self.send_button = tk.Button(
            composer, text="Send", command=self.send_message,
            bg=ACCENT, fg="white", activebackground="#7667e8",
            activeforeground="white", relief="flat", padx=22, pady=10,
            font=("Segoe UI", 10, "bold"), cursor="hand2"
        )
        self.send_button.pack(side="right")

    def sidebar_button(self, label, command):
        tk.Button(
            self.sidebar, text=label, command=command, anchor="w",
            bg=SIDEBAR_BG, fg="#b8c0cf", activebackground="#252c3b",
            activeforeground=TEXT, relief="flat", bd=0,
            font=("Segoe UI", 10), padx=22, pady=13,
            cursor="hand2"
        ).pack(fill="x", padx=8)

    def add_message(self, speaker, message):
        self.chat.configure(state="normal")
        timestamp = datetime.now().strftime("%H:%M")
        self.chat.insert("end", f"{speaker}  ·  {timestamp}\n", "name")
        self.chat.insert("end", message + "\n\n", "body")
        self.chat.configure(state="disabled")
        self.chat.see("end")

    def clear_placeholder(self, _event):
        if self.entry.get() == "Type a message to Maxima...":
            self.entry.delete(0, "end")

    def send_message(self):
        if self.is_waiting:
            return

        message = self.entry.get().strip()
        if not message or message == "Type a message to Maxima...":
            return

        self.entry.delete(0, "end")
        self.add_message("You", message)

        remembered = self.remember_user_fact(message)
        if remembered:
            kind, value = remembered
            if kind == "note":
                reply = f"I've saved that note in my local memory: {value}"
            else:
                reply = f"I've saved your {kind}: {value}"
            self.add_message("Maxima", reply)
            self.conversation.extend([
                {"role": "user", "content": message},
                {"role": "assistant", "content": reply}
            ])
            return

        saved_answer = self.find_memory_answer(message)
        if saved_answer:
            self.add_message("Maxima", saved_answer)
            self.conversation.extend([
                {"role": "user", "content": message},
                {"role": "assistant", "content": saved_answer}
            ])
            return

        self.conversation.append({"role": "user", "content": message})
        self.add_message("Maxima", "Thinking...")
        self.is_waiting = True
        self.send_button.configure(state="disabled")

        self.active_request += 1
        request_id = self.active_request
        current_conversation_id = self.conversation_id

        messages = [{
            "role": "system",
            "content": (
                "You are Maxima, a helpful personal AI assistant. "
                "Be friendly, clear and useful. Use the conversation "
                "history and saved facts below when answering. "
                "Saved facts: " + json.dumps(
                    self.memory, ensure_ascii=False
                )
            )
        }] + self.conversation.copy()

        threading.Thread(
            target=self.get_ai_response,
            args=(messages, current_conversation_id, request_id),
            daemon=True
        ).start()

    def get_ai_response(self, messages, conversation_id, request_id):
        try:
            client = OpenAI(
                base_url="http://localhost:11434/v1",
                api_key="ollama"
            )
            response = client.chat.completions.create(
                model=OLLAMA_MODEL,
                messages=messages
            )
            answer = response.choices[0].message.content
            success = True
        except APIConnectionError:
            answer = (
                "I couldn't connect to Ollama at http://localhost:11434. "
                "Make sure Ollama is installed and running, then try again."
            )
            success = False
        except APITimeoutError:
            answer = (
                "Ollama took too long to respond. Check that the model is "
                "available and that your computer has enough memory, then try again."
            )
            success = False
        except APIStatusError as error:
            if error.status_code == 404:
                answer = (
                    f"Ollama could not find the model '{OLLAMA_MODEL}'. "
                    f"In PowerShell, run: ollama pull {OLLAMA_MODEL}"
                )
            else:
                answer = (
                    f"Ollama returned an error (HTTP {error.status_code}). "
                    "Check that Ollama is running and try again."
                )
            success = False
        except Exception:
            answer = (
                "Maxima couldn't get a response from Ollama. Check that "
                "Ollama is running and the configured model is available, "
                "then try again."
            )
            success = False

        self.root.after(
            0,
            lambda: self.finish_response(
                answer, success, conversation_id, request_id
            )
        )

    def finish_response(self, answer, success, conversation_id, request_id):
        if (
            conversation_id != self.conversation_id
            or request_id != self.active_request
        ):
            return

        self.add_message("Maxima", answer)

        if success:
            self.conversation.append({
                "role": "assistant",
                "content": answer
            })

        self.is_waiting = False
        self.send_button.configure(state="normal")

    def new_conversation(self):
        self.conversation_id += 1
        self.active_request += 1
        self.is_waiting = False
        self.send_button.configure(state="normal")
        self.conversation = []

        self.chat.configure(state="normal")
        self.chat.delete("1.0", "end")
        self.chat.configure(state="disabled")
        self.add_message(
            "Maxima",
            "New conversation started. Chat context cleared. "
            "Your saved local memory is still available."
        )

    def show_history(self):
        messagebox.showinfo(
            "Conversation history",
            "Full conversation history will be added in a future update."
        )

    def show_settings(self):
        messagebox.showinfo(
            "Settings",
            "Voice, AI connection, and personalization settings "
            "will be added in future updates."
        )


if __name__ == "__main__":
    window = tk.Tk()
    app = MaximaApp(window)
    window.mainloop()
