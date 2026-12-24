 RMC Workspace

RMC Workspace is a collection of practical software tools for chemical process planning, material calculations, molecular drawing, safety reference lookup, and support-ticket management.

The workspace contains two applications:

1. **LAB Buddy— a local Python desktop suite for chemistry planning.
2. **CareDesk Helpdesk— a Django web application for support-ticket operations.

 Applications

| Application | Location | Purpose |

| LAB Buddy | [`MYRMC/`](MYRMC/) | Integrated chemistry planning desktop application |
| RMC Calculator | [`MYRMC/docs/RMC_CALCULATOR.md`](MYRMC/docs/RMC_CALCULATOR.md) | Raw-material costing and backward recipe calculation |
| Stoichiometry Calculator | [`MYRMC/docs/STOICHIOMETRY.md`](MYRMC/docs/STOICHIOMETRY.md) | Assay correction, equivalents, dosing, and solution-volume calculations |
| Flow Chemistry Calculator | [`MYRMC/docs/FLOW_CHEMISTRY.md`](MYRMC/docs/FLOW_CHEMISTRY.md) | Reactor flow, feed streams, formulation volume, and preparation checks |
| Atom Draw | [`MYRMC/docs/ATOM_DRAW.md`](MYRMC/docs/ATOM_DRAW.md) | Interactive molecule and reaction-scheme editor |
| Safety + SDS | [`MYRMC/docs/SAFETY_SDS.md`](MYRMC/docs/SAFETY_SDS.md) | Chemical identity, hazard references, NFPA, GHS, and SDS discovery |
| CareDesk Helpdesk | [`helpdesk/README.md`](helpdesk/README.md) | Ticket creation, queue management, filtering, and resolution tracking |

 Start LAB Buddy

From the repository root:

powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python MYRMC/main.py


The application opens as a desktop window with tabs for Calculator, Atom Draw, Safety, and About. The Calculator tab contains RMC Calculator, Stoichiometry, Flow Chemistry, and Help.

 Start CareDesk

powershell
cd helpdesk
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install django
python manage.py migrate
python manage.py runserver


Open `http://127.0.0.1:8000/`.

## Build Windows executables

The repository includes PyInstaller specifications for both applications. From the repository root:

```powershell
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
.\build_executables.ps1
```

The executables are written to `dist/`:

- `dist/LABBuddy.exe` launches the local chemistry desktop suite.
- `dist/CareDesk.exe` starts the local CareDesk web server and opens `http://127.0.0.1:8000/` in the default browser.

CareDesk stores its mutable SQLite database in `dist/data/db.sqlite3`. Keep that `data` folder when moving or backing up the Helpdesk application.

 Important scope

These tools support planning and reference work. They do not replace qualified process review, supplier SDS documents, formal risk assessment, validated process calculations, or production-system controls. Confirm units, assumptions, source documents, and outputs independently before using results in laboratory or manufacturing work.

 Documentation map

- [LAB Buddy suite documentation](MYRMC/README.md)
- [RMC Calculator](MYRMC/docs/RMC_CALCULATOR.md)
- [Stoichiometry Calculator](MYRMC/docs/STOICHIOMETRY.md)
- [Flow Chemistry Calculator](MYRMC/docs/FLOW_CHEMISTRY.md)
- [Atom Draw](MYRMC/docs/ATOM_DRAW.md)
- [Safety + SDS](MYRMC/docs/SAFETY_SDS.md)
- [CareDesk Helpdesk](helpdesk/README.md)

## License

RMC Workspace and its original source code are licensed under the
[MIT License](LICENSE).

The MIT License allows anyone to use, copy, modify, merge, publish,
distribute, sublicense, and sell copies of the software, provided that the
copyright notice and license text are included in all copies or substantial
portions of the software.

The software is provided **as-is**, without warranty of any kind. The license
does not grant trademark rights, and it does not replace any applicable
process-safety, laboratory-safety, regulatory, or data-quality requirements.
Third-party dependencies and bundled assets may have their own licenses;
their respective terms remain applicable.
