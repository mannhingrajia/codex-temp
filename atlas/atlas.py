"""
UBC Aerodesign Atlas

Atlas shows current path of the plane and predicted GPS points for the PADA landing.
"""

# streamlit imports
import streamlit as st
import streamlit_folium
import folium
from folium.features import DivIcon
from PIL import Image
import os
from collections import deque
import time

# dataclasses for the data packets
from dataclasses import asdict
import fake_data_gen
import atlas_classes
import canonicalization

# imports for the redis connection and json packets
import json
import redis
import threading

grid_width = 11
grid_height = 14
max_index = grid_width * grid_height - 1

redis_host = os.environ.get("redis_host", "127.0.0.1")


def get_grid():
    bl_corner = (32.6092372, -97.4840895)
    # make 8x8 grid of points around main_location
    locations = []
    for i in range(0, grid_height):
        for j in range(0, grid_width):
            locations.append(
                (bl_corner[0] + i * 0.0001, bl_corner[1] + (j + 1) * 0.00006)
            )
    return locations


class Atlas:
    # setup redis connection for the atlas topic thread
    def setup_atlas_redis(self):
        redis_client = redis.Redis(
            host=redis_host, port=6379, db=0, decode_responses=True
        )

        pubsub = redis_client.pubsub()
        pubsub.subscribe("atlas")

        first_message_received = False

        for message in pubsub.listen():
            if not first_message_received:
                first_message_received = True
                continue
            json_data = json.loads(message["data"])
            latitude = json_data["latitude"]
            longitude = json_data["longitude"]
            latitude, longitude = canonicalization.lat_long_to_degrees_not_e7(
                latitude, longitude
            )
            self.data_packet = atlas_classes.AtlasDataPacket(
                latitude, longitude, json_data["altitude"]
            )
            self.read_data_flag = True

    # setup redis connection for the target_prediction topic thread
    def setup_target_redis(self):
        redis_client = redis.Redis(
            host=redis_host, port=6379, db=0, decode_responses=True
        )

        pubsub = redis_client.pubsub()
        pubsub.subscribe("target_prediction")

        first_message_received = False

        for message in pubsub.listen():
            if not first_message_received:
                first_message_received = True
                continue
            json_data = json.loads(message["data"])
            self.target_packet = atlas_classes.TargetPrediction(
                json_data["lat"],
                json_data["long"],
                json_data["colour"],
                json_data["human"],
                json_data["name"],
            )
            self.target_flag = True

    def get_boundings(self, flight_path, targets):
        at_comp = True
        if at_comp:
            return (32.60986120804518, -97.485000), (32.610220873016864, -97.483044)
        min_lat, min_long = float("inf"), float("inf")
        max_lat, max_long = float("-inf"), float("-inf")
        for point in flight_path:
            min_lat = min(min_lat, point[0])
            min_long = min(min_long, point[1])
            max_lat = max(max_lat, point[0])
            max_long = max(max_long, point[1])
        for target in targets:
            min_lat = min(min_lat, target.lat)
            min_long = min(min_long, target.long)
            max_lat = max(max_lat, target.lat)
            max_long = max(max_long, target.long)
        return (min_lat, min_long), (max_lat, max_long)

    def create_map(self, flight_path, targets):
        sw, ne = self.get_boundings(flight_path, targets)
        map = folium.Map(
            zoom_start=18, max_zoom=18
        )  # 18 is the max for satellite unfortunately
        folium.TileLayer(
            tiles="https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}",
            attr="Esri",
            name="Esri Satellite",
            overlay=False,
            control=True,
        ).add_to(map)
        map.fit_bounds([sw, ne])
        for index, point in enumerate(flight_path):
            # make red circle marker with alpha set to value

            opacity = (len(flight_path) - index) / len(flight_path)
            folium.CircleMarker(
                location=(point[0], point[1]),
                radius=2,
                color="red",
                opacity=opacity,
                fill=True,
            ).add_to(map)
        for index, target in enumerate(targets):
            if target.name[0] == "h":
                target_num = int(target.name[1:])
                if target_num % grid_width not in [0, grid_width - 1]:
                    continue
            # todo consider giving targets unique ids so they can be deleted more easily
            icon = folium.plugins.BeautifyIcon(
                border_color=target.colour,
                text_color="black",
                icon_shape="marker",
                number=index + 1,
                border_width=1,
            )
            folium.Marker(location=(target.lat, target.long), icon=icon).add_to(map)
        return map

    def page_setup(self):
        """
        Set the team logo to the favicon, the tab name, page layout, hides footer and header.

        Must be called first in program.
        :return: None
        """

        im = Image.open(
            os.path.join(
                os.path.dirname(os.path.abspath(__file__)), "assets", "ubcaerologo.png"
            )
        )

        menu_items = {
            "Report a bug": "https://gitlab.com/ubcaerodesign/dash/-/issues",
            "About": """
            ## UBC Aerodesign Avionics Dashboard
            https://gitlab.com/ubcaerodesign/dash/-/blob/master/README.md
            """,
        }
        st.set_page_config(
            page_title="UBCAD Atlas",
            page_icon=im,
            layout="wide",
            menu_items=menu_items,
            initial_sidebar_state="collapsed",
        )
        # Hides "Made With Streamlit footer, shrinks header, and uses scuffed css to make altitude metrics 1 inch high
        hide_streamlit_style = """
                            <style>
                                footer {visibility: hidden;}
                                #root > div:nth-child(1) > div > div > div > div > section > div {padding-top: 1rem;}
                                div[data-testid="stMetricValue"] > div {
                                        font-size: 12rem;
                                    }
                            </style>
                            """
        st.markdown(hide_streamlit_style, unsafe_allow_html=True)
        st.header("""UBC AeroDesign Atlas""")

    def __init__(self):
        self.page_setup()
        self.read_data_flag = False
        self.target_flag = False
        # start threads for redis listeners
        atlas_listener_thread = threading.Thread(
            target=self.setup_atlas_redis, daemon=True
        )
        atlas_listener_thread.daemon = True
        atlas_listener_thread.start()

        target_listener_thread = threading.Thread(
            target=self.setup_target_redis, daemon=True
        )
        target_listener_thread.daemon = True
        target_listener_thread.start()
        self.col1, col2 = st.columns([1, 5])

        map_area = col2.empty()
        st.sidebar.write("# Targets:")

        flight_path = deque(maxlen=50)  # to not have to store 10 billion points
        map_update_count = 0
        targets = []
        self.redis = redis.Redis(host=redis_host, port=6379, db=0)

        info = st.empty()
        info.info("Loading grid...")
        progress = st.progress(0)
        locations = get_grid()
        total = len(locations)
        for index, location in enumerate(locations):
            name = f"h{index}"
            prediction_dict = {
                "lat": location[0],
                "long": location[1],
                "colour": "#000000",
                "human": True,
                "name": name,
            }
            progress.progress(index / total)

            self.redis.hset("target_prediction", name, json.dumps(prediction_dict))
            targets.append(atlas_classes.TargetPrediction(**prediction_dict))
            time.sleep(0.1)
        info.empty()
        progress.empty()

        while True:
            map_update_count += 1

            # 1. Do stuff with the flight path
            if self.read_data_flag:
                flight_path.appendleft((self.data_packet.lat, self.data_packet.long))

            # 2. Do stuff with the target prediction
            if self.target_flag:
                if prediction := self.target_packet:
                    emoji = "🧠" if prediction.human else "🤖"
                    targets.append(prediction)
                    # make new columns each time for alignment
                    target_index = len(targets)
                    self.col1.write(f"#{target_index}: {prediction.name}")
                    self.target_flag = False

            # 3. Update the map _after_ we've updated flight path and targets
            map = self.create_map(flight_path, targets)
            if map_update_count % 6 == 0:
                with map_area:
                    streamlit_folium.folium_static(map, width=400, height=700)

            time.sleep(0.2)


if __name__ == "__main__":
    atlas = Atlas()
