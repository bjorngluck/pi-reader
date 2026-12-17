# File-backed card for the boot gate. The image is not in the heap.

import os

IMAGE = ""
saw_raw = False
saw_cover = False
saw_face = False


def live():
    return None


class SDCard:
    def __init__(self, spi, cs, baudrate=1320000):
        self.spi = spi
        self.blocks = os.stat(IMAGE)[6] // 512

    def init_spi(self, baudrate):
        self.baud = baudrate
        self.spi.init(baudrate=baudrate, polarity=0, phase=0)

    def readblocks(self, block, buf, off=0):
        handle = open(IMAGE, "rb")
        try:
            handle.seek(block * 512 + off)
            handle.readinto(buf)
            blob = bytes(buf)
            global saw_raw, saw_cover, saw_face
            if b"RAW!" in blob:
                saw_raw = True
            if b"CVR!" in blob:
                saw_cover = True
            if b"FAC!" in blob:
                saw_face = True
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
