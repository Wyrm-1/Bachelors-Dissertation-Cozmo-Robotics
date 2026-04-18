import time
import cozmo
import math
import random
from cozmo.objects import CustomObject, CustomObjectMarkers, CustomObjectTypes
from cozmo.util import Pose,degrees, distance_mm, speed_mmps

custom_object_seen = False  # Initialize custom_object_seen flag on the robot object
distance = ""

def pythagoras(dx,dy):
    n = dx*dx + dy*dy
    n = math.sqrt(n)
    return n

def handle_object_observed(evt, **kw):
    global custom_object_seen,distance,custom_object_get
    # This will be called whenever an EvtObjectAppeared is dispatched -
    # whenever an Object comes into view.
    if isinstance(evt.obj, CustomObject):
        #print(f"Cozmo observed a {str(evt.obj.object_type)}")  # Debugging
        #print(f"Object Type: {evt.obj.object_type}")  # Debugging
        #print(f"   Pose {str(evt.obj.pose.to_matrix())}")  # Debugging
        distance = str(evt.obj.pose.to_matrix())
        # Check if the object is the one we're interested in (Triangles2)
        if evt.obj.object_type == CustomObjectTypes.CustomType02:
            #print("Circles2 object detected!")  # Debugging
            custom_object_seen = True  # Mark that the object has been detected
            custom_object_get = evt.obj

def adjust(robot:cozmo.robot.Robot,offset = 0):
    global custom_object_seen,distance,custom_object_get
    print("Adjusting")
    lock_object = False
 

    # Add event handlers for whenever Cozmo sees a new object
    robot.add_event_handler(cozmo.objects.EvtObjectObserved, handle_object_observed)
    
    
    for i in range(3):
        # Define the custom object (a cube with the Triangles2 marker)
        obj = robot.world.define_custom_cube(CustomObjectTypes.CustomType02,
                                         CustomObjectMarkers.Circles2,
                                         100, 30, 30, False)
        print(f"Object defined: {obj}")  # Debugging

        if obj is not None:
            print("Object defined successfully!")

            # Now wait until Cozmo detects the object before moving
            print("Waiting for Circles2 object to appear...")

            # Loop until the custom object (Circles2) is detected
            count = 0
            while not custom_object_seen and count < 20 and not lock_object:
                time.sleep(0.1)  # Check every 100ms if the object is detected
                print("Still waiting for the object...")  # Debugging
                count+=1

            # Once the object is detected, perform an action
            print("Performing action after detecting Circles2 object...")
            if custom_object_seen or lock_object:
                if not lock_object:
                    custom_object = custom_object_get
                    lock_object = True
                    object_pose = custom_object.pose
                    robot_pose = robot.pose
                    dx = object_pose.position.x - robot_pose.position.x
                    dy = object_pose.position.y - robot_pose.position.y
                    if offset == 0:
                        offset = (pythagoras(dx,dy) // 100 )* 100
                        if offset == 0:
                            offset = 100
                print(distance)
                print(str(robot.pose.to_matrix()))
                robot_pose = robot.pose
                
                dx = object_pose.position.x - robot_pose.position.x
                dy = object_pose.position.y - robot_pose.position.y
                angle_to_object = math.atan2(dy, dx)
                print("offset",offset)
                target_x = object_pose.position.x - offset * math.cos(angle_to_object)
                target_y = object_pose.position.y - offset * math.sin(angle_to_object)
                target_pose = Pose(target_x,target_y,0,angle_z=object_pose.rotation.angle_z)
                robot.go_to_pose(target_pose).wait_for_completed()
        else:
            print("Object definition failed!")
            return 100
    print("adjusted to grid")
    return offset
            
def move(robot:cozmo.robot.Robot):
    offset = 0
    robot.turn_in_place(degrees(random.randint(-1,1)*90)).wait_for_completed()
    while offset < 150:
        offset = adjust(robot)
        print("offset",offset)
        if offset < 150:
            robot.turn_in_place(degrees(90)).wait_for_completed()
    if offset > 100:
        print("Move")
        distance = random.randint(1,(offset//100)-1) * 100
        print(distance)
        robot.drive_straight(distance_mm(distance-20), speed_mmps(50)).wait_for_completed()
        offset = adjust(robot,offset-distance)

def search(robot:cozmo.robot.Robot):
    print("Searching")
    robot.set_head_angle(degrees(0)).wait_for_completed()
    robot.add_event_handler(cozmo.objects.EvtObjectObserved, handle_object_observed)
    obj = robot.world.define_custom_cube(CustomObjectTypes.CustomType02,
                                         CustomObjectMarkers.Circles2,
                                         100, 30, 30, False)
    got_cube = False
    for i in range(12):
        robot.turn_in_place(degrees(30)).wait_for_completed()
        cubes = robot.world.wait_until_observe_num_objects(num=1,     object_type=cozmo.objects.LightCube, timeout=1)
        time.sleep(1)
        if len(cubes) > 0 and not got_cube:
            print("Cube found")
            cube = cubes[0]
            got_cube = True
        elif not got_cube:
            cube = None
    return got_cube,cube

def main(robot:cozmo.robot.Robot):
    got_cube = False
    count = 0
    while not got_cube and count < 5:
        got_cube,cube = search(robot)
        if not got_cube:
            adjust(robot)
            move(robot)
            count +=1
    if got_cube:
        robot.pickup_object(cube, num_retries=3).wait_for_completed()
    else:
        print("End without cube")

cozmo.run_program(main,use_viewer=True, use_3d_viewer=True)
