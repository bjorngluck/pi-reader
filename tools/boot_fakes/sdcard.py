# File-backed card for the boot gate. The image is not in the heap.

import os

IMAGE = ""


class SDCard:
    def __init__(self, spi, cs, baudrate=1320000):
        self.blocks = os.stat(IMAGE)[6] // 512

    def readblocks(self, block, buf, off=0):
        handle = open(IMAGE, "rb")
        try:
            handle.seek(block * 512 + off)
            handle.readinto(buf)
        finally:
            handle.close()

    def writeblocks(self, block, buf, off=0):
        handle = open(IMAGE, "r+b")
        try:
            handle.seek(block * 512 + off)
            handle.write(buf)
        finally:
            handle.close()

    def ioctl(self, op, arg):
        if op == 4:
            return self.blocks
        if op == 5:
            return 512
        return 0
