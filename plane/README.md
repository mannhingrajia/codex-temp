# Telemetry

0MQ client and server code for getting images from a raspberry pi configured as an access point.

`client.py` is intended to run on the airplane, while server.py is running on the ground. The onboard and ground 
computers should be on the same wifi/access point. 


## Getting started
- Install Python 3
- Install requirements with `pip install -r requirements.txt`
- Run `python localtest.py` to run both the client and server.
- The local test runs both the client and server, but in reality the client will be on the plane and the server
will probably be integrated into Dash

## Troubleshooting
dependency issue solves:

sudo pat-get install libatlas-base-dev libjasper-dev libqtgui4 python3-pygq5
