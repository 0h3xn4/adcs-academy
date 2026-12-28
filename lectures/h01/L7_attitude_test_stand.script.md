# h01.L7 Attitude control on a test stand

## open | Scope of the lab

[open.1 | normal | labs, Module 7, "Goal"]
This video accompanies the drone lab in Module seven. For the first time, your estimator and your controller act on a real plant in a closed loop. The vehicle doesn't fly yet. First, it's mounted on a hinge with one degree of freedom, and then on a ball joint with three.

[open.2 | normal | Grip et al. 2018, p. 1 and §VIII, p. 14]
Tests on a restrained vehicle are standard practice. The engineers of the Mars helicopter Ingenuity mounted their vehicle on a force and torque sensor, and then on a gimbal that left roll and pitch free. The tests took place in a vacuum chamber at the density of the Martian atmosphere, and the vehicle was excited with defined commands.

[open.3 | normal | Grip et al. 2017, §8.1.2]
The result justified the effort. One of the measured rotor coefficients was about two and a half times larger than the value of the model. A controller that is designed with the wrong coefficient may have less stability margin than the analysis claims. On the stand, this is a finding. In flight, it can be a loss.

[open.4 | normal | labs, Module 7, "Goal" | pause]
The video follows the same logic. It covers the commissioning without propellers, the verification of the signs, the identification of the plant, the tuning of the rate loop and the attitude loop, the ball joint, the comparison with the simulation, and the first hover on a tether.

[open.5 | normal | hardware guide, "Rules and safety"]
From this lab on, the propellers are mounted during some of the tests. The safety concept of the second video is a precondition. If you haven't watched it, please do so before you continue.

[open.6 | key | labs, Module 7, "Acceptance criteria"]
After this video, you can commission the drive system in a safe sequence. You can identify the inertia and the motor lag from a step response. You can tune a cascaded controller in a defined order. And you can use a deviation from the simulation to improve the model.

## com | Commissioning without propellers

[com.1 | normal | -]
Until now, the board was supplied over U S B, where the current is limited. A lithium battery delivers many times more, without any limitation. A short circuit that was harmless at the computer destroys the board now, and it can start a fire.

[com.2 | normal | labs, Module 7, "Safety rules"]
So before the first connection of the battery, measure the resistance between the two battery pads with a multimeter. A solder bridge is sufficient to cause a short circuit. This measurement takes a few seconds, and it's done after every change of the wiring.

[com.3 | normal | labs, Module 7, "Safety rules"; Betaflight docs, "Motors Tab"]
The first tests with battery power are done without propellers. In addition, the firmware limits the motor commands, for example to thirty percent. This limit is independent of the controller, so an error in the control law can't exceed it.

[com.4 | normal | labs, Module 7, "Safety rules"]
Then every function that stops the motors is tested, one by one. The kill switch on the remote control. The loss of the radio link, by switching the remote control off. And the tilt limit, by tilting the vehicle by hand. This sequence is repeated and logged in every session.

[com.5 | question | labs, Module 7, "Safety rules"]
For the last function, a quantity has to be selected that triggers the shutdown. Is the total attitude error suitable?

[com.6 | normal | labs, Module 7, "Safety rules"]
No, because it also contains the yaw error. After a command to turn by one hundred and eighty degrees, the error is large, although the vehicle is level and safe. The hazard is the tilt, the angle between the thrust axis and the vertical. A shutdown criterion has to measure the hazard, and not the control error.

[com.7 | key | labs, Module 7, "Safety rules"]
Check for a short circuit, remove the propellers, and limit the motor commands. Then verify the kill switch, the link loss and the tilt limit, in every session.

## pol | Motor numbering and polarity

[pol.1 | normal | labs, Module 7, "Stage 0"]
The next step is the verification of the signs. The allocation computes four motor commands from the thrust and three torque commands. It assumes a certain numbering of the motors, a position for each number, and a direction of rotation.

[pol.2 | normal | labs, Module 7, "Stage 0"]
Between this model and the hardware are the pin assignment, the wiring and the assembly. So each motor is started individually, at a low command. You verify that the correct motor turns, and that its direction is the one in the model. In the course, motor one is at the front right and turns counter clockwise.

[pol.3 | normal | labs, Module 7, "Stage 0"]
Then the complete chain is tested, from the sensor to the actuator. The controller holds a level attitude, and you tilt the vehicle by hand, for example to the right. The motors on the lower side must accelerate. The same test is done for pitch and for yaw.

[pol.4 | normal | -]
Write down the expected reaction before each test, as in the third video. In a satellite project, this is the polarity test of the attitude control system. It's performed end to end, because an even number of sign errors in the chain cancels, and a test of single components doesn't show whether the remaining number is even or odd.

[pol.5 | question | -]
What's the consequence of a single wrong sign that remains undetected?

