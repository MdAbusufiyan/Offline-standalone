"""About page content for the main application window."""

import tkinter as tk
from tkinter import ttk
import webbrowser

try:
    from .help import _add_help_branding, _scrollable_content
except ImportError:
    from help import _add_help_branding, _scrollable_content


def create_about_page(parent):
    """Build the app's About, attribution, privacy, and beta notices."""
    _canvas, content = _scrollable_content(parent)
    _add_help_branding(parent)
    ttk.Label(content, text="About LAB Buddy", font=("Segoe UI", 20, "bold")).pack(
        anchor="w", pady=(0, 6)
    )
    ttk.Label(
        content,
        text="An independent, locally run toolkit for raw-material costing, "
             "stoichiometry, flow chemistry, molecular drawing, and chemical safety lookups.",
        wraplength=900,
        justify="left",
    ).pack(anchor="w", pady=(0, 16))

    sections = [
        (
            "Beta software and important notice",
            "LAB Buddy is under active development and is provided as a beta tool. "
            "Features, calculations, and displayed data may be incomplete, outdated, "
            "or incorrect. Do not rely on this software as the sole basis for chemical, "
            "laboratory, process, costing, regulatory, or safety decisions. Independently "
            "check inputs, units, assumptions, calculations, and results; have qualified "
            "personnel review them before use. This software is not a substitute for a "
            "current supplier Safety Data Sheet (SDS), a formal risk assessment, validated "
            "procedures, or professional advice. Use of the tool does not guarantee any "
            "particular result. The application and third-party data are provided without "
            "a guarantee of accuracy, completeness, or fitness for a particular purpose.",
            (),
        ),
        (
            "External data sources and attribution",
            "Chemical names, properties, identifiers, structure images, and available GHS "
            "information are retrieved from PubChem, provided by the U.S. National Library "
            "of Medicine (NLM/NIH). PubChem records may include information from multiple "
            "contributors; review the individual record and its source details. LAB Buddy "
            "is independent and is not endorsed by PubChem, NLM, or NIH.",
            (("PubChem", "https://pubchem.ncbi.nlm.nih.gov/"),
             ("PubChem PUG REST API", "https://pubchem.ncbi.nlm.nih.gov/docs/pug-rest")),
        ),
        (
            "Wikipedia safety information",
            "Some hazard and NFPA fields are extracted from English Wikipedia article "
            "infoboxes. The Safety page's Open Wiki source button links to the article used "
            "for a result. Wikipedia text is generally available under CC BY-SA 4.0 (some "
            "content may have different terms). If you redistribute Wikipedia-derived "
            "material, credit the specific article, link to its license, indicate changes, "
            "and follow the applicable license terms. The extracted information may be "
            "incomplete or out of date.",
            (("Wikipedia copyright and reuse information",
              "https://en.wikipedia.org/wiki/Wikipedia:Copyrights"),
             ("Creative Commons Attribution-ShareAlike 4.0",
              "https://creativecommons.org/licenses/by-sa/4.0/")),
        ),
        (
            "Safety Data Sheet search",
            "If SERPER_API_KEY or SERPER_API_KEYS is configured, the app can send a chemical "
            "name to Serper's search API and display links to potentially relevant SDS "
            "documents. Serper provides search results; SDS files remain hosted by their "
            "respective publishers. Confirm the chemical identity, supplier, document "
            "revision, and applicability before relying on an SDS. The configured Serper "
            "API key is sent to Serper to authenticate these searches. Serper is not "
            "affiliated with or endorsed by Google.",
            (("Serper API terms", "https://serper.dev/terms"),),
        ),
        (
            "Privacy and local data",
            "The current app has no developer-operated account service, telemetry, or "
            "analytics, and it does not automatically send your calculator entries or "
            "workbooks to the developer. Safety lookups do make internet requests directly "
            "to PubChem and Wikipedia; optional SDS searches go to Serper when configured. "
            "Those providers receive the lookup query and may receive connection metadata "
            "such as your IP address. Avoid entering confidential chemical or project "
            "information into online lookups, and review each provider's terms and privacy "
            "practices. Safety search results are cached on this computer under "
            "%LOCALAPPDATA%\\LabBuddy\\backend. Excel files are imported from or saved to "
            "locations you choose.",
            (),
        ),
        (
            "Molecular drawing",
            "The Atom Draw feature uses RDKit for cheminformatics and structure operations.",
            (("RDKit", "https://www.rdkit.org/"),),
        ),
    ]
    for title, description, links in sections:
        section = ttk.LabelFrame(content, text=title, padding=12)
        section.pack(fill="x", expand=True, pady=(0, 14))
        ttk.Label(section, text=description, wraplength=950, justify="left").pack(
            anchor="w", fill="x", pady=(0, 6) if links else 0
        )
        for label, url in links:
            _add_external_link(section, label, url)


def _add_external_link(parent, text, url):
    link = ttk.Label(
        parent,
        text=text,
        foreground="#0B5ED7",
        cursor="hand2",
        font=("Segoe UI", 9, "underline"),
    )
    link.pack(anchor="w", pady=2)
    link.bind("<Button-1>", lambda _event: webbrowser.open_new_tab(url))
