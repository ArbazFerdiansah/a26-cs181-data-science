import unittest
import warnings

import pandas as pd

from forecast_engine import DASHBOARD_DATA, load_model_package, make_projection, normalise_daily_history


class ForecastEngineTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        warnings.filterwarnings("ignore", category=UserWarning)
        cls.history = pd.read_csv(DASHBOARD_DATA / "riwayat_harian_penjualan_stok_sintetis.csv")
        cls.model = load_model_package()

    def test_model_has_expected_features(self):
        self.assertEqual(len(self.model["fitur"]), 28)

    def test_six_month_projection_matches_notebook_export(self):
        actual, daily = make_projection(self.history, self.model, 6, "bulan", "bulanan")
        expected = pd.read_csv(DASHBOARD_DATA / "forecast_permintaan_stok_harga_fleksibel.csv")
        self.assertEqual(len(daily), 182)
        for column in [
            "permintaan_prediksi_kg", "permintaan_prediksi_ekor",
            "proyeksi_stok_akhir_kg", "proyeksi_stok_akhir_ekor",
            "indikasi_kekurangan_kg",
        ]:
            max_difference = (actual[column] - expected[column]).abs().max()
            self.assertLess(max_difference, 1e-8, column)

    def test_two_week_forecast_has_fourteen_days(self):
        summary, daily = make_projection(self.history, self.model, 14, "hari", "harian")
        self.assertEqual(len(daily), 14)
        self.assertEqual(len(summary), 14)

    def test_history_requires_all_operational_columns(self):
        with self.assertRaises(ValueError):
            normalise_daily_history(pd.DataFrame({"tanggal": ["2026-01-01"]}))


if __name__ == "__main__":
    unittest.main()
