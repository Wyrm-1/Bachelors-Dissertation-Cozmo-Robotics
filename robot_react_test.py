##!/usr/bin/env python3

''' Modified from Anki's 09_custom_objects.py example
'''

import time
import cozmo
from cozmo.objects import CustomObject, CustomObjectMarkers, CustomObjectTypes
from cozmo.util import degrees, distance_mm, speed_mmps

custom_object_seen = False  # Initialize custom_object_seen flag on the robot object

def handle_object_observed(evt, **kw):
    global custom_object_seen
    # This will be called whenever an EvtObjectAppeared is dispatched -
    # whenever an Object comes into view.
    if isinstance(evt.obj, CustomObject):
        print(f"Cozmo observed a {str(evt.obj.object_type)}")  # Debugging
        print(f"Object Type: {evt.obj.object_type}")  # Debugging
        print(f"   Pose {str(evt.obj.pose.to_matrix())}")  # Debugging
        
        # Check if the object is the one we're interested in (Triangles2)
        if evt.obj.object_type == CustomObjectTypes.CustomType02:
            print("Triangles2 object detected!")  # Debugging
            custom_object_seen = True  # Mark that the object has been detected

def custom_objects(robot: cozmo.robot.Robot):
    global custom_object_seen

    # Add event handlers for whenever Cozmo sees a new object
    robot.add_event_handler(cozmo.objects.EvtObjectObserved, handle_object_observed)

    # Define the custom object (a cube with the Triangles2 marker)
    obj = robot.world.define_custom_cube(CustomObjectTypes.CustomType02,
                                         CustomObjectMarkers.Triangles2,
                                         10, 30, 30, True)
    print(f"Object defined: {obj}")  # Debugging

    if obj is not None:
        print("Object defined successfully!")

        # Now wait until Cozmo detects the object before moving
        print("Waiting for Triangles2 object to appear...")

        # Loop until the custom object (Triangles2) is detected
        count = 0
        while not custom_object_seen and count < 100:
            time.sleep(0.1)  # Check every 100ms if the object is detected
            print("Still waiting for the object...")  # Debugging
            count+=1

        # Once the object is detected, perform an action
        print("Performing action after detecting Triangles2 object...")
        if custom_object_seen:
            # Move forward for 150mm at 50 mm/s
            robot.drive_straight(distance_mm(150), speed_mmps(50)).wait_for_completed()
            print("Robot moved forward!")  # Debugging
        else:
            robot.drive_straight(distance_mm(-150), speed_mmps(50)).wait_for_completed()
            print("Robot moved backward!")  # Debugging

    else:
        print("Object definition failed!")

    print("Show the above markers to Cozmo and you will see the related objects "
          "annotated in Cozmo's view window, you will also see print messages "
          "every time a custom object enters or exits Cozmo's view.")

    print("Press CTRL-C to quit")
    while True:
        time.sleep(0.1)

cozmo.run_program(custom_objects, use_3d_viewer=True, use_viewer=True)

