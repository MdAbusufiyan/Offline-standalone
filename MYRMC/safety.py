"""Tkinter safety lookup UI backed by the repository's safety providers."""

import importlib
import importlib.util
import os
from pathlib import Path
import queue
import re
import sys
import threading
import webbrowser
from tkinter import filedialog, messagebox, ttk
import tkinter as tk


_REPOSITORY_ROOT = Path(__file__).resolve().parent.parent
_SAFETY_PACKAGE = _REPOSITORY_ROOT / "safety"
_BACKEND_PACKAGE_NAME = "_rmc_safety_backend"


def _load_safety_backend():
    """Load the safety package without colliding with this module's name."""
    package = sys.modules.get(_BACKEND_PACKAGE_NAME)
    if package is None:
        spec = importlib.util.spec_from_file_location(
            _BACKEND_PACKAGE_NAME,
            _SAFETY_PACKAGE / "__init__.py",
            submodule_search_locations=[str(_SAFETY_PACKAGE)],
        )
        if spec is None or spec.loader is None:
            raise ImportError(f"Unable to load safety providers from {_SAFETY_PACKAGE}")
        package = importlib.util.module_from_spec(spec)
        sys.modules[_BACKEND_PACKAGE_NAME] = package
        spec.loader.exec_module(package)
    return importlib.import_module(f"{_BACKEND_PACKAGE_NAME}.safety")


_backend = _load_safety_backend()
fetch_sds_safety = _backend.fetch_sds_safety
fetch_wikipedia_safety = _backend.fetch_wikipedia_safety

_ASSET_DIR = _SAFETY_PACKAGE / "assets"
_PICTOGRAM_DIR = _ASSET_DIR / "pictograms"

_PICTOGRAMS = (
    ("corrosion.png", ("corrosion", "corrosive", "skin corrosion", "eye damage", "burns skin", "damages")),
    ("flame.png", ("flame", "flammable", "pyrophoric", "self-heating", "organic peroxide", "emits flammable gas")),
    ("Explosives.png", ("exploding bomb", "explosive", "self reactive", "self-reactive")),
    ("Gases Under Pressure.png", ("gas cylinder", "gases under pressure", "compressed gas")),
    ("health.png", ("health hazard", "carcinogen", "respiratory sensitizer", "target organ")),
    ("exclamation.png", ("exclamation", "irritant", "harmful", "acute toxicity")),
    ("oxidizer.png", ("flame over circle", "oxidizer", "oxidizing")),
    ("skull.png", ("skull", "fatal", "toxic")),
    ("environment.png", ("environment", "aquatic", "toxic to aquatic")),
)

_NFPA_COLORS = {
    "H": ("#168dcc", "Health"),
    "F": ("#ef2535", "Flammability"),
    "R": ("#ffd42a", "Instability"),
    "S": ("#ffffff", "Special"),
}


def _pictogram_files(pictogram_text):
    text = (pictogram_text or "").casefold()
    matched = []
    for filename, aliases in _PICTOGRAMS:
        if any(
            alias in text and not (alias == "flame" and "flame over circle" in text)
            for alias in aliases
        ):
            matched.append(filename)
    return matched


def _parse_nfpa(value):
    result = {}
    for match in re.finditer(r"(?:^|[,;])\s*([HFRS])\s*:\s*([^,;]*)", value or "", re.I):
        result[match.group(1).upper()] = match.group(2).strip()
    return result


