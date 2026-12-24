 LAB Buddy

LAB Buddy is a local desktop chemistry-planning workspace built with Python and Tkinter. It brings several focused tools into one window so a chemist or process-development user can move from recipe costing to reaction stoichiometry, flow formulation, molecular drawing, and safety-reference lookup without switching applications.

 What is included

 RMC Calculator

Calculates raw-material requirements and cost through a multi-stage recipe. It supports starting materials, reagents, solvents, intermediates, and final stages; yield, recovery, equivalent, density, strength, and unit-cost inputs; backward propagation from the target batch quantity; consumed-quantity calculations; material cost; final unit cost; and cost-share reporting.

 Stoichiometry Calculator

Calculates reaction quantities from a KSM or base quantity. It supports moles, assay-corrected mass, stoichiometric moles, reagent requirements, reagent mass, liquid volume, prepared solvent volume, molarity volume, and normality volume. The table enables or locks fields according to the selected role and dosing mode.

 Flow Chemistry Calculator

Converts a recipe into reactor-feed information. It calculates component moles, stream concentrations, stream flow rates, flow ratios relative to the KSM stream, total reactor flow, preparation volume, stream sufficiency, and a scale factor when a stream is short.

 Atom Draw

Provides an editable canvas for atoms, bonds, rings, functional groups, reaction arrows, labels, plus signs, and conditions. It includes selection, movement, erase, copy/paste, undo/redo, SMILES import, Molfile export, structure checks, and optional RDKit-backed cleanup and descriptors.

 Safety + SDS

Looks up chemical identity and public safety references. Depending on configuration and provider availability, it can show PubChem identity and properties, GHS information, Wikipedia-derived fields, NFPA values, structure images, and SDS search results. Results can be cached locally for reuse when a matching online lookup is unavailable.

 Architecture

The application starts at `main.py`, which creates `MasterWindow` in `master_ui.py`. The master window hosts the main tabs and delegates each tool to its own UI and calculation modules:

| Area | UI | Calculation / backend |

| RMC | `rmc_ui.py` | `rmc_math_engine.py` |
| Stoichiometry | `stoichiometry_ui.py` | `stoichiometry_engine.py` |
| Flow | `flow_ui.py` | `flow_engine.py` |
| Drawing | `draw.py` | Optional RDKit integration |
| Safety | `safety_search.py` | `safety_engine.py`, `safety_backend.py` |
| Workbooks | UI-specific actions | `spreadsheet_io.py` |

The calculation engines are separated from most interface logic so their validation and numeric behavior can be tested independently. Excel import/export is handled through `openpyxl`. `tksheet` provides spreadsheet-like tables, Pillow handles image/icon work, and RDKit is used where available for chemistry-aware drawing operations.

 Installation

From the repository root:

powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt


Run the suite:

powershell
python MYRMC/main.py


The application is primarily developed for Windows. The `LABBuddy.spec` file contains the PyInstaller configuration used to build a windowed executable and includes the application icon, assets, safety add-ons, and RDKit collection.

 Excel files

The `add-ons/` directory contains example workbooks and test fixtures for the calculation tools. Users can import templates and export reports from the relevant tool. Imported calculated output should be reviewed and recalculated after changing source inputs.

 Configuration and optional services

The core calculators work locally. Safety lookup can use public providers and optional SDS search integration. Network results may change, fail, or be incomplete; the Safety documentation explains source limitations and responsible use.

 Validation and testing

The repository includes calculation test modules and workbook fixtures under `add-ons/`. Before relying on a change, run the relevant test suite from the directory containing the test module, for example:

powershell
python -m unittest discover -s add-ons -p "test_*.py" -v


Use the supplied workbooks and test guides for UI-level verification of imported values, expected outputs, validation errors, and report generation.

 Limitations

LAB Buddy is a planning toolkit, not a validated manufacturing execution system. It does not establish reaction feasibility, process safety, kinetic behavior, heat transfer, mixing performance, tubing hold-up, gas evolution, or regulatory compliance. All production use requires independent technical review.

 Detailed tool documentation

- [RMC Calculator](docs/RMC_CALCULATOR.md)
- [Stoichiometry Calculator](docs/STOICHIOMETRY.md)
- [Flow Chemistry Calculator](docs/FLOW_CHEMISTRY.md)
- [Atom Draw](docs/ATOM_DRAW.md)
- [Safety + SDS](docs/SAFETY_SDS.md)

## License

The LAB Buddy source code and repository-authored documentation are covered
by the [MIT License](../LICENSE). Redistribution and bundled-application
requirements are described in the [project notice](../NOTICE.md).
