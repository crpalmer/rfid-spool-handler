from machine import UART, Pin, PWM
from pn532.uart import PN532_UART as PN532
import asyncio
import json
import sys
import time

from controller import controller

class RFIDReader:
    def __init__(self, tx, rx, buzzer):
        self._uart = UART(0, tx=tx, rx=rx, baudrate=115200)
        self._pn = PN532(self._uart, debug=False) #, reset=reset)
        self._buzzer = PWM(buzzer)

    async def _tone(self, freq, ms, ms_quiet = 0):
        self._buzzer.duty_u16(32768)
        self._buzzer.freq(freq)
        await asyncio.sleep_ms(ms)
        self._buzzer.duty_u16(0)
        if ms_quiet > 0:
            await asyncio.sleep_ms(ms_quiet)
        
    async def _positive_sound(self):
        await self._tone(523, 100, 50)
        await self._tone(659, 100, 50)
        await self._tone(784, 100)

    def run(self):
        asyncio.create_task(self._task())

    async def is_present_async(self, timeout=100):
        try:
            return await self._pn.read_passive_target_async(timeout=timeout) is not None
        except Exception as e:
            print(f"RFID is present test failed: {e}")
            return False

    async def read_tag_async(self):
        try:
            data = bytearray()
            block_num = 4
            while True:
                try:
                    block = await self._pn.ntag2xx_read_block_async(block_num, timeout=30000)
                except Exception as e:
                    print(f"Failed to read data: {e}")
                    sys.print_exception(e)
                    return None
                if block is None or not(any(block)):
                    break
                data += block
                block_num += 1
                done = False

            if len(data) < 50:
                return

            record = data[2:(2+data[1])]
            tnf = record[0] & 0x07
            type_len = record[1]
            payload_len = record[2]
            
            idx = 4 if record[0] & 0x08 else 3
            type = record[idx:(idx+type_len)]
            payload = record[(idx+type_len):(idx+type_len+payload_len)]
            parsed = json.loads(payload)
            return parsed
        except Exception as e:
            print("Failed to process rfid payload: " + str(e))
            sys.print_exception(e)
            await self._pn.reset()
            return None

    async def _task(self):
        rfid_busy = False
        start = time.ticks_ms()
        await self._positive_sound()
        while True:
            try:
                if rfid_busy:
                    rfid_busy = await self.is_present_async(500)
                elif await self.is_present_async(30000):
                    spool = await self.read_tag_async()
                    if spool is not None:
                        controller.record_rfid_read(spool)
                        await self._positive_sound()
                        rfid_busy = True
            except Exception as e:
                print("Unhandled exception in rfid reader task:")
                sys.print_exception(e)
