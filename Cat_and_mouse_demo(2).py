import asyncio
import sys
import time
import cozmo
import math
import random
from cozmo.objects import CustomObject, CustomObjectMarkers, CustomObjectTypes
from cozmo.util import Pose,degrees, distance_mm, speed_mmps

def pythagoras(dx,dy):
    n = dx*dx + dy*dy
    n = math.sqrt(n)
    return n

def offset_check(robot_pose,offset,object_pose):
    dx = object_pose.position.x - robot_pose.position.x
    dy = object_pose.position.y - robot_pose.position.y
    angle_to_object = math.atan2(dy, dx)
    print("offset", offset)
    target_x = object_pose.position.x - offset * math.cos(angle_to_object)
    target_y = object_pose.position.y - offset * math.sin(angle_to_object)
    return target_x,target_y

def handle_object_observed(evt, **kw):
    global custom_object_seen, distance, custom_object_get,cat_pos,mouse_pos,cat_loc,mouse_loc
    # This will be called whenever an EvtObjectAppeared is dispatched -
    # whenever an Object comes into view.
    if isinstance(evt.obj, CustomObject):
        #print(f"Cozmo observed a {str(evt.obj.object_type)}")  # Debugging
        #print(f"Object Type: {evt.obj.object_type}")  # Debugging
        #print(f"   Pose {str(evt.obj.pose.to_matrix())}")  # Debugging
        distance = str(evt.obj.pose.to_matrix())
        # Check if the object is the one we're interested in (Triaitngles2)
        if evt.obj.object_type == CustomObjectTypes.CustomType02:
            #print("Circles2 object detected!")  # Debugging
            custom_object_seen = True  # Mark that the object has been detected
            custom_object_get = evt.obj
        if evt.obj.object_type == CustomObjectTypes.CustomType03:
            #print("Triangles2 object detected!")  # Debugging
            #print(str(evt.obj.pose.to_matrix()))
            if not cat_loc:
                 cat_pos = evt.obj
                 cat_loc = True
            if not mouse_loc:
                 mouse_pos = evt.obj
                 mouse_loc = True
            

