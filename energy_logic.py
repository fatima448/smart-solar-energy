import math

def weather(hour, cloud, capacity):
    # Simplified daylight curve: sunrise 06:00, sunset 18:00.
    daylight = max(0, math.sin(math.pi * (hour - 6) / 12)) if 6 < hour < 18 else 0
    return round(capacity * daylight * (1 - 0.75 * cloud / 100), 2)

def select_energy_source(solar, battery, demand):
    return 'SOLAR' if solar >= demand else 'BATTERY' if battery > 20 else 'GRID'

def manage_appliances(solar, battery, demand):
    return {'essential': 'ON', 'nonessential': 'ON' if solar >= demand or battery > 20 else 'OFF'}
