import serial
import time

ser = serial.Serial("COM9", baudrate=115200, timeout=0)

count = 0
while True:
    
    sensor_data = ser.readline().decode('utf-8', errors='replace')
    sensor_data.rstrip("\n").rstrip("\r")
    if sensor_data:
        data_list = sensor_data.split(',')

        data = {
            "id": count,
            "latitude": float(data_list[0]),
            "longitude": float(data_list[1]),
            "altitude": float(data_list[2]),
            "velocity": float(data_list[3]),
            "pitch": float(data_list[4]),
            "roll": float(data_list[5]),
            "yaw": float(data_list[6]),
            "time": time.time(),
        }

        print(data)
        count += 1