[pol.6 | normal | -]
The negative feedback becomes a positive one. A small tilt produces a torque that increases the tilt, and the motion diverges exponentially. On the stand, the vehicle hits the mechanical stop. In free flight, the time constant is a fraction of a second, so a pilot can't react in time.

[pol.7 | normal | labs, Module 7, "Stage 0"]
One error can't be found without propellers. If a propeller of the wrong type is mounted, the motor turns in the correct direction, but the thrust points the wrong way. So before the first run, inspect each propeller, and compare its type with the direction of rotation. Document how each sign was verified.

[pol.8 | key | labs, Module 7, "Stage 0"]
Verify the numbering, the direction of rotation and the polarity of the complete chain, without propellers and with a prediction. Then inspect the type of each propeller.

## idn | Identification on the hinge stand

[idn.1 | normal | hardware guide, "Test stands before free flight"]
The first stand is a hinge. A steel rod with a diameter of three millimetres passes through the frame along the longitudinal axis, and it runs in two small ball bearings. Only roll is free. All other motions, including the translation, are blocked.

[idn.2 | normal | labs, Module 7, "Safety rules"]
The stand is screwed or clamped to a heavy base. Now the propellers are mounted. Wear eye protection, and keep everybody out of the plane of the propellers and out of their reach.

[idn.3 | normal | m07.L5]
The plant is simple. The torque command passes the motor lag, which is modelled as a first order system. Then the torque accelerates the inertia, and the integral gives the roll rate. So the model has two parameters, the inertia and the time constant of the motor.

[idn.4 | normal | labs, Module 7, "Stage 1"]
Both follow from the same experiment. You apply a known torque, and you record the rate. After the motor has reached its new speed, the slope of the rate is the torque, divided by the inertia. The delay at the beginning contains the time constant.

[idn.5 | normal | labs, Module 7, "Stage 1"]
A single step moves the vehicle against the stop. The usual excitation is therefore a doublet, a positive pulse followed by a negative one of the same duration. At the end, the rate returns to zero, and the angle has changed by a limited amount.

[idn.6 | normal | -]
The amplitude can be calculated in advance. Take an inertia of three times ten to the minus five kilogram square metres as an example, a torque of one thousandth of a newton metre, and pulses of one tenth of a second. Without the motor lag, the maximum rate is one hundred and ninety degrees per second, and the final angle is nineteen degrees. So check the travel of the stand before the test.

[idn.7 | normal | labs, Module 7, "Stage 1"]
During the test, a rate loop with a low proportional gain remains active. It prevents a slow drift against the stop. The integral part is switched off, because it would counteract the excitation. The identification uses the actual motor commands from the log, so the weak feedback doesn't falsify the result.

[idn.8 | question | -]
Which value should be used in the design, if the identified inertia differs from the calculated one?

[idn.9 | normal | -]
First check whether the difference is plausible. The rod adds inertia, and if the axis of the hinge doesn't pass through the centre of mass, the parallel axis theorem gives an additional term, and gravity acts as a spring. Correct for these effects. Then the measured value has priority, because it contains the real mass distribution.

[idn.10 | key | labs, Module 7, "Stage 1"]
A doublet with a known torque identifies the inertia and the motor lag in one experiment. The amplitude is limited by the travel of the stand, and the effects of the stand are corrected.

## rat | Rate loop

[rat.1 | normal | m07.L5]
The controller is a cascade. The inner loop controls the angular rate, and the outer loop gives it a rate command that is proportional to the attitude error. The inner loop is tuned first, because the outer loop relies on it.

[rat.2 | normal | labs, Module 7, "Stage 1"; PX4 Guide, "Multicopter PID Tuning Guide"]
Begin with half of the designed gain, and increase it in small steps. The guide of the P X four autopilot recommends steps of twenty to thirty percent, and five to ten percent for the final adjustment.

[rat.3 | question | -]
The gains come from an analysis with margins. Why not start with the full value?

[rat.4 | normal | PX4 Guide, "Multicopter PID Tuning Guide"]
Because the consequences are asymmetric. A gain that is too low gives a slow response. A gain that is too high gives an oscillation that grows, and it can damage the vehicle. The analysis is valid for the model, and the purpose of this test is to find out whether the model is valid.

[rat.5 | normal | -]
The limit comes from the phase. Assume a motor lag of thirty milliseconds. At a crossover frequency of twenty radians per second, it costs thirty one degrees of phase margin. An additional delay of five milliseconds in the filter and the software costs almost six degrees more. Both increase with the crossover frequency.

[rat.6 | normal | labs, Module 7, "Stage 1"]
At each step, record the response to a rate doublet. For example, one hundred degrees per second in each direction, for at most fifteen hundredths of a second. The angle is then at most fifteen degrees. Verify that the stand allows this travel, and that the tilt limit isn't triggered.

