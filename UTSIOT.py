import machine
import time
import network
from machine import Pin
from HCSR04 import HCSR04
from umqtt.simple import MQTTClient

# WiFi Settings
SSID = "#POLSRI"
PASSWORD = "polsri2004-08-08"

# MQTT Settings
MQTT_BROKER = "mqtt_broker_ip"
MQTT_TOPIC = "sensor_data"

# Ultrasonic Sensor Setup
sensor = HCSR04(trigger_pin=4, echo_pin=5)

# Antenna Gain Configuration
sectors = {
    1: {"gain": 3, "distance": (2.16, 2.25)},
    2: {"gain": -1.5, "distance": (2.01, 2.15)},
    3: {"gain": -0.5, "distance": (1.86, 2.00)},
    4: {"gain": 3, "distance": (1.76, 1.85)},
    5: {"gain": 1.5, "distance": (1.66, 1.75)},
    6: {"gain": 0.5, "distance": (1.55, 1.65)},
}

# Connect to WiFi
def connect_to_wifi():
    sta_if = network.WLAN(network.STA_IF)
    sta_if.active(True)
    sta_if.connect(SSID, PASSWORD)

    while not sta_if.isconnected():
        pass

    print("Connected to WiFi")

# Connect to MQTT broker
def connect_to_mqtt():
    client = MQTTClient("esp32", MQTT_BROKER)
    client.connect()
    return client

# Read distance from ultrasonic sensor
def read_distance():
    return sensor.distance_cm() / 100  # Convert distance to meters

# Determine antenna gain based on distance
def determine_antenna_gain(distance):
    for sector, config in sectors.items():
        min_distance, max_distance = config["distance"]
        if min_distance <= distance <= max_distance:
            return config["gain"]
    return 0  # Default gain if no matching sector is found

# Main program
connect_to_wifi()
mqtt_client = connect_to_mqtt()

while True:
    distance = read_distance()
    gain = determine_antenna_gain(distance)

    # Publish data to MQTT broker
    mqtt_client.publish(MQTT_TOPIC, f"Distance: {distance} m, Gain: {gain} dB")

    time.sleep(5)  # Delay for 5 seconds before next reading