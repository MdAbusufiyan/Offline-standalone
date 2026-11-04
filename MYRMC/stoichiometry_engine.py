"""LAB Buddy - Reaction Planner Stoichiometry Engine.

This module contains calculation logic only.  It deliberately has no Tkinter,
Excel, file-system, or other UI dependencies.  A future UI can collect rows and
call :func:`calculate_reaction` to obtain the calculated values.

Input conventions
-----------------
* ``mw`` / ``molecular_weight``: g/mol.
* ``qty_g`` / ``mass_g`` on the KSM row: gross weighed mass in g.
* ``assay_percent`` on the KSM row: active mass percentage (w/w); defaults to
  100 when omitted.
* ``equiv`` on non-solvent rows: mol component per mol KSM.
* ``strength_percent`` / ``concentration_percent`` / ``concentration``:
  mass percentage (w/w) of active reagent in the supplied material.  Defaults
  to 100 for mass-based dosing.
* ``density`` / ``density_g_ml``: g/mL of the supplied material/solution.
* ``dosing_mode``: ``"mass"``, ``"molarity"``, or ``"normality"``.
* ``molarity``: mol/L. ``normality``: equivalents/L.
* ``n_factor``: chemical equivalents per mole of reagent.  This is NOT the
  reaction-planning ``equiv`` value.
* On a ``Solvent`` row, ``solvent_factor_ml_per_g`` (or legacy ``equiv``)
  means mL of solvent per g of KSM.  The factor is applied to the gross weighed
  KSM mass by default; set ``solvent_mass_basis`` to ``"active"`` to use the
  assay-corrected KSM mass instead.

Percentage concentrations are treated as w/w percentages.  Volume-percent,
weight/volume, and molar concentrations require different equations and must
not be entered into these fields without an explicit conversion.

All calculations retain full floating-point precision.  Rounding belongs in
presentation code, not in this engine.
"""

from __future__ import annotations

from math import isfinite
from typing import Any, Mapping, Sequence


ML_PER_LITER = 1000.0
DEFAULT_ASSAY_PERCENT = 100.0
DEFAULT_STRENGTH_PERCENT = 100.0

ROLES = frozenset(
    {
        "Unassigned",
        "KSM",
        "Reagent",
        "Solvent",
        "Catalyst",
        "Additive",
    }
)
DOSING_MODES = frozenset({"mass", "molarity", "normality"})


class CalculationError(ValueError):
    """Raised when a reaction input is invalid or cannot be calculated."""


def _number(value: Any, field_name: str, *, allow_blank: bool = False) -> float | None:
    """Convert a numeric input to float and reject NaN/infinity."""
    if value is None or (isinstance(value, str) and not value.strip()):
        if allow_blank:
            return None
        raise CalculationError(f"'{field_name}' is required.")

    if isinstance(value, bool):
        raise CalculationError(f"'{field_name}' must be a number, not a boolean.")

    try:
        result = float(value)
    except (TypeError, ValueError) as exc:
        raise CalculationError(f"'{field_name}' must be a valid number.") from exc

    if not isfinite(result):
        raise CalculationError(f"'{field_name}' must be finite.")
    return result


def _positive(value: Any, field_name: str) -> float:
    result = _number(value, field_name)
    assert result is not None
    if result <= 0:
        raise CalculationError(f"'{field_name}' must be greater than zero.")
    return result


def _percentage(value: Any, field_name: str) -> float:
    result = _positive(value, field_name)
    if result > 100:
        raise CalculationError(f"'{field_name}' must be in the range (0, 100].")
    return result


def _first_present(row: Mapping[str, Any], *keys: str, default: Any = None) -> Any:
    """Return the first present, non-blank alias from a mapping."""
    for key in keys:
        if key in row and row[key] is not None:
            if not isinstance(row[key], str) or row[key].strip():
                return row[key]
    return default


