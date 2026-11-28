# Safe mode only. USB is off while this file runs.
# Hold Back (GP21) for a REPL. An exception here skips main.py.
from machine import Pin

if Pin(21, Pin.IN, Pin.PULL_UP).value() == 0:
    raise RuntimeError("safe mode")
