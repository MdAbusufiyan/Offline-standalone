"""Regression tests for stoichiometry_engine.py.

Run with:
    python -m unittest -v test_stoichiometry_engine.py
"""

import unittest

import stoichiometry_engine as engine

class FormulaTests(unittest.TestCase):
    def test_moles(self):
        self.assertAlmostEqual(engine.calculate_moles(10.0, 100.0), 0.1)

    def test_assay_correction(self):
        self.assertAlmostEqual(engine.calculate_assay_corrected_mass(10.0, 98.0), 9.8)
        self.assertAlmostEqual(engine.calculate_required_weighed_mass(9.8, 98.0), 10.0)

    def test_reagent_mass(self):
        self.assertAlmostEqual(engine.calculate_reagent_mass(0.2, 50.0, 80.0), 12.5)

    def test_density_volume(self):
        self.assertAlmostEqual(engine.calculate_volume(12.5, 1.25), 10.0)

    def test_solution_volume(self):
        self.assertAlmostEqual(engine.calculate_solution_volume(10.0, 50.0, 1.2), 16.6666666667)

    def test_pure_solvent_volume(self):
        self.assertAlmostEqual(engine.calculate_pure_solvent_volume(10.0, 50.0, 0.8), 12.5)

    def test_molarity_volume(self):
        self.assertAlmostEqual(engine.calculate_molarity_volume(0.5, 2.0), 250.0)

    def test_normality_volume_includes_n_factor(self):
        self.assertAlmostEqual(engine.calculate_normality_volume(0.5, 2.0, 2.0), 500.0)


class ReactionWorkflowTests(unittest.TestCase):
    def setUp(self):
        self.rows = [
            {
                "name": "KSM",
                "role": "KSM",
                "mw": 100.0,
                "qty_g": 10.0,
                "assay_percent": 98.0,
                "density": 1.1,
            },
            {
                "name": "Mass reagent",
                "role": "Reagent",
                "mw": 50.0,
                "equiv": 2.0,
                "strength_percent": 80.0,
                "density": 1.25,
            },
            {
                "name": "Molarity reagent",
                "role": "Additive",
                "mw": 60.0,
                "equiv": 1.0,
                "dosing_mode": "molarity",
                "molarity": 2.0,
            },
            {
                "name": "Normality reagent",
                "role": "Catalyst",
                "mw": 70.0,
                "equiv": 0.5,
                "dosing_mode": "normality",
                "normality": 1.0,
                "n_factor": 2.0,
            },
            {
                "name": "Solvent",
                "role": "Solvent",
                "equiv": 5.0,  # mL per g KSM
            },
        ]

    def test_complete_reaction(self):
        result = engine.calculate_reaction(self.rows)
        self.assertAlmostEqual(result["summary"]["ksm_active_mass_g"], 9.8)
        self.assertAlmostEqual(result["summary"]["ksm_moles"], 0.098)

        mass_reagent = result["rows"][1]
        self.assertAlmostEqual(mass_reagent["moles"], 0.196)
        self.assertAlmostEqual(mass_reagent["qty_g"], 12.25)
        self.assertAlmostEqual(mass_reagent["qty_ml"], 9.8)

        molarity_reagent = result["rows"][2]
        self.assertAlmostEqual(molarity_reagent["qty_ml"], 49.0)

        normality_reagent = result["rows"][3]
        self.assertAlmostEqual(normality_reagent["qty_ml"], 98.0)

        solvent = result["rows"][4]
        self.assertAlmostEqual(solvent["qty_ml"], 50.0)

    def test_solvent_can_use_active_ksm_mass(self):
        self.rows[-1]["solvent_mass_basis"] = "active"
        result = engine.calculate_reaction(self.rows)
        self.assertAlmostEqual(result["rows"][-1]["qty_ml"], 49.0)

    def test_exactly_one_ksm_is_required(self):
        duplicate_ksm = [self.rows[0], dict(self.rows[0])]
        with self.assertRaisesRegex(engine.CalculationError, "Exactly one KSM"):
            engine.calculate_reaction(duplicate_ksm)

    def test_non_ksm_requires_equivalence(self):
        rows = [self.rows[0], {"name": "Reagent", "role": "Reagent", "mw": 50}]
        with self.assertRaisesRegex(engine.CalculationError, "equivalence is required"):
            engine.calculate_reaction(rows)

    def test_normality_requires_n_factor(self):
        rows = [
            self.rows[0],
            {
                "name": "Normality reagent",
                "role": "Reagent",
                "equiv": 1.0,
                "dosing_mode": "normality",
                "normality": 1.0,
            },
        ]
        with self.assertRaisesRegex(engine.CalculationError, "n_factor"):
            engine.calculate_reaction(rows)

    def test_unassigned_role_is_rejected(self):
        rows = [self.rows[0], {"name": "Unknown", "role": "Unassigned"}]
        with self.assertRaisesRegex(engine.CalculationError, "assign a role"):
            engine.calculate_reaction(rows)


if __name__ == "__main__":
    unittest.main()
