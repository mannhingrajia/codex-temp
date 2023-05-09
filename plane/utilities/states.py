from enum import Enum

class States(Enum):
    STOP        = -2
    PREFLIGHT   = -1
    IDLE        = 0
    COLLECT     = 1  # This state can only be entered by a command from the ground
    GPS_AVAIL   = 2  # The gps can be loaded via the algorithm, or a manual input
    ARMING_PADA = 3  # Arming starts every time the gps is updated
    READY       = 4
    DROPPED     = 5

class StateMachine:
    def __init__(self, initial_state):
        self.state = initial_state
        self.last_state = initial_state
        self.states_lookup = {
            "STOP"          : States.STOP,
            "PREFLIGHT"     : States.PREFLIGHT,
            "IDLE"          : States.IDLE,
            "COLLECT"       : States.COLLECT
        }

    # I don't like this
    # def check_state(self, command:dict):
    #     '''
    #         Check incoming state message to change state

    #         Message format(s):
    #             1. Take a single picture with camera
    #             {
    #                 "type"      : "capture"
    #             }

    #             2. Set state to ______
    #             {
    #                 "type"      : "set_state"
    #                 "state"     : (STOP, PREFLIGHT, IDLE, COLLECT)
    #             }

    #             3. Send target (+drop PADA when armed)
    #             {
    #                 "type"      : "set_target"
    #                 "latitude"  : longitude in degrees
    #                 "longitude" : latitude in degrees
    #             }

    #         ---- (Need to update) ----
    #         Nominal operation is:
    #             - Ground changes the latlon to the target GPS coordinate
    #                 - This should never be changed until the ground is reset.
    #             - PA beings arming process for PADA
    #             - PA enters armed state, meaning PADA has flight path
    #                 loaded and is ready to drop
    #             - PA flies to proper position
    #                 - PA reaches close enough to target or
    #                 - Ground changes the drop command to true

    #         Override operation allowed:
    #             - GPS loading can be forced, regardless of previous state
    #             - Arming can only be done by going through the GPS_LOADED state
    #                 - We can't arm without a GPS point because the PADA needs to
    #                     be given a flight path
    #             - Dropping can be forced, regardless of previous state

    #     '''
    #     self.last_state = self.state

    #     if command is None:
    #         self.state = self.state
    #     else:
    #         if (command.get("type") == "picture"):


    #         if command.get("start", False) and self.last_state == States.IDLE:
    #             self.state = States.COLLECT
    #         if (command.get("longitude", False) and command.get("latitude", False)  \
    #             and self.last_state in [States.IDLE, States.COLLECT]):
    #             self.state = States.GPS_AVAIL
    #             self.lat = command.get("longitude", False)
    #             self.long = command.get("latitude", False)
    #         if command.get("drop", None) == "force": # shouldn't get here
    #             self.state = States.DROPPING

    #     return self.state

    def __str__(self):
        return self.name

    def __repr__(self):
        return self.name

