from atlas_classes import AtlasDataPacket, TargetPrediction
import paho.mqtt.client as mqtt
import json
import time


def on_connect(client, userdata, flags, rc):
    print("Connected with result code " + str(rc))
    client.subscribe("atlas/data")  # change this later to the topic


def on_message(userdata, client, msg):
    print(msg.topic + " " + str(msg.payload))
    data = json.loads(msg.payload)
    print(data)

    return AtlasDataPacket(data["latitude"], data["longitude"], data["altitude"], None)


def start_mqtt():
    broker_url = "mqtt.eclipse.org"
    client = mqtt.Client("mqtt_id_0")
    client.connect("localhost", 1883, 60)
    client.on_connect = on_connect
    client.on_message = on_message

    client.loop_forever()
