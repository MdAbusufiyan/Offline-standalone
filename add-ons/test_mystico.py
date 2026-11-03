import unittest

from stoichiometry_engine import (
    calculate_moles,
    calculate_stoichiometric_moles,
    calculate_reagent_mass,
    calculate_volume,
    calculate_solvent_volume,
    calculate_molarity_volume,
    calculate_normality_volume,
    calculate_reagent_requirement,
)


class TestStoichiometryEngine(unittest.TestCase):

    def test_reagent_requirement(self):

        reagent_moles, reagent_mass = calculate_reagent_requirement(
            2, 100, 120, 1.5, 80
        )

        self.assertAlmostEqual(reagent_moles, 0.03)
        self.assertAlmostEqual(reagent_mass, 4.5)
    
    def test_calculate_moles(self):
        self.assertAlmostEqual(
            calculate_moles(2, 100),
            0.02
        )

    def test_stoichiometric_moles(self):
        self.assertAlmostEqual(
            calculate_stoichiometric_moles(0.02, 1.5),
            0.03
        )

    def test_reagent_mass(self):
        self.assertAlmostEqual(
            calculate_reagent_mass(0.03, 100, 80),
            3.75
        )

    def test_volume(self):
        self.assertAlmostEqual(
            calculate_volume(3.75, 1.25),
            3.0
        )

    def test_solvent_volume(self):
        self.assertAlmostEqual(
            calculate_solvent_volume(2, 8, 80),
            20.0
        )

    def test_molarity_volume(self):
        self.assertAlmostEqual(
            calculate_molarity_volume(0.02, 2),
            10.0
        )

    def test_normality_volume(self):
        self.assertAlmostEqual(
            calculate_normality_volume(0.02, 1, 2),
            40.0
        )

    def test_invalid_inputs(self):

        with self.assertRaises(ValueError):
            calculate_moles(0, 100)

        with self.assertRaises(ValueError):
            calculate_stoichiometric_moles(0.02, 0)

        with self.assertRaises(ValueError):
            calculate_reagent_mass(0.03, 100, 0)

        with self.assertRaises(ValueError):
            calculate_volume(5, 0)

        with self.assertRaises(ValueError):
            calculate_solvent_volume(2, 8, 0, 0.79, 0.85)

        with self.assertRaises(ValueError):
            calculate_molarity_volume(0.02, 0)

        with self.assertRaises(ValueError):
            calculate_normality_volume(0.02, 1, 0)

    def test_reagent_calculation_chain(self):

        ksm_moles = calculate_moles(2, 100)

        reagent_moles = calculate_stoichiometric_moles(
            ksm_moles, 1.5
        )

        reagent_mass = calculate_reagent_mass(
            reagent_moles, 120, 80
        )

        reagent_volume = calculate_volume(
            reagent_mass, 1.2
        )

        self.assertAlmostEqual(ksm_moles, 0.02)
        self.assertAlmostEqual(reagent_moles, 0.03)
        self.assertAlmostEqual(reagent_mass, 4.5)
        self.assertAlmostEqual(reagent_volume, 3.75)

    def test_solution_calculation_chain(self):

        ksm_moles = calculate_moles(2, 100)

        required_moles = calculate_stoichiometric_moles(
            ksm_moles, 1.0
        )

        molarity_volume = calculate_molarity_volume(
            required_moles, 2
        )

        normality_volume = calculate_normality_volume(
            required_moles, 1, 2
        )

        self.assertAlmostEqual(
            molarity_volume, 10.0
        )

        self.assertAlmostEqual(
            normality_volume, 40.0
        )

    def test_non_finite_inputs(self):

        with self.assertRaises(ValueError):
            calculate_moles(float("nan"), 100)

        with self.assertRaises(ValueError):
            calculate_moles(float("inf"), 100)

    def test_non_finite_stoichiometric_inputs(self):

        with self.assertRaises(ValueError):
            calculate_stoichiometric_moles(
                float("nan"), 1.5
            )

        with self.assertRaises(ValueError):
            calculate_stoichiometric_moles(
                0.02, float("inf")
            )

    def test_solvent_volume(self):

        self.assertAlmostEqual(
            calculate_solvent_volume(
                2,
                8,
                80,
                0.79,
                0.85,
            ),
            18.5882352941
        )
if __name__ == "__main__":
    unittest.main()