class SafetyUI(ttk.Frame):
    """Chemical safety profile, GHS symbol, NFPA 704, and SDS viewer."""

    def __init__(self, parent):
        super().__init__(parent, padding=18)
        self.pack(fill="both", expand=True)
        self._results = queue.Queue()
        self._searching = False
        self._compound_names = []
        self._wikipedia_data = None
        self._sds_data = None
        self._pictogram_images = []
        self._create_layout()
        self.after(100, self._drain_results)

    def _create_layout(self):
        header = ttk.Frame(self)
        header.pack(fill="x")
        ttk.Label(header, text="Chemical Safety", font=("Segoe UI", 22, "bold")).pack(anchor="w")
        ttk.Label(
            header,
            text="Look up hazard information, GHS pictograms, NFPA 704 ratings, and safety data sheets.",
            wraplength=900,
        ).pack(anchor="w", pady=(3, 14))

        search = ttk.LabelFrame(self, text="Find a chemical", padding=10)
        search.pack(fill="x", pady=(0, 12))
        self.query_var = tk.StringVar()
        self.query_entry = ttk.Entry(search, textvariable=self.query_var, font=("Segoe UI", 11))
        self.query_entry.pack(side="left", fill="x", expand=True, padx=(0, 8))
        self.query_entry.bind("<Return>", lambda _event: self.search())
        self.search_button = ttk.Button(search, text="Search", command=self.search)
        self.search_button.pack(side="left")
        self.clear_button = ttk.Button(search, text="Clear", command=self.clear)
        self.clear_button.pack(side="left", padx=(6, 0))

        self.status_var = tk.StringVar(value="Enter a chemical name to search online sources.")
        ttk.Label(self, textvariable=self.status_var, foreground="#52616b").pack(anchor="w", pady=(0, 8))

        self.tabs = ttk.Notebook(self)
        self.tabs.pack(fill="both", expand=True)
        self.overview_tab = ttk.Frame(self.tabs, padding=14)
        self.hazards_tab = ttk.Frame(self.tabs, padding=14)
        self.sds_tab = ttk.Frame(self.tabs, padding=14)
        self.sources_tab = ttk.Frame(self.tabs, padding=14)
        self.tabs.add(self.overview_tab, text="Overview")
        self.tabs.add(self.hazards_tab, text="GHS & NFPA")
        self.tabs.add(self.sds_tab, text="Safety Data Sheets")
        self.tabs.add(self.sources_tab, text="Sources & Notes")
        self._build_overview()
        self._build_hazards()
        self._build_sds()
        self._build_sources()

    def _build_overview(self):
        self.compound_title = ttk.Label(
            self.overview_tab, text="No chemical selected", font=("Segoe UI", 16, "bold")
        )
        self.compound_title.pack(anchor="w", pady=(0, 10))
        cards = ttk.Frame(self.overview_tab)
        cards.pack(fill="x", pady=(0, 12))
        signal_card = ttk.LabelFrame(cards, text="Signal word", padding=10)
        signal_card.pack(side="left", fill="both", expand=True, padx=(0, 6))
        nfpa_card = ttk.LabelFrame(cards, text="NFPA 704", padding=10)
        nfpa_card.pack(side="left", fill="both", expand=True, padx=(6, 0))
        self.signal_value = ttk.Label(signal_card, text="—", font=("Segoe UI", 16, "bold"))
        self.signal_value.pack(anchor="w")
        self.nfpa_value = ttk.Label(nfpa_card, text="Not found", font=("Segoe UI", 12, "bold"))
        self.nfpa_value.pack(anchor="w")

        profile = ttk.LabelFrame(self.overview_tab, text="Reported hazard information", padding=8)
        profile.pack(fill="both", expand=True)
        self.profile_text = tk.Text(profile, wrap="word", height=12, padx=8, pady=8, state="disabled")
        scrollbar = ttk.Scrollbar(profile, orient="vertical", command=self.profile_text.yview)
        self.profile_text.configure(yscrollcommand=scrollbar.set)
        self.profile_text.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

    def _build_hazards(self):
        self.pictogram_heading = ttk.Label(
            self.hazards_tab, text="GHS pictograms reported by the source", font=("Segoe UI", 12, "bold")
        )
        self.pictogram_heading.pack(anchor="w")
        self.pictogram_frame = ttk.Frame(self.hazards_tab)
        self.pictogram_frame.pack(fill="x", pady=(8, 14))
        self.pictogram_message = ttk.Label(
            self.pictogram_frame,
            text="Search for a chemical to see any pictograms reported by the source.",
            wraplength=700,
        )
        self.pictogram_message.pack(anchor="w")

        nfpa_section = ttk.LabelFrame(self.hazards_tab, text="NFPA 704 rating", padding=10)
        nfpa_section.pack(fill="x")
        nfpa_content = ttk.Frame(nfpa_section)
        nfpa_content.pack(fill="x")
        self.nfpa_canvas = tk.Canvas(nfpa_content, width=190, height=180, highlightthickness=0)
        self.nfpa_canvas.pack(side="left", padx=(0, 16))
        self._draw_nfpa_diamond({})
        ttk.Label(
            nfpa_content,
            text="Health · Flammability · Instability · Special hazard\n"
                 "Values are displayed only when reported by the source.",
            justify="left",
            wraplength=400,
        ).pack(side="left", anchor="center")
        legend_path = _ASSET_DIR / "nfpa.png"
        if legend_path.is_file():
            try:
                legend = tk.PhotoImage(file=str(legend_path))
                scale = max(1, (max(legend.width(), legend.height()) + 179) // 180)
                self.nfpa_legend = legend.subsample(scale, scale) if scale > 1 else legend
                self.nfpa_canvas.create_image(95, 90, image=self.nfpa_legend)
                self._draw_nfpa_values({})
            except tk.TclError:
                self.nfpa_legend = None

    def _build_sds(self):
        ttk.Label(
            self.sds_tab,
            text="Verified PDF links returned by the SDS search provider.",
            wraplength=800,
        ).pack(anchor="w", pady=(0, 8))
        list_frame = ttk.Frame(self.sds_tab)
        list_frame.pack(fill="both", expand=True)
        self.sds_list = tk.Listbox(list_frame, height=10, activestyle="dotbox")
        scrollbar = ttk.Scrollbar(list_frame, orient="vertical", command=self.sds_list.yview)
        self.sds_list.configure(yscrollcommand=scrollbar.set)
        self.sds_list.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        self.sds_list.bind("<Double-Button-1>", lambda _event: self.open_selected_sds())
        actions = ttk.Frame(self.sds_tab)
        actions.pack(fill="x", pady=(8, 0))
        ttk.Button(actions, text="Open selected PDF", command=self.open_selected_sds).pack(side="left")
        ttk.Button(actions, text="Copy link", command=self.copy_selected_sds).pack(side="left", padx=8)

    def _build_sources(self):
        self.source_summary = ttk.Label(
            self.sources_tab,
            text="Search results include public chemical safety information and SDS PDF links.",
            justify="left",
            wraplength=800,
        )
        self.source_summary.pack(anchor="w", pady=(0, 12))
        self.source_link = ttk.Label(self.sources_tab, text="", foreground="#0563c1", cursor="hand2")
        self.source_link.pack(anchor="w")
        self.source_link.bind("<Button-1>", lambda _event: self._open_source())
        ttk.Separator(self.sources_tab).pack(fill="x", pady=12)
        ttk.Label(
            self.sources_tab,
            text="Safety information is for reference only. Confirm hazards and handling requirements "
                 "against the current supplier SDS and your organization's procedures. Online data may "
                 "be incomplete or out of date.",
            justify="left",
            wraplength=850,
        ).pack(anchor="w")
        actions = ttk.Frame(self.sources_tab)
        actions.pack(anchor="w", pady=(16, 0))
        ttk.Button(actions, text="Export report…", command=self.export_report).pack(side="left")
        ttk.Button(actions, text="Copy report", command=self.copy_report).pack(side="left", padx=8)

    def search(self):
        if self._searching:
            return
        names = [name.strip() for name in re.split(r"[,;\n]+", self.query_var.get()) if name.strip()]
        if not names:
            messagebox.showwarning("Chemical required", "Enter at least one chemical name to search.", parent=self)
            self.query_entry.focus_set()
            return

        self._searching = True
        self._compound_names = names
        self.search_button.configure(state="disabled")
        self.clear_button.configure(state="disabled")
        self.status_var.set(f"Searching safety sources for {', '.join(names)}…")
        self._clear_results()
        threading.Thread(target=self._lookup, args=(names,), daemon=True).start()

    def _lookup(self, names):
        wiki_data = None
        sds_data = None
        errors = []
        try:
            wiki_data = fetch_wikipedia_safety(names)
        except Exception as exc:
            errors.append(f"Wikipedia lookup failed: {exc}")
        try:
            sds_data = fetch_sds_safety(names)
        except Exception as exc:
            errors.append(f"SDS search failed: {exc}")
        self._results.put((wiki_data, sds_data, errors))

    def _drain_results(self):
        try:
            wiki_data, sds_data, errors = self._results.get_nowait()
        except queue.Empty:
            self.after(100, self._drain_results)
            return
        self._searching = False
        self.search_button.configure(state="normal")
        self.clear_button.configure(state="normal")
        self._wikipedia_data = wiki_data or {}
        self._sds_data = sds_data or {}
        self._render_results(errors)
        self.after(100, self._drain_results)

    def _clear_results(self):
        self._wikipedia_data = {}
        self._sds_data = {}
        self.compound_title.configure(text="Searching…")
        self.signal_value.configure(text="—")
        self.nfpa_value.configure(text="Not found")
        self._set_profile_text("")
        self._draw_nfpa_diamond({})
        self.sds_list.delete(0, tk.END)
        self.source_link.configure(text="")
        for child in self.pictogram_frame.winfo_children():
            child.destroy()

    def _render_results(self, errors):
        wiki = self._wikipedia_data
        sds = self._sds_data
        compound = ", ".join(self._compound_names)
        self.compound_title.configure(text=compound)

        fields = (
            "Main hazards",
            "Pictograms",
            "Signal word",
            "Hazard statements",
            "Precautionary statements",
            "NFPA 704",
        )
        lines = []
        for field in fields:
            value = wiki.get(field) or "Not found"
            lines.extend((f"{field}:", str(value), ""))
        self._set_profile_text("\n".join(lines).rstrip())

        signal = wiki.get("Signal word") or "Not found"
        self.signal_value.configure(text=signal)
        nfpa = wiki.get("NFPA 704") or "Not found"
        self.nfpa_value.configure(text=nfpa)
        self._draw_nfpa_diamond(_parse_nfpa(nfpa))
        self._render_pictograms(wiki.get("Pictograms", ""))

        links = [value for key, value in sorted((sds or {}).items()) if key.startswith("SDS_Link_") and value]
        for index, link in enumerate(links, start=1):
            self.sds_list.insert(tk.END, f"SDS {index}: {link}")
        if not links:
            self.sds_list.insert(tk.END, "No verified SDS PDFs found.")
            if not os.getenv("SERPER_API_KEY") and not os.getenv("SERPER_API_KEYS"):
                self.sds_list.insert(tk.END, "Configure SERPER_API_KEY or SERPER_API_KEYS to enable SDS search.")

        source_url = wiki.get("source_url", "")
        self._source_url = source_url
        self.source_link.configure(text=source_url or "No Wikipedia source page found")
        if wiki or links:
            status = "Lookup complete."
        else:
            status = "No safety data was found for this search."
        if errors:
            status += " " + " ".join(errors)
        self.status_var.set(status)

    def _render_pictograms(self, pictogram_text):
        for child in self.pictogram_frame.winfo_children():
            child.destroy()
        files = _pictogram_files(pictogram_text)
        if not files:
            self.pictogram_message = ttk.Label(
                self.pictogram_frame,
                text="No GHS pictograms were reported by the available source.",
                wraplength=700,
            )
            self.pictogram_message.pack(anchor="w")
            return
        self._pictogram_images = []
        labels = {
            filename: next((alias.title() for alias in aliases if alias in (pictogram_text or "").casefold()), filename[:-4])
            for filename, aliases in _PICTOGRAMS
        }
        for filename in files:
            item = ttk.Frame(self.pictogram_frame, padding=8)
            item.pack(side="left", anchor="n")
            asset = _PICTOGRAM_DIR / filename
            try:
                image = tk.PhotoImage(file=str(asset))
                scale = max(1, (max(image.width(), image.height()) + 95) // 96)
                if scale > 1:
                    image = image.subsample(scale, scale)
                self._pictogram_images.append(image)
                ttk.Label(item, image=image).pack()
            except tk.TclError as exc:
                ttk.Label(item, text=f"Unable to load {filename}: {exc}").pack()
            ttk.Label(item, text=labels[filename], wraplength=120, justify="center").pack(pady=(4, 0))

    def _draw_nfpa_diamond(self, values):
        canvas = self.nfpa_canvas
        canvas.delete("all")
        if getattr(self, "nfpa_legend", None):
            canvas.create_image(95, 90, image=self.nfpa_legend)
            self._draw_nfpa_values(values)
            return
        center_x, center_y, radius = 95, 88, 70
        points = {
            "H": (center_x - radius, center_y, center_x, center_y - radius, center_x, center_y),
            "F": (center_x, center_y - radius, center_x + radius, center_y, center_x, center_y),
            "R": (center_x, center_y, center_x + radius, center_y, center_x, center_y + radius),
            "S": (center_x - radius, center_y, center_x, center_y, center_x, center_y + radius),
        }
        outlines = {
            "H": (center_x - radius, center_y, center_x, center_y - radius, center_x + radius, center_y,
                  center_x, center_y + radius),
        }
        for key, coords in points.items():
            canvas.create_polygon(*coords, fill=_NFPA_COLORS[key][0], outline="#222222", width=2)
            x = center_x + (-27 if key in ("H", "S") else 27)
            y = center_y + (-27 if key in ("H", "F") else 27)
            canvas.create_text(x, y, text=values.get(key, ""), font=("Segoe UI", 16, "bold"))
        canvas.create_polygon(*outlines["H"], fill="", outline="#222222", width=3)

    def _draw_nfpa_values(self, values):
        positions = {"H": (60, 90), "F": (95, 55), "R": (130, 90), "S": (95, 125)}
        for key, (x, y) in positions.items():
            self.nfpa_canvas.create_text(x, y, text=values.get(key, ""), fill="#111111", font=("Segoe UI", 15, "bold"))

    def _set_profile_text(self, text):
        self.profile_text.configure(state="normal")
        self.profile_text.delete("1.0", tk.END)
        self.profile_text.insert("1.0", text)
        self.profile_text.configure(state="disabled")

    def _selected_sds_url(self):
        selection = self.sds_list.curselection()
        if not selection:
            return ""
        links = [value for key, value in sorted((self._sds_data or {}).items()) if key.startswith("SDS_Link_") and value]
        index = selection[0]
        return links[index] if index < len(links) else ""

    def open_selected_sds(self):
        url = self._selected_sds_url()
        if not url:
            messagebox.showinfo("Select a document", "Select an SDS link first.", parent=self)
            return
        webbrowser.open_new_tab(url)

    def copy_selected_sds(self):
        url = self._selected_sds_url()
        if not url:
            messagebox.showinfo("Select a document", "Select an SDS link first.", parent=self)
            return
        self.clipboard_clear()
        self.clipboard_append(url)
        self.status_var.set("SDS link copied to clipboard.")

    def _open_source(self):
        if self._source_url:
            webbrowser.open_new_tab(self._source_url)

    def _report_text(self):
        wiki = self._wikipedia_data or {}
        sds = self._sds_data or {}
        lines = [
            "CHEMICAL SAFETY REPORT",
            f"Chemical: {', '.join(self._compound_names) or self.query_var.get().strip()}",
            "",
        ]
        for field in (
            "Main hazards",
            "Pictograms",
            "Signal word",
            "Hazard statements",
            "Precautionary statements",
            "NFPA 704",
        ):
            lines.append(f"{field}: {wiki.get(field, 'Not found')}")
        lines.extend(("", "Safety Data Sheets:"))
        links = [value for key, value in sorted(sds.items()) if key.startswith("SDS_Link_") and value]
        lines.extend(f"- {link}" for link in links)
        lines.extend(("", f"Wikipedia source: {wiki.get('source_url', 'Not found')}"))
        lines.extend(("", "Reference only. Confirm details against the current supplier SDS."))
        return "\n".join(lines)

    def copy_report(self):
        self.clipboard_clear()
        self.clipboard_append(self._report_text())
        self.status_var.set("Safety report copied to clipboard.")

    def export_report(self):
        path = filedialog.asksaveasfilename(
            parent=self,
            title="Export safety report",
            defaultextension=".txt",
            initialfile="chemical_safety_report.txt",
            filetypes=(("Text files", "*.txt"), ("All files", "*.*")),
        )
        if not path:
            return
        try:
            with open(path, "w", encoding="utf-8") as report:
                report.write(self._report_text())
        except OSError as exc:
            messagebox.showerror("Export failed", f"Could not save the report:\n{exc}", parent=self)
            return
        self.status_var.set(f"Report exported to {path}")

    def clear(self):
        self.query_var.set("")
        self._compound_names = []
        self._clear_results()
        self.compound_title.configure(text="No chemical selected")
        self.status_var.set("Enter a chemical name to search online sources.")
        self.query_entry.focus_set()


def create_safety_ui(parent):
    """Build the safety lookup page inside the workspace."""
    return SafetyUI(parent)


if __name__ == "__main__":
    root = tk.Tk()
    root.title("Chemical Safety")
    root.geometry("1000x720")
    root.minsize(760, 560)
    SafetyUI(root)
    root.mainloop()
