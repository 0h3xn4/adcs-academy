# m07.L2 PID and loop shaping

## open | Introduction
[open.1 | normal | FBS §11, p. 11-1]
This lecture is about the PID controller and about loop shaping. PID control is the most common form of feedback in engineering systems. Loop shaping is the method that selects its gains, using the frequency response of the open loop. We treat the design and the implementation in a flight computer.
[open.2 | normal | -]
The equation of a PID controller has one line. The problems occur around it. The derivative amplifies sensor noise, the integral grows while the actuator is saturated, and the sampling adds a delay. A controller that ignores these effects can be stable in the analysis and unstable on the spacecraft.
[open.3 | normal | -]
In a satellite, such loops control the wheel speed, the temperature of an instrument, the angle of a solar array drive, and often also the attitude. The same analysis is required for each of them, because the design documents must show stability margins for the complete loop, including delays and flexible structures.
[open.4 | normal | - | pause]
We assume that you know transfer functions, poles and the step response from the last lecture. Two results are your own work. You derive the gain crossover frequency of the standard second-order loop, and you map a continuous pole to discrete time with the Tustin method.
[open.5 | normal | - | pause]
The lecture has eight sections. Section one describes the feedback loop, section two the PID controller, and section three its practical form. Section four treats saturation, and section five the implementation in discrete time. Section six defines the stability margins. The last two sections treat loop shaping and flexible structures.
[open.6 | key | -]
After this lecture you can write a PID controller with a filtered derivative and with protection against windup. You can convert it to discrete time. You can determine the gain margin, the phase margin and the sensitivity peak, and explain which limits the design must respect.

## loop | 1 · Feedback loop
[loop.1 | normal | FBS §10.1, p. 10-2; FBS §12.1, p. 12-2]
The controller compares the reference with the measurement and calculates a command from the error. The plant contains the actuator and the satellite. Two disturbances act on the loop. A load disturbance, for example an external torque, enters before the plant, and the sensor noise is added to the output.
[loop.2 | normal | FBS §10.1, p. 10-2]
The product of controller and plant is the loop transfer function L. It describes what happens to a signal that passes once around the opened loop. All important properties of the closed loop can be calculated from L, and this is the reason why the design concentrates on this one function.
[loop.3 | normal | FBS §12.1, p. 12-3, Eq. (12.2); FBS §12.2, p. 12-9]
The sensitivity function S is one divided by one plus L. A disturbance at the output is multiplied by S when the loop is closed. If the magnitude of S is less than one, the feedback attenuates the disturbance. If it is greater than one, the feedback amplifies it.
[loop.4 | normal | FBS §12.1, p. 12-3, Table 12.1 and Eq. (12.2)]
The complementary sensitivity function T is L divided by one plus L. It describes how the output follows the reference, and also how the sensor noise reaches the output. The sum of S and T is always one. At a given frequency, a good attenuation of disturbances and of sensor noise at the same time is therefore impossible.
[loop.5 | normal | FBS §12.3, p. 12-13, Fig. 12.8]
The solution is to separate them by frequency. Disturbance torques and references change slowly, so the magnitude of L must be large at low frequencies. Sensor noise and unknown dynamics are found at high frequencies, where L must be small. In between, L passes the magnitude of one.
[loop.6 | normal | -]
As an example we use the attitude loop of the last lecture, now with a PID controller and more damping. At a frequency of zero point zero one radians per second, a disturbance at the output is reduced to half a percent. At zero point three it is amplified by a factor of one point three five. At two radians per second, only two percent of the sensor noise reaches the attitude.
[loop.7 | key | FBS §12.1, p. 12-3; FBS §12.3, p. 12-13]
The loop transfer function determines the behaviour of the closed loop. S describes the effect of disturbances, and T the effect of the reference and of the noise. Because their sum is one, the design selects the frequency at which one task ends and the other begins.

