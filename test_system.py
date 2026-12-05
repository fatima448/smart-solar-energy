import unittest
from simulation import Simulation
from battery_model import Battery
from energy_logic import weather

class FakePredictor:

    def __init__(self, p):
        self.p = p

    def predict(self, *args):
        return self.p

class Tests(unittest.TestCase):

    def test_night(self):
        self.assertEqual(weather(2, 0, 1000), 0)

    def test_cloud(self):
        self.assertLess(weather(12, 90, 1000), weather(12, 0, 1000))

    def test_charge(self):
        b = Battery(50)
        f = b.dispatch(900, 400, 20, 0.25)
        self.assertGreater(b.soc, 50)
        self.assertEqual(f['grid_power_w'], 0)

    def test_discharge(self):
        b = Battery(21)
        f = b.dispatch(0, 1000, 20, 0.25)
        self.assertAlmostEqual(b.soc, 20)
        self.assertAlmostEqual(f['battery_power_w'] + f['grid_power_w'], 1000)

    def test_forecast_effect(self):
        data = dict(solar=400, battery=35, demand=900, cloud=80)
        low = Simulation(FakePredictor(100), 12).step(data)
        high = Simulation(FakePredictor(900), 12).step(data)
        self.assertEqual(low['nonessential'], 'OFF')
        self.assertEqual(high['nonessential'], 'ON')
        self.assertEqual(low['effective_demand'], 600)
        self.assertLess(low['effective_demand'], high['effective_demand'])

    def test_invalid(self):
        with self.assertRaises(ValueError):
            Simulation(FakePredictor(100)).step(dict(solar=1001, battery=50, demand=500, cloud=20))

    def test_initial_battery_only(self):
        s = Simulation(FakePredictor(900), 12)
        d = dict(solar=0, battery=80, demand=500, cloud=0)
        a = s.step(d)
        b = s.step(d)
        self.assertLess(b['battery'], a['battery'])
if __name__ == '__main__':
    unittest.main()
