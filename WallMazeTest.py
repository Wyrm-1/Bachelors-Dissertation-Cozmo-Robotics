#!/usr/bin/env python3

# Copyright (c) 2016-2017 Anki, Inc.
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License in the file LICENSE.txt or at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

'''Use custom objects to create a wall in front of Cozmo.

This example demonstrates how you can create custom objects in the world, and
automatically have Cozmo path around them as if they are real obstacles.

It creates a wall in front of cozmo and tells him to drive around it.
He will plan a path to drive 200mm in front of himself after these objects are created.

The `use_3d_viewer=True` argument causes the 3D visualizer to open in a new
window - this shows where Cozmo believes this imaginary object is.
'''

import cozmo
import time
from cozmo.util import degrees, Pose

grid = [[1,1,1,1,1,1,1],
	[1,0,0,1,0,4,1],
	[1,1,0,1,0,1,1],
	[1,0,0,0,0,0,1],
	[1,0,1,1,1,1,1],
	[1,0,0,0,0,0,1],
	[1,1,1,0,1,1,1],
	[0,0,1,2,1,0,0],
	[0,0,1,1,1,0,0]]
	
robot_start_x = 3
robot_start_y = 7

def cozmo_program(robot: cozmo.robot.Robot):
    global grid,robot_start_x,robot_start_y
    
    """                                                    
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
    """
    
    for y in range(len(grid)):
    	for x in range(len(grid[y])):
            pos_x = (robot_start_x - x) * 100
            pos_y = (robot_start_y - y) * 100
            if grid[y][x] == 1:
                e = robot.world.create_custom_fixed_object(Pose(pos_x, pos_y, 0, angle_z=degrees(0)),
                                                        100, 100, 100, relative_to_robot=True)
            if grid[y][x] == 4:
                goto_x = pos_x
                goto_y = pos_y
    
   			                                   
  	
    if e:
        print("fixed_object created successfully")
    print(goto_x,goto_y)
    robot.go_to_pose(Pose(200, 600, 0, angle_z=degrees(0)), relative_to_robot=True).wait_for_completed()
    time.sleep(10)


cozmo.run_program(cozmo_program, use_3d_viewer=True)

