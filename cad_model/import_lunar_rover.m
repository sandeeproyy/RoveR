%% Import the lunar rover URDF into Simscape Multibody
% Requires: MATLAB + Simscape Multibody. Run from this folder.
% Generated from Fusion ROVER_MASTER_REV00 v18 (units m, kg; X forward, Y left, Z up).
here = fileparts(mfilename('fullpath'));
urdf = fullfile(here, '..', 'lunar_rover.urdf');
[mdl, info] = smimport(urdf, 'ModelName', 'lunar_rover_sm');  %#ok<ASGLU>
disp(info)  % lists any URDF items the importer did not map

% NEXT STEPS INSIDE THE MODEL (done by hand once, then saved):
% 1) Differential: the URDF writes it as <mimic> joints
%    (rocker_left = -1 x rocker_right, diff_gear = 0.5 x rocker_right).
%    If smimport leaves rocker_left_joint free, couple it to rocker_right_joint
%    with a "Common Gear Constraint" (ratio 1, opposite sense) or drive both from
%    one signal through a "-1" gain. diff_gear_joint can be welded if not needed.
% 2) Ground contact: add "Spatial Contact Force" blocks between each wheel
%    (cylinder r = 0.05155 m, w = 0.046 m) and a ground brick at Z = 0.
% 3) Gravity: Mechanism Configuration -> [0 0 -9.81] (Earth test) or [0 0 -1.62] (Moon).
% 4) Drive: actuate the six wheel revolute joints by torque or speed.