## pid | 2 · PID controller
[pid.1 | normal | FBS §11.1, p. 11-2, Eq. (11.1)]
The command is the sum of three terms. The proportional term multiplies the error, the integral term its sum over time, and the derivative term its rate of change. In the transfer function, the integral becomes a division by s, and the derivative a multiplication by s.
[pid.2 | normal | -]
For the attitude, the proportional term acts like a torsion spring, and the derivative term like a damper. The satellite itself has neither. With the proportional term alone, the attitude oscillates without damping, and with the delay of the wheel the oscillation even grows. The derivative term is therefore necessary here.
[pid.3 | normal | -]
A spring needs a deflection to produce a torque. A constant disturbance torque of one hundred micronewton metres acts on our satellite. With a proportional gain of zero point three newton metres per radian, the controller holds an attitude error of sixty-nine arcseconds. A higher gain reduces this error but never removes it.
[pid.4 | normal | FBS §11.1, p. 11-4]
The integral term removes it. As long as an error exists, the integral continues to change. A steady state is only possible with an error of zero. This is valid also for a nonlinear plant and for an unknown disturbance, provided that the loop is stable and the actuator isn't saturated.
[pid.5 | normal | FBS §11.1, p. 11-5]
In our example, the error rises to fifty-seven arcseconds after the start of the torque, and disappears within three hundred seconds. The integral then contains exactly the torque that compensates the disturbance. The accumulated error is inversely proportional to the integral gain, so this gain is a measure of the attenuation.
[pid.6 | normal | -]
The integral has a price. After a step of the reference, the integral has accumulated a positive error, and only a negative error can remove it. The attitude must therefore exceed the target. Without the integral term our loop has no overshoot. With it the overshoot is twenty-four percent.
[pid.7 | normal | -]
In the frequency response, the integral term adds phase lag at low frequencies, and the derivative term adds phase lead at high frequencies. The double integration of torque to angle already has a lag of one hundred and eighty degrees. Only the derivative term can supply the lead that a stable loop requires.
[pid.8 | key | FBS §11.1, pp. 11-1 to 11-5]
The proportional term determines the stiffness, the derivative term the damping, and the integral term removes the effect of constant disturbances. Each term also has a disadvantage, namely a remaining error, amplified noise, or additional overshoot.

## prac | 3 · Practical form
[prac.1 | normal | FBS §11.5, p. 11-19]
An ideal derivative has a gain that increases with frequency without limit. The noise of the sensor is therefore amplified strongly. In the practical form, the derivative is combined with a low-pass filter. Its time constant is usually five to twenty times smaller than the ratio of derivative and proportional gain.
[prac.2 | normal | -]
We calculate the effect for a star tracker with a noise of five arcseconds and ten measurements per second. The derivative as a simple difference gives a noise of one point seven millinewton metres in the torque command. With a filter of half a second it is zero point two two, and the attitude is almost the same.
[prac.3 | normal | FBS §12.2, pp. 12-10 to 12-11]
The attitude isn't the only criterion. Noise in the command produces wear in the actuator, costs electrical power, and can excite vibrations. A specification therefore also limits the noise in the command, usually to a small fraction of the available range.
[prac.4 | normal | FBS §11.5, p. 11-20, Eq. (11.15)]
The second change concerns the reference. If the derivative acts on the error, a sudden change of the reference produces a large peak in the command. For a step of one degree the peak is one hundred and fifty millinewton metres in our loop. The wheel can only produce twenty.
[prac.5 | normal | FBS §11.5, p. 11-20]
In the practical form, the derivative acts only on the measurement. The first command is then only five millinewton metres. The response to disturbances and to noise remains the same, because in both cases the reference is constant. Only the response to the reference changes.
[prac.6 | normal | -]
On a spacecraft there are two more improvements. A gyro measures the rate directly, so no attitude signal has to be differentiated. And the reference isn't a step but a smooth manoeuvre profile, for which the necessary torque is known and can be added as a feedforward command.
[prac.7 | key | FBS §11.5, pp. 11-19 to 11-20]
The practical controller filters the derivative and applies it to the measurement. The filter limits the noise in the command, and it adds a small phase lag. A smooth reference and a rate sensor reduce the remaining problems at their origin.

