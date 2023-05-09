#!usr/bin/env python2.7

"""
Copyright 2015-2016, 3D Robotics.
mission_basic.py: Example demonstrating basic mission operations including creating, clearing and monitoring missions.

Full documentation is provided at http://python.dronekit.io/examples/mission_basic.html
"""
from __future__ import print_function

from dronekit-python.dronekit import connect, VehicleMode, LocationGlobalRelative, LocationGlobal, Command
import time
import math
import json
from pymavlink import mavutil


#Set up option parsing to get connection string
import argparse  
parser = argparse.ArgumentParser(description='Demonstrates basic mission operations.')
parser.add_argument('--connect', 
                   help="vehicle connection target string. If not specified, SITL automatically started and used.",
                    default = "udp:0.0.0.0:14550")

args = parser.parse_args()
connection_string = args.connect
sitl = None

def run_setup():
    
    print('Connecting to vehicle on: %s' % connection_string)
    vehicle = connect(connection_string, wait_ready=True)
    
    # setting to manual so that a mission doesn't try to execute before anything is sent. 
#     vehicle.mode = VehicleMode("MANUAL")
#     while vehicle.mode != "MANUAL":
#         vehicle.mode = VehicleMode("MANUAL")
    
    print("[PADA] - Reading file")

    with open("drop_location.json", 'r') as f:
        data = json.load(f)

    latitude7  = data["latitude"]
    longitude7 = data["longitude"]
    altitude7  = data["altitude"]
 
    print("latitude:%s longitude: %s altitude: %s " %(latitude7, longitude7, altitude7))
    longitude = float(latitude7)
    latitude  = float(longitude7)
    altitude  = float(altitude7)
    
    cmds = vehicle.commands

    print(" Clear any existing commands")
    cmds.clear() 
    
    print(" Define/add new commands.")
    
    # Add new commands. The meaning/order of the parameters is documented in the Command class. 
    #Define the MAV_CMD_NAV_ commands and add the commands
    
    
    #Add MAV_CMD_NAV_TAKEOFF command. This is ignored if the vehicle is already in the air.
    cmds.add(Command( 0, 0, 0, mavutil.mavlink.MAV_FRAME_GLOBAL_RELATIVE_ALT, mavutil.mavlink.MAV_CMD_NAV_TAKEOFF, 30, 0, 0, 0, 0, 0, 0, 0, 10))

    cmds.add(Command( 0, 0, 0, mavutil.mavlink.MAV_FRAME_GLOBAL_RELATIVE_ALT, mavutil.mavlink.MAV_CMD_NAV_WAYPOINT, 0, 0, 0, 0, 0, 0, latitude, longitude, 0.00))
    #add dummy waypoint "2" at point 1 (lets us know when have reached destination)
    #cmds.add(Command( 0, 0, 0, mavutil.mavlink.MAV_FRAME_GLOBAL_RELATIVE_ALT, mavutil.mavlink.MAV_CMD_NAV_WAYPOINT, 0, 0, 0, 0, 0, 0, point1.lat, point1.lon, 14))

    print(" Upload new commands to vehicle")
    print("mavutil.mavlink.MAV_FRAME_GLOBAL_RELATIVE_ALT: %s" % (mavutil.mavlink.MAV_FRAME_GLOBAL_RELATIVE_ALT))
    cmds.upload()
    """
    Arms vehicle and fly to aTargetAltitude.
    """

    print("Basic pre-arm checks")
    # Don't let the user try to arm until autopilot is ready
    while not vehicle.is_armable:
        print(" Waiting for vehicle to initialise...")
        time.sleep(1)

        
    print("Arming motors")
    # Copter should arm in GUIDED mode
    #vehicle.mode = VehicleMode("AUTO")
    vehicle.armed = True
    print(vehicle.armed)

    while not vehicle.armed:      
        print(" Waiting for arming...")
        vehicle.armed = True
        time.sleep(1)
        
    vehicle.mode = VehicleMode("AUTO")
    while vehicle.mode != "AUTO":
        vehicle.mode = VehicleMode("AUTO")

    # Write to auto.json so the primary script knows that the drone is ready to go
    with open("auto.json", 'w') as f:
        data = json.dump({"auto": True}, f, ensure_ascii=False, indent=4)
        
    print("[PADA] - Set to auto, ready to take off!")
    vehicle.close()

def fake_run_setup():

    with open("drop_location.json", 'r') as f:
        data = json.load(f)

    latitude7  = data["latitude"]
    longitude7 = data["longitude"]
    altitude7  = data["altitude"]
 
    print("latitude:%s longitude: %s altitude: %s " %(latitude7, longitude7, altitude7))

    f = open("fake.txt", "w")
    f.write("TRUE")
    f.close()
    time.sleep(5)
    
    with open("auto.json", 'w') as f:
        data = json.dump({"auto": True}, f, ensure_ascii=False, indent=4)

    

if __name__ == "__main__":
    fake_run_setup()


