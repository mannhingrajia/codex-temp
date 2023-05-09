import zmq
import bson
import yaml

'''
Sends a single command to the plane

Format of the message:
            {
                "start"     : (True, False)
                "drop"      : (True, False, "force")
                "longitude" : longitude in degrees,
                "latitude"  : latitude in degrees,
            }

'''

with open("config.yaml", "r") as yml_file:
    try:
        config = yaml.safe_load(yml_file)
        start_mode         = config["start_mode"]
        peripherals_config = config["peripherals"]
        comms_config       = config["communication"]
        logging_config     = config["logging"]
        devel_config       = config["development"]
        data_format        = config["data_structure"]

    except yaml.YAMLError as exc:
        print(exc)

message = {
    "start"     : True,
    "drop"      : False,
    "longitude" : 0,
    "latitude"  : 0,
}


context = zmq.Context()

server_ip = "127.0.0.1"
ground_pub_port = comms_config["ground_pub_port"]

pub_address = f"tcp://{server_ip}:{ground_pub_port}"
print(pub_address)
ground_pub = context.socket(zmq.PUB)
ground_pub.connect(pub_address)
context.setsockopt(zmq.LINGER, 1)
bson_message = bson.dumps(message)
ground_pub.send(bson_message)
print(f"sent: {message}")