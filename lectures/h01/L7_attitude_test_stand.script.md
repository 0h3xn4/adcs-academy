# h01.L7 Attitude control on a test stand

## open | Introduction

[open.1 | normal | labs, Module 7, "Goal"]
This video describes the first closed loop tests of an attitude controller on a restrained vehicle. It's the subject of the lab in Module seven. The estimator and the controller act on a real plant for the first time. The vehicle doesn't fly yet. It's mounted on a hinge with one degree of freedom, and then on a ball joint with three.

[open.2 | normal | Grip et al. 2018, p. 1 and §VIII, p. 14]
Tests on a restrained vehicle are standard practice. The engineers of the Mars helicopter Ingenuity mounted their vehicle on a force and torque sensor, and then on a gimbal that left roll and pitch free. The tests took place in a vacuum chamber at the density of the Martian atmosphere, and the vehicle was excited with defined commands.

[open.3 | normal | Grip et al. 2017, §8.1.2]
The result justified the effort. One of the measured rotor coefficients was about two and a half times larger than the value of the model. A controller that is designed with the wrong coefficient may have less stability margin than the analysis claims. On the stand, this is a finding. In flight, it can cause the loss of the vehicle.

[open.4 | normal | hardware guide, "Rules and safety"]
We assume that the controller was verified in the simulation, and that the estimator of the previous video runs on the flight controller. From this lab on, the propellers are mounted during some of the tests, so the safety concept of the second video is a precondition. The gains of the controller and the matrix of the control allocation aren't shown, because they're part of your design.

[open.5 | normal | labs, Module 7, "Goal" | pause]
The video has eight sections. They cover the commissioning without propellers, the motor numbering and the polarity, the identification on the hinge stand, the rate loop, the attitude loop and its disturbances, the ball joint stand, the comparison with the simulation, and the hover on a tether.

[open.6 | key | labs, Module 7, "Acceptance criteria"]
After this video, you can commission the drive system in a safe sequence, identify the inertia and the motor lag from a step response, tune a cascaded controller in a defined order, and use a deviation from the simulation to improve the model.

## com | 1 · Commissioning without propellers

[com.1 | normal | -]
Until this lab, the board was supplied over U S B, where the current is limited. A lithium battery delivers many times more, without any limitation. A short circuit that was harmless at the computer destroys the board, and it can start a fire.

[com.2 | normal | labs, Module 7, "Safety rules"]
Before the first connection of the battery, the resistance between the two battery pads is measured with a multimeter. A solder bridge is sufficient to cause a short circuit. The measurement is repeated after every change of the wiring.

[com.3 | normal | labs, Module 7, "Safety rules"; Betaflight docs, "Motors Tab"]
The first tests with battery power are done without propellers. In addition, the firmware limits the motor commands, for example to thirty percent. This limit is independent of the controller, so an error in the control law can't exceed it.

[com.4 | normal | labs, Module 7, "Safety rules"]
Every function that stops the motors is then tested individually. The first one is the kill switch on the remote control. The second one is the reaction to the loss of the radio link, which is tested by switching the remote control off. The third one is the tilt limit, which is tested by tilting the vehicle by hand. This sequence is repeated and logged in every session.

[com.5 | normal | labs, Module 7, "Safety rules"]
The tilt limit needs a suitable quantity. The total attitude error isn't suitable, because it also contains the yaw error. After a command to turn by one hundred and eighty degrees, the error is large, although the vehicle is level and safe.

[com.6 | normal | labs, Module 7, "Safety rules"]
The hazard is the tilt, which is the angle between the thrust axis and the vertical. A shutdown criterion has to measure the hazard, and not the control error. The lab proposes a limit of forty five degrees on the hinge stand, and five degrees less than the mechanical limit on the ball joint.

[com.7 | key | labs, Module 7, "Safety rules"]
The short circuit is excluded by a measurement, the propellers are removed, and the motor commands are limited. The kill switch, the link loss and the tilt limit are verified in every session.

## pol | 2 · Motor numbering and polarity

