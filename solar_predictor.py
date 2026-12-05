from pathlib import Path
import math
import joblib
import pandas as pd

class SolarPredictor:

    def __init__(self):
        bundle = joblib.load(Path(__file__).parent / 'models' / 'solar_predictor_v2.pkl')
        self.model = bundle['model']
        self.features = bundle['features']
        self.max_w = float(bundle['simulation_max_w'])

    def predict(self, solar, cloud, hour):
        # Encode the hour cyclically, matching the training features.
        angle = 2 * math.pi * hour / 24
        x = pd.DataFrame([dict(hour_sin=math.sin(angle), hour_cos=math.cos(angle),
                                cloudCover=cloud / 100, solar_normalized=solar / self.max_w)])
        return round(max(0, min(self.max_w, float(self.model.predict(x[self.features])[0]) * self.max_w)), 2)
