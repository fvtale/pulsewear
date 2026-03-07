import streamlit as st
import pandas as pd
from sensor_simulation import generate_sensor_data

st.set_page_config(page_title='Wearable Health Dashboard', layout='wide')

# Simulate data storage (in-memory for demonstration)
if 'data' not in st.session_state:
    st.session_state['data'] = []

st.title("Wearable Health Monitoring Dashboard")

placeholder = st.empty()

# Stream data and update dashboard
gen = generate_sensor_data()
for _ in range(50):  # Simulate 50 samples
    new_data = next(gen)
    st.session_state['data'].append(new_data)
    df = pd.DataFrame(st.session_state['data'])
    with placeholder.container():
        st.write(df.tail(10))  # Display last 10 samples
        st.line_chart(df.set_index('timestamp')[['heart_rate', 'temperature']])
    time.sleep(1)
