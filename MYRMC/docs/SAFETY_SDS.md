# Safety + SDS

The Safety + SDS tool provides a convenient local interface for collecting public chemical identity and hazard-reference information. It is a research and planning aid, not an authoritative safety system.

## Lookup workflow

1. Enter or select a chemical name, identifier, or synonym.
2. Use autocomplete or choose the intended compound when suggestions are available.
3. Retrieve public compound and safety information.
4. Review identity, synonyms, structure, GHS fields, NFPA values, and source links.
5. Search for SDS documents when the optional search integration is configured.
6. Save selected properties to a chemical log workbook if needed.

## Information sources

Depending on availability, the tool can use:

- **PubChem** for compound identity, synonyms, properties, structure images, and available GHS data.
- **Wikipedia** for selected infobox fields and NFPA-related values.
- **Serper**, when configured, for discovering candidate SDS PDF links.
- **A local cache** for matching previously retrieved records when online retrieval fails.

The provider and source link should be reviewed for every result. Public data can be incomplete, stale, incorrectly matched, or unavailable.

## Local cache and privacy

Safety profiles are cached locally with a checksum. A cache match may be used as an offline fallback. Public lookups send the query to the relevant provider. Do not enter confidential project information into an external lookup. When SDS search is enabled, the configured API key is used with the search provider and the returned links still require identity, supplier, and revision checks.

## SDS handling

An SDS search result is a discovery link, not an automatically verified document. Before using an SDS, confirm:

- Chemical identity and CAS/identifier
- Supplier or manufacturer
- Document revision and issue date
- Concentration and grade applicability
- Jurisdiction and intended use
- Whether it is the current supplier document

## Implementation

The main interface is in `MYRMC/safety_search.py`. Lookup and cache orchestration are in `MYRMC/safety_engine.py`. Provider parsing and optional integrations are in `MYRMC/safety_backend.py` and the safety add-ons.

## Responsible-use warning

Use current supplier SDS documents and formal risk assessments as the authoritative working references. This tool does not establish that a chemical is safe, that a reaction is feasible, or that a process meets regulatory requirements. Qualified personnel must review hazards, controls, exposure limits, incompatibilities, waste handling, emergency response, and site-specific requirements.