async def adjust(robot:cozmo.robot.Robot, offset = 0):
    global custom_object_seen, distance, custom_object_get
    print("Adjusting")
    lock_object = False
    custom_object_seen = False
    custom_object_get = None
    distance = ""

    # Add event handlers for whenever Cozmo sees a new object
    robot.add_event_handler(cozmo.objects.EvtObjectObserved, handle_object_observed)
    
    for i in range(3):
        # Define the custom object (a cube with the Triangles2 marker)
        obj = await robot.world.define_custom_cube(CustomObjectTypes.CustomType02,
                                                  CustomObjectMarkers.Circles2,
                                                  100, 30, 30, False)  # Await here
        await asyncio.sleep(0.1)
        print(f"Object defined: {obj}")  # Debugging

        if obj is not None:
            print("Object defined successfully!")

            # Now wait until Cozmo detects the object before moving
            print("Waiting for Circles2 object to appear...")

            # Loop until the custom object (Circles2) is detected
            count = 0
            while not custom_object_seen and count < 20 and not lock_object:
                await asyncio.sleep(0.2)  # Check every 100ms if the object is detected
                print("Still waiting for the object...")  # Debugging
                count += 1

            # Once the object is detected, perform an action
            if custom_object_seen or lock_object:
                print("Performing action after detecting Circles2 object...")
                robot_pose = robot.pose
                if not lock_object:
                    custom_object = custom_object_get
                    lock_object = True
                    object_pose = custom_object.pose
                    dx = object_pose.position.x - robot_pose.position.x
                    dy = object_pose.position.y - robot_pose.position.y
                    if offset == 0:
                        offset = (pythagoras(dx, dy) // 100) * 100
                        if offset == 0:
                            offset = 100
                print(distance)
                print(str(robot.pose.to_matrix()))
                target_x,target_y = offset_check(robot_pose,offset,object_pose)
                target_pose = Pose(target_x, target_y, 0, angle_z=object_pose.rotation.angle_z)
                await robot.go_to_pose(target_pose).wait_for_completed()
            else:
                r = robot.set_head_angle(degrees(-10))
                await r.wait_for_completed()
                offset = 200
        else:
            print("Object definition failed!")
            return 100
    print("Adjusted to grid")
    r = robot.set_head_angle(degrees(0))
    await r.wait_for_completed()
    return offset

async def search(cat,mouse):
    print("Searching")
    cat.add_event_handler(cozmo.objects.EvtObjectObserved, handle_object_observed)
    mouse.add_event_handler(cozmo.objects.EvtObjectObserved, handle_object_observed)
    cat_obj = await cat.world.define_custom_cube(CustomObjectTypes.CustomType02,
                                         CustomObjectMarkers.Circles2,
                                         100, 30, 30, False)
    mouse_obj = await mouse.world.define_custom_cube(CustomObjectTypes.CustomType02,
                                         CustomObjectMarkers.Circles2,
                                         100, 30, 30, False)
    is_cat = await mouse.world.define_custom_cube(CustomObjectTypes.CustomType03,
                                         CustomObjectMarkers.Triangles2,
                                         10, 30, 30, True)
    is_mouse = await cat.world.define_custom_cube(CustomObjectTypes.CustomType03,
                                         CustomObjectMarkers.Triangles2,
                                         10, 30, 30, True)
    await asyncio.sleep(0.1)
    got_cube = False
    mouse_flee = False
    cat_capture = False
    mouse_pose = None
    loop = asyncio.get_event_loop()
    for i in range(12):
        cat_r = cat.turn_in_place(degrees(30))
        mouse_r = mouse.turn_in_place(degrees(30))
        await cat_r.wait_for_completed()
        await mouse_r.wait_for_completed()
        cubes = await mouse.world.wait_until_observe_num_objects(num=1,     object_type=cozmo.objects.LightCube, timeout=1)
        count = 0
        while count < 5:
            await asyncio.sleep(0.2)  # Check every 100ms if the object is detected
            count += 1
        if len(cubes) > 0 and not got_cube:
            print("Cube found")
            cube = cubes[0]
            got_cube = True
        elif not got_cube:
            cube = None
        if is_cat is not None:
            mouse_flee = True
        if is_mouse is not None:
            cat_capture = True
    return got_cube,cube,mouse_flee,cat_capture
    
async def move(robot:cozmo.robot.Robot):
    offset = 0
    await robot.turn_in_place(degrees(random.randint(-1,1)*90)).wait_for_completed()
    while offset < 150:
        offset = await adjust(robot)
        print("offset",offset)
        if offset < 150:
            await robot.turn_in_place(degrees(90)).wait_for_completed()
    if offset > 100:
        print("Move")
        distance = random.randint(1,(offset//100)-1) * 100
        await robot.drive_straight(distance_mm(distance-20), speed_mmps(50)).wait_for_completed()
        offset = await adjust(robot,offset-distance)

async def main(cat,mouse):
    global cat_pos,mouse_pos,cat_loc,mouse_loc
    got_cube = False
    cat_win = False
    mouse_run = False
    while not got_cube and not cat_win:
        cat_loc = False
        mouse_loc = False
        cat_pos = None
        mouse_pos = None
        got_cube,cube,mouse_flee,cat_capture = await search(cat,mouse)
        if mouse_flee:
            if mouse_run:
                cat_win = True
            else:
                mouse_run = True
                for i in range(3):
                    mouse_off = await adjust(mouse)
                    await move(mouse)
        elif cat_capture:
            cat_win = True
        elif not got_cube:
            mouse_run = False
            cat_off = await adjust(cat)
            mouse_off = await adjust(mouse)
            await move(cat)
            await move(mouse)
    if got_cube:
        mouse.pickup_object(cube, num_retries=3).wait_for_completed()
        print("The Mouse has won")
    elif cat_win:
        print("Begin capture")
        target_x,target_y = offset_check(cat.pose,100,mouse_pos.pose)
        target_pose = Pose(target_x, target_y, 0, angle_z=cat.pose.rotation.angle_z)
        await cat.go_to_pose(target_pose).wait_for_completed()
        print("The Cat has won")

async def run(sdk_conn1, sdk_conn2):
    cat = await sdk_conn1.wait_for_robot()
    mouse = await sdk_conn2.wait_for_robot()
    cat_reg = cat.set_head_angle(degrees(30))
    await cat_reg.wait_for_completed()
    await cat.say_text("Cat").wait_for_completed()
    await mouse.say_text("Mouse").wait_for_completed()
    input("Robots registered, press enter to begin test once aligned")
    cat_reg = cat.set_head_angle(degrees(0))
    mouse_reg = mouse.set_head_angle(degrees(0))
    await cat_reg.wait_for_completed()
    await mouse_reg.wait_for_completed()
    await asyncio.sleep(1)
    await main(cat,mouse)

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
