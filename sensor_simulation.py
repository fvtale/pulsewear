import random
import time
import pandas as pd

def generate_sensor_data():
    """Simulate streaming wearable sensor data."""
    while True:
        data = {
            'timestamp': pd.Timestamp.now(),
            'heart_rate': random.randint(60, 100),
            'temperature': round(random.uniform(36.0, 38.5), 1),
        }
        yield data
        time.sleep(1)  # Simulate 1Hz sampling

if __name__ == "__main__":
    gen = generate_sensor_data()
    for i in range(10):
        print(next(gen))