[pol.1 | normal | labs, Module 7, "Stage 0"]
The next step is the verification of the signs. The control allocation computes four motor commands from the thrust and three torque commands. It assumes a certain numbering of the motors, a position for each number, and a direction of rotation.

[pol.2 | normal | labs, Module 7, "Stage 0"]
Between this model and the hardware are the pin assignment, the wiring and the assembly. Each motor is therefore started individually, at a low command. The test verifies that the correct motor turns, and that its direction is the one in the model. In the course, motor one is at the front right and turns counter clockwise.

[pol.3 | normal | labs, Module 7, "Stage 0"]
The complete chain is tested next, from the sensor to the actuator. The controller holds a level attitude, and the vehicle is tilted by hand, for example to the right. The motors on the lower side must accelerate. The same test is done for pitch and for yaw.

[pol.4 | normal | -]
The expected reaction is written down before each test, as in the third video. In a satellite project, this is the polarity test of the attitude control system. It's performed end to end, because an even number of sign errors in the chain cancels. A test of single components doesn't show whether the remaining number is even or odd.

[pol.5 | normal | -]
A single wrong sign that remains undetected turns the negative feedback into a positive one. The diagram shows the simulated rate of our example vehicle with the correct and with the wrong sign, after a small disturbance. With the wrong sign, the rate doubles within less than a tenth of a second.

[pol.6 | normal | -]
On the stand, the vehicle hits the mechanical stop. In free flight, it turns over within about half a second, so a pilot can't react in time. The shutdown at the tilt limit is the only effective barrier.

[pol.7 | normal | labs, Module 7, "Stage 0"]
One error can't be found without propellers. If a propeller of the wrong type is mounted, the motor turns in the correct direction, but the thrust points the wrong way. Before the first run, each propeller is inspected, and its type is compared with the direction of rotation. The report states how each sign was verified.

[pol.8 | key | labs, Module 7, "Stage 0"]
The numbering, the direction of rotation and the polarity of the complete chain are verified without propellers, and with a prediction. The type of each propeller is then inspected.

## idn | 3 · Identification on the hinge stand

[idn.1 | normal | hardware guide, "Test stands before free flight"]
The first stand is a hinge. A steel rod with a diameter of three millimetres passes through the frame along the longitudinal axis, and it runs in two small ball bearings. Only roll is free. All other motions, including the translation, are blocked.

[idn.2 | normal | labs, Module 7, "Safety rules"]
The stand is screwed or clamped to a heavy base, and the propellers are mounted for the first time. Eye protection is mandatory. Nobody may be in the plane of the propellers or within their reach.

[idn.3 | normal | m07.L5]
The model of the plant has two elements. The torque command passes the motor lag, which is modelled as a first order system. The torque then accelerates the inertia, and the integral gives the roll rate. The two unknown parameters are the inertia and the time constant of the motor.

[idn.4 | normal | labs, Module 7, "Stage 1"]
Both follow from the same experiment. A known torque is applied, and the rate is recorded. After the motor has reached its new speed, the slope of the rate is the torque divided by the inertia. The delay at the beginning contains the time constant.

[idn.5 | normal | labs, Module 7, "Stage 1"]
A single step moves the vehicle against the stop. The usual excitation is therefore a doublet, which is a positive pulse followed by a negative one of the same duration. At the end, the rate returns to zero, and the angle has changed by a limited amount.

[idn.6 | normal | -]
The amplitude can be derived in advance. During the first pulse, the rate increases linearly, and its maximum is the torque multiplied by the pulse duration, and divided by the inertia. The curve of the rate is a triangle, so the final angle is the maximum rate multiplied by the pulse duration.

[idn.7 | normal | -]
As an example, the inertia is three times ten to the minus five kilogram square metres, the torque is one thousandth of a newton metre, and each pulse lasts one tenth of a second. Without the motor lag, the maximum rate is one hundred and ninety degrees per second, and the final angle is nineteen degrees. The travel of the stand has to exceed this value.

