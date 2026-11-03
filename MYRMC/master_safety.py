"""PubChem safety explorer with an NFPA diamond using its existing data pipeline."""

import sys
import webbrowser
from pathlib import Path
import tkinter as tk

_REPOSITORY_ROOT = Path(__file__).resolve().parent.parent
if str(_REPOSITORY_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPOSITORY_ROOT))

from MYRMC.safety_search import PubChemScraperApp


_NFPA_COLORS = {
    "H": "#168dcc",
    "F": "#ef2535",
    "R": "#ffd42a",
    "S": "#ffffff",
}


def _parse_nfpa(value):
    """Parse labeled NFPA values without relying on their display order."""
    import re

    return {
        match.group(1).upper(): match.group(2).strip()
        for match in re.finditer(r"(?:^|[,;])\s*([HFRS])\s*:\s*([^,;]*)", value or "", re.I)
    }


class MasterSafetyApp(PubChemScraperApp):
    """Keep the explorer's PubChem → Wikipedia/SDS flow and add NFPA display."""

    def __init__(self, root):
        super().__init__(root)
        if isinstance(root, (tk.Tk, tk.Toplevel)):
            root.title("MYRMC Chemical Safety")
        self._create_nfpa_diamond()
        self._layout_hazard_contents()
        self._add_safety_controls()

    def _add_safety_controls(self):
        search_box = self.name_entry.master
        self.wiki_open_button = tk.Button(
            search_box,
            text="Open Wiki source",
            command=self.open_wikipedia_source,
            state="disabled",
            font=("Arial", 9),
            padx=5,
        )
        self.wiki_open_button.pack(side="right", padx=(4, 0))

    def _create_nfpa_diamond(self):
        self.nfpa_canvas = tk.Canvas(
            self.hazard_frame,
            width=156,
            height=140,
            bg="black",
            highlightthickness=0,
            bd=0,
        )
        self.nfpa_canvas.place(relx=1.0, x=-4, y=0, anchor="ne")
        self._draw_nfpa_diamond({})

    def _layout_hazard_contents(self):
        for child in self.hazard_frame.winfo_children():
            if child is self.nfpa_canvas:
                continue
            child.pack_forget()
            child.place(relx=0.32, rely=0.5, anchor="center", relwidth=0.62)

    def _draw_nfpa_diamond(self, values):
        canvas = self.nfpa_canvas
        canvas.delete("all")
        center_x, center_y, radius = 78, 59, 48
        edge_offset = radius / 2
        quadrants = {
            "H": (
                (center_x - radius, center_y),
                (center_x - edge_offset, center_y - edge_offset),
                (center_x, center_y),
                (center_x - edge_offset, center_y + edge_offset),
            ),
            "F": (
                (center_x, center_y - radius),
                (center_x + edge_offset, center_y - edge_offset),
                (center_x, center_y),
                (center_x - edge_offset, center_y - edge_offset),
            ),
            "R": (
                (center_x + radius, center_y),
                (center_x + edge_offset, center_y + edge_offset),
                (center_x, center_y),
                (center_x + edge_offset, center_y - edge_offset),
            ),
            "S": (
                (center_x, center_y + radius),
                (center_x - edge_offset, center_y + edge_offset),
                (center_x, center_y),
                (center_x + edge_offset, center_y + edge_offset),
            ),
        }
        for key, points in quadrants.items():
            coords = [coordinate for point in points for coordinate in point]
            canvas.create_polygon(
                *coords,
                fill=_NFPA_COLORS[key],
                outline="#171717",
                width=2,
            )

        canvas.create_polygon(
            center_x,
            center_y - radius,
            center_x + radius,
            center_y,
            center_x,
            center_y + radius,
            center_x - radius,
            center_y,
            fill="",
            outline="#171717",
            width=2,
        )
        positions = {
            "H": (center_x - edge_offset, center_y),
            "F": (center_x, center_y - edge_offset),
            "R": (center_x + edge_offset, center_y),
            "S": (center_x, center_y + edge_offset),
        }
        for key, (x, y) in positions.items():
            canvas.create_text(
                x,
                y - 5,
                text=key,
                fill="#111111",
                font=("Segoe UI", 7, "bold"),
            )
            canvas.create_text(
                x,
                y + 6,
                text=values.get(key) or "-",
                fill="#111111",
                font=("Segoe UI", 10, "bold"),
            )
        canvas.create_text(
            center_x,
            126,
            text="NFPA 704",
            fill="white",
            font=("Segoe UI", 8, "bold"),
        )

    def _refresh_nfpa(self):
        data = self.current_data or {}
        wiki = data.get("wikipedia_safety") or {}
        self._draw_nfpa_diamond(_parse_nfpa(wiki.get("NFPA 704", "")))

    def display_ghs_images(self, images, labels):
        for child in self.hazard_frame.winfo_children():
            if child is not self.nfpa_canvas:
                child.destroy()

        if not images:
            self.hazard_label = tk.Label(
                self.hazard_frame,
                text="No GHS pictograms",
                bg="black",
                fg="gray",
            )
            self.hazard_label.place(relx=0.32, rely=0.5, anchor="center", relwidth=0.62)
            return

        image_container = tk.Frame(self.hazard_frame, bg="black")
        image_container.place(relx=0.32, rely=0.5, anchor="center", relwidth=0.62)
        for photo, label in zip(images, labels):
            pictogram = tk.Frame(image_container, bg="black")
            pictogram.pack(side="left", expand=True, padx=4, pady=4)
            image_label = tk.Label(pictogram, image=photo, bg="black")
            image_label.image = photo
            image_label.pack()
            tk.Label(
                pictogram,
                text=label,
                bg="black",
                fg="white",
                font=("Arial", 8, "bold"),
                wraplength=90,
            ).pack()
        self._layout_hazard_contents()

    def clear_results(self):
        super().clear_results()
        self._create_nfpa_diamond()
        self._layout_hazard_contents()
        if hasattr(self, "wiki_open_button"):
            self.wiki_open_button.configure(state="disabled")

    def search_chemical(self):
        super().search_chemical()
        if self.current_data:
            wikipedia_safety = self.current_data.get("wikipedia_safety") or {}
            self.wiki_open_button.configure(
                state="normal" if wikipedia_safety.get("source_url") else "disabled"
            )
        elif hasattr(self, "wiki_open_button"):
            self.wiki_open_button.configure(state="disabled")
        self._refresh_nfpa()
        self._layout_hazard_contents()

    def open_wikipedia_source(self):
        safety = (self.current_data or {}).get("wikipedia_safety") or {}
        source = safety.get("source_url")
        if source:
            webbrowser.open_new_tab(source)


def main():
    root = tk.Tk()
    MasterSafetyApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
