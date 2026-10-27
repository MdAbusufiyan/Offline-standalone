import tkinter as tk
from tkinter import ttk

root = tk.Tk()
root.title("RMC Calculator")
root.geometry("1100x700")
root.minsize(900, 600)

main_frame = ttk.Frame(root, padding=20)
main_frame.pack(fill="both", expand=True)

title_label = ttk.Label(
    main_frame,
    text= "RMC Calculator",
    font=("segoe UI",20, "bold")
)

title_label.pack(anchor='w')

subtitle_label = ttk.Label(
    main_frame,
    text = "Scientific process Planning and Raw material costing"
)

subtitle_label.pack(anchor='w',pady=(4, 16))

separator = ttk.Separator(
    main_frame,
    orient="horizontal"
)

separator.pack(fill='x')

root.mainloop()