[idn.8 | normal | labs, Module 7, "Stage 1"]
During the test, a rate loop with a low proportional gain remains active. It prevents a slow drift against the stop. The integral part is switched off, because it would counteract the excitation. The identification uses the actual motor commands from the log, so the weak feedback doesn't falsify the result.

[idn.9 | normal | -]
If the identified inertia differs from the calculated one, the difference is checked for plausibility. The rod adds inertia. If the axis of the hinge doesn't pass through the centre of mass, the parallel axis theorem gives an additional term, and gravity acts as a spring. After the correction of these effects, the measured value has priority, because it contains the real mass distribution.

[idn.10 | key | labs, Module 7, "Stage 1"]
A doublet with a known torque identifies the inertia and the motor lag in one experiment. The amplitude is limited by the travel of the stand, and the effects of the stand are corrected.

## rat | 4 · Rate loop

[rat.1 | normal | m07.L5]
The controller is a cascade. The inner loop controls the angular rate, and the outer loop gives it a rate command that is proportional to the attitude error. The inner loop is tuned first, because the outer loop relies on it.

[rat.2 | normal | labs, Module 7, "Stage 1"; PX4 Guide, "Multicopter PID Tuning Guide"]
The tuning begins with half of the designed gain, and the gain is increased in small steps. The guide of the P X four autopilot recommends steps of twenty to thirty percent, and five to ten percent for the final adjustment.

[rat.3 | normal | -]
The gains come from an analysis with margins, so the full value seems justified. However, the analysis is valid for the model, and the purpose of this test is to determine whether the model is valid.

[rat.4 | normal | PX4 Guide, "Multicopter PID Tuning Guide"]
The consequences of an error are also asymmetric. A gain that is too low gives a slow response. A gain that is too high gives an oscillation that grows, and it can damage the vehicle. The approach from below reaches the limit with a warning.

[rat.5 | normal | -]
The limit comes from the phase. The motor lag costs a phase equal to the arc tangent of the frequency multiplied by the time constant. With a lag of thirty milliseconds and a crossover frequency of twenty radians per second, that's thirty one degrees of phase margin. An additional delay of five milliseconds in the filter and the software costs almost six degrees more.

[rat.6 | normal | labs, Module 7, "Stage 1"]
At each step, the response to a rate doublet is recorded. A suitable command is one hundred degrees per second in each direction, for at most fifteen hundredths of a second. The angle is then at most fifteen degrees. The stand has to allow this travel, and the tilt limit must not be triggered.

[rat.7 | normal | labs, Module 7, "Stage 1" and "Data analysis"]
The rise time and the overshoot are compared with the simulation, using the same gain and the same command. As long as both agree, the next step is predictable. If they diverge at a certain gain, the tuning stops there. This gain marks the limit of the model, and not only of the controller.

[rat.8 | normal | PX4 Guide, "Multicopter PID Tuning Guide"]
Two observations indicate that the gain is too high, before the log shows it clearly. The motors have a rough sound, or they're hot after a short run. Both are caused by fast oscillations of the motor commands, usually from amplified measurement noise. The motors are stopped, and the gain is reduced.

[rat.9 | key | labs, Module 7, "Stage 1"]
The inner loop is tuned first. The gain starts at half of the design value and increases in small steps, and each step is compared with the simulation. The motor lag and the delays limit the achievable bandwidth.

## att | 5 · Attitude loop and disturbances

[att.1 | normal | labs, Module 7, "Stage 1"]
The outer loop is closed next. The command is an attitude, with steps of ten and twenty degrees in both directions. The rise time, the overshoot and the settling time are again compared with the simulation.

[att.2 | normal | labs, Module 7, "Stage 1"]
The second test is the rejection of a disturbance. The frame is pushed with a wooden stick, from outside the plane of the propellers, and never with the hand. The vehicle has to return to the commanded attitude without a sustained oscillation.

[att.3 | normal | labs, Module 7, "Stage 1"]
The third test is a constant disturbance. With the motors disarmed, a small known mass is clamped to one arm. The motors are then armed, and the command is zero degrees. The mass produces a constant torque about the roll axis.