def _normalise_role(value: Any, index: int) -> str:
    if value is None or not str(value).strip():
        raise CalculationError(f"Row {index}: role is required.")
    role = str(value).strip()
    if role not in ROLES:
        allowed = ", ".join(sorted(ROLES))
        raise CalculationError(f"Row {index}: unsupported role '{role}'. Allowed roles: {allowed}.")
    if role == "Unassigned":
        raise CalculationError(f"Row {index}: assign a role before calculating the reaction.")
    return role


def calculate_moles(mass_g: float, molecular_weight: float) -> float:
    """Calculate moles from mass (g) and molecular weight (g/mol)."""
    mass = _positive(mass_g, "mass_g")
    mw = _positive(molecular_weight, "molecular_weight")
    return mass / mw


def calculate_assay_corrected_mass(mass_g: float, assay_percent: float) -> float:
    """Return active mass contained in a weighed sample (w/w assay)."""
    mass = _positive(mass_g, "mass_g")
    assay = _percentage(assay_percent, "assay_percent")
    return mass * (assay / 100.0)


def calculate_required_weighed_mass(active_mass_g: float, assay_percent: float) -> float:
    """Return gross mass to weigh to obtain a target active mass."""
    active_mass = _positive(active_mass_g, "active_mass_g")
    assay = _percentage(assay_percent, "assay_percent")
    return active_mass / (assay / 100.0)


def calculate_stoichiometric_moles(base_moles: float, equivalent: float) -> float:
    """Calculate component moles from KSM moles and molar ratio (equiv)."""
    moles = _positive(base_moles, "base_moles")
    eq = _positive(equivalent, "equivalent")
    return moles * eq


def calculate_reagent_mass(
    required_moles: float,
    molecular_weight: float,
    strength_percent: float = DEFAULT_STRENGTH_PERCENT,
) -> float:
    """Calculate gross supplied mass for a w/w strength or assay percentage."""
    moles = _positive(required_moles, "required_moles")
    mw = _positive(molecular_weight, "molecular_weight")
    strength = _percentage(strength_percent, "strength_percent")
    pure_reagent_mass = moles * mw
    return pure_reagent_mass / (strength / 100.0)


def calculate_volume(mass_g: float, density_g_ml: float) -> float:
    """Convert mass (g) to volume (mL) using density (g/mL)."""
    mass = _positive(mass_g, "mass_g")
    density = _positive(density_g_ml, "density_g_ml")
    return mass / density


def calculate_solution_volume(
    required_solute_mass_g: float,
    strength_percent: float,
    solution_density_g_ml: float,
) -> float:
    """Calculate solution volume for a w/w solution strength and density.

    V_solution = m_solute / ((strength/100) * density_solution)
    """
    solute_mass = _positive(required_solute_mass_g, "required_solute_mass_g")
    strength = _percentage(strength_percent, "strength_percent") / 100.0
    density = _positive(solution_density_g_ml, "solution_density_g_ml")
    return solute_mass / (strength * density)


def calculate_pure_solvent_volume(
    required_solute_mass_g: float,
    strength_percent: float,
    pure_solvent_density_g_ml: float,
) -> float:
    """Calculate pure-solvent component volume for a binary w/w solution.

    Assumes the solution contains only solute and solvent, with no reaction,
    evaporation, or volume-contraction correction.
    """
    solute_mass = _positive(required_solute_mass_g, "required_solute_mass_g")
    mass_fraction = _percentage(strength_percent, "strength_percent") / 100.0
    solvent_density = _positive(pure_solvent_density_g_ml, "pure_solvent_density_g_ml")
    solvent_mass = solute_mass * (1.0 - mass_fraction) / mass_fraction
    if solvent_mass == 0:
        return 0.0
    return solvent_mass / solvent_density


def calculate_solvent_volume(
    base_qty_g: float,
    solvent_factor_ml_per_g: float,
) -> float:
    """Calculate solvent volume from a direct mL solvent per g KSM factor."""
    base_mass = _positive(base_qty_g, "base_qty_g")
    factor = _positive(solvent_factor_ml_per_g, "solvent_factor_ml_per_g")
    return base_mass * factor


