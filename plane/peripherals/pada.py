from pymavlink import mavutil
import socket
import pymavlink
from multiprocessing import Process


def arm_pada(longitude, latitude):
    p = Process(
        target=_arm_pada,
        args=(
            longitude,
            latitude,
        ),
    )
    p.start()
    p.join()


def _generate_path(longitude, latitude):
    """Creates the flight path for the PADA"""
    # @TODO
    ...


def _arm_pada(longitude, latitude):
    try:
        _generate_path(longitude, latitude)

        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        sock.bind(("127.0.0.1", 14550))
        # print(socket.gethostbyname("raspberrypi"))
        # Start a connection listening on a UDP port
        mavcon = mavutil.mavlink_connection("udp:192.168.4.2:14550")

        # Wait for the first heartbeat``
        #   This sets the system and component ID of remote system for the link
        mavcon.wait_heartbeat()
        print(
            "Heartbeat from system (system %u component %u)"
            % (mavcon.target_system, mavcon.target_component)
        )

        mavcon.mav.command_long_send(
            mavcon.target_system,
            mavcon.target_component,
            mavutil.mavlink.MAV_CMD_COMPONENT_ARM_DISARM,
            0,
            1,
            0,
            0,
            0,
            0,
            0,
            0,
        )

        msg = mavcon.recv_match(type="COMMAND_ACK", blocking=True)
        print(msg)
    except Exception as e:
        print("Are you sure you're connected to the PADA?")