[att.4 | normal | m07.L2]
A controller without an integral part responds with a remaining error, because it produces a torque only if an error exists. In equilibrium, the stiffness multiplied by the error equals the disturbance torque. A mass of two grams at a distance of four centimetres gives eight ten thousandths of a newton metre. With a stiffness of one hundredth of a newton metre per radian, the error is four and a half degrees.

[att.5 | normal | labs, Module 7, "Stage 1" and "Acceptance criteria"]
With the integral part, the error returns to zero, and the integrator then contains the disturbance torque. This is the required result. If an error remains, the possible causes are the limit of the integrator, or a reset at the wrong moment.

[att.6 | normal | -]
In flight, the same situation occurs with a battery that isn't centred. On a satellite, the solar pressure and an offset of the centre of mass have this effect, and the integral part of the controller absorbs them in the same way.

[att.7 | key | labs, Module 7, "Stage 1"]
Attitude steps show the dynamics, a push shows the disturbance rejection, and an offset mass shows the integral action. With the offset mass, the steady state error must be zero.

## bal | 6 · Ball-joint stand

[bal.1 | normal | hardware guide, "Test stands before free flight"]
The second stand is a ball joint with a diameter of five millimetres, on a post, below the centre of mass. All three rotations are free, within a mechanical limit for the tilt. For satellites, the corresponding facility is an air bearing.

[bal.2 | normal | labs, Module 7, "Stage 2"]
The tests are repeated for all three axes. The behaviour differs from the hinge, because the stand itself adds a torque. The pivot isn't at the centre of mass, so gravity acts on the vehicle with a lever arm.

[bal.3 | normal | labs, Module 7, "Stage 2"]
With the pivot below the centre of mass, gravity destabilises the vehicle. The torque acts in the direction of the tilt, as for an inverted pendulum. If the pivot were above the centre of mass, the torque would act against the tilt, and the controller would seem better than it is. In free flight, neither effect exists.

[bal.4 | normal | -]
The magnitude can be estimated. For a mass of fifty grams and a distance of five millimetres, the torque at a tilt of twenty degrees is eight ten thousandths of a newton metre. For small angles, the inertia multiplied by the angular acceleration equals the weight multiplied by the distance and the angle. The solution is an exponential function with a time constant of about one tenth of a second. The control loops have to be faster than that.

[bal.5 | normal | labs, Module 7, "Stage 2"]
The distance is therefore measured, and the torque is added to the simulation model. If the gains are tuned on the stand without this term, the controller is optimised for the stand. The model separates the two effects, and for the flight, the term is set to zero.

[bal.6 | normal | labs, Module 7, "Stage 2"; m07.L5]
The ball joint also allows a test of the control allocation. A large tilt and a yaw step are commanded at the same time, so that the sum exceeds the capability of the motors. According to the design, yaw is reduced first, because roll and pitch determine the direction of the thrust. The log must show this priority, and no motor command may exceed its limits.

[bal.7 | normal | labs, Module 7, "Stage 2"]
If the stand allows a complete rotation, an attitude command with a yaw angle close to one hundred and eighty degrees is tested. The vehicle must take the shorter path, and it must not switch between the two directions. This verifies the sign logic of the quaternion error.

[bal.8 | key | labs, Module 7, "Stage 2"]
On the ball joint, all axes are active, and the offset of the pivot adds a gravity torque that belongs in the model. The priority of the allocation and the shortest path are tested as well.

## cmp | 7 · Comparison with the simulation

[cmp.1 | normal | labs, Module 7, "Data analysis"]
The result of the lab is a validated model, in addition to the controller. For each step response, the measurement and the simulation are drawn in one diagram, with the same command and the same gains.

[cmp.2 | normal | labs, Module 7, "Data analysis"]
The criterion is quantitative. The rise time, the overshoot and the settling time are computed with the same function for both curves. A difference of more than twenty percent has to be explained.