## wind | 4 · Saturation and windup
[wind.1 | normal | FBS §11.4, p. 11-15]
Every actuator has a limit. If the command is larger, the actuator remains at the limit, and the command has no influence on the plant. The feedback loop is then open. The linear analysis from the last lecture isn't valid during this time.
[wind.2 | normal | FBS §11.4, p. 11-15]
The integral term doesn't know this. The error remains large, so the integral continues to grow, far beyond the value that the actuator can produce. This is called integrator windup. When the error changes its sign, the integral must first decrease, and the actuator remains at the wrong limit.
[wind.3 | normal | -]
We simulate a step of thirty degrees with a wheel limit of twenty millinewton metres. The command is saturated for about one hundred seconds in total. The satellite moves to fifty-three degrees and returns slowly. The overshoot is seventy-six percent, compared with twenty-four percent in the linear model.
[wind.4 | normal | -]
With a step of sixty degrees the result is worse. The satellite never reaches a steady state. It rotates several times, changes its direction, and each oscillation is larger than the one before. A controller that is stable in the linear analysis becomes unstable because of the limited torque and the integral.
[wind.5 | normal | FBS §11.4, pp. 11-16 to 11-17, Fig. 11.11]
A common solution is back-calculation. The software contains a model of the limit and calculates the difference between the limited and the original command. This difference, multiplied by a gain, is added to the input of the integrator. The command then stays close to the limit, and it leaves the limit as soon as the error changes its sign.
[wind.6 | normal | -]
With this correction, the step of thirty degrees ends without a visible overshoot, and the step of sixty degrees is stable. The gain has a unit of one divided by time. We used zero point one per second. Its inverse gives the time in which the integral follows the limit.
[wind.7 | normal | -]
The other common solution is clamping. The integrator is stopped while the command is saturated and the error would increase it further. This method needs no additional gain. In both cases, the software should use the real limit, which can be lower than the data sheet value, for example at a high wheel speed.
[wind.8 | key | FBS §11.4, pp. 11-15 to 11-16]
A saturated actuator opens the loop, and an unprotected integral then grows without a benefit. Every integrator in flight software needs protection against windup. Test it with commands that saturate the actuator, because small commands never show the problem.

## disc | 5 · Discrete implementation
[disc.1 | normal | FBS §11.5, p. 11-22]
A flight computer executes the controller in every cycle. It reads the sensor, calculates the command, sends it to the actuator, and then updates the integral and the filter. This order keeps the delay between measurement and command as short as possible.
[disc.2 | normal | Chen et al. 2026, §II-A, p. 2, Eq. (7); Table I, p. 4]
The continuous controller must be converted to a difference equation. The variable s is replaced by an expression in z, where a multiplication by one over z means a delay of one cycle. Three common rules differ only in the point at which the derivative is evaluated. They are forward Euler, backward Euler, and the Tustin rule.
[disc.3 | normal | Chen et al. 2026, §II-B, pp. 3–4, Eqs. (14)–(15)]
The figure shows the image of the left half of the complex plane. With forward Euler it is larger than the unit circle, so that a stable filter can become unstable. With backward Euler it is a smaller circle inside. Only the Tustin rule fills the unit circle exactly.
[disc.4 | normal | -]
Our filter has a time constant of half a second. On a small satellite, the control cycle is often one second. With forward Euler the discrete pole is then minus one. The output of the filter changes its sign in every cycle and never decays. Backward Euler gives a stable filter for every cycle time.
[disc.5 | normal | FBS §11.5, pp. 11-22 to 11-23, Eqs. (11.17)–(11.18)]
A usual combination is forward Euler for the integral and backward Euler for the filtered derivative. The integral used in a cycle then contains only errors of earlier cycles. You derive the equation of the filter yourself in the lesson and compare it with a reference.
[disc.6 | normal | Chen et al. 2026, §II-C, p. 4]
The Tustin rule compresses the frequency axis. A property of the filter at a given frequency appears at a lower frequency in the discrete version. For a cycle of one second, a frequency of one radian per second moves to zero point nine three. If one frequency is important, the design is corrected in advance, which is called pre-warping.
[disc.7 | normal | FBS §6.3, p. 6-27, Eq. (6.28)]
For the plant, no approximation is necessary. The command is constant during a cycle, so the discrete model can be calculated exactly with the matrix exponential. This is called the zero-order hold model. The stability of the sampled loop is analysed with this plant model and the discrete controller.
[disc.8 | normal | Parrish et al. 1976, §1.0, p. 2]
The hold also has a disadvantage. Between two samples the command is outdated, which acts like an additional delay. The phase lag becomes larger with a longer cycle and reduces the relative stability. According to an early NASA study, this effect is more important than the choice of the conversion rule.
[disc.9 | key | FBS §11.5, pp. 11-22 to 11-23; Chen et al. 2026, §II-B, pp. 3–4]
Calculate the command first and update the states afterwards. Select a conversion rule that keeps the filter stable. Model the plant with the zero-order hold, and verify the loop in the discrete form in which it will run.

