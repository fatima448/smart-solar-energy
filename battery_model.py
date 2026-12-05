class Battery:
    capacity = 2000.0
    efficiency = 0.95
    max_power = 500.0

    def __init__(self, soc):
        self.wh = self.capacity * soc / 100

    @property
    def soc(self):
        return 100 * self.wh / self.capacity

    # Use solar first, then battery within its reserve, then grid.
    def dispatch(self, solar, demand, reserve, dt):
        used = min(solar, demand)
        deficit = demand - used
        surplus = solar - used
        discharge = min(deficit, self.max_power, max(0, self.wh - self.capacity * reserve / 100) * self.efficiency / dt)
        charge = min(surplus, self.max_power, max(0, self.capacity - self.wh) / (self.efficiency * dt))
        # Update stored energy using the simulated interval and efficiency.
        self.wh += (charge * self.efficiency - discharge / self.efficiency) * dt
        return dict(solar_used_w=used, battery_power_w=discharge, charging_power_w=charge, 
                    grid_power_w=max(0, deficit - discharge), curtailed_solar_w=surplus - charge,
                      battery_status='CHARGING' if charge > 0 else 'DISCHARGING' if discharge > 0 else 'IDLE')
