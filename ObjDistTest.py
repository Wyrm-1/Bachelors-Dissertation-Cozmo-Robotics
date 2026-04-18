import cozmo
from cozmo.objects import CustomObject, CustomObjectMarkers, CustomObjectTypes
from cozmo.util import degrees, Pose
import time

def handle_object_observed(evt, **kw):
    # This will be called whenever an EvtObjectAppeared is dispatched -
    # whenever an Object comes into rview.
    if isinstance(evt.obj, CustomObject):
        print("Cozmo observed a %s" % str(evt.obj.object_type))
        print("   Pose %s" % str(evt.obj.pose.to_matrix()))
        
def cozmo_program(robot: cozmo.robot.Robot):
    robot.set_head_angle(degrees(10))
    robot.add_event_handler(cozmo.objects.EvtObjectObserved, handle_object_observed)
    obj = robot.world.define_custom_cube(CustomObjectTypes.CustomType02,
                                              CustomObjectMarkers.Circles2,
                                              110,
                                              80, 80, False)
    time.sleep(10)
        
        
cozmo.run_program(cozmo_program, use_viewer=True, use_3d_viewer=True)