## marg | 6 · Stability margins
[marg.1 | normal | FBS §10.1, p. 10-2, Eq. (10.1); FBS §10.3, p. 10-15, Fig. 10.11]
How far is a stable loop from instability? The critical value of L is minus one. A signal with this frequency returns after one pass around the loop with the same amplitude and phase, and the oscillation continues. The curve of L in the complex plane, the Nyquist plot, must keep a distance from this point.
[marg.2 | normal | FBS §10.3, p. 10-15, Eq. (10.5)]
At the phase crossover frequency, the phase of L is minus one hundred and eighty degrees. The gain margin is the inverse of the magnitude at this frequency. It is the factor by which the gain may increase before the loop becomes unstable. In our example the factor is thirteen point seven.
[marg.3 | normal | FBS §10.3, p. 10-15, Eq. (10.6)]
At the gain crossover frequency, the magnitude of L is one. The phase margin is the additional phase lag that would bring the curve to minus one. In our example the gain crossover is at zero point one seven radians per second, and the phase margin is fifty-one degrees.
[marg.4 | normal | -]
Our loop also has a lower limit. The integral term and the double integration of the plant together have a lag of two hundred and seventy degrees at low frequencies. If the gain falls below thirteen percent of its nominal value, the loop becomes unstable. A saturated actuator reduces the effective gain and leads to the same result.
[marg.5 | normal | FBS §10.3, p. 10-16; FBS §12.2, p. 12-10]
Gain margin and phase margin measure the distance in only two directions. The shortest distance between the curve and minus one is the stability margin. It is equal to the inverse of the largest value of the sensitivity function. This sensitivity peak contains the information about gain and phase in one number.
[marg.6 | normal | FBS §10.3, p. 10-17]
Common design values are a phase margin of thirty to sixty degrees, a gain margin of two to five, and a stability margin of zero point five to zero point eight. The last range corresponds to a sensitivity peak of one point two five to two. Our loop has a peak of one point three five.
[marg.7 | normal | FBS §9.6, p. 9-35; FBS §10.3, p. 10-17]
A delay doesn't change the magnitude of L, but it adds a phase lag that is proportional to the frequency. The delay margin is the smallest additional delay that makes the loop unstable. In the lesson you calculate it from the phase margin and the gain crossover frequency.
[marg.8 | normal | FBS §10.2, pp. 10-6 and 10-12, Theorems 10.1 and 10.3]
The usual interpretation of the margins is valid only if L has no poles in the right half plane. Poles at the origin are permitted. For an unstable plant, for example a rocket with aerodynamic instability, the encirclements of minus one must be counted. The eigenvalues of the closed loop are an independent check.
[marg.9 | key | FBS §10.3, pp. 10-15 to 10-17]
The gain margin limits the error of the gain, the phase margin the additional lag, and the sensitivity peak both at the same time. State all three values, check for a lower gain limit, and confirm the result with the poles of the closed loop.

## shape | 7 · Loop shaping
[shape.1 | normal | FBS §12.3, p. 12-13, Fig. 12.8]
Loop shaping means that the controller is selected such that L has a desired shape. L is large at low frequencies for the attenuation of disturbances. It is small at high frequencies because of noise and unknown dynamics. Near the gain crossover it must have enough phase margin.
[shape.2 | normal | FBS §12.3, p. 12-13, Fig. 12.8]
The gain crossover frequency is the most important design parameter. It determines approximately how fast the closed loop responds and up to which frequency disturbances are attenuated. A higher value improves both, but it brings the crossover closer to all effects that were neglected in the model.
[shape.3 | normal | -]
The lower limit of the crossover follows from the requirement for pointing accuracy. The upper limit has several causes. These are the delay of the wheel, the cycle time and the computation, the noise in the command, the maximum torque, and the first flexible mode of the structure.
[shape.4 | normal | -]
We calculate the effect of the computer for our loop. The continuous design has a phase margin of fifty-one degrees. With a cycle of one second forty-two degrees remain, including the changed controller equations. If the command is sent one cycle later, the margin is only thirty-two degrees, and the sensitivity peak is two point two.
[shape.5 | normal | -]
A cycle of two seconds with the same additional delay leaves thirteen degrees. The gain margin decreases to one point four, and the sensitivity peak is five point seven. The loop is still stable in the simulation of the nominal case, but an inertia that is a third lower than assumed makes it unstable.
[shape.6 | normal | -]
The usual design sequence is the following. Select the crossover frequency from the requirements. Set the derivative and the proportional gain for this crossover and the desired phase margin. Add the integral term with a corner frequency far below the crossover, and the filter far above it. Then calculate all margins with the complete model.
[shape.7 | normal | -]
Each of these additions costs phase at the crossover. The integral term takes one degree, the filter four, the wheel fourteen, and the computer nineteen. A phase budget lists these contributions in one table. It shows early whether a requirement for a faster loop is feasible.
[shape.8 | key | FBS §12.3, p. 12-13]
Loop shaping selects the crossover frequency between the requirement for accuracy and the limits of delay, noise, torque and structure. A phase budget contains all contributions. The controller gains follow from this choice and not from trial and error.

