import json, os, ssl
import paho.mqtt.client as mqtt
from dotenv import load_dotenv
from simulation import Simulation
from solar_predictor import SolarPredictor

def main():
    load_dotenv(override=True)
    sim = Simulation(SolarPredictor(), float(os.getenv('SIMULATION_HOUR', '9')))
    topic = 'solar-iot-demo-48271'
    device = os.getenv('THINGER_DEVICE_ID', 'solar_energy_manager').strip()
    user = os.getenv('THINGER_USERNAME', '').strip()
    password = os.getenv('THINGER_DEVICE_PASSWORD', '')
    if not user or not password:
        raise RuntimeError('Missing Thinger credentials in .env')
    # Thinger.io receives telemetry over TLS.
    cloud = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id=device, protocol=mqtt.MQTTv311)
    cloud.username_pw_set(user, password)
    cloud.tls_set_context(ssl.create_default_context())

    def connected(c, u, f, r, p):
        print('Thinger connection:', r, flush=True)
    cloud.on_connect = connected
    cloud.connect_async('iot.thinger.io', 8883, 60)
    cloud.loop_start()
    # HiveMQ carries readings and LED commands.
    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, protocol=mqtt.MQTTv311)

    def on_connect(c, u, f, r, p):
        print('HiveMQ connection:', r, flush=True)
        if r == 0:
            c.subscribe(topic + '/sensors')

    # Process one reading and publish the resulting state.
    def on_message(c, u, m):
        try:
            result = sim.step(json.loads(m.payload))
            c.publish(topic + '/commands', result['source'])
            if cloud.is_connected():
                cloud.publish(f'sensors/{device}/telemetry', json.dumps(result), qos=1)
            else:
                print('Thinger offline')
            print(json.dumps(result, indent=2), flush=True)
        except Exception as e:
            print('Processing error:', e, flush=True)
    client.on_connect = on_connect
    client.on_message = on_message
    try:
        client.connect('broker.hivemq.com', 1883, 60)
        client.loop_forever()
    except KeyboardInterrupt:
        pass
    finally:
        client.disconnect()
        cloud.disconnect()
        cloud.loop_stop()
if __name__ == '__main__':
    main()