[cmp.3 | normal | -]
A deviation is assigned to a parameter by its signature. A delay shifts the curve, without a change of its slope. A larger inertia reduces the slope from the beginning. A larger motor lag rounds the start and increases the overshoot. A lower thrust per command acts like a lower gain.

[cmp.4 | normal | labs, Module 7, "Data analysis" and "Safety rules"; PX4 Guide, "Multicopter PID Tuning Guide"]
The battery voltage is a frequent cause that is easily overlooked. At a constant command, the thrust increases approximately with the square of the voltage. If a cell drops from four point two to three point five volts, about thirty percent of the thrust is lost, and the loop gain decreases by the same factor. The voltage is therefore part of every log.

[cmp.5 | normal | labs, Module 7, "Data analysis"]
If the cause is known, the parameter is updated in the simulation, and not the gain on the vehicle. The comparison is then repeated with a manoeuvre that wasn't used for the update. If the simulation predicts this one as well, the model is validated in this range.

[cmp.6 | normal | -]
A parameter that is adjusted without a physical reason may improve one curve. However, it compensates an unknown error, and it fails with the next manoeuvre.

[cmp.7 | key | labs, Module 7, "Data analysis"]
Every difference above twenty percent is explained, the model is corrected, and it's validated with an independent manoeuvre. After this step, the simulation can support decisions for the flight.

## tet | 8 · Hover on a tether

[tet.1 | normal | hardware guide, "Test stands before free flight"; labs, Module 9, "Prerequisite"]
Between this lab and the next one, there's a short test that the lab in Module nine expects. It's the hover on a tether. The vehicle leaves the stand, the attitude controller keeps it level, and the pilot controls the thrust manually. A thin string to a heavy object limits the range.

[tet.2 | normal | Shi et al. 2019, §I, p. 1]
The new element is the influence of the ground. Close to the floor, the airflow of the rotors is deflected, and the lift changes. A publication on learned landing controllers describes this effect as difficult to model, in particular for several rotors, and as helpful or disturbing, depending on the situation.

[tet.3 | normal | Grip et al. 2018, §III, pp. 5–6]
The Mars helicopter avoided the problem with its procedure. It climbed through the first centimetres with a fixed thrust command, and controlled only the angular rates during this phase. The same principle applies here. The vehicle leaves the ground with a clear command, and rises to a height of about half a metre without a stop close to the floor.

[tet.4 | normal | m10.L1]
In this hover, a slow lateral motion isn't an error of the attitude controller, because the controller doesn't know the position. A tilt error of one degree gives a lateral acceleration of seventeen hundredths of a metre per second squared. After three seconds, that's a distance of almost eighty centimetres. The position loop follows in Module ten, and until then, the pilot and the tether limit the drift.

[tet.5 | normal | hardware guide, "Test stands before free flight"]
These flights are limited to about ten seconds, and the log is evaluated after each one. The commanded attitude is compared with the measured one, and the hover thrust with the calculated value. The next flight takes place only if both comparisons are explained.

[tet.6 | key | -]
The hover on a tether verifies the attitude control without the stand. The ground effect is passed quickly, the flight is short, and a lateral drift is expected.

## recap | Summary

[recap.1 | normal | -]
The commissioning without propellers verifies the electrical system, the shutdown functions and the polarity. The hinge stand gives the inertia and the motor lag.

[recap.2 | normal | -]
The rate loop is tuned from low to high gain, then the attitude loop is closed, and the offset mass verifies the integral part. The ball joint adds the coupling, the allocation and the gravity torque of the stand.

[recap.3 | normal | -]
The most valuable result is the updated model. It predicts the behaviour in tests that haven't been done yet, so it's the basis for the decision about the first flight.

[recap.4 | plain | labs, Module 7]
The lab takes three to five sessions of two to three hours. At the end, a short report contains the parameters before and after the update, the diagrams, and the list of open issues. This list determines whether the hover on a tether may begin.

[recap.5 | plain | -]
The next video covers the altitude control and the landing. The vehicle follows a landing trajectory that is computed on board, with the methods from the landing guidance of Module nine.
