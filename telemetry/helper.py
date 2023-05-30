import time
import execnet
import subprocess
import os

class CONSTANTS:

    # Commonly changed constants
    #SERVER_IP       = "localhost"
    SERVER_IP      = "144.126.213.3" # VPS IP
    DATA_RATE       = 20  # hertz, data accumulation rate
    #SERIAL_PORT     = "COM15"
    SERIAL_PORT     = "/dev/ttyACM0"

    # Servo constants
    COMMON_PIN    = 12
    UNIQUE_PIN    = 14
    PWM_FREQUENCY = 500

    # Servo pulse widths to set angle of servo
    COMMON_OPEN  = 500  #  0 degrees
    COMMON_CLOSE = 1500 # 90 degrees

    UNIQUE_OPEN  = 1500 # 90 degrees
    UNIQUE_CLOSE = 500  #  0 degrees

    # Networking ports
    PLANE_PUB_PORT = 5555  # PUB port for plane, SUB port for server
    PLANE_SUB_PORT = 5554  # SUB port for plane, PUB port for server

    GROUND_PUB_PORT = 5556 # PUB port for ground, SUB port for server
    GROUND_SUB_PORT = 5557 # SUB port for ground, PUB port for server

    SERVER2PLANE_SUB_PORT = PLANE_PUB_PORT
    SERVER2PLANE_PUB_PORT = PLANE_SUB_PORT
    SERVER2GROUND_SUB_PORT = GROUND_PUB_PORT
    SERVER2GROUND_PUB_PORT = GROUND_SUB_PORT

    # Use this to pack and unpack data
    DATA_DICT = {
            "altitude"  : None,
            "pressure"  : None,
            "latitude"  : None,
            "longitude" : None,
            "pitch"     : None,
            "roll"      : None,
            "yaw"       : None,
            "ax"        : None,
            "ay"        : None,
            "az"        : None,
            "gx"        : None,
            "gy"        : None,
            "gz"        : None,
            "mx"        : None,
            "my"        : None,
            "mz"        : None,
            "time"      : None,
    }

def millis():
    return time.time_ns() // 1000000

def zapdos_call(module="zapdos_flight", fn="fake_run_setup", args=[]):
    f = open(str(time.time()), "w")
    f.write("in helper")
    f.close()
    gw = execnet.makegateway(f"popen//python=python2.7")
    channel = gw.remote_exec("""
        from %s import %s as the_function
        channel.send(the_function(*channel.receive()))
    """ % (module, fn))
    channel.send(args)
    return channel.receive()

def bash():
    os.system("bash zapdos.sh")

if __name__ == "__main__":

    print(bash())
