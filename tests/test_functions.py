import os
import unittest
import numpy
from datetime import datetime, timedelta
from pymock import main, libs
arg_file = os.path.join(os.path.dirname(__file__), 'artifacts',
                        'args_test.txt')
cat_file = os.path.join(os.path.dirname(__file__), 'artifacts', 'iside_tests')


class TestMain(unittest.TestCase):

    def test_params_reader(self):
        args = libs.read_args(arg_file)
        assert args['start_date'] == datetime(2016, 11, 5, 3, 22, 31)
        assert args['end_date'] == datetime(2016, 11, 6, 3, 22, 30)

    def test_make_forecast(self):
        catalog = libs.load_cat(cat_file)
        params = libs.read_args(arg_file)
        n_sims = 100
        seed = 24
        forecast = main.make_forecast(catalog, params, n_sims, seed)
        # Check total number of events
        assert len(forecast) == 10

        numpy.testing.assert_almost_equal(forecast[9][0], 13.297)
        numpy.testing.assert_almost_equal(forecast[9][1], 42.82)
        numpy.testing.assert_almost_equal(forecast[9][2], 4.4)
        numpy.testing.assert_equal(forecast[9][3], datetime(2016, 11, 5, 19, 0, 56,759566))
        numpy.testing.assert_almost_equal(forecast[9][4], 10.0)
        numpy.testing.assert_almost_equal(forecast[9][5], 97)
        numpy.testing.assert_almost_equal(forecast[9][6], 1)

    def test_empty_past(self):
        catalog = libs.load_cat(cat_file)
        params = libs.read_args(arg_file)
        past = [i for i in catalog if i[3] >= params["start_date"]]
        assert main.make_forecast(past, params, 10, 1, verbose=False) == []

    def test_mag_compl_guard(self):
        catalog = [i for i in libs.load_cat(cat_file) if i[2] >= 3.5]
        params = libs.read_args(arg_file)
        with self.assertRaises(ValueError):
            main.make_forecast(catalog, params, 10, 1, verbose=False)
        params["mag_compl"] = 3.5
        main.make_forecast(catalog, params, 10, 1, verbose=False)

    def test_distribution(self):
        catalog = libs.load_cat(cat_file)
        params = libs.read_args(arg_file)
        params["distribution"] = "nbinom"
        with self.assertRaises(ValueError):
            main.make_forecast(catalog, params, 10, 1, verbose=False)

    def test_negbinom_moments(self):
        catalog = libs.load_cat(cat_file)
        t0 = datetime(2016, 8, 25)
        params = {"start_date": t0, "end_date": t0 + timedelta(days=1), "mag_min": 3.5,
                  "mag_compl": 2.5, "distribution": "negbinom"}
        past = [i for i in catalog if i[3] < t0 and i[2] >= 3.5]
        n_days = int((t0 - min(i[3] for i in catalog)).total_seconds() // 86400)
        edges = [(t0 - timedelta(days=n_days - k)).timestamp() for k in range(n_days + 1)]
        counts, _ = numpy.histogram([i[3].timestamp() for i in past], edges)
        n_sims = 20000
        forecast = main.make_forecast(catalog, params, n_sims, 3, verbose=False)
        n = numpy.bincount([i[5] for i in forecast], minlength=n_sims)
        prev = [i for i in past if i[3] >= t0 - timedelta(days=1)]
        mean = counts.mean() + len(prev)
        assert abs(n.mean() / mean - 1) < 0.05
        disp = counts.var() / counts.mean()
        assert abs(n.var() / (mean * disp) - 1) < 0.1

    def test_negbinom_params(self):
        tau, theta = main.negbinom_params(2.0, 6.0)
        numpy.testing.assert_almost_equal(tau * (1 - theta) / theta, 2.0)
        numpy.testing.assert_almost_equal(tau * (1 - theta) / theta**2, 6.0)
        tau, theta = main.negbinom_params(2.0, 1.0)
        numpy.testing.assert_almost_equal(tau * (1 - theta) / theta**2, 2.0, decimal=4)


if __name__ == '__main__':
    testobj = TestMain()
    testobj.test_params_reader()
    testobj.test_make_forecast()
