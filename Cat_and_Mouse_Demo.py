import asyncio
import sys
import time
import cozmo
from cozmo.util import degrees, distance_mm, speed_mmps

async def run(sdk_conn1, sdk_conn2):
    cat = await sdk_conn1.wait_for_robot()
    mouse = await sdk_conn2.wait_for_robot()
    cat_reg = robot.Lift_Position(1)
    await cat_reg.wait_for_completed()
    await cat.say_text("Cat").wait_for_completed()
    await mouse.say_text("Mouse").wait_for_completed()
    input("Robots registered, press enter to begin test once aligned"
    cat_reg = robot.Lift_Position(0)
    await cat_reg.wait_for_completed() 

if __name__ == '__main__':
    cozmo.setup_basic_logging()
    loop = asyncio.get_event_loop()

    # Connect to both robots
    # NOTE: to connect to a specific device with a specific serial number,
    # create a connector (eg. `cozmo.IOSConnector(serial='abc')) and pass it
    # explicitly to `connect` or `connect_on_loop`
    try:
        conn1 = cozmo.connect_on_loop(loop)
        conn2 = cozmo.connect_on_loop(loop)
    except cozmo.ConnectionError as e:
        sys.exit("A connection error occurred: %s" % e)

    # Run a coroutine controlling both connections
    loop.run_until_complete(run(conn1, conn2))
