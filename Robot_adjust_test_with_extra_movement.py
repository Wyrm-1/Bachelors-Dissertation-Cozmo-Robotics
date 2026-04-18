##!/usr/bin/env python3

''' Modified from Anki's 09_custom_objects.py example
'''

import time
import cozmo
import math
from cozmo.objects import CustomObject, CustomObjectMarkers, CustomObjectTypes
from cozmo.util import Pose,degrees, distance_mm, speed_mmps

custom_object_seen = False  # Initialize custom_object_seen flag on the robot object
distance = ""

def handle_object_observed(evt, **kw):
    global custom_object_seen,distance,custom_object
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
            custom_object = evt.obj

def custom_objects(robot: cozmo.robot.Robot):
    global custom_object_seen,distance,custom_object
   

    # Add event handlers for whenever Cozmo sees a new object
    robot.add_event_handler(cozmo.objects.EvtObjectObserved, handle_object_observed)
    
    
    for i in range(10):
        if i % 5 == 0:
    	    robot.go_to_pose(Pose(400,0,0,angle_z = degrees(0)),relative_to_robot=True).wait_for_completed()
        # Define the custom object (a cube with the Triangles2 marker)
        obj = robot.world.define_custom_cube(CustomObjectTypes.CustomType02,
                                         CustomObjectMarkers.Circles2,
                                         100, 30, 30, False)
        print(f"Object defined: {obj}")  # Debugging

        if obj is not None:
            print("Object defined successfully!")

            # Now wait until Cozmo detects the object before moving
            print("Waiting for Circles2 object to appear...")

            # Loop until the custom object (Triangles2) is detected
            count = 0
            while not custom_object_seen and count < 100:
                time.sleep(0.1)  # Check every 100ms if the object is detected
                print("Still waiting for the object...")  # Debugging
                count+=1

            # Once the object is detected, perform an action
            print("Performing action after detecting Circles2 object...")
            if custom_object_seen:
                print(distance)
                print(str(robot.pose.to_matrix()))
                object_pose = custom_object.pose
                robot_pose = robot.pose
                
                dx = object_pose.position.x - robot_pose.position.x
                dy = object_pose.position.y - robot_pose.position.y
                angle_to_object = math.atan2(dy, dx)
                offset = 200
                target_x = object_pose.position.x - offset * math.cos(angle_to_object)
                target_y = object_pose.position.y - offset * math.sin(angle_to_object)
                target_pose = Pose(target_x,target_y,0,angle_z=object_pose.rotation.angle_z)
                robot.go_to_pose(target_pose).wait_for_completed()
        else:
            print("Object definition failed!")

        print("Show the above markers to Cozmo and you will see the related objects "
          "annotated in Cozmo's view window, you will also see print messages "
          "every time a custom object enters or exits Cozmo's view.")

        print("Press CTRL-C to quit")
        time.sleep(1)

cozmo.run_program(custom_objects, use_3d_viewer=True, use_viewer=True)

