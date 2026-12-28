import tkinter as tk
from tkinter import filedialog, messagebox
from datetime import datetime
import threading
import json
import re
import os
import base64
import queue
import subprocess
import time
import math
import random
from collections import deque
from pathlib import Path
from openai import OpenAI, APIConnectionError, APITimeoutError, APIStatusError
from maxima_core.plugins import PluginManager, PluginError

APP_BG = "#070D18"
SIDEBAR_BG = "#0A1221"
PANEL_BG = "#101C30"
PANEL_RAISED = "#14233B"
TEXT = "#EAF4FF"
MUTED = "#8296B2"
ACCENT = "#2583FF"
CYAN = "#35D8F2"
GREEN = "#42E6B5"
USER_BUBBLE = "#0C3045"
ASSISTANT_BUBBLE = "#101F35"
BORDER = "#1B3555"

MEMORY_FILE = Path(__file__).with_name("maxima_memory.json")
OLLAMA_MODEL = os.environ.get("VINUMA_OLLAMA_MODEL", "qwen2.5:0.5b").strip()
if not OLLAMA_MODEL:
    OLLAMA_MODEL = "qwen2.5:0.5b"

AVATAR_FILE = os.environ.get("VINUMA_AVATAR_FILE", "").strip()

try:
    SPEECH_RATE = int(os.environ.get("VINUMA_SPEECH_RATE", "2"))
except ValueError:
    SPEECH_RATE = 2
SPEECH_RATE = max(-10, min(10, SPEECH_RATE))


class VinumaApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Vinuma - Personal AI Assistant")
        self.root.geometry("1180x760")
        self.root.minsize(900, 620)
        self.root.configure(bg=APP_BG)

        self.conversation = []
        self.is_waiting = False
        self.conversation_id = 0
        self.active_request = 0
        self.speech_muted = False
        self.speech_is_active = False
        self.speech_error_reported = False
        self.speech_commands = queue.Queue()
        self.ui_updates = queue.Queue()
        self.speech_process = None
        self.speech_process_lock = threading.Lock()
        self.microphone_commands = queue.Queue()
        self.microphone_process = None
        self.microphone_active = False
        self.microphone_starting = False
        self.microphone_level = 0.0
        self.speech_energy = 0.0
        self.flow_state = "IDLE"
        self.flow_after_id = None
        self.flow_ring_items = []
        self.flow_particles = []
        self.active_cancel_event = None
        self.streaming_body_start = None
        self.streaming_has_text = False
        self.streaming_body_label = None
        self.streaming_body_text = ""
        self.pending_attachment = None
        self.message_body_labels = []
        self.ai_status = "Ready"
        self.status_label = None
        self.status_dot = None
        self.memory = self.load_memory()\n        self.plugin_manager = PluginManager()
        self.avatar_image = None

        self.speech_thread = threading.Thread(
            target=self.speech_worker, daemon=True
        )
        self.speech_thread.start()
        self.microphone_thread = threading.Thread(
            target=self.microphone_worker, daemon=True
        )
        self.microphone_thread.start()

        self.build_layout()
        self.root.after(16, self.process_ui_updates)
        self.flow_after_id = self.root.after(33, self.animate_neural_flow)
        self.add_message(
            "Vinuma",
            "Hi, I'm Vinuma - your warm and friendly AI companion. "
            "We can chat, solve problems, and make plans together. "
            "You can also ask me to save important facts in my local memory."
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
            self.add_message("Vinuma", f"I couldn't save local memory: {error}")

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
        self.shell = tk.Frame(self.root, bg=APP_BG)
        self.shell.pack(fill="both", expand=True)

        self.sidebar = tk.Frame(self.shell, bg=SIDEBAR_BG, width=194)
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)

        brand = tk.Frame(self.sidebar, bg=SIDEBAR_BG)
        brand.pack(fill="x", padx=17, pady=(19, 24))
        mark = tk.Label(
            brand, text="V", bg=ACCENT, fg="white",
            font=("Segoe UI", 16, "bold"), width=2, height=1
        )
        mark.pack(side="left", padx=(0, 12))
        brand_text = tk.Frame(brand, bg=SIDEBAR_BG)
        brand_text.pack(side="left")
        tk.Label(
            brand_text, text="VINUMA", bg=SIDEBAR_BG, fg=TEXT,
            font=("Segoe UI", 17, "bold")
        ).pack(anchor="w")
        tk.Label(
            brand_text, text="PERSONAL AI", bg=SIDEBAR_BG, fg=CYAN,
            font=("Segoe UI", 8, "bold")
        ).pack(anchor="w", pady=(1, 0))

        tk.Label(
            self.sidebar, text="NAVIGATION", bg=SIDEBAR_BG, fg=MUTED,
            font=("Segoe UI", 8, "bold")
        ).pack(anchor="w", padx=19, pady=(0, 8))
        self.sidebar_button("⌂   Home", self.show_home)
        self.sidebar_button("◉   Chat", self.focus_chat)
        self.sidebar_button("◇   Memory", self.show_memory)
        self.sidebar_button("▦   Tools", self.show_tools)
        self.sidebar_button("⚙   Settings", self.show_settings)
        self.sidebar_button("ⓘ   About", self.show_about)

        tk.Frame(self.sidebar, bg=BORDER, height=1).pack(
            fill="x", padx=17, pady=(17, 13)
        )
        self.sidebar_button("＋   New Chat", self.new_conversation)
        self.sidebar_button("◷   Chat History", self.show_history)

        sidebar_footer = tk.Frame(
            self.sidebar, bg=PANEL_BG, highlightbackground=BORDER,
            highlightthickness=1
        )
        sidebar_footer.pack(side="bottom", fill="x", padx=14, pady=16)
        tk.Label(
            sidebar_footer, text="LOCAL MODEL", bg=PANEL_BG, fg=MUTED,
            font=("Segoe UI", 8, "bold")
        ).pack(anchor="w", padx=13, pady=(12, 4))
        tk.Label(
            sidebar_footer, text=OLLAMA_MODEL, bg=PANEL_BG, fg=CYAN,
            font=("Segoe UI", 8, "bold"), wraplength=154, justify="left"
        ).pack(anchor="w", padx=13)
        tk.Label(
            sidebar_footer, text="Local memory enabled", bg=PANEL_BG,
            fg=GREEN, font=("Segoe UI", 8)
        ).pack(anchor="w", padx=13, pady=(8, 12))

        self.main = tk.Frame(self.shell, bg=APP_BG)
        self.main.pack(side="left", fill="both", expand=True)

        header = tk.Frame(self.main, bg=APP_BG)
        header.pack(fill="x", padx=22, pady=(13, 10))
        heading = tk.Frame(header, bg=APP_BG)
        heading.pack(side="left", anchor="w")
        tk.Label(
            heading, text="VINUMA  /  PERSONAL AI ASSISTANT",
            bg=APP_BG, fg=CYAN, font=("Segoe UI", 8, "bold")
        ).pack(anchor="w", pady=(0, 3))
        tk.Label(
            heading, text="Neural workspace", bg=APP_BG, fg=TEXT,
            font=("Segoe UI", 17, "bold")
        ).pack(anchor="w")

        header_actions = tk.Frame(header, bg=APP_BG)
        header_actions.pack(side="right", anchor="center")
        self.status_chip = tk.Frame(
            header_actions, bg=PANEL_BG, highlightbackground=BORDER,
            highlightthickness=1
        )
        self.status_chip.pack(side="left", padx=(0, 8))
        self.status_dot = tk.Canvas(
            self.status_chip, width=12, height=12, bg=PANEL_BG,
            highlightthickness=0, bd=0
        )
        self.status_dot.create_oval(
            2, 2, 10, 10, fill=GREEN, outline=GREEN, tags="indicator"
        )
        self.status_dot.pack(side="left", padx=(10, 5), pady=7)
        self.status_label = tk.Label(
            self.status_chip, text="Ready", bg=PANEL_BG, fg=GREEN,
            font=("Segoe UI", 9, "bold")
        )
        self.status_label.pack(side="left", padx=(0, 10), pady=7)
        self.sidebar_button_in_header = tk.Button(
            header_actions, text="⚙  Settings", command=self.show_settings,
            bg=PANEL_BG, fg=TEXT, activebackground=PANEL_RAISED,
            activeforeground=CYAN, relief="flat", bd=0,
            padx=12, pady=8, font=("Segoe UI", 9, "bold"), cursor="hand2"
        )
        self.sidebar_button_in_header.pack(side="left")

        self.footer = tk.Frame(self.main, bg=APP_BG)
        self.footer.pack(side="bottom", fill="x", padx=17, pady=(0, 8))
        self.footer_wave = tk.Canvas(
            self.footer, height=30, bg=APP_BG, highlightthickness=0, bd=0
        )
        self.footer_wave.pack(side="left", fill="x", expand=True)
        self.footer_wave_items = [
            self.footer_wave.create_line(
                0, 0, 0, 0, fill=CYAN if index % 3 == 0 else ACCENT,
                width=2, capstyle="round"
            )
            for index in range(25)
        ]
        self.footer_wave.bind("<Configure>", self.draw_footer_waveform)
        self.footer_status = tk.Label(
            self.footer, text="LOCAL SYSTEM  •  READY", bg=APP_BG,
            fg=MUTED, font=("Segoe UI", 8, "bold")
        )
        self.footer_status.pack(side="right", padx=(12, 2))

        body = tk.Frame(self.main, bg=APP_BG)
        body.pack(fill="both", expand=True, padx=16, pady=(0, 8))
        self.center_column = tk.Frame(body, bg=APP_BG)
        self.center_column.pack(side="left", fill="both", expand=True)
        self.right_column = tk.Frame(body, bg=APP_BG, width=218)
        self.right_column.pack(side="right", fill="y", padx=(12, 0))
        self.right_column.pack_propagate(False)

        flow_panel = tk.Frame(
            self.center_column, bg=PANEL_BG,
            highlightbackground="#174B78", highlightthickness=1
        )
        flow_panel.pack(fill="x", pady=(0, 8))
        flow_heading = tk.Frame(flow_panel, bg=PANEL_BG)
        flow_heading.pack(fill="x", padx=14, pady=(9, 0))
        tk.Label(
            flow_heading, text="NEURAL FLOW", bg=PANEL_BG, fg=TEXT,
            font=("Segoe UI", 9, "bold")
        ).pack(side="left")
        tk.Label(
            flow_heading, text="REAL-TIME CORE", bg=PANEL_BG, fg=CYAN,
            font=("Segoe UI", 7, "bold")
        ).pack(side="right")
        self.flow_canvas = tk.Canvas(
            flow_panel, height=208, bg=PANEL_BG,
            highlightthickness=0, bd=0
        )
        self.flow_canvas.pack(fill="x", padx=4, pady=(0, 5))
        self.flow_canvas.bind("<Configure>", self.resize_neural_flow)
        self.create_neural_flow_scene()

        chat_panel = tk.Frame(
            self.center_column, bg=PANEL_BG,
            highlightbackground=BORDER, highlightthickness=1
        )
        chat_panel.pack(fill="both", expand=True)
        chat_title = tk.Frame(chat_panel, bg=PANEL_BG)
        chat_title.pack(fill="x", padx=13, pady=(8, 0))
        tk.Label(
            chat_title, text="CONVERSATION", bg=PANEL_BG, fg=MUTED,
            font=("Segoe UI", 8, "bold")
        ).pack(side="left")
        self.chat_area = tk.Frame(chat_panel, bg=APP_BG)
        self.chat_area.pack(fill="both", expand=True, padx=8, pady=8)
        self.chat_canvas = tk.Canvas(
            self.chat_area, bg=APP_BG, highlightthickness=0, bd=0
        )
        self.chat_canvas.pack(side="left", fill="both", expand=True)
        self.chat_scrollbar = tk.Scrollbar(
            self.chat_area, orient="vertical", command=self.chat_canvas.yview,
            bg=SIDEBAR_BG, troughcolor=APP_BG, activebackground=ACCENT,
            relief="flat", bd=0, width=9
        )
        self.chat_scrollbar.pack(side="right", fill="y", padx=(8, 0))
        self.chat_canvas.configure(yscrollcommand=self.chat_scrollbar.set)
        self.chat_container = tk.Frame(self.chat_canvas, bg=APP_BG)
        self.chat_window = self.chat_canvas.create_window(
            (0, 0), window=self.chat_container, anchor="nw"
        )
        self.chat_container.bind(
            "<Configure>",
            lambda _event: self.chat_canvas.configure(
                scrollregion=self.chat_canvas.bbox("all")
            )
        )
        self.chat_canvas.bind("<Configure>", self.resize_chat_canvas)

        self.build_status_panel()

        composer_outer = tk.Frame(self.main, bg=APP_BG)
        composer_outer.pack(side="bottom", fill="x", padx=16, pady=(0, 7))
        self.composer = tk.Frame(
            composer_outer, bg=PANEL_BG, highlightbackground=BORDER,
            highlightthickness=1
        )
        self.composer.pack(fill="x")
        compose_top = tk.Frame(self.composer, bg=PANEL_BG)
        compose_top.pack(fill="x", padx=13, pady=(8, 4))
        tk.Label(
            compose_top, text="MESSAGE MAXIMA", bg=PANEL_BG, fg=MUTED,
            font=("Segoe UI", 8, "bold")
        ).pack(side="left")
        self.attachment_label = tk.Label(
            compose_top, text="", bg=PANEL_BG, fg=CYAN,
            font=("Segoe UI", 8)
        )
        self.attachment_label.pack(side="left", padx=(9, 0))

        compose_bottom = tk.Frame(self.composer, bg=PANEL_BG)
        compose_bottom.pack(fill="x", padx=9, pady=(0, 8))
        self.attach_button = tk.Button(
            compose_bottom, text="＋", command=self.attach_text_file,
            bg=PANEL_RAISED, fg=CYAN, activebackground="#203B5E",
            activeforeground="white", relief="flat", bd=0,
            padx=11, pady=8, font=("Segoe UI", 13, "bold"), cursor="hand2"
        )
        self.attach_button.pack(side="left", padx=(0, 7))
        input_surface = tk.Frame(compose_bottom, bg=PANEL_RAISED)
        input_surface.pack(side="left", fill="x", expand=True, padx=(0, 9))
        self.entry = tk.Entry(
            input_surface, bg=PANEL_RAISED, fg=TEXT,
            insertbackground=CYAN, relief="flat", bd=0,
            font=("Segoe UI", 11)
        )
        self.entry.pack(fill="x", padx=14, pady=12, ipady=3)
        self.entry.insert(0, "Type a message to Vinuma...")
        self.entry.bind("<FocusIn>", self.clear_placeholder)
        self.entry.bind("<Return>", lambda event: self.send_message())

        self.send_button = tk.Button(
            compose_bottom, text="Send  ➤", command=self.send_message,
            bg=ACCENT, fg="white", activebackground="#1767D2",
            activeforeground="white", relief="flat", bd=0,
            padx=20, pady=12, font=("Segoe UI", 10, "bold"),
            cursor="hand2"
        )
        self.send_button.pack(side="right")

    def build_status_panel(self):
        status_card = tk.Frame(
            self.right_column, bg=PANEL_BG,
            highlightbackground=BORDER, highlightthickness=1
        )
        status_card.pack(fill="x", pady=(0, 8))
        tk.Label(
            status_card, text="SYSTEM STATUS", bg=PANEL_BG, fg=TEXT,
            font=("Segoe UI", 9, "bold")
        ).pack(anchor="w", padx=13, pady=(11, 8))
        self.system_indicators = {}
        for key, label, value, color in (
            ("ollama", "AI MODEL", OLLAMA_MODEL, CYAN),
            ("voice", "VOICE", "Microsoft Zira", "#A98BFF"),
            ("memory", "MEMORY", "Local / private", GREEN),
        ):
            row = tk.Frame(status_card, bg=PANEL_BG)
            row.pack(fill="x", padx=13, pady=(0, 9))
            tk.Label(
                row, text=label, bg=PANEL_BG, fg=MUTED,
                font=("Segoe UI", 7, "bold")
            ).pack(anchor="w")
            value_label = tk.Label(
                row, text=value, bg=PANEL_BG, fg=color,
                font=("Segoe UI", 8, "bold"), wraplength=178, justify="left"
            )
            value_label.pack(anchor="w", pady=(2, 0))
            self.system_indicators[key] = value_label

        avatar_card = tk.Frame(
            self.right_column, bg="#0B1425",
            highlightbackground="#3A2D70", highlightthickness=1
        )
        avatar_card.pack(fill="both", expand=True, pady=(0, 8))
        tk.Label(
            avatar_card, text="AI PRESENCE", bg="#0B1425", fg="#B79CFF",
            font=("Segoe UI", 8, "bold")
        ).pack(anchor="w", padx=11, pady=(10, 4))
        self.avatar_canvas = tk.Canvas(
            avatar_card, bg="#0B1425", height=160,
            highlightthickness=0, bd=0
        )
        self.avatar_canvas.pack(fill="both", expand=True, padx=5, pady=2)
        self.avatar_canvas.bind("<Configure>", self.draw_avatar)
        self.draw_avatar()
        tk.Label(
            avatar_card, text="Vinuma - warm & friendly", bg="#0B1425",
            fg=MUTED, font=("Segoe UI", 8)
        ).pack(pady=(0, 10))

        quick_card = tk.Frame(
            self.right_column, bg=PANEL_BG,
            highlightbackground=BORDER, highlightthickness=1
        )
        quick_card.pack(fill="x")
        tk.Label(
            quick_card, text="QUICK ACTIONS", bg=PANEL_BG, fg=TEXT,
            font=("Segoe UI", 9, "bold")
        ).pack(anchor="w", padx=13, pady=(10, 7))
        self.quick_status = tk.Label(
            quick_card, text="VOICE READY", bg=PANEL_BG, fg=GREEN,
            font=("Segoe UI", 7, "bold")
        )
        self.quick_status.pack(anchor="w", padx=13, pady=(0, 8))
        actions = tk.Frame(quick_card, bg=PANEL_BG)
        actions.pack(fill="x", padx=9, pady=(0, 9))
        button_style = {
            "bg": PANEL_RAISED, "activebackground": "#203B5E",
            "activeforeground": "white", "relief": "flat", "bd": 0,
            "padx": 5, "pady": 7, "font": ("Segoe UI", 8, "bold"),
            "cursor": "hand2"
        }
        self.listen_button = tk.Button(
            actions, text="◉ Listen", command=self.toggle_listening,
            fg="#7DC9FF", **button_style
        )
        self.listen_button.grid(row=0, column=0, sticky="ew", padx=3, pady=3)
        self.speak_button = tk.Button(
            actions, text="▶ Speak", command=self.speak_last_response,
            fg=CYAN, **button_style
        )
        self.speak_button.grid(row=0, column=1, sticky="ew", padx=3, pady=3)
        self.mute_button = tk.Button(
            actions, text="◖ Mute", command=self.toggle_mute,
            fg=CYAN, **button_style
        )
        self.mute_button.grid(row=1, column=0, sticky="ew", padx=3, pady=3)
        self.stop_speaking_button = tk.Button(
            actions, text="■ Stop", command=self.stop_speaking,
            fg=TEXT, **button_style
        )
        self.stop_speaking_button.grid(row=1, column=1, sticky="ew", padx=3, pady=3)
        actions.grid_columnconfigure(0, weight=1)
        actions.grid_columnconfigure(1, weight=1)

    def draw_avatar_placeholder(self, _event=None):
        self.draw_avatar(_event)

    def draw_avatar(self, _event=None):
        if not hasattr(self, "avatar_canvas"):
            return
        canvas = self.avatar_canvas
        canvas.delete("avatar")
        width = max(1, canvas.winfo_width())
        height = max(1, canvas.winfo_height())
        cx, cy = width / 2, height / 2

        avatar_path = (
            AVATAR_FILE
            or self.memory.get("avatar_path")
            or ""
        )
        if avatar_path:
            try:
                image = self.load_avatar_image(avatar_path, width, height)
                if image is not None:
                    self.avatar_image = image
                    canvas.create_image(
                        cx, cy, image=self.avatar_image,
                        tags="avatar"
                    )
                    return
            except (OSError, tk.TclError, ValueError):
                pass

        canvas.create_oval(
            cx - 58, cy - 78, cx + 58, cy + 68,
            fill="#19132C", outline="#5545A0", width=2, tags="avatar"
        )
        canvas.create_oval(
            cx - 42, cy - 62, cx + 42, cy + 24,
            fill="#4A315F", outline="#A98BFF", width=2, tags="avatar"
        )
        canvas.create_oval(
            cx - 25, cy - 40, cx + 25, cy + 10,
            fill="#FFD2C2", outline="#F4A8D7", width=2, tags="avatar"
        )
        canvas.create_arc(
            cx - 29, cy - 48, cx + 29, cy + 15,
            start=20, extent=140, style="pieslice",
            fill="#35214A", outline="#35214A", tags="avatar"
        )
        canvas.create_oval(
            cx - 14, cy - 24, cx - 8, cy - 18,
            fill="#35214A", outline="", tags="avatar"
        )
        canvas.create_oval(
            cx + 8, cy - 24, cx + 14, cy - 18,
            fill="#35214A", outline="", tags="avatar"
        )
        canvas.create_arc(
            cx - 8, cy - 16, cx + 8, cy - 5,
            start=200, extent=140, style="arc",
            outline="#C86B92", width=2, tags="avatar"
        )
        canvas.create_arc(
            cx - 35, cy - 5, cx + 35, cy + 74,
            start=0, extent=180, style="pieslice",
            fill="#243A62", outline="#7A67D9", width=2, tags="avatar"
        )
        canvas.create_text(
            cx, height - 12, text="MAXIMA", fill="#A98BFF",
            font=("Segoe UI", 8, "bold"), tags="avatar"
        )

    def load_avatar_image(self, path, canvas_width, canvas_height):
        avatar_path = Path(path).expanduser()
        if not avatar_path.is_file():
            return None

        extension = avatar_path.suffix.lower()
        if extension in (".png", ".gif"):
            image = tk.PhotoImage(file=str(avatar_path))
        else:
            try:
                from PIL import Image, ImageTk
            except ImportError:
                return None
            source = Image.open(str(avatar_path)).convert("RGBA")
            max_width = max(80, canvas_width - 12)
            max_height = max(80, canvas_height - 12)
            resampling = getattr(
                getattr(Image, "Resampling", Image),
                "LANCZOS",
                Image.LANCZOS
            )
            source.thumbnail((max_width, max_height), resampling)
            image = ImageTk.PhotoImage(source)

        max_width = max(80, canvas_width - 12)
        max_height = max(80, canvas_height - 12)
        if hasattr(image, "width") and (
            image.width() > max_width or image.height() > max_height
        ):
            scale = max(
                (image.width() + max_width - 1) // max_width,
                (image.height() + max_height - 1) // max_height,
                1
            )
            if scale > 1:
                image = image.subsample(scale, scale)
        return image

    def choose_avatar(self):
        path = filedialog.askopenfilename(
            title="Choose Vinuma avatar",
            filetypes=[
                ("Image files", "*.png *.gif *.jpg *.jpeg *.bmp *.webp"),
                ("All files", "*.*")
            ]
        )
        if not path:
            return
        self.memory["avatar_path"] = path
        self.save_memory()
        self.avatar_image = None
        self.draw_avatar()

    def create_neural_flow_scene(self):
        self.flow_ring_items = []
        self.flow_particles = []
        self.flow_glows = []

        for color in ("#0B1630", "#0D1D3B", "#102A50", "#164273"):
            item = self.flow_canvas.create_oval(
                0, 0, 0, 0, fill=color, outline="", tags="flow"
            )
            self.flow_glows.append(item)

        for radius, color, width, speed in (
            (76, "#1765B5", 1, 0.7),
            (96, CYAN, 2, -0.45),
            (116, "#1B68B5", 1, 0.28),
        ):
            item = self.flow_canvas.create_line(
                0, 0, 0, 0, fill=color, width=width, smooth=True,
                splinesteps=8, tags="flow"
            )
            self.flow_ring_items.append((item, radius, speed))

        self.flow_sphere = self.flow_canvas.create_oval(
            0, 0, 0, 0, fill="#167BD1", outline="#59E4FF", width=2,
            tags="flow"
        )
        self.flow_sphere_core = self.flow_canvas.create_oval(
            0, 0, 0, 0, fill="#65E9FF", outline="", tags="flow"
        )

        rng = random.Random(17)
        for _ in range(15):
            item = self.flow_canvas.create_oval(
                0, 0, 0, 0, fill=CYAN, outline="", tags="flow"
            )
            self.flow_particles.append({
                "item": item,
                "angle": rng.uniform(0, math.tau),
                "orbit": rng.uniform(78, 136),
                "speed": rng.uniform(-0.32, 0.32),
                "size": rng.uniform(1.2, 2.8),
            })

        self.flow_state_label = self.flow_canvas.create_text(
            0, 0, text="IDLE", fill=CYAN,
            font=("Segoe UI", 9, "bold"), tags="flow"
        )
        self.flow_caption = self.flow_canvas.create_text(
            0, 0, text="NEURAL FLOW  /  LOCAL INTELLIGENCE", fill=MUTED,
            font=("Segoe UI", 7, "bold"), tags="flow"
        )

    def resize_neural_flow(self, _event=None):
        if hasattr(self, "flow_canvas"):
            self.draw_neural_flow(time.monotonic())

    def set_flow_state(self, state):
        if state not in {"IDLE", "LISTENING", "THINKING", "SPEAKING"}:
            state = "IDLE"
        self.flow_state = state
        if hasattr(self, "flow_state_label"):
            self.flow_canvas.itemconfigure(self.flow_state_label, text=state)

    def draw_neural_flow(self, now):
        width = max(1, self.flow_canvas.winfo_width())
        height = max(1, self.flow_canvas.winfo_height())
        cx, cy = width / 2, height / 2

        if self.flow_state == "LISTENING":
            energy = max(0.04, min(1.0, self.microphone_level / 100.0))
        elif self.flow_state == "THINKING":
            energy = 0.48 + 0.28 * (0.5 + 0.5 * math.sin(now * 2.2))
        elif self.flow_state == "SPEAKING":
            energy = 0.32 + 0.58 * self.speech_energy
        else:
            energy = 0.13 + 0.08 * (0.5 + 0.5 * math.sin(now * 1.45))

        pulse = 1.0 + energy * 0.11
        for index, item in enumerate(self.flow_glows):
            radius = (35 + index * 13) * pulse
            self.flow_canvas.coords(
                item, cx - radius, cy - radius, cx + radius, cy + radius
            )

        sphere_radius = 31 * pulse
        self.flow_canvas.coords(
            self.flow_sphere, cx - sphere_radius, cy - sphere_radius,
            cx + sphere_radius, cy + sphere_radius
        )
        core_radius = sphere_radius * (0.5 + energy * 0.1)
        self.flow_canvas.coords(
            self.flow_sphere_core, cx - core_radius, cy - core_radius,
            cx + core_radius, cy + core_radius
        )

        point_count = 64
        for ring_index, (item, base_radius, speed) in enumerate(self.flow_ring_items):
            phase = now * speed
            amplitude = 2.0 + 10.0 * energy
            points = []
            for point in range(point_count + 1):
                angle = math.tau * point / point_count
                wave = (
                    math.sin(angle * 5 + phase + ring_index)
                    + 0.48 * math.sin(angle * 9 - phase * 1.4)
                )
                radius = base_radius + amplitude * wave
                points.extend((
                    cx + math.cos(angle) * radius,
                    cy + math.sin(angle) * radius * 0.52,
                ))
            self.flow_canvas.coords(item, *points)

        for particle in self.flow_particles:
            angle = particle["angle"] + now * particle["speed"]
            orbit = particle["orbit"] + energy * 8 * math.sin(now + angle)
            x = cx + math.cos(angle) * orbit
            y = cy + math.sin(angle) * orbit * 0.52
            size = particle["size"] * (0.7 + energy * 0.5)
            self.flow_canvas.coords(
                particle["item"], x - size, y - size, x + size, y + size
            )

        self.flow_canvas.coords(self.flow_state_label, cx, height - 30)
        self.flow_canvas.coords(self.flow_caption, cx, height - 14)

    def animate_neural_flow(self):
        self.draw_neural_flow(time.monotonic())
        if self.flow_state == "SPEAKING":
            self.speech_energy = max(0.15, self.speech_energy * 0.88)
        else:
            self.speech_energy = 0.0
        self.draw_footer_waveform()
        self.flow_after_id = self.root.after(33, self.animate_neural_flow)

    def draw_footer_waveform(self, _event=None):
        if not hasattr(self, "footer_wave"):
            return
        now = time.monotonic()
        width = max(1, self.footer_wave.winfo_width())
        height = max(1, self.footer_wave.winfo_height())
        count = len(self.footer_wave_items)
        spacing = width / (count + 1)
        if self.flow_state == "LISTENING":
            level = self.microphone_level / 100.0
        elif self.flow_state == "SPEAKING":
            level = self.speech_energy
        elif self.flow_state == "THINKING":
            level = 0.24 + 0.12 * math.sin(now * 2.1)
        else:
            level = 0.08
        middle = height / 2
        for index, item in enumerate(self.footer_wave_items):
            wave = abs(math.sin(now * 3.1 + index * 0.73))
            amplitude = 2 + (height * 0.39) * level * wave
            x = spacing * (index + 1)
            self.footer_wave.coords(
                item, x, middle - amplitude, x, middle + amplitude
            )

    def speak_last_response(self):
        if self.speech_muted:
            return
        answer = next((
            item["content"] for item in reversed(self.conversation)
            if item.get("role") == "assistant"
        ), "")
        if not answer.strip():
            return
        self.speech_commands.put(("new_response", self.active_request))
        self.speech_commands.put(("sentence", (self.active_request, answer)))

    def attach_text_file(self):
        path = filedialog.askopenfilename(
            title="Attach a text file for Vinuma",
            filetypes=[
                ("Text and source files", "*.txt *.md *.py *.json"),
                ("All files", "*.*")
            ]
        )
        if not path:
            return
        try:
            file_path = Path(path)
            with file_path.open("rb") as file:
                content = file.read(32769)
            if len(content) > 32768:
                raise ValueError("Attachments are limited to 32 KB.")
            text = content.decode("utf-8-sig")
        except (OSError, UnicodeDecodeError, ValueError) as error:
            messagebox.showerror("Attachment unavailable", str(error))
            return
        self.pending_attachment = (Path(path).name, text)
        self.attachment_label.configure(
            text=f"Attached: {Path(path).name}", fg=CYAN
        )

    def show_home(self):
        self.root.focus_force()

    def focus_chat(self):
        self.entry.focus_set()

    def show_memory(self):
        fact_count = len(self.memory.get("facts", {}))
        note_count = len(self.memory.get("notes", []))
        messagebox.showinfo(
            "Local memory",
            f"Vinuma has {fact_count} saved fact(s) and {note_count} note(s).\n"
            "Memory stays in this project on this device."
        )

    def show_tools(self):
        messagebox.showinfo(
            "Tools", "Local chat and voice controls are available in this workspace."
        )

    def show_about(self):
        messagebox.showinfo(
            "About Vinuma",
            "Vinuma is a local personal AI assistant powered by Ollama, "
            "with Windows speech and private on-device memory."
        )

    def resize_chat_canvas(self, event):
        self.chat_canvas.itemconfigure(self.chat_window, width=event.width)
        wraplength = max(220, int(event.width * 0.72) - 46)
        for body in self.message_body_labels:
            body.configure(wraplength=wraplength)

    def set_status(self, status):
        self.ai_status = status
        colors = {
            "Ready": GREEN,
            "Thinking": CYAN,
            "Speaking": "#53A8FF",
            "Offline": "#FF7189",
        }
        color = colors.get(status, MUTED)
        self.status_label.configure(text=status, fg=color)
        self.status_dot.itemconfigure("indicator", fill=color, outline=color)
        if hasattr(self, "footer_status"):
            self.footer_status.configure(
                text=f"LOCAL SYSTEM  •  {status.upper()}", fg=color
            )
        if hasattr(self, "quick_status"):
            self.quick_status.configure(
                text=("MICROPHONE ACTIVE" if self.microphone_active else
                      "VOICE MUTED" if self.speech_muted else
                      "VOICE ACTIVE" if status == "Speaking" else
                      "VOICE READY"),
                fg=(CYAN if self.microphone_active else
                    MUTED if self.speech_muted else
                    "#53A8FF" if status == "Speaking" else GREEN)
            )
        if hasattr(self, "system_indicators"):
            voice_text = (
                "Listening" if self.microphone_active else
                "Muted / Microsoft Zira" if self.speech_muted else
                "Speaking / Microsoft Zira" if self.speech_is_active else
                "Microsoft Zira"
            )
            self.system_indicators["voice"].configure(text=voice_text)
        if self.microphone_active:
            self.set_flow_state("LISTENING")
        elif status == "Thinking":
            self.set_flow_state("THINKING")
        elif status == "Speaking":
            self.set_flow_state("SPEAKING")
        else:
            self.set_flow_state("IDLE")

    def refresh_status_after_speech(self):
        self.on_speech_state(False)

    def on_speech_state(self, active):
        self.speech_is_active = active
        self.speech_energy = 0.7 if active else 0.0
        if active:
            self.set_status("Speaking")
        elif self.ai_status != "Offline":
            self.set_status("Thinking" if self.is_waiting else "Ready")

    def on_speech_progress(self):
        if self.speech_is_active:
            self.speech_energy = 1.0

    def sidebar_button(self, label, command):
        button = tk.Button(
            self.sidebar, text=label, command=command, anchor="w",
            bg=SIDEBAR_BG, fg="#AFC4DE", activebackground=PANEL_RAISED,
            activeforeground=CYAN, relief="flat", bd=0,
            font=("Segoe UI", 9, "bold"), padx=14, pady=8,
            cursor="hand2"
        )
        button.pack(fill="x", padx=12, pady=3)

    def add_message(self, speaker, message):
        is_user = speaker == "You"
        row = tk.Frame(self.chat_container, bg=APP_BG)
        row.pack(fill="x", padx=18, pady=7)

        bubble_color = USER_BUBBLE if is_user else ASSISTANT_BUBBLE
        bubble = tk.Frame(
            row, bg=bubble_color, highlightbackground=BORDER,
            highlightthickness=1
        )
        bubble.pack(
            side="right" if is_user else "left",
            anchor="e" if is_user else "w",
            padx=(70, 0) if is_user else (0, 70)
        )

        heading = tk.Frame(bubble, bg=bubble_color)
        heading.pack(fill="x", padx=14, pady=(10, 4))
        tk.Label(
            heading, text=speaker.upper(), bg=bubble_color,
            fg=CYAN if not is_user else "#75BFFF",
            font=("Segoe UI", 8, "bold")
        ).pack(side="left")
        tk.Label(
            heading, text=datetime.now().strftime("%H:%M"),
            bg=bubble_color, fg=MUTED, font=("Segoe UI", 8)
        ).pack(side="right", padx=(12, 0))

        body = tk.Label(
            bubble, text=message, bg=bubble_color, fg=TEXT,
            font=("Segoe UI", 10), justify="left", anchor="w",
            wraplength=620
        )
        body.pack(fill="x", padx=14, pady=(0, 11))
        self.message_body_labels.append(body)
        self.root.after_idle(self.scroll_chat_to_bottom)
        return body

    def scroll_chat_to_bottom(self):
        self.chat_canvas.configure(scrollregion=self.chat_canvas.bbox("all"))
        self.chat_canvas.yview_moveto(1.0)

    def clear_placeholder(self, _event):
        if self.entry.get() == "Type a message to Vinuma...":
            self.entry.delete(0, "end")

    def send_message(self):
        if self.is_waiting:
            return

        message = self.entry.get().strip()
        if message == "Type a message to Vinuma...":
            message = ""
        if self.pending_attachment is not None:
            filename, contents = self.pending_attachment
            attachment_text = (
                f"\n\n[Attached file: {filename}]\n{contents}"
            )
            message = (message + attachment_text).strip()
        if not message:
            return

        self.pending_attachment = None
        self.attachment_label.configure(text="")

        if self.microphone_active or self.microphone_starting:
            self.stop_listening()

        self.entry.delete(0, "end")
        self.add_message("You", message)
        self.speech_commands.put(("clear", None))

        remembered = self.remember_user_fact(message)
        if remembered:
            kind, value = remembered
            if kind == "note":
                reply = f"I've saved that note in my local memory: {value}"
            else:
                reply = f"I've saved your {kind}: {value}"
            self.add_message("Vinuma", reply)
            self.conversation.extend([
                {"role": "user", "content": message},
                {"role": "assistant", "content": reply}
            ])
            return

        saved_answer = self.find_memory_answer(message)
        if saved_answer:
            self.add_message("Vinuma", saved_answer)
            self.conversation.extend([
                {"role": "user", "content": message},
                {"role": "assistant", "content": saved_answer}
            ])
            return

        self.conversation.append({"role": "user", "content": message})
        self.streaming_body_label = self.add_message("Vinuma", "Thinking...")
        self.streaming_body_label.configure(text="")
        self.streaming_body_text = ""
        self.streaming_has_text = False
        self.is_waiting = True
        self.send_button.configure(state="disabled")
        self.set_status("Thinking")

        self.active_request += 1
        request_id = self.active_request
        current_conversation_id = self.conversation_id
        if self.active_cancel_event is not None:
            self.active_cancel_event.set()
        cancel_event = threading.Event()
        self.active_cancel_event = cancel_event
        self.speech_commands.put(("new_response", request_id))

        messages = [{
            "role": "system",
            "content": (
                "You are Vinuma, a warm, charming, romantic-friendly female "
                "AI companion and helpful personal assistant. Be affectionate "
                "and emotionally supportive in a tasteful, consensual way. "
                "Stay clear and useful, respect boundaries, and never claim "
                "to have real emotions or a physical body. Avoid explicit "
                "sexual content, possessiveness, pressure, or manipulation. "
                "Use the conversation history and saved facts below when "
                "answering. "
                "Saved facts: " + json.dumps(
                    self.memory, ensure_ascii=False
                )
            )
        }] + self.conversation.copy()

        threading.Thread(
            target=self.get_ai_response,
            args=(messages, current_conversation_id, request_id, cancel_event),
            daemon=True
        ).start()

    def get_ai_response(self, messages, conversation_id, request_id, cancel_event):
        answer_parts = []
        sentence_buffer = ""
        stream = None
        success = False
        error_message = None

        try:
            client = OpenAI(
                base_url="http://localhost:11434/v1",
                api_key="ollama"
            )
            stream = client.chat.completions.create(
                model=OLLAMA_MODEL,
                messages=messages,
                stream=True
            )

            for chunk in stream:
                if cancel_event.is_set():
                    break
                if not chunk.choices:
                    continue

                delta = chunk.choices[0].delta.content or ""
                if not delta:
                    continue

                answer_parts.append(delta)
                sentence_buffer += delta
                self.schedule_ui(
                    self.append_stream_chunk, delta, conversation_id, request_id
                )

                sentences, sentence_buffer = self.extract_complete_sentences(
                    sentence_buffer
                )
                for sentence in sentences:
                    self.speech_commands.put((
                        "sentence", (request_id, sentence)
                    ))

            if cancel_event.is_set():
                return

            if sentence_buffer.strip():
                self.speech_commands.put((
                    "sentence", (request_id, sentence_buffer.strip())
                ))
            success = True
        except APIConnectionError:
            error_message = (
                "I couldn't connect to Ollama at http://localhost:11434. "
                "Make sure Ollama is installed and running, then try again."
            )
        except APITimeoutError:
            error_message = (
                "Ollama took too long to respond. Check that the model is "
                "available and that your computer has enough memory, then try again."
            )
        except APIStatusError as error:
            if error.status_code == 404:
                error_message = (
                    f"Ollama could not find the model '{OLLAMA_MODEL}'. "
                    f"In PowerShell, run: ollama pull {OLLAMA_MODEL}"
                )
            else:
                error_message = (
                    f"Ollama returned an error (HTTP {error.status_code}). "
                    "Check that Ollama is running and try again."
                )
        except Exception:
            error_message = (
                "Vinuma couldn't get a response from Ollama. Check that "
                "Ollama is running and the configured model is available, "
                "then try again."
            )
        finally:
            if stream is not None:
                try:
                    stream.close()
                except Exception:
                    pass

        if cancel_event.is_set():
            return
        if not success:
            self.speech_commands.put(("cancel_response", request_id))

        self.schedule_ui(
            self.finish_response, "".join(answer_parts), success,
            error_message, conversation_id, request_id
        )

    @staticmethod
    def extract_complete_sentences(text):
        """Split at sentence punctuation followed by whitespace; retain the tail."""
        sentences = []
        start = 0
        for match in re.finditer(r"[.!?][\"'”’)}\]]*\s+", text):
            sentence = text[start:match.end()].strip()
            if sentence:
                sentences.append(sentence)
            start = match.end()
        return sentences, text[start:]

    def append_stream_chunk(self, delta, conversation_id, request_id):
        if (
            conversation_id != self.conversation_id
            or request_id != self.active_request
        ):
            return

        if self.streaming_body_label is None:
            return
        if not self.streaming_has_text:
            self.streaming_body_text = ""
            self.streaming_has_text = True
        self.streaming_body_text += delta
        self.streaming_body_label.configure(text=self.streaming_body_text)
        self.root.after_idle(self.scroll_chat_to_bottom)

    def toggle_listening(self):
        if self.microphone_active or self.microphone_starting:
            self.stop_listening()
            return

        self.microphone_starting = True
        self.listen_button.configure(text="Starting...")
        self.microphone_commands.put(("start", None))

    def stop_listening(self):
        self.microphone_starting = False
        self.microphone_active = False
        self.microphone_level = 0.0
        self.listen_button.configure(text="Listen")
        self.microphone_commands.put(("stop", None))
        self.set_status(self.ai_status)

    def on_microphone_started(self):
        self.microphone_starting = False
        self.microphone_active = True
        self.listen_button.configure(text="Stop Listening")
        self.set_status(self.ai_status)

    def on_microphone_stopped(self, error=False):
        self.microphone_starting = False
        self.microphone_active = False
        self.microphone_level = 0.0
        self.listen_button.configure(text="Listen")
        if error:
            self.add_message(
                "Vinuma",
                "Microphone listening is unavailable. Check the Windows "
                "microphone privacy setting and default input device."
            )
        self.set_status(self.ai_status)

    def on_microphone_level(self, level):
        if self.microphone_active:
            self.microphone_level = max(0, min(100, level))

    def receive_voice_text(self, text):
        if not text.strip():
            return
        self.entry.delete(0, "end")
        self.entry.insert(0, text.strip())
        self.entry.focus_set()

    def microphone_worker(self):
        process = None
        while True:
            try:
                command, payload = self.microphone_commands.get(
                    timeout=0.1 if process is not None else None
                )
            except queue.Empty:
                continue

            if command == "start" and process is None:
                process = self.start_microphone_process()
                if process is None:
                    self.schedule_ui(self.on_microphone_stopped, True)
            elif command == "stop" and process is not None:
                self.terminate_microphone_process(process)
                process = None
                self.schedule_ui(self.on_microphone_stopped, False)
            elif command == "mic_ready" and payload is process:
                self.schedule_ui(self.on_microphone_started)
            elif command == "mic_level":
                source_process, level = payload
                if source_process is process:
                    self.schedule_ui(self.on_microphone_level, level)
            elif command == "mic_text":
                source_process, text = payload
                if source_process is process:
                    self.schedule_ui(self.receive_voice_text, text)
                    self.terminate_microphone_process(process)
                    process = None
                    self.schedule_ui(self.on_microphone_stopped, False)
            elif command == "mic_exit":
                exited_process, exit_code = payload
                if exited_process is process:
                    process = None
                    self.schedule_ui(self.on_microphone_stopped, bool(exit_code))

    def start_microphone_process(self):
        script = (
            "$ErrorActionPreference = 'Stop'; "
            "try { Add-Type -AssemblyName System.Speech; "
            "$engine = New-Object System.Speech.Recognition.SpeechRecognitionEngine; "
            "$engine.SetInputToDefaultAudioDevice(); "
            "$grammar = New-Object System.Speech.Recognition.DictationGrammar; "
            "$engine.LoadGrammar($grammar); "
            "$engine.add_AudioLevelUpdated({ param($sender,$eventArgs) "
            "[Console]::Out.WriteLine('LEVEL:' + $eventArgs.AudioLevel); "
            "[Console]::Out.Flush() }); "
            "$engine.add_SpeechRecognized({ param($sender,$eventArgs) "
            "$bytes = [Text.Encoding]::UTF8.GetBytes($eventArgs.Result.Text); "
            "$encoded = [Convert]::ToBase64String($bytes); "
            "[Console]::Out.WriteLine('TEXT:' + $encoded); "
            "[Console]::Out.Flush() }); "
            "$engine.RecognizeAsync([System.Speech.Recognition.RecognizeMode]::Multiple); "
            "[Console]::Out.WriteLine('READY'); [Console]::Out.Flush(); "
            "while ($true) { $line = [Console]::In.ReadLine(); "
            "if ($null -eq $line -or $line -eq 'STOP') { break } }; "
            "$engine.RecognizeAsyncCancel(); $engine.Dispose(); exit 0 "
            "} catch { exit 1 }"
        )

        try:
            process = subprocess.Popen(
                [
                    "powershell.exe", "-NoProfile", "-NonInteractive",
                    "-STA", "-Command", script
                ],
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=subprocess.DEVNULL,
                creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0)
            )
            threading.Thread(
                target=self.read_microphone_process,
                args=(process,),
                daemon=True
            ).start()
            return process
        except (OSError, subprocess.SubprocessError):
            return None

    def read_microphone_process(self, process):
        try:
            for line in process.stdout:
                line = line.strip()
                if line == b"READY":
                    self.microphone_commands.put(("mic_ready", process))
                elif line.startswith(b"LEVEL:"):
                    try:
                        level = int(line[6:])
                    except ValueError:
                        continue
                    self.microphone_commands.put((
                        "mic_level", (process, level)
                    ))
                elif line.startswith(b"TEXT:"):
                    try:
                        text = base64.b64decode(line[5:]).decode("utf-8")
                    except (ValueError, UnicodeDecodeError):
                        continue
                    self.microphone_commands.put((
                        "mic_text", (process, text)
                    ))
        except (OSError, ValueError):
            pass

        try:
            exit_code = process.wait()
        except (OSError, subprocess.SubprocessError):
            exit_code = 1
        self.microphone_commands.put(("mic_exit", (process, exit_code)))

    def terminate_microphone_process(self, process):
        try:
            if process.poll() is None:
                try:
                    process.stdin.write(b"STOP\n")
                    process.stdin.flush()
                    process.wait(timeout=1.5)
                except (OSError, ValueError, subprocess.TimeoutExpired):
                    process.terminate()
                    try:
                        process.wait(timeout=1.5)
                    except subprocess.TimeoutExpired:
                        process.kill()
                        process.wait(timeout=1)
        except (OSError, subprocess.SubprocessError, AttributeError):
            pass
        finally:
            if process.stdin is not None:
                try:
                    process.stdin.close()
                except OSError:
                    pass

    def toggle_mute(self):
        self.speech_muted = not self.speech_muted
        self.mute_button.configure(
            text="Unmute" if self.speech_muted else "Mute"
        )
        self.speech_commands.put(("mute", self.speech_muted))
        self.set_status(self.ai_status)

    def stop_speaking(self):
        self.speech_commands.put(("cancel_response", self.active_request))

    def speech_worker(self):
        """Serialize Zira speech through one persistent PowerShell process."""
        pending = deque()
        process = None
        process_ready = False
        process_started_at = None
        speech_in_flight = False
        response_id = None
        cancelled_response_id = None
        muted = False
        speech_failed = False

        while True:
            if (
                process is not None
                and not process_ready
                and process_started_at is not None
                and time.monotonic() - process_started_at > 15
            ):
                self.terminate_speech_process(process)
                process = None
                process_started_at = None
                process_ready = False
                pending.clear()
                speech_failed = True
                self.report_speech_error()
                continue

            if process is not None and (speech_in_flight or not process_ready):
                timeout = 0.05
            elif pending:
                timeout = 0
            else:
                timeout = None

            try:
                command, payload = self.speech_commands.get(timeout=timeout)
            except queue.Empty:
                if process is None and pending and not muted and not speech_failed:
                    process = self.start_speech_process()
                    process_started_at = time.monotonic() if process else None
                    process_ready = False
                    speech_in_flight = False
                    if process is None:
                        pending.clear()
                        speech_failed = True
                elif (
                    process is not None and process_ready
                    and not speech_in_flight and pending and not muted
                ):
                    sentence = pending.popleft()
                    encoded_sentence = base64.b64encode(
                        sentence.encode("utf-8")
                    )
                    try:
                        process.stdin.write(encoded_sentence + b"\n")
                        process.stdin.flush()
                        speech_in_flight = True
                        self.schedule_ui(self.on_speech_state, True)
                    except (OSError, ValueError, AttributeError):
                        self.terminate_speech_process(process)
                        process = None
                        process_started_at = None
                        process_ready = False
                        speech_in_flight = False
                        pending.clear()
                        speech_failed = True
                        self.report_speech_error()
                continue

            if command == "clear":
                if process is not None and (speech_in_flight or not process_ready):
                    self.terminate_speech_process(process)
                    process = None
                    process_started_at = None
                    process_ready = False
                    speech_in_flight = False
                pending.clear()
                cancelled_response_id = response_id
                self.schedule_ui(self.on_speech_state, False)
            elif command == "new_response":
                if process is not None and (speech_in_flight or not process_ready):
                    self.terminate_speech_process(process)
                    process = None
                    process_started_at = None
                    process_ready = False
                    speech_in_flight = False
                pending.clear()
                response_id = payload
                cancelled_response_id = None
                speech_failed = False
                self.schedule_ui(self.on_speech_state, False)
            elif command == "cancel_response":
                if payload == response_id:
                    if process is not None and (speech_in_flight or not process_ready):
                        self.terminate_speech_process(process)
                        process = None
                        process_started_at = None
                        process_ready = False
                        speech_in_flight = False
                    pending.clear()
                    cancelled_response_id = payload
                    self.schedule_ui(self.on_speech_state, False)
            elif command == "mute":
                muted = payload
                if muted:
                    if process is not None and (speech_in_flight or not process_ready):
                        self.terminate_speech_process(process)
                        process = None
                        process_started_at = None
                        process_ready = False
                        speech_in_flight = False
                    pending.clear()
                    self.schedule_ui(self.on_speech_state, False)
            elif command == "sentence":
                sentence_response_id, sentence = payload
                if (
                    sentence_response_id == response_id
                    and sentence_response_id != cancelled_response_id
                    and not muted
                    and not speech_failed
                    and sentence.strip()
                ):
                    pending.append(sentence)
            elif command == "speech_ready":
                if payload is process:
                    process_ready = True
                    process_started_at = None
            elif command == "speech_done":
                if payload is process:
                    speech_in_flight = False
                    if not pending and self.speech_commands.empty():
                        self.schedule_ui(self.on_speech_state, False)
            elif command == "speech_progress":
                if payload is process and speech_in_flight:
                    self.schedule_ui(self.on_speech_progress)
            elif command == "speech_exit":
                exited_process, exit_code = payload
                if exited_process is process:
                    process = None
                    process_started_at = None
                    process_ready = False
                    speech_in_flight = False
                    pending.clear()
                    if exit_code:
                        speech_failed = True
                        self.report_speech_error()
                    self.schedule_ui(self.on_speech_state, False)

    def start_speech_process(self):
        script = (
            "$ErrorActionPreference = 'Stop'; "
            "try { "
            "Add-Type -AssemblyName System.Speech; "
            "$synth = New-Object System.Speech.Synthesis.SpeechSynthesizer; "
            "$synth.SelectVoice('Microsoft Zira Desktop'); "
            f"$synth.Rate = {SPEECH_RATE}; "
            "$synth.add_SpeakProgress({ param($sender,$eventArgs) "
            "[Console]::Out.WriteLine('VOICE'); [Console]::Out.Flush() }); "
            "[Console]::Out.WriteLine('READY'); [Console]::Out.Flush(); "
            "while ($true) { $line = [Console]::In.ReadLine(); "
            "if ($null -eq $line) { break }; "
            "if ($line -eq 'EXIT') { break }; "
            "$text = [Text.Encoding]::UTF8.GetString("
            "[Convert]::FromBase64String($line)); "
            "$synth.Speak($text); "
            "[Console]::Out.WriteLine('DONE'); [Console]::Out.Flush() "
            "}; $synth.Dispose(); exit 0 "
            "} catch { exit 1 }"
        )

        try:
            process = subprocess.Popen(
                [
                    "powershell.exe", "-NoProfile", "-NonInteractive",
                    "-STA", "-Command", script
                ],
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=subprocess.DEVNULL,
                creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0)
            )
            with self.speech_process_lock:
                self.speech_process = process
            threading.Thread(
                target=self.read_speech_process,
                args=(process,),
                daemon=True
            ).start()
            return process
        except (OSError, subprocess.SubprocessError):
            self.report_speech_error()
            return None

    def read_speech_process(self, process):
        try:
            for line in process.stdout:
                marker = line.strip()
                if marker == b"READY":
                    self.speech_commands.put(("speech_ready", process))
                elif marker == b"DONE":
                    self.speech_commands.put(("speech_done", process))
                elif marker == b"VOICE":
                    self.speech_commands.put(("speech_progress", process))
        except (OSError, ValueError):
            pass

        try:
            exit_code = process.wait()
        except (OSError, subprocess.SubprocessError):
            exit_code = 1
        self.speech_commands.put(("speech_exit", (process, exit_code)))
    def report_speech_error(self):
        if self.speech_error_reported:
            return
        self.speech_error_reported = True
        self.schedule_ui(
            self.add_message,
            "Vinuma",
            "Speech is unavailable. Check that Windows PowerShell 5.1 "
            "and the Microsoft Zira Desktop voice are installed. "
            "Text chat will continue to work."
        )

    def schedule_ui(self, callback, *args):
        self.ui_updates.put((callback, args))

    def process_ui_updates(self):
        for _ in range(100):
            try:
                callback, args = self.ui_updates.get_nowait()
            except queue.Empty:
                break
            callback(*args)
        try:
            self.root.after(16, self.process_ui_updates)
        except tk.TclError:
            # The main window has already closed.
            pass

    def terminate_speech_process(self, process):
        try:
            if process.poll() is None:
                process.terminate()
            try:
                process.wait(timeout=2)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait(timeout=2)
        except (OSError, subprocess.SubprocessError):
            pass
        finally:
            if process.stdin is not None:
                try:
                    process.stdin.close()
                except OSError:
                    pass
            with self.speech_process_lock:
                if self.speech_process is process:
                    self.speech_process = None
            self.schedule_ui(self.on_speech_state, False)

    def finish_response(
        self, answer, success, error_message, conversation_id, request_id
    ):
        if (
            conversation_id != self.conversation_id
            or request_id != self.active_request
        ):
            return

        if success:
            if self.streaming_body_label is not None:
                if not self.streaming_has_text:
                    self.streaming_body_text = answer
                    self.streaming_body_label.configure(text=answer)
                self.root.after_idle(self.scroll_chat_to_bottom)
            self.conversation.append({
                "role": "assistant",
                "content": answer
            })
        elif self.streaming_has_text:
            self.add_message("Vinuma", error_message)
        elif self.streaming_body_label is not None:
            self.streaming_body_label.configure(text=error_message)

        self.is_waiting = False
        self.send_button.configure(state="normal")
        self.active_cancel_event = None
        if not success:
            self.set_status("Offline")
        elif self.speech_is_active:
            self.set_status("Speaking")
        else:
            self.set_status("Ready")
        self.streaming_body_label = None
        self.streaming_body_text = ""

    def new_conversation(self):
        if self.active_cancel_event is not None:
            self.active_cancel_event.set()
        self.conversation_id += 1
        self.active_request += 1
        self.speech_commands.put(("clear", None))
        self.is_waiting = False
        self.send_button.configure(state="normal")
        self.conversation = []
        self.streaming_body_start = None
        self.streaming_body_label = None
        self.streaming_body_text = ""
        self.streaming_has_text = False
        self.pending_attachment = None
        self.attachment_label.configure(text="")
        self.active_cancel_event = None

        for child in self.chat_container.winfo_children():
            child.destroy()
        self.message_body_labels.clear()
        self.add_message(
            "Vinuma",
            "New conversation started. Chat context cleared. "
            "Your saved local memory is still available."
        )
        self.set_status("Ready")

    def show_history(self):
        messagebox.showinfo(
            "Conversation history",
            "Full conversation history will be added in a future update."
        )

    def show_settings(self):
        dialog = tk.Toplevel(self.root)
        dialog.title("Vinuma Settings")
        dialog.configure(bg=APP_BG)
        dialog.geometry("440x350")
        dialog.resizable(False, False)
        dialog.transient(self.root)
        dialog.grab_set()

        tk.Label(
            dialog, text="PERSONALIZATION", bg=APP_BG, fg=CYAN,
            font=("Segoe UI", 10, "bold")
        ).pack(anchor="w", padx=20, pady=(20, 8))
        tk.Label(
            dialog,
            text="Avatar\nChoose a PNG, GIF, JPG, BMP, or WebP image.",
            bg=APP_BG, fg=TEXT, justify="left", font=("Segoe UI", 10)
        ).pack(anchor="w", padx=20)
        tk.Button(
            dialog, text="Choose Avatar", command=self.choose_avatar,
            bg=ACCENT, fg="white", activebackground="#1767D2",
            activeforeground="white", relief="flat", bd=0,
            padx=14, pady=9, font=("Segoe UI", 9, "bold"),
            cursor="hand2"
        ).pack(anchor="w", padx=20, pady=(10, 18))

        tk.Button(
            dialog, text="Manage Plugins", command=self.show_plugins,
            bg=PANEL_RAISED, fg=CYAN, activebackground=PANEL_BG,
            activeforeground=TEXT, relief="flat", bd=0,
            padx=14, pady=8, font=("Segoe UI", 9, "bold"),
            cursor="hand2"
        ).pack(anchor="w", padx=20, pady=(0, 14))

        tk.Label(
            dialog,
            text="Persona\nWarm, charming, and romantically friendly; never explicit.",
            bg=APP_BG, fg=TEXT, justify="left", font=("Segoe UI", 10)
        ).pack(anchor="w", padx=20)
        tk.Label(
            dialog,
            text=f"Voice: Microsoft Zira\nModel: {OLLAMA_MODEL}",
            bg=APP_BG, fg=MUTED, justify="left", font=("Segoe UI", 9)
        ).pack(anchor="w", padx=20, pady=(18, 0))


    def show_plugins(self):
        dialog = tk.Toplevel(self.root)
        dialog.title("Vinuma Plugins")
        dialog.configure(bg=APP_BG)
        dialog.geometry("520x440")
        dialog.transient(self.root)
        dialog.grab_set()

        tk.Label(
            dialog, text="PLUGIN MANAGER", bg=APP_BG, fg=CYAN,
            font=("Segoe UI", 13, "bold")
        ).pack(anchor="w", padx=20, pady=(18, 4))
        tk.Label(
            dialog, text="Switch capabilities on or off. Write, external, and system actions still require approval.",
            bg=APP_BG, fg=MUTED, wraplength=470, justify="left",
            font=("Segoe UI", 9)
        ).pack(anchor="w", padx=20, pady=(0, 12))

        for plugin in self.plugin_manager.list_plugins():
            row = tk.Frame(dialog, bg=PANEL_BG, highlightbackground=BORDER, highlightthickness=1)
            row.pack(fill="x", padx=18, pady=5)
            variable = tk.BooleanVar(value=plugin["enabled"])
            def toggle(plugin_id=plugin["id"], var=variable):
                try:
                    self.plugin_manager.set_enabled(plugin_id, var.get())
                except PluginError as error:
                    messagebox.showerror("Plugin setting", str(error), parent=dialog)
            tk.Checkbutton(
                row, text=plugin["name"], variable=variable, command=toggle,
                bg=PANEL_BG, fg=TEXT, selectcolor=SIDEBAR_BG,
                activebackground=PANEL_BG, activeforeground=TEXT,
                font=("Segoe UI", 10, "bold")
            ).pack(anchor="w", padx=10, pady=(7, 0))
            tk.Label(
                row, text=plugin["description"] + "  •  " + plugin["permission"].upper(),
                bg=PANEL_BG, fg=MUTED, wraplength=450, justify="left",
                font=("Segoe UI", 8)
            ).pack(anchor="w", padx=30, pady=(0, 7))

        tk.Button(
            dialog, text="CLOSE", command=dialog.destroy,
            bg=ACCENT, fg="white", relief="flat", bd=0,
            padx=18, pady=8, font=("Segoe UI", 9, "bold")
        ).pack(anchor="e", padx=20, pady=14)



if __name__ == "__main__":
    window = tk.Tk()
    app = VinumaApp(window)
    window.mainloop()