## flex | 8 · Flexible structures and verification
[flex.1 | normal | -]
A satellite with solar arrays isn't a rigid body. The arrays vibrate with very low damping. In the frequency response of the plant, each vibration mode gives a narrow peak. We add one mode with a frequency of one radian per second to our example, which is six times the crossover frequency, and a damping ratio of half a percent.
[flex.2 | normal | FBS §10.3, p. 10-16]
The peak raises the magnitude of L above one again. The curve crosses the magnitude of one several times. The phase margin at the first crossing is still fifty-one degrees, and the gain margin is five. A program that evaluates only these two values reports a good design.
[flex.3 | normal | -]
The sensitivity peak shows the problem. It is three point six, so the curve passes the critical point at a distance of only zero point two eight. At the last crossing, the phase margin is just eighteen degrees. An attitude step excites the mode, and the vibration remains visible for several minutes.
[flex.4 | normal | -]
There are three measures. The crossover frequency can be reduced, a low-pass filter can reduce the magnitude at the mode, or a notch filter can cancel the peak. A notch at the correct frequency reduces the sensitivity peak from three point six to one point four in our example.
[flex.5 | normal | -]
A narrow notch needs an accurate frequency. If the notch is converted with the Tustin rule without a correction, it moves to zero point nine three radians per second for a cycle of one second. The peak then remains above one, and L crosses it again. An error in the finite element model of the array has the same effect.
[flex.6 | normal | -]
The verification therefore uses variations. The inertia, the frequencies and the damping of the modes, and the delays are changed within their tolerances, and the margins are calculated for every combination. A good nominal value is of little use if one combination fails.
[flex.7 | normal | -]
After the analysis of the linear loop comes the nonlinear simulation with saturation, sampling, quantisation and the original flight code. Finally the loop is tested with the real computer. Measured delays often differ from the assumed ones, so the phase budget is updated with the measured values.
[flex.8 | key | FBS §10.3, p. 10-16; FBS §12.2, p. 12-10]
Flexible modes can bring the curve close to the critical point although gain margin and phase margin look good. Check all crossings and the sensitivity peak. Verify the design with parameter variations and with the discrete controller.

## recap | Summary
[recap.1 | normal | FBS §11.1, p. 11-2; FBS §11.5, pp. 11-19 to 11-20; FBS §11.4, p. 11-16]
The PID controller combines stiffness, damping and the compensation of constant disturbances. The flight version filters the derivative, applies it to the measurement instead of the error, and protects the integral against windup.
[recap.2 | normal | Chen et al. 2026, §II-B, pp. 3–4; Parrish et al. 1976, §1.0, p. 2]
The controller is converted to a difference equation. The conversion rule must keep the filter stable. The cycle time and the computation delay reduce the phase margin, so they belong in the analysis from the beginning.
[recap.3 | normal | FBS §10.3, pp. 10-15 to 10-17; FBS §12.3, p. 12-13]
Loop shaping selects the frequency at which the magnitude of L is one. The gain margin, the phase margin and the sensitivity peak measure the distance to instability. Flexible structures require a check of all crossings.
[recap.4 | key | -]
In the lesson you program the PID controller, the conversion to discrete time, and the calculation of the margins. The next lecture uses the complete state instead of one output. It treats controllability, pole placement, the linear quadratic regulator, and the combination with an estimator.
