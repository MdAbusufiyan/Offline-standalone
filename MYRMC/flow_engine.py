"""Flow-chemistry calculation engine: chemistry, formulation and feed-flow balances.

Units
-----
Mass: g; molecular weight: g/mol; amount: mol; volume: mL; density: g/mL;
concentration/molarity: mol/L; normality: equivalents/L; time: min; flow: mL/min.

Core assumptions
----------------
* One KSM feed stream is the stoichiometric reference (alpha = 1).
* All reactive components are expressed as molar equivalents relative to active
  KSM, except normality dosing, which additionally requires an explicit
  equivalents-per-mole n_factor_eq_mol.
* Stream volumes are either estimated additively from component/solvent
  contributions or supplied as measured final volumes. Real solution volumes
  can be non-additive; measured final volumes are preferred.
* Reactor volumetric flow is V_reactor / residence_time. This assumes a
  constant volumetric flow and a liquid, single-phase system. It does not
  model gas evolution, compressibility, density changes, mixing, tubing hold-up,
  or reactor/tubing dead volume.
* Preparation requirement is the desired base preparation volume plus
  discard_count reactor volumes: V_required = V_reactor * preparation_factor
  + discard_count * V_reactor. Here discard_count explicitly means the number
  of full reactor volumes discarded (e.g. priming/steady-state displacement).

This is a material-balance calculator, not a reaction-kinetics or process-safety
model. All outputs are unrounded. See returned warnings for limitations.
"""
from __future__ import annotations

from math import isclose, isfinite
from typing import Any, Mapping, Sequence

ML_PER_L = 1000.0
DEFAULT_ASSAY_PERCENT = 100.0
DEFAULT_STRENGTH_PERCENT = 100.0
DEFAULT_RATIO_TOLERANCE = 1e-4
ROLES = {"KSM", "Reagent", "Catalyst", "Additive"}
DOSING_MODES = {"mass", "molarity", "normality"}


class CalculationError(ValueError):
    """Base exception for invalid or undefined calculations."""


class MissingPhysicalPropertyError(CalculationError):
    """A required density or other physical property is missing."""


class StoichiometryError(CalculationError):
    """Feed streams cannot satisfy the specified stoichiometric ratios."""


class SolventOnlyStreamError(CalculationError):
    """A stream contains solvent but no stoichiometric component."""


class DuplicateIdentifierError(CalculationError):
    """An identifier is duplicated within a collection."""


def _num(value: Any, field: str, *, default: float | None = None) -> float:
    if value is None or (isinstance(value, str) and not value.strip()):
        if default is not None:
            return default
        raise CalculationError(f"{field} is required.")
    if isinstance(value, bool):
        raise CalculationError(f"{field} must be numeric, not boolean.")
    try:
        x = float(value)
    except (TypeError, ValueError) as exc:
        raise CalculationError(f"{field} must be numeric.") from exc
    if not isfinite(x):
        raise CalculationError(f"{field} must be finite.")
    return x


def _positive(value: Any, field: str) -> float:
    x = _num(value, field)
    if x <= 0:
        raise CalculationError(f"{field} must be greater than zero.")
    return x


def _percent(value: Any, field: str, default: float) -> float:
    x = _num(value, field, default=default)
    if not 0 < x <= 100:
        raise CalculationError(f"{field} must be in the range (0, 100].")
    return x


def _optional_positive(row: Mapping[str, Any], key: str, label: str) -> float | None:
    value = row.get(key)
    return None if value is None or value == "" else _positive(value, label)


def _unique(values: Sequence[str], label: str) -> None:
    seen: set[str] = set()
    duplicates: set[str] = set()
    for value in values:
        if value in seen:
            duplicates.add(value)
        seen.add(value)
    if duplicates:
        raise DuplicateIdentifierError(f"Duplicate {label}: {', '.join(sorted(duplicates))}.")


def _role(row: Mapping[str, Any], index: int) -> str:
    role = str(row.get("role", "")).strip()
    if role not in ROLES:
        raise CalculationError(f"Component {index}: role must be one of {', '.join(sorted(ROLES))}.")
    return role


