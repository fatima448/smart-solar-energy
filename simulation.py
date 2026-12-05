from energy_logic import weather
from battery_model import Battery
from automatic_controller import AutomaticEnergyController

class Simulation:

    def __init__(self, predictor, initial_hour=9, ai=True):
        self.predictor = predictor
        self.hour = initial_hour
        self.ai = ai
        self.battery = None
        self.controller = AutomaticEnergyController()
        self.grid_wh = 0
        self.shed_wh = 0
        self.dt = 0.25

    # One MQTT reading advances the simulation by 15 minutes.
    def step(self, data):
        capacity, battery, demand, cloud = [float(data[k]) for k in ('solar', 'battery', 'demand', 'cloud')]
        for v, m in zip((capacity, battery, demand, cloud), (1000, 100, 1500, 100)):
            if not 0 <= v <= m:
                raise ValueError('Sensor out of range')
        # The battery slider is only used at startup.
        if self.battery is None:
            self.battery = Battery(battery)
        hour = int(self.hour)
        solar = weather(self.hour, cloud, capacity)
        predicted = self.predictor.predict(solar, cloud, hour)
        decision = self.controller.decide(solar, self.battery.soc, demand, predicted, self.ai)
        # Flexible appliances represent up to 300 W or 40% of demand.
        reduction = min(300, demand * 0.4) if decision['nonessential'] == 'OFF' else 0
        effective = demand - reduction
        flow = self.battery.dispatch(solar, effective, decision['battery_reserve'], self.dt)
        self.grid_wh += flow['grid_power_w'] * self.dt
        self.shed_wh += reduction * self.dt
        # Encode active sources for the ESP32 LEDs.
        flags = [flow['solar_used_w'] > 1e-08 or flow['charging_power_w'] > 1e-08, flow['battery_power_w'] > 1e-08, 
                 flow['grid_power_w'] > 1e-08]
        source = '_AND_'.join((n for n, f in zip(('SOLAR', 'BATTERY', 'GRID'), flags) if f)) or 'IDLE'
        result = dict(solar=solar, battery=self.battery.soc, demand=demand, cloud=cloud, hour=self.hour, 
                      predicted_solar_next_hour=predicted, source=source, effective_demand=effective,
                     load_reduction=reduction, grid_energy_wh=self.grid_wh, shed_energy_wh=self.shed_wh, **decision, **flow)
        self.hour = (self.hour + self.dt) % 24
        return {k: round(v, 3) if isinstance(v, float) else v for k, v in result.items()}
