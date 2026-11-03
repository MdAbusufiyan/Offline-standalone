from math import isfinite

ML_PER_LITER = 1000

def calculate_moles(
        mass_g: float,
        molecular_weight: float,
) -> float:

    if (
        not isfinite(mass_g)
        or not isfinite(molecular_weight)
        or mass_g <= 0
        or molecular_weight <= 0
    ):
        raise ValueError(
            "Mass and molecular weight must be positive, finite number"
        )
        
    return mass_g/ molecular_weight

def calculate_assay_corrected_mass(
        mass_g: float,
        assay_percent: float,
) -> float:

    if (
        not isfinite(mass_g)
        or not isfinite(assay_percent)
        or mass_g <= 0
        or not 0 < assay_percent <=100
    ):
        raise ValueError("Invalid mass or assay input.")

    return mass_g * (assay_percent / 100)

def calculate_stoichiometric_moles(
        base_moles: float,
        equivalent: float,
) -> float:

    if (
        not isfinite(base_moles)
        or not isfinite(equivalent)
        or base_moles <= 0
        or equivalent <= 0
    ):
        raise ValueError("Moles and equivalent must be (+Ve) positive")

    return base_moles * equivalent

def calculate_reagent_mass(
        required_moles: float,
        molecular_weight: float,
        strength_percent: float,
) -> float:

    if (
        not isfinite(required_moles)
        or not isfinite(molecular_weight)
        or not isfinite(strength_percent)
        or required_moles <= 0
        or molecular_weight <= 0
        or not 0 < strength_percent <= 100
    ):
        raise ValueError("Invalid reagent calculation inputs.")

    return(
        required_moles * molecular_weight/ (strength_percent/ 100)
    )

def calculate_volume(
        mass_g: float,
        density_g_ml: float,
) -> float:

    if (
        not isfinite(mass_g)
        or not isfinite(density_g_ml)
        or mass_g <= 0
        or density_g_ml <= 0
    ):
        raise ValueError(" Mass and density must be positive.")

    return mass_g/ density_g_ml

def calculate_solvent_volume(
        base_qty_g: float,
        equivalent: float,
        strength_percent: float,
        pure_solvent_density: float,
        solution_density: float,
) -> float:

    if(
        not isfinite(base_qty_g)
        or not isfinite(equivalent)
        or not isfinite(strength_percent)
        or not isfinite(pure_solvent_density)
        or not isfinite(solution_density)
        or base_qty_g <= 0
        or equivalent <= 0
        or pure_solvent_density <= 0
        or solution_density <= 0
        or not 0 < strength_percent <= 100
    ):
        raise ValueError(" Invalid calcualtion Inputs")

    return (
        base_qty_g * equivalent * pure_solvent_density / ((strength_percent/ 100) * solution_density) 
    )

def calculate_molarity_volume(
        required_moles: float,
        molarity: float,
) -> float:

    if (
        not isfinite(required_moles)
        or not isfinite(molarity)
        or required_moles <= 0
        or molarity <= 0
    ):
        raise ValueError("Moles and molarity must be (+Ve) positive")

    return(
        (required_moles/ molarity)* ML_PER_LITER
    )

def calculate_normality_volume(
        required_moles: float,
        normality: float,
        n_factor: float,
) -> float:
    if (
        not isfinite(required_moles)
        or not isfinite(normality)
        or not isfinite(n_factor)
        or required_moles <= 0
        or normality <= 0
        or n_factor <= 0
    ):
        raise ValueError("Invaild normality calculation input")

    return(
        (required_moles*n_factor / normality)* ML_PER_LITER
    )

def calculate_reagent_requirement(
        base_qty_g: float,
        base_molecular_weight: float,
        reagent_molecular_weight: float,
        equivalent: float,
        strength_percent: float,
) -> tuple[float, float]:

    base_moles = calculate_moles(base_qty_g, base_molecular_weight,)

    reagent_moles = calculate_stoichiometric_moles( base_moles, equivalent,)

    reagent_mass_g = calculate_reagent_mass (reagent_moles, reagent_molecular_weight, strength_percent,)

    return reagent_moles, reagent_mass_g