class AutomaticEnergyController:
    def decide(self, solar, battery, demand, predicted_solar, ai=True):
        # Preserve more battery when the forecast indicates a shortage.
        reserve = 20
        if ai and predicted_solar < demand and solar < demand:
            reserve = 30

        # Essential appliances always remain enabled.
        if solar >= demand:
            off = False
        elif battery <= 20:
            off = True
        elif ai and battery < 50 and predicted_solar < 0.5 * demand:
            off = True
        else:
            off = False

        return {
            'essential': 'ON',
            'nonessential': 'OFF' if off else 'ON',
            'battery_reserve': reserve,
            'alert': 'Flexible load shed to preserve battery' if off else 'Flexible load enabled',
        }
