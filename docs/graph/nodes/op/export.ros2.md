# export.ros2

Render Box operation · `op:export.ros2`

Writes a ROS 2 description package for an MJCF robot under out/ros2/<name>_description/ (name defaults to the file's stem, a lowercase ROS stem): package.xml and CMakeLists.txt (ament_cmake), urdf/<name>.urdf (robot.convert's URDF with...

- Source: ops.py (OPS['export.ros2'])
- Status: offered
- State: world_derived
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: export.ros2, 导出机器人描述包

## Guidance

Writes a ROS 2 description package for an MJCF robot under out/ros2/<name>_description/ (name defaults to the file's stem, a lowercase ROS stem): package.xml and CMakeLists.txt (ament_cmake), urdf/<name>.urdf (robot.convert's URDF with a ros2_control block on mock_components/GenericSystem), urdf/<name>.urdf.xacro (the same, its hardware plugin a xacro argument), config/controllers.yaml (joint_state_broadcaster and one controller for the actuated joints: a JointTrajectoryController for interface position, the default, or a joint-group velocity or effort controller), launch/<name>.launch.py (robot_state_publisher, ros2_control_node and the two spawners) and meshes/. No ROS 2 runs here: out/ros2.json carries robot.convert's four read-back blockers on the URDF, and the launch file is compiled as Python; set the maintainer and licence in package.xml. fieldbus (a .json register map: {"protocol": "modbus_tcp", "host", "port", "unit", "period_s", "registers": [{"name", "kind": holding | input | coil | discrete, "address", "topic", "scale", "offset", "signed", "write"}]}) adds scripts/modbus_bridge.py, a ROS 2 node that polls a PLC over Modbus/TCP (framing in the standard library, rclpy only) and publishes each register as std_msgs/Float64, writing those marked write from <topic>/set, with the map as config/fieldbus.json. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: world derived. Rebuild after a source change. Keep results outside source-only projects. Never merge or hand-edit a derived result. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for a ROS 2 description package from MJCF. Not for MJCF/URDF conversion alone: use robot.convert.

## Choice

- Best for: a ROS 2 description package from MJCF
- Not for: MJCF/URDF conversion alone
- Instead: `robot.convert`
- Costs: cpu on cpu, start 45.0 s, 2 s per call (estimate)
- Limits: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a ; wall 600 s
- Evidence (best_for, row): ops.py OPS['export.ros2'] guidance
- Evidence (costs, estimate): design estimate: robot.convert's work plus five small text files
- Evidence (limits, row): ops.py OPS['export.ros2'] params and guidance
- Evidence (instead, row): ops.py OPS['robot.convert'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row export.ros2: writes out/ros2.json

## Linked from

- [render-box-ros-2-and-robot-software-integration](../skill/render-box-ros-2-and-robot-software-integration.md) (`skill:render-box-ros-2-and-robot-software-integration`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [ros2_control documentation](https://control.ros.org) · Reviewed 2026-12-14 · export.ros2 writes a ros2_control block on the mock GenericSystem, a controllers file and a launch file in the layout this documentation describes.
  **Limit** · Nothing runs ROS 2 here: the package is not built or launched; only the URDF read-back and a Python compile of the launch file are checked.
