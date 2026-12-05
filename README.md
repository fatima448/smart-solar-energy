# Smart Solar Energy Management System

## Project Overview

This project is an IoT and AI-based home solar energy management and storage system. It simulates household energy consumption, solar power generation, battery storage, and electrical grid usage.

The system uses a machine learning model to predict solar energy production for the next simulated hour and automatically manages energy sources and flexible household appliances.

This project was developed for the COM469 – Internet of Things (IoT) Principles course.

## Features

- Real-time sensor communication using MQTT.
- ESP32 hardware simulation using Wokwi.
- AI-based solar power forecasting.
- Automatic energy source selection.
- Battery charging and discharging simulation.
- Forecast-assisted battery reserve management.
- Essential and flexible appliance management.
- Real-time monitoring through Thinger.io.
- Automated unit testing.

## Technologies Used

| Technology | Purpose |
|---|---|
| Python | Energy management and simulation |
| ESP32 | IoT microcontroller |
| Wokwi | Hardware simulation |
| MQTT | Communication protocol |
| HiveMQ | MQTT message broker |
| Thinger.io | Real-time monitoring dashboard |
| Scikit-learn | Machine learning |
| Pandas and NumPy | Data preprocessing |
| Joblib | Model storage and loading |
| Arduino C++ | ESP32 firmware |

## System Architecture

ESP32 (Wokwi) → HiveMQ MQTT Broker → Python Energy Management System

The Python application processes sensor readings, predicts solar production, manages energy distribution, and sends control commands back to the ESP32.

The system also publishes telemetry to Thinger.io for real-time visualization.

## Project Structure

| File | Description |
|---|---|
| energy_manager.py | MQTT communication and dashboard integration |
| simulation.py | Main simulation workflow |
| energy_logic.py | Solar power calculation |
| battery_model.py | Battery charging and discharging |
| automatic_controller.py | Energy and appliance control decisions |
| solar_predictor.py | Solar power prediction |
| preprocess_data.py | Dataset preprocessing |
| train_model.py | Machine learning model training |
| test_system.py | Automated unit tests |
| requirements.txt | Python dependencies |
| models/ | Trained machine learning model |
| data/ | Dataset files |

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/fatima448/smart-solar-energy.git
cd smart-solar-energy
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure environment variables

Create a `.env` file in the project directory:

```env
THINGER_USERNAME=your_username
THINGER_DEVICE_ID=your_device_id
THINGER_DEVICE_PASSWORD=your_device_password
SIMULATION_HOUR=9
```

Do not share or commit this file to GitHub.

### 4. Run the Python application

```bash
python energy_manager.py
```

### 5. Start the Wokwi simulation

Open the ESP32 project in Wokwi and start the simulation.

Wokwi project: https://wokwi.com/projects/481468520103425025

### 6. Monitor the system

Open the configured Thinger.io dashboard to monitor solar production, battery level, energy consumption, grid usage, and AI predictions.

## Machine Learning Model

The system uses HistGradientBoostingRegressor to forecast solar production for the next simulated hour.

The trained model is stored in:

`models/solar_predictor_v2.pkl`

### Model Evaluation

| Metric | Result |
|---|---|
| Training samples | 6,718 |
| Testing samples | 1,680 |
| Mean Absolute Error | 35.78 W |
| Persistence baseline MAE | 46.46 W |
| R² Score | 0.8799 |
| Daylight MAE | 98.15 W |

The model achieved approximately 23% lower prediction error than the persistence baseline on the evaluated dataset. These results are preliminary and do not represent measured household energy savings.

## Dataset

The model was trained using the Smart Home Dataset with Weather Information (HomeC).

https://www.kaggle.com/datasets/taranvee/smart-home-dataset-with-weather-information

The original raw dataset is not included in the repository.

## Testing

Run the automated unit tests using:

```bash
python -m unittest test_system -v
```

The tests cover solar generation, battery management, forecast-assisted decisions, input validation, and simulation initialization.

## Limitations

- The system uses simulated hardware rather than physical solar panels and batteries.
- Solar production is calculated using a simplified daylight and cloud cover model.
- The simulation uses predefined battery parameters.
- The public MQTT broker is used for educational purposes.
- Actual household energy savings have not been measured.

## Academic Information

- Course: COM469 – Internet of Things (IoT) Principles
- Department: Software Engineering
- Instructor: Dr. Wasim Raad
- Year: 2026
