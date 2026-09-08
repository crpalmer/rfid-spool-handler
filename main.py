from machine import Pin
import asyncio
import time

from controller import controller
from rfid import RFIDReader
from webserver import web_server_start

async def main():
    asyncio.create_task(controller.run())
    web_server_start()

    try:
        rfid_reader = RFIDReader(Pin(0), Pin(1), Pin(15, machine.Pin.OUT))
        rfid_reader.run()
    except Exception as e:
        print(f"Failed to find RFID reader: {e}\nNO RFIDS WILL BE SCANNED DURING THIS RUN")
        controller.set_rfid_error(str(e))

    while True:
        await asyncio.sleep(1000)

asyncio.run(main())
