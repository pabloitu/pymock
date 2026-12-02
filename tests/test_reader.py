import numpy
import os
import tempfile
import unittest
import warnings
from pymock import libs
from datetime import datetime

# Get test file path
current_dir = os.path.dirname(__file__)
# Here we get the path from the catalog that the modeler provides as artifact
catalog_path = os.path.join(current_dir, 'artifacts', 'iside_tests')


class TestMain(unittest.TestCase):
    def test_catread(self):
        # Reads the artifact catalog
        catalog = libs.load_cat(catalog_path)

        # Test number of events in catalog
        assert len(catalog) == 35499
        # Test max mag (uses numpy to test floating points)
        assert numpy.isclose(numpy.max([i[2] for i in catalog]), 6.2)

        # Test an individual event
        # lat, lon, mag, datetime, depth, cat_id, event_id
        # 14.02,38.592,2.2,2008-06-22T23:43:42.78,10.0,-1,1827439
        assert numpy.isclose(catalog[3211][0], 14.02)
        assert numpy.isclose(catalog[3211][1], 38.592)
        assert numpy.isclose(catalog[3211][2], 2.2)
        assert catalog[3211][3] == datetime(2008, 6, 22, 23, 43, 42, 780000)
        assert numpy.isclose(catalog[3211][4], 10.0)
        assert catalog[3211][5] == -1
        assert catalog[3211][6] == 1827439

    def test_args_bool(self):
        path = os.path.join(tempfile.mkdtemp(), "args.txt")
        with open(path, "w") as f_:
            f_.write("# comment\nstart_date = 2018-07-02T00:00:00\napply_mc_to_lambda = False\n")
        args = libs.read_args(path)
        assert args["apply_mc_to_lambda"] is False
        with open(path, "w") as f_:
            f_.write("apply_mc_to_lookback = True\nlookback_days = 1.5\n")
        args = libs.read_args(path)
        assert args["apply_mc_to_lambda"] is True
        assert args["lookback_days"] == 1.5

    def test_args_unknown(self):
        path = os.path.join(tempfile.mkdtemp(), "args.txt")
        with open(path, "w") as f_:
            f_.write("mag_complete = 3.0\nforce = True\n")
        with warnings.catch_warnings(record=True) as w:
            warnings.simplefilter("always")
            args = libs.read_args(path)
        assert args == {}
        assert len(w) == 1 and "mag_complete" in str(w[0].message)


if __name__ == '__main__':
    TestMain().test_catread()
