import serial
import time
import json


class SerialReader:
    def __init__(self, s):
        self.buf = bytearray()
        self.s = s

    def read_line(self):
        i = self.buf.find(b"\n")
        if i >= 0:
            r = self.buf[: i + 1]
            self.buf = self.buf[i + 1 :]
            return r
        while True:
            i = max(1, min(2048, self.s.in_waiting))
            data = self.s.read(i)
            i = data.find(b"\n")
            if i >= 0:
                r = self.buf + data[: i + 1]
                self.buf[0:] = data[i + 1 :]
                return r
            else:
                self.buf.extend(data)

    def read_dict(self):
        while True:
            try:
                return json.loads(self.read_line().decode())
            except Exception as e:
                print(e)


import matplotlib.pyplot as plt
from collections import deque
import threading


class LivePlotter:
    def __init__(self, keys, window_size=100):
        self.fig, self.ax = plt.subplots()
        self.keys = keys
        self.plots = {}
        self.data = {}
        self.window_size = window_size
        plt.ion()
        plt.show()

    def update_plot(self, dict_data):
        for key in self.keys:
            if key not in self.plots:
                # If the key is not already in the plots, create a new plot for it
                self.data[key] = deque(maxlen=self.window_size)
                (self.plots[key],) = self.ax.plot([], [], label=key)
                self.ax.legend()
            # Update the data and plot for each key
            new_data = dict_data[key]
            self.data[key].append(new_data)
            self.plots[key].set_data(range(len(self.data[key])), self.data[key])

        # Adjust the limits of the plot
        all_data = [item for sublist in self.data.values() for item in sublist]
        if all_data:  # Check if all_data is not empty
            self.ax.set_xlim(0, self.window_size)
            self.ax.set_ylim(min(all_data), max(all_data))

        plt.draw()
        plt.pause(0.1)


if __name__ == "__main__":
    ser = serial.Serial("COM15", 115200)
    sensors = SerialReader(ser)
    plotter = LivePlotter(["A", "F"])

    try:
        while True:
            plotter.update_plot(sensors.read_dict())
    except KeyboardInterrupt:
        quit()