def _component_calculation(row: Mapping[str, Any], index: int, ksm_moles: float) -> dict[str, Any]:
    role = _role(row, index)
    if role == "KSM":
        raise CalculationError("KSM is calculated separately; only one KSM row is allowed.")
    name = str(row.get("name") or f"Component {index}")
    component_id = str(row.get("id") or f"component_{index}").strip()
    stream_id = str(row.get("stream_id") or "").strip()
    if not stream_id:
        raise CalculationError(f"{name}: stream_id is required.")
    eq = _positive(row.get("equiv"), f"{name} equiv")
    n = ksm_moles * eq
    mw = _optional_positive(row, "mw_g_mol", f"{name} mw_g_mol")
    mode = str(row.get("dosing_mode", "mass")).strip().lower()
    if mode not in DOSING_MODES:
        raise CalculationError(f"{name}: dosing_mode must be mass, molarity, or normality.")
    density = _optional_positive(row, "density_g_ml", f"{name} density_g_ml")
    volume_basis = str(row.get("volume_basis") or "density").lower()
    if volume_basis not in {"density", "none"}:
        raise CalculationError(f"{name}: volume_basis must be density or none.")

    active_mass = n * mw if mw is not None else None
    supplied_mass = None
    volume_ml = None
    strength = None
    if mode == "mass":
        if mw is None:
            raise CalculationError(f"{name}: mw_g_mol is required for mass dosing.")
        strength = _percent(row.get("strength_percent"), f"{name} strength_percent", DEFAULT_STRENGTH_PERCENT)
        supplied_mass = active_mass / (strength / 100.0)
        if volume_basis == "density":
            if density is None:
                raise MissingPhysicalPropertyError(
                    f"{name}: density_g_ml is required when mass dosing uses volume_basis='density'. "
                    "Supply density or explicitly set volume_basis='none' and provide a measured final stream volume."
                )
            volume_ml = supplied_mass / density
    elif mode == "molarity":
        molarity = _positive(row.get("molarity_mol_l"), f"{name} molarity_mol_l")
        volume_ml = n / molarity * ML_PER_L
        if density is not None:
            supplied_mass = volume_ml * density
    else:
        normality = _positive(row.get("normality_eq_l"), f"{name} normality_eq_l")
        n_factor = _positive(row.get("n_factor_eq_mol"), f"{name} n_factor_eq_mol")
        volume_ml = n * n_factor / normality * ML_PER_L
        if density is not None:
            supplied_mass = volume_ml * density

    volume_contribution = volume_ml if (mode != "mass" or volume_basis == "density") else None
    return {
        **dict(row), "id": component_id, "name": name, "role": role,
        "stream_id": stream_id, "equiv": eq, "moles": n,
        "active_mass_g": active_mass, "supplied_mass_g": supplied_mass,
        "solution_volume_ml": volume_ml, "density_g_ml": density,
        "strength_percent": strength, "dosing_mode": mode,
        "volume_basis": volume_basis, "volume_contribution_ml": volume_contribution,
    }


def _calculate_ksm(row: Mapping[str, Any]) -> dict[str, Any]:
    mass = _positive(row.get("mass_g"), "KSM mass_g")
    mw = _positive(row.get("mw_g_mol"), "KSM mw_g_mol")
    assay = _percent(row.get("assay_percent"), "KSM assay_percent", DEFAULT_ASSAY_PERCENT)
    active = mass * assay / 100.0
    n = active / mw
    density = _optional_positive(row, "density_g_ml", "KSM density_g_ml")
    volume_basis = str(row.get("volume_basis") or "density").lower()
    if volume_basis not in {"density", "none"}:
        raise CalculationError("KSM volume_basis must be density or none.")
    if volume_basis == "density" and density is None:
        raise MissingPhysicalPropertyError(
            "KSM: density_g_ml is required when volume_basis='density'. "
            "Set volume_basis='none' if KSM solid volume is intentionally excluded from the formulation estimate."
        )
    volume = mass / density if density is not None else None
    return {
        **dict(row), "id": str(row.get("id") or "ksm").strip(),
        "name": str(row.get("name") or "KSM"), "role": "KSM",
        "stream_id": str(row.get("stream_id") or "KSM").strip(),
        "mass_g": mass, "mw_g_mol": mw, "assay_percent": assay,
        "active_mass_g": active, "moles": n, "equiv": 1.0,
        "solution_volume_ml": volume, "density_g_ml": density,
        "dosing_mode": "ksm_anchor", "volume_basis": volume_basis,
        "volume_contribution_ml": volume if volume_basis == "density" else None,
    }


