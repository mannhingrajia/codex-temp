import os
import yaml
from pathlib import Path
from dotenv import load_dotenv


class Config:
    def __init__(self):
        load_dotenv()
        self.load_yaml_config()
        self.use_server = os.environ["use_server"].lower() == "true"

    def load_yaml_config(self):
        config_path = Path(__file__).resolve().parent.parent / "config.yaml"
        with open(config_path, "r") as yml_file:
            try:
                # Config yaml object
                config = yaml.safe_load(yml_file)

                # Config settings
                self.plane = config["plane"]
                self.camera = config["camera"]
                self.sensors = config["sensors"]
                self.servo = config["servo"]
                self.logging = config["logging"]

                # Data packet formats
                self.imu_format = config["imu_data_structure"]
                self.gps_format = config["gps_data_structure"]
                self.img_format = config["img_data_structure"]
                self.state_format = config["state_data_structure"]
            except yaml.YAMLError as exc:
                print(exc)
