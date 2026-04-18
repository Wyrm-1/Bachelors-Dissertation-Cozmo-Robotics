import cozmo
from cozmo.objects import CustomObject, CustomObjectMarkers, CustomObjectTypes
from cozmo.util import degrees, Pose
import time
import random

def handle_object_observed(evt, **kw):
    # This will be called whenever an EvtObjectAppeared is dispatched -
    # whenever an Object comes into rview.
    if isinstance(evt.obj, CustomObject):
        print("Cozmo observed a %s" % str(evt.obj.object_type))
        print("   Pose %s" % str(evt.obj.pose.to_matrix()))

def cozmo_program(robot: cozmo.robot.Robot):
    robot.set_head_angle(degrees(10))
    hole_back = robot.world.create_custom_fixed_object(Pose(-100, 0, 0, angle_z=degrees(0)),
                                                        100, 100, 100, relative_to_robot=True)
    hole_left = robot.world.create_custom_fixed_object(Pose(0, -100, 0, angle_z=degrees(0)),
                                                        300, 100, 100, relative_to_robot=True)
    hole_right = robot.world.create_custom_fixed_object(Pose(0, 100, 0, angle_z=degrees(0)),
                                                        300, 100, 100, relative_to_robot=True)
    barrier_bottom_left = robot.world.create_custom_fixed_object(Pose(100, 200, 0, angle_z=degrees(0)),
                                                        100, 100, 100, relative_to_robot=True)
    barrier_bottom_right = robot.world.create_custom_fixed_object(Pose(100, -200, 0, angle_z=degrees(0)),
                                                        100, 100, 100, relative_to_robot=True)
    barrier_left = robot.world.create_custom_fixed_object(Pose(400, -300, 0, angle_z=degrees(0)),
                                                        700, 100, 100, relative_to_robot=True)
    barrier_right = robot.world.create_custom_fixed_object(Pose(400, 300, 0, angle_z=degrees(0)),
                                                        700, 100, 100, relative_to_robot=True)
    barrier_top = robot.world.create_custom_fixed_object(Pose(800, 0, 0, angle_z=degrees(0)),
                                                        100, 700, 100, relative_to_robot=True)
    robot.add_event_handler(cozmo.objects.EvtObjectObserved, handle_object_observed)
    obj = robot.world.define_custom_cube(CustomObjectTypes.CustomType02,
                                              CustomObjectMarkers.Circles2,
                                              120,
                                              80, 80, False)
    for i in range(5):
        print(5-i)
        time.sleep(1)
    robot.go_to_pose(Pose(200, 0, 0, angle_z=degrees(0)), relative_to_robot=True).wait_for_completed()
    got_cube = False
    pos_x = 0
    pos_y = 200
    while not got_cube:
        print("Searching for Cube")
        for i in range(12):
            obj = robot.world.define_custom_cube(CustomObjectTypes.CustomType02,
                                              CustomObjectMarkers.Circles2,
                                              120,
                                              80, 80, False)
            time.sleep(1)
            cubes = robot.world.wait_until_observe_num_objects(num=1, object_type=cozmo.objects.LightCube, timeout=1)
            robot.turn_in_place(degrees(30)).wait_for_completed()
            if len(cubes) > 0 and not got_cube:
                print("Cube found")
                cube = cubes[0]
                got_cube = True
            elif not got_cube:
            	cube = None
        if got_cube:
            print("Picking up cube")
            robot.pickup_object(cube, num_retries=3).wait_for_completed()
        else:
            print("Changing location")
            goto_x = random.randint(0,5) * 100
            goto_y = random.randint(0,5) * 100
            temp_x = goto_x
            temp_y = goto_y
            goto_x -= pos_x
            goto_y -= pos_y
            pos_x = temp_x
            pos_y = temp_y
            robot.go_to_pose(Pose(goto_x, goto_y, 0, angle_z=degrees(0)), relative_to_robot=True).wait_for_completed()
            
             
    	


cozmo.run_program(cozmo_program, use_viewer=True, use_3d_viewer=True)