def _calculate_solvents(solvents: Sequence[Mapping[str, Any]], ksm: Mapping[str, Any]) -> list[dict[str, Any]]:
    calculated = []
    ids: list[str] = []
    for i, row in enumerate(solvents, start=1):
        if not isinstance(row, Mapping):
            raise CalculationError(f"Solvent {i} must be a mapping/dictionary.")
        name = str(row.get("name") or f"Solvent {i}")
        solvent_id = str(row.get("id") or f"solvent_{i}").strip()
        ids.append(solvent_id)
        stream_id = str(row.get("stream_id") or "").strip()
        if not stream_id:
            raise CalculationError(f"{name}: stream_id is required.")
        mode = str(row.get("mode", "volume")).lower()
        if mode == "volume":
            volume = _positive(row.get("volume_ml"), f"{name} volume_ml")
        elif mode == "factor":
            factor = _positive(row.get("factor_ml_per_g"), f"{name} factor_ml_per_g")
            basis = str(row.get("mass_basis", "gross")).lower()
            if basis not in {"gross", "active"}:
                raise CalculationError(f"{name}: mass_basis must be gross or active.")
            mass = ksm["mass_g"] if basis == "gross" else ksm["active_mass_g"]
            volume = factor * mass
        else:
            raise CalculationError(f"{name}: solvent mode must be volume or factor.")
        calculated.append({**dict(row), "id": solvent_id, "name": name, "stream_id": stream_id,
                           "calculated_volume_ml": volume, "mode": mode})
    _unique(ids, "solvent IDs")
    return calculated


