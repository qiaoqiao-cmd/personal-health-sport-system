import unittest
from recommender import calculate_bmi, make_recommendations

class RecommenderTests(unittest.TestCase):
    def test_bmi(self):
        self.assertEqual(calculate_bmi(68, 170), 23.5)
    def test_bmi_without_height(self):
        self.assertIsNone(calculate_bmi(68, 0))
    def test_low_activity_tip(self):
        row = {"steps": 3000, "exercise_minutes": 10}
        tips = make_recommendations(row, 22.0)
        self.assertTrue(any("步数相对较少" in x for x in tips))
        self.assertTrue(any("运动时间不足" in x for x in tips))

if __name__ == "__main__":
    unittest.main()
