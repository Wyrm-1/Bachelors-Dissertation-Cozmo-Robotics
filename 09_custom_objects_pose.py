#!/usr/bin/env python3



''' Modified from Anki's 09_custom_objects.py example
'''

import time

import cozmo
from cozmo.objects import CustomObject, CustomObjectMarkers, CustomObjectTypes



def handle_object_observed(evt, **kw):
    # This will be called whenever an EvtObjectAppeared is dispatched -
    # whenever an Object comes into rview.
    if isinstance(evt.obj, CustomObject):
        print("Cozmo observed a %s" % str(evt.obj.object_type))
        print("   Pose %s" % str(evt.obj.pose.to_matrix()))


def custom_objects(robot: cozmo.robot.Robot):
    # Add event handlers for whenever Cozmo sees a new object
    robot.add_event_handler(cozmo.objects.EvtObjectObserved, handle_object_observed)

    # define a unique wall (150mm x 120mm (x10mm thick for all walls)
    # with a 50mm x 30mm Circles2 image on front and back
    #wall_obj = robot.world.define_custom_wall(CustomObjectTypes.CustomType02,
    #                                          CustomObjectMarkers.Circles2,
    #                                          150, 120,
    #                                          50, 30, True)

    obj = robot.world.define_custom_cube(CustomObjectTypes.CustomType02,
                                              CustomObjectMarkers.Circles2,
                                              100,
                                              80, 80, False)

    if obj is not None:
        print("All objects defined successfully!")
    else:
        print("One or more object definitions failed!")

    print("Show the above markers to Cozmo and you will see the related objects "
          "annotated in Cozmo's view window, you will also see print messages "
          "everytime a custom object enters or exits Cozmo's view.")

    print("Press CTRL-C to quit")
    while True:
        time.sleep(0.1)

cozmo.run_program(custom_objects, use_3d_viewer=True, use_viewer=True)