def calculate_molarity_volume(required_moles: float, molarity: float) -> float:
    """Calculate solution volume (mL) from moles and molarity (mol/L)."""
    moles = _positive(required_moles, "required_moles")
    molar = _positive(molarity, "molarity")
    return (moles / molar) * ML_PER_LITER


def calculate_normality_volume(
    required_moles: float,
    normality: float,
    n_factor: float,
) -> float:
    """Calculate solution volume using normality (eq/L) and eq/mol n-factor."""
    moles = _positive(required_moles, "required_moles")
    norm = _positive(normality, "normality")
    factor = _positive(n_factor, "n_factor")
    return ((moles * factor) / norm) * ML_PER_LITER


def calculate_reagent_requirement(
    base_qty_g: float,
    base_molecular_weight: float,
    reagent_molecular_weight: float,
    equivalent: float,
    strength_percent: float = DEFAULT_STRENGTH_PERCENT,
    base_assay_percent: float = DEFAULT_ASSAY_PERCENT,
) -> tuple[float, float]:
    """Return ``(reagent_moles, supplied_reagent_mass_g)`` for a KSM charge.

    ``base_qty_g`` is the gross weighed KSM mass.  Its assay is applied before
    calculating KSM moles.
    """
    active_base_mass = calculate_assay_corrected_mass(base_qty_g, base_assay_percent)
    base_moles = calculate_moles(active_base_mass, base_molecular_weight)
    reagent_moles = calculate_stoichiometric_moles(base_moles, equivalent)
    reagent_mass = calculate_reagent_mass(
        reagent_moles, reagent_molecular_weight, strength_percent
    )
    return reagent_moles, reagent_mass


def _get_optional_density(row: Mapping[str, Any], row_number: int) -> float | None:
    raw = _first_present(row, "density_g_ml", "density")
    if raw is None:
        return None
    return _positive(raw, f"row {row_number} density_g_ml")


def _get_mw(row: Mapping[str, Any], row_number: int, *, required: bool) -> float | None:
    raw = _first_present(row, "molecular_weight", "mw")
    if raw is None:
        if required:
            raise CalculationError(f"Row {row_number}: molecular weight (g/mol) is required.")
        return None
    return _positive(raw, f"row {row_number} molecular_weight")


def _get_equivalent(row: Mapping[str, Any], row_number: int) -> float:
    raw = _first_present(row, "equiv", "equivalent")
    if raw is None:
        raise CalculationError(f"Row {row_number}: equivalence is required.")
    return _positive(raw, f"row {row_number} equiv")


