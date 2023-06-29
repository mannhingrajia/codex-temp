import serial

ser = serial.Serial("/dev/ttyUSB0", baudrate=9600, timeout=0)

while True:
    data = ser.readline().decode("utf-8", errors="replace")
    data.rstrip("\n").rstrip("\r")
    if data:
        d = {
            # data passed to websocket with type "send_to_all" will be shared with all clients, i.e. the website
            "type": "send_to_all",
            "flightData": {
                "latitude": 49.258381363187276,
                "longitude": -123.19507976825994,
                "altitude": int(data),
                "velocity": 14.272902869735958,
                "headwind": -0.9,
            },
        }

        print(d)
