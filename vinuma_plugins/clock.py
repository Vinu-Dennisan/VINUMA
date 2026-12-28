"""A read-only local date and time plugin."""
from datetime import datetime
PLUGIN = {"id": "clock", "name": "Date and time",
          "description": "Read the computer's local date and time.",
          "permission": "read", "enabled_by_default": True}
def run(parameters: dict) -> str:
    return datetime.now().astimezone().strftime("%A, %d %B %Y at %I:%M %p %Z")