def _calculate_component(
    row: Mapping[str, Any],
    row_number: int,
    ksm_moles: float,
    ksm_gross_mass_g: float,
    ksm_active_mass_g: float,
    default_dosing_mode: str,
) -> dict[str, Any]:
    result = dict(row)
    role = _normalise_role(_first_present(row, "role"), row_number)
    name = str(_first_present(row, "name", "chemical", default=f"Row {row_number}")).strip()
    result["name"] = name
    result["role"] = role
    result["equiv"] = 1.0 if role == "KSM" else _first_present(row, "equiv", "equivalent")

    if role == "Solvent":
        factor_raw = _first_present(row, "solvent_factor_ml_per_g", "equiv", "equivalent")
        factor = _positive(factor_raw, f"row {row_number} solvent_factor_ml_per_g")
        basis = str(_first_present(row, "solvent_mass_basis", default="weighed")).strip().lower()
        if basis not in {"weighed", "active"}:
            raise CalculationError(
                f"Row {row_number}: solvent_mass_basis must be 'weighed' or 'active'."
            )
        basis_mass = ksm_active_mass_g if basis == "active" else ksm_gross_mass_g
        volume_ml = calculate_solvent_volume(basis_mass, factor)
        result.update(
            {
                "moles": None,
                "active_mass_g": None,
                "qty_g": None,
                "qty_ml": volume_ml,
                "calculation_mode": "solvent_volume_ratio",
                "solvent_factor_ml_per_g": factor,
                "solvent_mass_basis": basis,
            }
        )
        return result

    equivalent = _get_equivalent(row, row_number)
    required_moles = calculate_stoichiometric_moles(ksm_moles, equivalent)
    mode = str(_first_present(row, "dosing_mode", default=default_dosing_mode)).strip().lower()
    if mode not in DOSING_MODES:
        raise CalculationError(
            f"Row {row_number}: dosing_mode must be one of {', '.join(sorted(DOSING_MODES))}."
        )

    density = _get_optional_density(row, row_number)
    mw = _get_mw(row, row_number, required=(mode == "mass"))
    active_mass = required_moles * mw if mw is not None else None
    supplied_mass: float | None = None
    volume_ml: float | None = None

    if mode == "mass":
        strength_raw = _first_present(
            row,
            "strength_percent",
            "concentration_percent",
            "concentration",
            default=DEFAULT_STRENGTH_PERCENT,
        )
        strength = _percentage(strength_raw, f"row {row_number} strength_percent")
        assert mw is not None
        supplied_mass = calculate_reagent_mass(required_moles, mw, strength)
        if density is not None:
            volume_ml = calculate_volume(supplied_mass, density)
        result["strength_percent"] = strength

    elif mode == "molarity":
        molarity = _positive(_first_present(row, "molarity"), f"row {row_number} molarity")
        volume_ml = calculate_molarity_volume(required_moles, molarity)
        result["molarity"] = molarity

    else:  # normality
        normality = _positive(_first_present(row, "normality"), f"row {row_number} normality")
        n_factor = _positive(_first_present(row, "n_factor"), f"row {row_number} n_factor")
        volume_ml = calculate_normality_volume(required_moles, normality, n_factor)
        result["normality"] = normality
        result["n_factor"] = n_factor

    result.update(
        {
            "moles": required_moles,
            "active_mass_g": active_mass,
            "qty_g": supplied_mass,
            "qty_ml": volume_ml,
            "calculation_mode": mode,
        }
    )
    if density is not None:
        result["density_g_ml"] = density
    return result


