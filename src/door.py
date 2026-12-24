"""Serial link with the Arduino that controls the door."""
import time

import serial

import config

arduino = serial.Serial(
    port=config.ARDUINO_PORT, baudrate=config.ARDUINO_BAUDRATE, timeout=0.1
)


def send_command(command):
    arduino.write(bytes(command, "utf-8"))
    time.sleep(0.1)
    return arduino.readline()