[rat.7 | normal | labs, Module 7, "Stage 1" and "Data analysis"]
Compare the rise time and the overshoot with the simulation, using the same gain and the same command. As long as both agree, the next step is predictable. If they diverge at a certain gain, stop there. You've found the limit of the model, and not only of the controller.

[rat.8 | normal | PX4 Guide, "Multicopter PID Tuning Guide"]
Two observations indicate that the gain is too high, before the log shows it clearly. A rough sound of the motors, and motors that are hot after a short run. Both are caused by fast oscillations of the motor commands, usually from amplified measurement noise. Stop the motors and reduce the gain.

[rat.9 | key | labs, Module 7, "Stage 1"]
Tune the inner loop first. Start at half of the design gain, increase it in small steps, and compare each step with the simulation. The motor lag and the delays limit the achievable bandwidth.

## att | Attitude loop and disturbances

[att.1 | normal | labs, Module 7, "Stage 1"]
Now the outer loop is closed. The command is an attitude, with steps of ten and twenty degrees in both directions. Again, the rise time, the overshoot and the settling time are compared with the simulation.

[att.2 | normal | labs, Module 7, "Stage 1"]
The second test is the rejection of a disturbance. Push the frame with a wooden stick, from outside the plane of the propellers, and never with the hand. The vehicle has to return to the commanded attitude without a sustained oscillation.

[att.3 | normal | labs, Module 7, "Stage 1"]
The third test is a constant disturbance. With the motors disarmed, clamp a small known mass to one arm. Then arm, and command zero degrees. The mass produces a constant torque about the roll axis.

[att.4 | question | -]
How does a controller without an integral part respond to this torque?

[att.5 | normal | m07.L2]
With a remaining error. A proportional controller produces a torque only if an error exists. For example, a mass of two grams at a distance of four centimetres gives eight ten thousandths of a newton metre. With a stiffness of one hundredth of a newton metre per radian, the error is four and a half degrees.

[att.6 | normal | labs, Module 7, "Stage 1" and "Acceptance criteria"]
With the integral part, the error returns to zero, and the integrator then contains the disturbance torque. This is the required result. If an error remains, check the limit of the integrator, and check whether it's reset at the wrong moment.

[att.7 | normal | -]
In flight, the same situation occurs with a battery that isn't centred. On a satellite, the solar pressure and an offset of the centre of mass have this effect, and the integral part of the controller absorbs them in the same way.

[att.8 | key | labs, Module 7, "Stage 1"]
Attitude steps show the dynamics, a push shows the disturbance rejection, and an offset mass shows the integral action. With the offset mass, the steady state error must be zero.

## bal | Ball joint stand

[bal.1 | normal | hardware guide, "Test stands before free flight"]
The second stand is a ball joint with a diameter of five millimetres, on a post, below the centre of mass. All three rotations are free, within a mechanical limit for the tilt. For satellites, the corresponding facility is an air bearing.

[bal.2 | normal | labs, Module 7, "Stage 2"]
The tests are repeated for all three axes. The behaviour will differ from the hinge, because the stand itself adds a torque. The pivot isn't at the centre of mass, so gravity acts on the vehicle with a lever arm.

[bal.3 | question | -]
The pivot is below the centre of mass. Does gravity stabilise the vehicle, or does it destabilise it?

[bal.4 | normal | labs, Module 7, "Stage 2"]
It destabilises it. The torque acts in the direction of the tilt, as for an inverted pendulum. If the pivot were above the centre of mass, the torque would act against the tilt, and the controller would look better than it is. In free flight, neither effect exists.

[bal.5 | normal | -]
The magnitude can be estimated. For a mass of fifty grams and a distance of five millimetres, the torque at a tilt of twenty degrees is eight ten thousandths of a newton metre. With the inertia of our example, the open loop diverges with a time constant of about one tenth of a second. The rate and attitude loops have to be faster than that.

[bal.6 | normal | labs, Module 7, "Stage 2"]
So measure the distance, and add the torque to the simulation model. If you tune the gains on the stand without this term, you optimise the controller for the stand. The model separates the two, and for the flight, the term is set to zero.

[bal.7 | normal | labs, Module 7, "Stage 2"; m07.L5]
The ball joint also allows a test of the allocation. Command a large tilt and a yaw step at the same time, so that the sum exceeds the capability of the motors. According to the design, yaw is reduced first, because roll and pitch determine the direction of the thrust. The log must show this priority, and no motor command may exceed its limits.

[bal.8 | normal | labs, Module 7, "Stage 2"]
If the stand allows a complete rotation, test an attitude command with a yaw angle close to one hundred and eighty degrees. The vehicle must take the shorter path, and it must not switch between the two directions. This verifies the sign logic of the quaternion error.