def calculate_reaction(
    rows: Sequence[Mapping[str, Any]],
    *,
    default_dosing_mode: str = "mass",
) -> dict[str, Any]:
    """Calculate a complete reaction-planner table.

    Parameters
    ----------
    rows:
        Sequence of component mappings.  Each mapping should contain at least
        ``name`` and ``role``.  The KSM row requires ``qty_g`` and ``mw``.
        Every non-KSM, non-solvent row requires ``equiv``.  Solvent rows require
        ``solvent_factor_ml_per_g`` or ``equiv`` (mL/g KSM).
    default_dosing_mode:
        Mode used when a non-solvent row omits ``dosing_mode``.  Individual rows
        can override it with ``mass``, ``molarity``, or ``normality``.

    Returns
    -------
    dict
        ``{"ksm": ..., "rows": [...], "summary": ..., "warnings": [...]}``.
        The returned rows preserve input fields and add calculated fields:
        ``moles``, ``active_mass_g``, ``qty_g``, ``qty_ml`` and
        ``calculation_mode``.  No rounding is applied.

    Raises
    ------
    CalculationError
        When the reaction is incomplete, invalid, or has other than exactly
        one KSM anchor.
    """
    if not isinstance(rows, Sequence) or isinstance(rows, (str, bytes)) or not rows:
        raise CalculationError("A reaction must contain at least one component row.")

    mode_default = str(default_dosing_mode).strip().lower()
    if mode_default not in DOSING_MODES:
        raise CalculationError(
            f"default_dosing_mode must be one of {', '.join(sorted(DOSING_MODES))}."
        )

    copied_rows: list[dict[str, Any]] = []
    ksm_positions: list[int] = []
    normalised_roles: list[str] = []

    for index, row in enumerate(rows, start=1):
        if not isinstance(row, Mapping):
            raise CalculationError(f"Row {index}: each component must be a mapping/dictionary.")
        role = _normalise_role(_first_present(row, "role"), index)
        normalised_roles.append(role)
        copied_rows.append(dict(row))
        if role == "KSM":
            ksm_positions.append(index - 1)

    if len(ksm_positions) != 1:
        raise CalculationError(
            f"Exactly one KSM must be assigned; found {len(ksm_positions)}."
        )

    ksm_index = ksm_positions[0]
    ksm_row = copied_rows[ksm_index]
    ksm_number = ksm_index + 1
    ksm_mass_raw = _first_present(ksm_row, "qty_g", "mass_g")
    ksm_mass = _positive(ksm_mass_raw, f"row {ksm_number} KSM qty_g")
    ksm_mw = _get_mw(ksm_row, ksm_number, required=True)
    assert ksm_mw is not None

    assay_raw = _first_present(ksm_row, "assay_percent", default=DEFAULT_ASSAY_PERCENT)
    assay = _percentage(assay_raw, f"row {ksm_number} assay_percent")
    active_ksm_mass = calculate_assay_corrected_mass(ksm_mass, assay)
    ksm_moles = calculate_moles(active_ksm_mass, ksm_mw)

    ksm_density = _get_optional_density(ksm_row, ksm_number)
    ksm_result = dict(ksm_row)
    ksm_result.update(
        {
            "name": str(_first_present(ksm_row, "name", "chemical", default="KSM")).strip(),
            "role": "KSM",
            "mw": ksm_mw,
            "qty_g": ksm_mass,
            "active_mass_g": active_ksm_mass,
            "assay_percent": assay,
            "moles": ksm_moles,
            "equiv": 1.0,
            "qty_ml": calculate_volume(ksm_mass, ksm_density) if ksm_density is not None else None,
            "calculation_mode": "ksm_anchor",
        }
    )
    if ksm_density is not None:
        ksm_result["density_g_ml"] = ksm_density

    calculated_rows: list[dict[str, Any]] = []
    for index, row in enumerate(copied_rows):
        if index == ksm_index:
            calculated_rows.append(ksm_result)
        else:
            calculated_rows.append(
                _calculate_component(
                    row=row,
                    row_number=index + 1,
                    ksm_moles=ksm_moles,
                    ksm_gross_mass_g=ksm_mass,
                    ksm_active_mass_g=active_ksm_mass,
                    default_dosing_mode=mode_default,
                )
            )

    summary = {
        "ksm_name": ksm_result["name"],
        "ksm_mass_g": ksm_mass,
        "ksm_active_mass_g": active_ksm_mass,
        "ksm_assay_percent": assay,
        "ksm_molecular_weight_g_mol": ksm_mw,
        "ksm_moles": ksm_moles,
        "component_count": len(calculated_rows),
    }

    return {
        "ksm": ksm_result,
        "rows": calculated_rows,
        "summary": summary,
        "warnings": [],
    }


__all__ = [
    "CalculationError",
    "DEFAULT_ASSAY_PERCENT",
    "DEFAULT_STRENGTH_PERCENT",
    "DOSING_MODES",
    "ML_PER_LITER",
    "ROLES",
    "calculate_assay_corrected_mass",
    "calculate_moles",
    "calculate_molarity_volume",
    "calculate_normality_volume",
    "calculate_pure_solvent_volume",
    "calculate_reaction",
    "calculate_reagent_mass",
    "calculate_reagent_requirement",
    "calculate_required_weighed_mass",
    "calculate_solution_volume",
    "calculate_solvent_volume",
    "calculate_stoichiometric_moles",
    "calculate_volume",
]
