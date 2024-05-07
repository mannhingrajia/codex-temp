import pigpio
import time
import logging
from pathlib import Path
import sys

sys.path.append(str(Path(__file__).resolve().parent.parent))
from utilities.config import Config


class Servos:
    """Opens and Closes servos by moving them to a hard-coded position."""

    def __init__(self):
        try:
            self.config = Config()
            self.pwm = pigpio.pi()
            self.servo = self.config.servo["pin"]
            self.open_pos = self.config.servo["open_position"]
            self.close_pos = self.config.servo["close_position"]
            self.pwm.set_mode(self.servo, pigpio.OUTPUT)
            self.pwm.set_PWM_frequency(self.servo, 50)

        except Exception as e:
            print(e)
            return

    def reset(self):
        logging.info("Resetting servo")
        self.pwm.set_servo_pulsewidth(self.servo, self.close_pos)
        time.sleep(1)

        # Turning off servo
        self.pwm.set_PWM_dutycycle(self.servo, 0)
        self.pwm.set_PWM_frequency(self.servo, 0)

    def drop(self):
        logging.info("Dropping servo")
        self.pwm.set_servo_pulsewidth(self.servo, self.open_pos)
        time.sleep(1)

        # Turning off servo
        self.pwm.set_PWM_dutycycle(self.servo, 0)
        self.pwm.set_PWM_frequency(self.servo, 0)

    def go_crazy(self):
        # try different servo positions in case it seems like it's getting stuck
        # move in intervals of 5 above and below the open position
        self.reset()
        time.sleep(0.1)
        self.drop()
        time.sleep(0.1)
        self.reset()
        time.sleep(0.1)
        self.drop()

    def custom(self, num):
        self.pwm.set_servo_pulsewidth(self.servo, num)


if __name__ == "__main__":
    servos = Servos()
    if len(sys.argv) > 1:
        servos.drop()
    else:
        servos.reset()
