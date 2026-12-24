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

RMC Workspace is licensed as an open-source project under the
[MIT License](LICENSE), copyright (c) 2026 Md Abusufiyan.

The MIT License applies to the original source code, documentation, and
repository-authored files contributed to this project, unless a file or
directory explicitly identifies a different license. It permits use,
modification, redistribution, sublicensing, and commercial use, subject to
the full terms and conditions in [LICENSE](LICENSE).

Redistributing this project, in source or executable form, must include:

- the copyright notice;
- the complete MIT License text; and
- notices for any third-party code or assets whose terms require attribution.

See [NOTICE.md](NOTICE.md) for the redistribution checklist, third-party
software summary, trademarks, data and safety limitations, and project
boundary details.
