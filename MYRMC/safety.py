"""Safety tab placeholder with a link to LabBuddy safety tools."""

import tkinter as tk
from tkinter import ttk
import webbrowser


LABBUDDY_URL = "https://labbuddy.org"


def create_safety_ui(parent):
    """Build the in-development safety page inside the master window."""
    page = ttk.Frame(parent, padding=32)
    page.pack(fill="both", expand=True)

    content = ttk.Frame(page)
    content.place(relx=0.5, rely=0.46, anchor="center")

    ttk.Label(
        content,
        text="UNDER DEVELOPMENT",
        font=("Segoe UI", 30, "bold"),
        foreground="#B54708",
    ).pack(pady=(0, 18))

    ttk.Label(
        content,
        text="We sincerely apologize for the inconvenience. The Safety Checking feature is not yet available in this application.",
        font=("Segoe UI", 14),
        justify="center",
        wraplength=620,
    ).pack(pady=(0, 10))

    ttk.Label(
        content,
        text="In the meantime, kindly visit our website to check safety. Thank you for your understanding and patience.",
        font=("Segoe UI", 12),
        justify="center",
    ).pack(pady=(0, 12))

    link = ttk.Label(
        content,
        text="Open labbuddy.org",
        foreground="#0563C1",
        cursor="hand2",
        font=("Segoe UI", 12, "underline"),
    )
    link.pack()
    link.bind("<Button-1>", lambda _event: webbrowser.open(LABBUDDY_URL))

    return page
