"""
UBC Aerodesign Icarus

Icarus is an application for viewing the current altitude and pada drop altitude.
"""

import time
import streamlit as st
import redis
import threading
import json
import re

from pathlib import Path
import os
from PIL import Image

from atlas_classes import AtlasDataPacket

default_text_size = 15  # rem

redis_host = os.environ.get("redis_host", "127.0.0.1")


class Icarus:
    # class variables for the data packet and state
    data_packet = AtlasDataPacket(0, 0, 0)
    state = "IDLE"
    pada_drop_flag = False

    redis = redis.Redis(host=redis_host, port=6379, db=0, decode_responses=True)

    # setup the session state variables especially for the slider
    def setup_session(self):
        if "slider_session" not in st.session_state:
            st.session_state["slider_session"] = default_text_size
            self.update_text_size(default_text_size)

        if "current_size" not in st.session_state:
            st.session_state["current_size"] = default_text_size

        if "base_altitude" not in st.session_state:
            st.session_state["base_altitude"] = 0

    def base_altitude_callback(self):
        st.session_state["base_altitude"] += self.data_packet.altitude
        self.update_text_size(
            st.session_state["slider_session"]
        )  # necessary for some reason

    # setup the redis connection for the atlas topic thread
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
            self.data_packet = AtlasDataPacket(
                json_data["latitude"], json_data["longitude"], json_data["altitude"]
            )

    # callback for the slider
    def update_text_size(self, new_size):
        st.markdown(
            f"""
            <style>
                [data-testid="stMetricValue"] {{
                    font-size: {new_size}rem;
                }}
            </style>
    """,
            unsafe_allow_html=True,
        )

    # page setup function
    def page_setup(self):
        """
        Set the team logo to the favicon, the tab name, page layout, hides footer and header.

        Must be called first in program.
        :return: None
        """
        im = Image.open(Path(__file__).resolve().parent / "assets" / "ubcaerologo.png")
        menu_items = {
            "Report a bug": "https://gitlab.com/ubcaerodesign/dash/-/issues",
            "About": """
            ## UBC Aerodesign Avionics Dashboard
            https://gitlab.com/ubcaerodesign/dash/-/blob/master/README.md
            """,
        }
        st.set_page_config(
            page_title="UBCAD Icarus",
            page_icon=im,
            layout="centered",
            menu_items=menu_items,
        )
        # Hides "Made With Streamlit footer, shrinks header, and uses scuffed css to make altitude metrics 1 inch high
        hide_streamlit_style = """
                            <style>
                                footer {visibility: hidden;}
                                #root > div:nth-child(1) > div > div > div > div > section > div {padding-top: 1rem;}
                            </style>
                            """
        st.markdown(hide_streamlit_style, unsafe_allow_html=True)
        # st.header("""UBC AeroDesign Icarus""")

    def __init__(self):
        self.page_setup()
        self.setup_session()

        self.redis.set("state", "idle")

        # start the threads for the redis connections
        atlas_listener_thread = threading.Thread(
            target=self.setup_atlas_redis, daemon=True
        )
        atlas_listener_thread.daemon = True
        atlas_listener_thread.start()

        # setup the page layout
        container_one = st.container()
        container_two = st.container()
        container_three = st.container()
        container_four = st.container()

        altitude_widget_container = container_one.empty()
        pada_drop_altitude_widget_container = container_two.empty()
        state_container = container_three.empty()
        text_slider_container = container_four.empty()

        # altitude widget
        with pada_drop_altitude_widget_container:
            altitude_str = f"--.--"
            st.metric("Pada Drop Altitude (ft)", value=altitude_str)

        # slider widget with callback to update the text size
        with text_slider_container:
            val = st.slider(
                "Text size slider",
                key="slider_session",
                min_value=0,
                max_value=20,
                value=st.session_state["slider_session"],
                step=1,
                on_change=self.update_text_size,
                args=(st.session_state["slider_session"],),
            )

        st.button("Zero Altitude", on_click=self.base_altitude_callback)
        # main loop
        while True:
            # update datapacket from atlas topic
            with altitude_widget_container:
                offset = st.session_state.get("base_altitude", 0)
                display_altitude = self.data_packet.altitude - offset
                altitude_str = f"{display_altitude:.2f}"
                st.metric(f"Altitude (ft) (offset: {-offset})", value=altitude_str)

            # update datapacket from state topic
            with pada_drop_altitude_widget_container:
                if (
                    "dropped" in self.redis.get("state").lower()
                ) and not self.pada_drop_flag:
                    altitude_str = f"{self.data_packet.altitude:.2f}"
                    st.metric("Pada Drop Altitude (ft)", value=altitude_str)
                    self.pada_drop_flag = True

            # displays current state
            with state_container:
                st.write("Current State: " + self.redis.get("state").upper())

            time.sleep(0.02)


if __name__ == "__main__":
    icarus = Icarus()
