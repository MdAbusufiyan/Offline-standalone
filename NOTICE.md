# RMC Workspace Notice

Copyright (c) 2026 Md Abusufiyan

This notice supplements, and does not replace, the [MIT License](LICENSE).
The governing terms for repository-authored materials are the full MIT License
text in `LICENSE`.

## 1. Licensed Project Scope

Unless an individual file, directory, or accompanying license says otherwise,
the MIT License applies to the original project source code, repository-authored
documentation, configuration, test files, templates, and build specifications
contained in this repository.

The MIT License does not automatically transfer ownership of:

- names, brands, logos, or other trademarks;
- data obtained from third-party services;
- public-domain or third-party assets whose terms differ;
- patents or patent rights not covered by an applicable license; or
- rights held by previous or separate contributors.

## 2. Redistribution Checklist

When redistributing source or binary copies, ensure that the distributed
package includes:

1. `LICENSE`, unchanged and complete;
2. this `NOTICE.md`, when redistributing repository-authored materials;
3. applicable notices and license terms for included third-party packages;
4. applicable source-attribution notices for bundled media or assets;
5. any license or notice files required by third-party dependencies;
6. no private credentials, API keys, database records, or personal data; and
7. an accurate identification of modifications made to the original code.

For executable distributions, the license and notices must be accessible to
the user. A text file in the package or an in-product "Licenses" or "About"
screen is acceptable when the underlying license requires inclusion.

## 3. Third-Party Software

The repository may use or bundle software governed by its own licenses. Examples
include, but are not limited to:

| Component | Purpose | Terms |
|---|---|---|
| Django | CareDesk web framework | Third-party license terms apply |
| Streamlit | Declared application dependency | Third-party license terms apply |
| pandas | Tabular data processing | Third-party license terms apply |
| openpyxl | Excel file reading and writing | Third-party license terms apply |
| tksheet | Spreadsheet-style Tkinter interface | Third-party license terms apply |
| RDKit | Molecular structure and descriptor support | Third-party license terms apply |
| Requests | HTTP requests | Third-party license terms apply |
| Pillow | Image processing | Third-party license terms apply |
| PyInstaller | Windows executable packaging | Third-party license terms apply |

Dependency licensing can change between versions. Before release, verify the
license and notice requirements of the exact installed versions and all
transitive dependencies. The presence of a dependency in `requirements.txt`
does not grant additional rights to that dependency or exempt a distribution
from its license.

## 4. Assets and External Data

Assets under `MYRMC/assets/`, image files, pictograms, icons, templates,
workbooks, and example data may have different provenance or usage rights even
when the surrounding source code is MIT licensed. Before redistribution:

- identify the original source and license of each asset;
- preserve applicable copyright and attribution statements;
- obtain permission where the asset license requires it;
- remove or replace any unlicensed or disputed asset; and
- preserve rights notices in derivative or packaged files.

Safety and chemistry results may include or link to data returned by external
providers. Those providers, rather than this project, may control reuse,
redistribution, availability, and accuracy of their data. Review the applicable
provider terms before storing, publishing, or redistributing such results.

## 5. Scientific and Process-Safety Disclaimer

LAB Buddy is a planning, reference, calculation, and training aid. It is not a
validated manufacturing execution system, process hazard analysis, laboratory
control system, professional engineering opinion, or substitute for:

- qualified process or chemical engineering review;
- validated models and instrumentation;
- approved standard operating procedures;
- supplier and manufacturer documentation;
- current Safety Data Sheets;
- process hazard analysis and consequence analysis;
- regulatory review; or
- independent laboratory or production verification.

Calculations may be incomplete or incorrect, unit conversions may be
misinterpreted, external information may be outdated, and safety classifications
may change. Do not rely on this software as the sole basis for a process decision,
emergency response, commercial release, disposal decision, or hazardous operation.

## 6. Data, Privacy, and Security

The project may process local files, tickets, chemical inputs, identifiers,
network requests, cached reference data, and other sensitive information.
Deployments are responsible for:

- restricting access and configuring secure authentication;
- using HTTPS and secure hosting for production services;
- protecting secrets and environment variables;
- setting secure Django settings and rotating the secret key;
- encrypting or controlling backups where required;
- applying retention and deletion policies;
- validating and sanitizing imported files and user data;
- limiting network and provider use; and
- complying with applicable privacy and security law.

The repository's local development settings are not suitable as a production
security configuration without review.

## 7. Trademarks and Naming

Use of project names, logos, or product names does not grant trademark rights.
A fork or redistribution that materially changes the software should use a
distinct name or branding unless the owner has granted permission. Do not imply
endorsement, sponsorship, certification, or affiliation where none exists.

## 8. Warranty and Limitation

The software is provided "AS IS", including all risk arising from use,
installation, modification, integration, and distribution. The MIT License
disclaims warranties and limits liability to the maximum extent permitted by
applicable law. Additional project documentation does not expand any warranty
or create an obligation of support.

## 9. Contributor and Release Guidance

Contributors should ensure that they have the right to submit contributed
content and that it does not include:

- copied third-party code without a compatible license;
- copied proprietary text or assets;
- malware or intentionally harmful functionality;
- private credentials or personal data;
- undisclosed tracked data or secrets; or
- generated content that is not safe or appropriate for its intended use.

Before a public release, maintainers should review dependency licenses, asset
licenses, source-attribution notices, credentials, database contents, and
security-sensitive configuration.