[bal.9 | key | labs, Module 7, "Stage 2"]
On the ball joint, all axes are active, and the offset of the pivot adds a gravity torque that belongs in the model. Test the priority of the allocation and the shortest path as well.

## cmp | Comparison with the simulation

[cmp.1 | normal | labs, Module 7, "Data analysis"]
The result of the lab isn't only a controller, but a validated model. For each step response, the measurement and the simulation are drawn in one diagram, with the same command and the same gains.

[cmp.2 | normal | labs, Module 7, "Data analysis"]
The criterion is quantitative. The rise time, the overshoot and the settling time are computed with the same function for both curves. A difference of more than twenty percent has to be explained.

[cmp.3 | question | -]
The measured response is slower than the simulation, and the final value is the same. Which parameters come into question?

[cmp.4 | normal | -]
The inertia, the motor lag, an unmodelled delay, or a lower thrust per command. Each one leaves a different signature. A delay shifts the curve, without a change of its slope. A larger inertia reduces the slope from the beginning. A larger motor lag rounds the start and increases the overshoot.

[cmp.5 | normal | labs, Module 7, "Data analysis" and "Safety rules"; PX4 Guide, "Multicopter PID Tuning Guide"]
The battery voltage is a frequent cause that is easily overlooked. At a constant command, the thrust increases approximately with the square of the voltage. If a cell drops from four point two to three point five volts, about thirty percent of the thrust is lost, and the loop gain decreases by the same factor. So the voltage is part of every log.

[cmp.6 | normal | labs, Module 7, "Data analysis"]
If the cause is known, update the parameter in the simulation, and not the gain on the vehicle. Then repeat the comparison. After that, use a manoeuvre that wasn't used for the update. If the simulation predicts this one as well, the model is validated in this range.

[cmp.7 | plain | -]
A parameter that is adjusted without a physical reason may improve one curve. But it's a compensation of an unknown error, and it fails with the next manoeuvre.

[cmp.8 | key | labs, Module 7, "Data analysis"]
Explain every difference above twenty percent, correct the model, and validate it with an independent manoeuvre. Only then the simulation can support decisions for the flight.

## tet | First hover on a tether

[tet.1 | normal | hardware guide, "Test stands before free flight"; labs, Module 9, "Prerequisite"]
Between this lab and the next one, there's a short test that the lab in Module nine expects. The tethered hover. The vehicle leaves the stand, the attitude controller keeps it level, and you control the thrust manually. A thin string to a heavy object limits the range.

[tet.2 | normal | Shi et al. 2019, §I, p. 1]
New is the influence of the ground. Close to the floor, the airflow of the rotors is deflected, and the lift changes. A publication on learned landing controllers describes this effect as difficult to model, in particular for several rotors, and as helpful or disturbing, depending on the situation.

[tet.3 | normal | Grip et al. 2018, §III, pp. 5–6]
The Mars helicopter avoided the problem with its procedure. It climbed through the first centimetres with a fixed thrust command, and controlled only the angular rates during this phase. Do the same in principle. Leave the ground with a clear command, and go to a height of about half a metre without a stop close to the floor.

[tet.4 | question | -]
The vehicle hovers level, and moves slowly sideways. Is this an error of the attitude controller?

[tet.5 | normal | m10.L1]
No. The attitude controller doesn't know the position. A tilt error of one degree gives a lateral acceleration of seventeen hundredths of a metre per second squared. After three seconds, that's a distance of almost eighty centimetres. The position loop follows in Module ten, and until then, the pilot and the tether limit the drift.

[tet.6 | normal | hardware guide, "Test stands before free flight"]
Limit these flights to about ten seconds, and evaluate the log after each one. Compare the commanded with the measured attitude, and the hover thrust with the calculated value. Then the next flight has a reason.

[tet.7 | key | -]
The tethered hover verifies the attitude control without the stand. Pass the ground effect quickly, keep the flight short, and expect a lateral drift.

## recap | Summary

[recap.1 | normal | -]
Let's summarise. The commissioning without propellers verifies the electrical system, the shutdown functions and the polarity. The hinge stand gives the inertia and the motor lag.

[recap.2 | normal | -]
The rate loop is tuned from low to high gain, then the attitude loop is closed, and the offset mass verifies the integral part. The ball joint adds the coupling, the allocation and the gravity torque of the stand.

[recap.3 | normal | -]
The most valuable result is the updated model. It predicts the behaviour in tests that haven't been done yet.

[recap.4 | plain | labs, Module 7]
Now it's your turn. Plan three to five sessions of two to three hours. At the end, write a short report with the parameters before and after the update, the diagrams, and the list of open issues. This list decides whether the tethered hover may begin.

[recap.5 | plain | -]
In the next video, the vehicle controls its altitude, and it follows a landing trajectory that is computed on board. The methods come from the landing guidance of Module nine.