def calculate_flow_reaction(
    data: Mapping[str, Any], *, ratio_tolerance: float = DEFAULT_RATIO_TOLERANCE
) -> dict[str, Any]:
    """Calculate chemistry, formulation, feed flow rates and preparation sufficiency.

    ``discard_count`` is the number of full reactor volumes discarded. The
    required total preparation volume is therefore:

        V_required = V_reactor * preparation_factor + discard_count * V_reactor

    The engine reports the scale factor and corresponding KSM/component/solvent
    quantities needed to meet each stream's preparation requirement. It does
    not silently alter the requested formulation.
    """
    if not isinstance(data, Mapping):
        raise CalculationError("Input must be a mapping/dictionary.")
    tolerance = _positive(ratio_tolerance, "ratio_tolerance")
    if tolerance >= 1:
        raise CalculationError("ratio_tolerance must be less than 1.")
    reactor = data.get("reactor")
    if not isinstance(reactor, Mapping):
        raise CalculationError("reactor settings are required.")
    vr = _positive(reactor.get("volume_ml"), "reactor volume_ml")
    rt = _positive(reactor.get("residence_time_min"), "reactor residence_time_min")
    prep_factor = _positive(reactor.get("preparation_factor"), "reactor preparation_factor")
    discard_raw = _num(reactor.get("discard_count"), "reactor discard_count")
    if discard_raw < 0 or not discard_raw.is_integer():
        raise CalculationError("reactor discard_count must be a non-negative integer.")
    discard_count = int(discard_raw)

    components = data.get("components")
    if not isinstance(components, Sequence) or isinstance(components, (str, bytes)) or not components:
        raise CalculationError("components must be a non-empty sequence.")
    if any(not isinstance(r, Mapping) for r in components):
        raise CalculationError("Every component must be a mapping/dictionary.")
    ksm_rows = [r for r in components if str(r.get("role", "")).strip() == "KSM"]
    if len(ksm_rows) != 1:
        raise CalculationError(f"Exactly one KSM component is required; found {len(ksm_rows)}.")
    raw_component_ids = [str(r.get("id") or ("ksm" if str(r.get("role", "")).strip() == "KSM" else f"component_{i}" )).strip()
                         for i, r in enumerate(components, start=1)]
    _unique(raw_component_ids, "component IDs")
    ksm = _calculate_ksm(ksm_rows[0])
    ksm_stream = ksm["stream_id"]
    calculated_components = [ksm]
    for i, row in enumerate(components, start=1):
        if str(row.get("role", "")).strip() != "KSM":
            calculated_components.append(_component_calculation(row, i, ksm["moles"]))

    solvents_in = data.get("solvents", [])
    if not isinstance(solvents_in, Sequence) or isinstance(solvents_in, (str, bytes)):
        raise CalculationError("solvents must be a sequence of solvent mappings.")
    solvents = _calculate_solvents(solvents_in, ksm)

    stream_ids = {ksm_stream}
    stream_ids.update(c["stream_id"] for c in calculated_components)
    stream_ids.update(s["stream_id"] for s in solvents)
    stream_components: dict[str, list[dict[str, Any]]] = {sid: [] for sid in stream_ids}
    for c in calculated_components:
        stream_components[c["stream_id"]].append(c)
    solvent_volumes = {sid: 0.0 for sid in stream_ids}
    for solvent in solvents:
        solvent_volumes[solvent["stream_id"]] += solvent["calculated_volume_ml"]

    stream_specs = data.get("streams", [])
    if not isinstance(stream_specs, Sequence) or isinstance(stream_specs, (str, bytes)):
        raise CalculationError("streams must be a sequence of stream mappings.")
    stream_volume_overrides: dict[str, float] = {}
    spec_ids: list[str] = []
    for i, spec in enumerate(stream_specs, start=1):
        if not isinstance(spec, Mapping):
            raise CalculationError(f"Stream specification {i} must be a mapping/dictionary.")
        sid = str(spec.get("id") or spec.get("stream_id") or "").strip()
        if not sid:
            raise CalculationError(f"Stream specification {i}: id is required.")
        spec_ids.append(sid)
        stream_volume_overrides[sid] = _positive(spec.get("final_volume_ml"), f"stream {sid} final_volume_ml")
        stream_ids.add(sid)
    _unique(spec_ids, "stream specifications")

    stream_results: dict[str, dict[str, Any]] = {}
    warnings: list[str] = []
    for sid in sorted(stream_ids):
        members = stream_components.get(sid, [])
        if not members:
            raise SolventOnlyStreamError(
                f"Stream {sid}: solvent-only feed streams cannot be assigned a stoichiometric flow ratio. "
                "Attach the solvent to a reactive feed stream or define a separate non-stoichiometric feed model."
            )
        chemical_volume = sum(c["volume_contribution_ml"] or 0.0 for c in members)
        solvent_volume = solvent_volumes.get(sid, 0.0)
        additive_volume = chemical_volume + solvent_volume
        override = stream_volume_overrides.get(sid)
        if override is None and any(c["volume_basis"] == "none" for c in members):
            raise CalculationError(
                f"Stream {sid}: at least one component has volume_basis='none'. A measured "
                "streams[].final_volume_ml is required because the omitted solid/component volume "
                "cannot be inferred reliably from the solvent addition."
            )
        total_volume = override if override is not None else additive_volume
        if total_volume <= 0:
            raise CalculationError(
                f"Stream {sid}: final formulation volume is undefined. Add solvent or provide a measured final volume."
            )
        volume_difference = (override - additive_volume) if override is not None else None
        if override is not None and override < additive_volume - max(1e-9, tolerance * additive_volume):
            warnings.append(
                f"Stream {sid}: specified final volume ({override:g} mL) is below the additive component-plus-solvent "
                f"estimate ({additive_volume:g} mL). The measured final volume is used, but verify the discrepancy; "
                "non-additive mixing/volume contraction may explain it. Supplied solvent volumes remain reported separately."
            )
        concentrations = []
        for c in members:
            conc = c["moles"] * ML_PER_L / total_volume
            if conc <= 0:
                raise CalculationError(f"{c['name']}: calculated concentration must be positive.")
            concentrations.append({"component_id": c["id"], "name": c["name"],
                                   "moles": c["moles"], "concentration_mol_l": conc,
                                   "equiv": c["equiv"]})
        stream_results[sid] = {
            "stream_id": sid, "component_ids": [c["id"] for c in members],
            "chemical_volume_ml": chemical_volume, "solvent_volume_ml": solvent_volume,
            "additive_volume_estimate_ml": additive_volume,
            "specified_final_volume_ml": override,
            "override_minus_additive_estimate_ml": volume_difference,
            "total_volume_ml": total_volume,
            "volume_basis": "specified_final_volume" if override is not None else "additive_estimate",
            "components": concentrations,
        }

    if ksm_stream not in stream_results:
        raise CalculationError("KSM reference stream was not constructed.")
    c_ksm = ksm["moles"] * ML_PER_L / stream_results[ksm_stream]["total_volume_ml"]
    stream_alpha: dict[str, float] = {}
    # Validate every stream, including the KSM stream. Its reference alpha is 1.
    for sid, stream in stream_results.items():
        alphas = [c["equiv"] * c_ksm / c["concentration_mol_l"] for c in stream["components"]]
        reference = 1.0 if sid == ksm_stream else alphas[0]
        if any(not isclose(a, reference, rel_tol=tolerance, abs_tol=tolerance) for a in alphas):
            raise StoichiometryError(
                f"Stream {sid}: components in the same stream require incompatible feed-flow ratios. "
                f"Calculated alpha values are {alphas}; expected a common alpha of {reference:g}. "
                "For the KSM stream, alpha must equal 1. Separate components into distinct streams or reformulate concentrations."
            )
        stream_alpha[sid] = reference

    alpha_sum = sum(stream_alpha.values())
    if alpha_sum <= 0 or not isfinite(alpha_sum):
        raise CalculationError("Flow allocation is undefined; check stream concentrations and equivalents.")
    total_flow = vr / rt
    ksm_flow = total_flow / alpha_sum
    for sid, stream in stream_results.items():
        alpha = stream_alpha[sid]
        q = alpha * ksm_flow
        stream.update({
            "reference_flow_ratio_to_ksm": alpha,
            "flow_ml_min": q,
            "flow_fraction": q / total_flow,
            "preparation_volume_ml": None,
        })

    base_prep_volume = vr * prep_factor
    discard_allowance = discard_count * vr
    total_prep_volume = base_prep_volume + discard_allowance
    scale_factor = 1.0
    for stream in stream_results.values():
        required = total_prep_volume * stream["flow_fraction"]
        available = stream["total_volume_ml"]
        sufficiency = available / required if required > 0 else float("inf")
        sufficient = available >= required * (1.0 - tolerance)
        stream.update({
            "preparation_volume_ml": required,
            "available_formulation_volume_ml": available,
            "preparation_sufficiency_ratio": sufficiency,
            "preparation_sufficient": sufficient,
            "run_time_from_prep_min": required / stream["flow_ml_min"] if stream["flow_ml_min"] > 0 else None,
        })
        if not sufficient:
            scale_factor = max(scale_factor, required / available)

    if scale_factor > 1.0:
        warnings.append(
            f"The current formulation is insufficient for the calculated preparation requirement. "
            f"A proportional batch scale factor of {scale_factor:.6g} is required to satisfy every stream. "
            "The original input quantities are not modified; scaled quantities are reported separately."
        )

    scaled_components = []
    for c in calculated_components:
        scaled = {"id": c["id"], "name": c["name"], "role": c["role"],
                  "scaled_mass_g": None, "scaled_supplied_mass_g": None}
        if c["role"] == "KSM":
            scaled["scaled_mass_g"] = c["mass_g"] * scale_factor
            scaled["scaled_active_mass_g"] = c["active_mass_g"] * scale_factor
            scaled["scaled_moles"] = c["moles"] * scale_factor
        else:
            if c["supplied_mass_g"] is not None:
                scaled["scaled_supplied_mass_g"] = c["supplied_mass_g"] * scale_factor
            if c["active_mass_g"] is not None:
                scaled["scaled_active_mass_g"] = c["active_mass_g"] * scale_factor
            scaled["scaled_moles"] = c["moles"] * scale_factor
            if c["solution_volume_ml"] is not None:
                scaled["scaled_solution_volume_ml"] = c["solution_volume_ml"] * scale_factor
        scaled_components.append(scaled)
    scaled_solvents = [{"id": s["id"], "name": s["name"], "stream_id": s["stream_id"],
                        "scaled_volume_ml": s["calculated_volume_ml"] * scale_factor}
                       for s in solvents]
    scaled_streams = [{
        "stream_id": sid,
        "scaled_final_volume_ml": stream["total_volume_ml"] * scale_factor,
        "required_preparation_volume_ml": stream["preparation_volume_ml"],
        "preparation_sufficient_after_scale": (
            stream["total_volume_ml"] * scale_factor
            >= stream["preparation_volume_ml"] * (1.0 - tolerance)
        ),
    } for sid, stream in stream_results.items()]

    warnings.extend([
        "The reactor flow relation Q = V_reactor / residence_time assumes constant volumetric flow and a single liquid phase; gas evolution, compressibility and density changes are not modelled.",
        "Mixer, reactor fittings, connectors and tubing dead volume/hold-up are not included. Add measured displacement volume to the discard-volume basis if required by the operating procedure.",
        "Unless streams[].final_volume_ml is supplied, formulation volume is estimated by adding component and solvent volumes. Real mixture volumes may be non-additive, especially when solids dissolve.",
        "w/w strength is assumed for strength_percent. Do not enter v/v or w/v values without converting to the supported basis.",
        "Molarity and normality are treated as concentrations of the active reactive species at the stated formulation conditions.",
        "Density-based volumes assume the supplied density applies at the preparation temperature and composition. No allowance is made for evaporation, precipitation, gas evolution, thermal expansion or reaction during preparation.",
    ])
    return {
        "ksm": ksm,
        "components": calculated_components,
        "solvents": solvents,
        "streams": stream_results,
        "scaled_batch_recommendation": {
            "scale_factor": scale_factor,
            "required_ksm_mass_g": ksm["mass_g"] * scale_factor,
            "required_ksm_active_mass_g": ksm["active_mass_g"] * scale_factor,
            "required_ksm_moles": ksm["moles"] * scale_factor,
            "components": scaled_components,
            "solvents": scaled_solvents,
            "streams": scaled_streams,
            "note": "Proportional scale-up assumes all component and solvent quantities scale linearly and that formulation concentrations remain unchanged.",
        },
        "summary": {
            "ksm_moles": ksm["moles"],
            "reactor_volume_ml": vr,
            "residence_time_min": rt,
            "total_flow_ml_min": total_flow,
            "ksm_flow_ml_min": ksm_flow,
            "total_formulation_volume_ml": sum(s["total_volume_ml"] for s in stream_results.values()),
            "base_preparation_volume_ml": base_prep_volume,
            "discard_allowance_ml": discard_allowance,
            "discard_count_reactor_volumes": discard_count,
            "total_preparation_volume_ml": total_prep_volume,
            "preparation_factor": prep_factor,
            "preparation_sufficient": all(s["preparation_sufficient"] for s in stream_results.values()),
            "required_scale_factor": scale_factor,
        },
        "warnings": warnings,
    }


__all__ = [
    "CalculationError", "MissingPhysicalPropertyError", "StoichiometryError",
    "SolventOnlyStreamError", "DuplicateIdentifierError", "DEFAULT_RATIO_TOLERANCE",
    "calculate_flow_reaction",
]
