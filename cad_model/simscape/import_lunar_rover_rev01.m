%% Import the lunar rover REV01 URDF into Simscape Multibody
% Requires: MATLAB + Simscape Multibody. Run from this folder.
% Generated from Fusion Rover_Final.f3z / ROVER_final.step (units m, kg, rad; X forward, Y left, Z up; ground Z = 0).
here = fileparts(mfilename('fullpath'));
urdf = fullfile(here, '..', 'lunar_rover_rev01.urdf');
[mdl, info] = smimport(urdf, 'ModelName', 'lunar_rover_rev01_sm');  %#ok<ASGLU>
disp(info)  % lists any URDF items the importer did not map

% NEXT STEPS INSIDE THE MODEL (done by hand once, then saved):
% 1) Differential: the URDF writes it as <mimic> joints
%    (rocker_left = -1 x rocker_right, diff_gear = +0.5 x rocker_right).
%    If smimport leaves rocker_left_joint free, couple it to rocker_right_joint
%    with a "Common Gear Constraint" (ratio 1, opposite sense) or drive both from
%    one signal through a "-1" gain. diff_gear_joint can be welded if not needed.
% 2) Ground contact: add "Spatial Contact Force" blocks between each wheel
%    (cylinder r = 0.10315 m, w = 0.070 m, already offset to the tread centre
%    in the URDF collision origin) and a ground brick at Z = 0.
% 3) Gravity: Mechanism Configuration -> [0 0 -9.81] (Earth test) or [0 0 -1.62] (Moon).
% 4) Drive: actuate the six wheel revolute joints by torque or speed.
%    URDF references: wheel effort 6.865 N*m (selected IG32-class rated torque),
%    velocity 3.141593 rad/s (30 rpm -> 0.324 m/s at r = 0.10315 m); final motor mass 177 g.
% 5) Drill sampler joints (zero = deployed mast, carriage at top, chute deployed):
%    mast_fold_joint    revolute   -1.570796..0 rad  effort 7.0 N*m    (0 = upright, -90 deg = folded on mast rest)
%    drill_feed_joint   prismatic  -0.526..0 m       effort 10 N       (0 = top stroke, -0.526 m = full feed)
%    auger_spin_joint   continuous +Z                effort 0.981 N*m, 31.415927 rad/s (300 rpm)
%    chute_tilt_joint   revolute   -0.872665..0 rad  effort 0.2 N*m    (0 = deployed, -50 deg = parked)
%    Limits, axes and origins for all 15 joints are in ../joint_table.csv.
