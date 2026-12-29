# m07.L1 Linear systems

## open | Introduction
[open.1 | normal | -]
This lecture is about linear systems. The design methods of this module, from the PID controller to state feedback, require a linear model of the plant. We derive such a model from the nonlinear equations of motion, and evaluate it with eigenvalues, transfer functions and step responses.
[open.2 | normal | FBS §6.4, p. 6-30]
Every real plant is nonlinear. The torque of the gravity gradient depends on the sine of the angle, and every actuator has a limit. A linear model describes the behaviour only in the neighbourhood of an operating point. An engineer must know the model and also the range in which it is valid.
[open.3 | normal | -]
Linear models are used in the whole development of a control system. The gains are calculated with them, the stability margins are verified with them, and the requirements for the speed and the accuracy of the response refer to them. The nonlinear simulation then confirms the result with the complete equations.
[open.4 | normal | - | pause]
We assume that you know Taylor series, matrices and eigenvalues, and the gravity gradient torque from lecture two point four. Two results are your own work. You linearise the equations of a cart with an inverted pendulum, and you derive the overshoot of a second-order system as a function of the damping ratio.
[open.5 | normal | - | pause]
The lecture has eight sections. The first two treat nonlinear models and their linearisation. Section three calculates the derivatives numerically. Section four treats stability, and section five discrete-time systems. Section six introduces the transfer function. The last two sections evaluate the step response, in general and for second-order systems.
[open.6 | key | -]
After this lecture you can linearise a nonlinear model about an equilibrium, analytically and with finite differences. You can decide on stability in continuous and in discrete time. You can calculate a transfer function from a state space model, and read the characteristic values of a step response.

## model | 1 · Nonlinear models and equilibria
[model.1 | normal | FBS §3.2, p. 3-14; FBS §6.4, p. 6-29, Eq. (6.33)]
The starting point is a model in state space form. The derivative of the state x is a function f of the state and of the input u. The state contains all variables that summarise the past for the prediction of the future. A second function h gives the measured output y.
[model.2 | normal | M&C §3.3.6.1, p. 104, Eq. (3.155)]
As an example we use the satellite of lecture two point four in an orbit at an altitude of five hundred and fifty kilometres. We consider the pitch angle, which is the rotation about the axis perpendicular to the orbital plane. The gravity gradient torque is proportional to the sine of twice the pitch angle.
[model.3 | normal | -]
The moments of inertia are twenty-four, thirty and twelve kilogram metres squared, and the axis with the smallest moment points to the Earth. The largest gravity gradient torque is twenty-two micronewton metres, at a pitch angle of forty-five degrees. A damper produces a torque proportional to the pitch rate. The input is an additional torque about the same axis.
[model.4 | normal | -]
The state vector has two components, the pitch angle and the pitch rate. The derivative of the angle is the rate. The derivative of the rate is the sum of the three torques divided by the moment of inertia. The only nonlinear term is the sine function.
[model.5 | normal | FBS §6.4, p. 6-30]
An equilibrium is a pair of a state and an input for which the function f is zero. The satellite then remains in this state. The input belongs to the definition, because a constant torque changes the equilibrium.
[model.6 | normal | -]
Without an additional torque, the pitch rate must be zero and the sine of twice the angle must be zero as well. This gives four equilibria, at zero, ninety, one hundred and eighty and two hundred and seventy degrees. With a constant torque of ten micronewton metres, the first one moves from zero to thirteen point eight degrees.
[model.7 | key | FBS §6.4, pp. 6-29 to 6-30, Eq. (6.33)]
A state space model calculates the derivative of the state from the state and the input. An equilibrium is a combination of both for which this derivative is zero. A nonlinear system can have several equilibria, and their position depends on the constant input.

## lin | 2 · Linearisation
[lin.1 | normal | FBS §6.4, p. 6-30]
For the linearisation we introduce deviations. The deviation of the state is the state minus its equilibrium value, and the deviation of the input is defined in the same way. Near the equilibrium both are small. All linear models in this module calculate with such deviations, not with the absolute values.
[lin.2 | normal | FBS §6.4, p. 6-30, Eqs. (6.34)–(6.35)]
The function f is expanded in a Taylor series about the equilibrium. The constant term is zero by definition. We keep the terms of first order and neglect all others. The result is a linear differential equation with two constant matrices, A for the state and B for the input.
[lin.3 | normal | FBS §6.4, p. 6-30, Eq. (6.35)]
A and B are Jacobian matrices. A column of A contains the derivatives of all components of f with respect to one state. A column of B contains the derivatives with respect to one input. The output function gives two more matrices, C and D. All derivatives are taken at the equilibrium.
[lin.4 | normal | -]
For the satellite the first row of A is simple, because the derivative of the angle is the rate. The second row contains the stiffness of the gravity gradient and the damping, both divided by the moment of inertia. The stiffness has the value of forty-three micronewton metres per radian.
[lin.5 | normal | -]
The matrix belongs to one equilibrium. At ninety degrees, the axis with the smallest moment lies in the direction of flight. The equations are the same, but the slope of the torque has the opposite sign. The first attitude has a restoring torque, while the second one has a torque that increases the deviation.
[lin.6 | normal | -]
How large may the deviation be? With a constant torque of ten micronewton metres, the linear model predicts an angle of thirteen point three degrees, and the correct value is thirteen point eight. With twenty micronewton metres the prediction is twenty-six point six degrees, but the correct value is already thirty-four.
[lin.7 | normal | -]
Above twenty-two micronewton metres, the nonlinear model has no equilibrium near the vertical. The satellite starts to rotate and doesn't return. The linear model gives no warning. It predicts an angle of about thirty degrees for this torque, because its restoring torque increases without limit.
[lin.8 | normal | -]
The dynamic limit is even lower. If the torque is applied suddenly, the satellite moves beyond the new equilibrium. In the simulation it starts to rotate at eighteen and a half micronewton metres, which is only eighty-six percent of the static limit. The valid range must therefore be tested with time-dependent inputs.
[lin.9 | normal | FBS §6.4, p. 6-31]
The equations can only be linearised about a solution of the nonlinear model. At any other point the constant term isn't zero, and the state moves away from the point. If the solution changes with time, for example during a planned slew, the matrices also change with time.
[lin.10 | key | FBS §6.4, p. 6-30, Eqs. (6.34)–(6.35)]
The linear model contains the first derivatives of f and h at the equilibrium. It describes deviations. Each equilibrium has its own matrices. The model doesn't contain its own limits, so they must be determined with the nonlinear equations.

## diff | 3 · Numerical derivatives
[diff.1 | normal | -]
Large models aren't linearised by hand. The simulation with aerodynamics, flexible parts and tables exists as a program, and the matrices are calculated from it with finite differences. Finite differences are also an independent test for derivatives that were calculated on paper.
[diff.2 | normal | Shi et al. 2021, §1, p. 2, Eq. (1.2); §3, p. 9, Eq. (3.11)]
The forward difference calculates the function at the operating point and at a point shifted by a step h, and divides the difference by h. The central difference uses one point on each side. For n states, the forward difference needs n plus one calls of the function, the central difference two n.
[diff.3 | normal | Shi et al. 2021, §2, p. 4, Eq. (2.1); §3, p. 9]
The first error is the truncation error, because the higher terms of the Taylor series are neglected. For the forward difference it is proportional to the step. For the central difference the terms of second order cancel, and the error is proportional to the square of the step.
[diff.4 | normal | Iott et al. 1985, pp. 1–2, Eq. (3)]
The second error comes from the computer. Two almost equal numbers are subtracted, and their rounding errors are divided by a small step. This part is inversely proportional to the step. A smaller step therefore reduces the first error and increases the second.
[diff.5 | normal | -]
The figure shows the relative error of the forward difference for the stiffness of our satellite, with double precision numbers. The error first decreases with the step. The smallest value is about one part in one hundred million, at a step of ten to the minus eight. With smaller steps the error increases again.
[diff.6 | normal | Iott et al. 1985, p. 3, Eq. (7); Shi et al. 2021, §2, p. 4, Eq. (2.2)]
The best step balances both errors. For the forward difference it is proportional to the square root of the error of the function. If the function contains an iteration that stops early, or a table with few digits, its error is much larger than the rounding error, and the step must be larger too.
[diff.7 | normal | -]
In our example we calculate the angular acceleration only to six decimal places, relative to its largest value. The best step is then about ten to the minus three, and the best relative error about one in a thousand. A step of ten to the minus eight gives a useless result.
[diff.8 | normal | -]
The states also have different magnitudes. An orbit radius in metres is a number of almost seven million. Double precision numbers of this size have a distance of about one nanometre. If the step is ten nanometres, the step itself is already wrong by up to five percent. Each state therefore needs its own step.
[diff.9 | key | Iott et al. 1985, pp. 1–2; Shi et al. 2021, §2, p. 4]
A large step gives a truncation error, a small step a rounding error. Select the step for each state, and check it with a second step. If both results agree, the derivative is reliable. You determine a good step for the central difference in the notebook.

## stab | 4 · Stability and eigenvalues
[stab.1 | normal | FBS §5.3, p. 5-12]
Without an input, the derivative of the state is A times the state. If A has different eigenvalues, a change of coordinates separates the equations. Each coordinate then follows an exponential function of its eigenvalue lambda times the time. The motion of the system is a sum of these functions.
[stab.2 | normal | FBS §9.2, p. 9-4, Fig. 9.2]
The real part of the eigenvalue decides whether the function decays or grows. The imaginary part gives the angular frequency of an oscillation. For a real matrix, complex eigenvalues always occur in conjugate pairs, so that the sum is a real oscillation.
[stab.3 | normal | FBS §5.3, p. 5-13, Theorem 5.1]
The eigenvalues decide the stability of a linear system. If every real part is negative, all deviations decay to zero, and the system is asymptotically stable. The converse is also true. If one eigenvalue has a positive real part, the system is unstable, no matter how strongly the other eigenvalues are damped.
[stab.4 | normal | -]
With the smallest moment towards the Earth, our satellite has a complex pair with a negative real part. It oscillates with a period of eighty-eight minutes, and the amplitude decreases by a factor of e in one hundred minutes. At the equilibrium at ninety degrees, one eigenvalue is positive, and a deviation grows by a factor of e in sixteen minutes.
[stab.5 | normal | FBS §5.3, p. 5-13; FBS §6.2, p. 6-11, Proposition 6.3]
Eigenvalues on the imaginary axis need more attention. A single pair gives an oscillation with a constant amplitude. A rigid satellite without external torque has two eigenvalues at zero, and its angle grows linearly with time after the smallest rotation rate. A real part of zero is therefore not sufficient for bounded motion.
[stab.6 | normal | FBS §5.4, p. 5-26, Theorem 5.3]
What does this mean for the nonlinear system? If all eigenvalues of the linear model have a negative real part, the equilibrium of the nonlinear system is asymptotically stable as well, but only locally. If one real part is positive, the equilibrium is unstable. The theorem gives no information about the size of the region.
[stab.7 | normal | -]
With a real part of exactly zero, the linear model doesn't decide. The neglected terms can stabilise or destabilise the system. Without the damper this is the case for our satellite. In practice, small effects such as the motion of propellant then determine whether the oscillation decays or grows.
[stab.8 | key | FBS §5.3, p. 5-13, Theorem 5.1; FBS §5.4, p. 5-26, Theorem 5.3]
All real parts must be negative. The largest real part determines how fast the slowest motion decays. For the nonlinear system, the statement is valid only in a neighbourhood of the equilibrium, and an eigenvalue on the imaginary axis requires a separate analysis.

## disc | 5 · Discrete-time systems
[disc.1 | normal | M&C §12.1.3, pp. 435–436, Eqs. (12.48)–(12.49)]
A flight computer calculates in cycles. The state is considered only at the sampling times, and the next state is a matrix times the present state plus the influence of the input. We call this matrix Phi. The input is usually held constant between two samples.
[disc.2 | normal | M&C §12.1.3, p. 436]
After k steps, the initial state has been multiplied k times by Phi. Each part of the motion is multiplied by the power of an eigenvalue. The system is stable if all eigenvalues lie inside the unit circle, which means that their magnitude is less than one.
[disc.3 | normal | M&C §12.1.3, p. 435, Eq. (12.47a)]
For a constant system, Phi is the matrix exponential of A times the sampling interval. An eigenvalue lambda in continuous time becomes the exponential function of lambda times this interval. The left half plane is mapped into the unit circle, so the exact conversion never changes the stability.
[disc.4 | normal | -]
Approximations can change it. The Euler method uses the identity matrix plus A times the step. We apply it to the satellite without the damper, with a step of one minute. The eigenvalues then have a magnitude of one point zero zero two six. The simulated amplitude grows by twenty-eight percent in each orbit, although the real one is constant.
[disc.5 | normal | -]
Fast modes are more critical. A wheel speed loop with an eigenvalue of minus fifteen per second is simulated with the Euler method. With a step of zero point one seconds, the discrete eigenvalue is minus zero point five. The result alternates its sign, but it decays. With zero point one five seconds it is minus one point two five, and the simulation diverges.
[disc.6 | normal | -]
A divergence in a simulation therefore has two possible causes, the system or the numerical method. Repeat the calculation with half the step. If the behaviour changes, the method is the cause. The eigenvalues of the discrete matrix show the same without a simulation.
[disc.7 | key | M&C §12.1.3, p. 436; FBS §5.3, p. 5-13]
In continuous time the real part must be negative. In discrete time the magnitude must be less than one. Before you apply one of the two tests, check whether the matrix gives a derivative or the next state. The same number can be stable in one case and unstable in the other.

## tf | 6 · Transfer functions
[tf.1 | normal | FBS §9.1, p. 9-2; FBS §9.2, p. 9-3]
Many tasks need only the relation between one input and one output. If the input is an exponential function with the complex parameter s, the output of a linear system contains the same function, multiplied by a factor. This factor depends on s, and it is called the transfer function.
[tf.2 | normal | FBS §9.1, p. 9-2; FBS §9.2, p. 9-4, Eq. (9.4)]
In the state space model, the transfer function is C times the inverse of s times the identity matrix minus A, times B, plus D. It is equal to the ratio of the Laplace transforms of output and input if the initial state is zero. The initial state itself doesn't appear in it.
[tf.3 | normal | FBS §9.5, pp. 9-23 to 9-24]
The transfer function is a ratio of two polynomials in s. The roots of the denominator are the poles. They are eigenvalues of A, so they describe the decay and the oscillation. The roots of the numerator are the zeros. An exponential input at a zero gives no output of the same form.
[tf.4 | normal | -]
For the satellite with the torque as the input and the angle as the output, the denominator is of second order and the numerator is constant. If the rate is the output, the denominator remains the same, but the numerator contains a factor s. This is a zero at the origin.
[tf.5 | normal | FBS §6.3, p. 6-20, Eq. (6.22); FBS §9.5, p. 9-23]
For s equal to zero we get the zero frequency gain, also called DC gain. It is the ratio of the constant final values of output and input. For the angle it is one point three degrees per micronewton metre. For the rate it is zero, because the satellite stops at its new equilibrium.
[tf.6 | normal | FBS §9.1, p. 9-2, Eq. (9.1)]
With s equal to j times omega, the transfer function describes the response to a sine function. A disturbance torque that changes with the orbital frequency is close to the natural frequency of the satellite. Its effect is three point three times larger than that of a constant torque with the same value.
[tf.7 | normal | FBS §9.2, p. 9-13, Example 9.7; FBS §9.5, p. 9-27]
Sometimes a pole and a zero cancel. The transfer function then has fewer poles than the system has states. The missing motion still exists inside the system, but it isn't visible in this relation. The reason is a lack of controllability or observability, which is a topic of lecture three.
[tf.8 | normal | -]
An example is a satellite with one reaction wheel and no external torque. The model has two states, the rate of the satellite and the speed of the wheel. The transfer function from the motor torque to the satellite rate has only one pole. The motor can't change the total angular momentum, and the missing pole belongs to it.
[tf.9 | normal | -]
A state space model describes all internal variables and several inputs and outputs. A transfer function describes one path and is convenient for frequency methods. In software it is safer to calculate the poles as eigenvalues of A, because the roots of a polynomial of high order react sensitively to rounding errors.
[tf.10 | key | FBS §9.2, p. 9-4, Eq. (9.4); FBS §9.5, pp. 9-23 to 9-24]
The transfer function relates one input to one output for a zero initial state. The poles are eigenvalues of A. The value at zero is the ratio of the final values. If fewer poles than states appear, a part of the system is hidden.

## step | 7 · Step response
[step.1 | normal | FBS §6.3, p. 6-20]
Requirements for a control loop are often written for the step response. The input changes suddenly from one constant value to another, and the output is recorded from the equilibrium. For a stable system the output approaches a new constant value, the final value.
[step.2 | normal | FBS §6.3, p. 6-21, Fig. 6.9]
Three values describe the response. The rise time is the time from ten to ninety percent of the final value. The overshoot is the largest value above the final value, in percent of the final value. The settling time is the time after which the output remains within two percent.
[step.3 | normal | -]
As an example we use an attitude control loop of the same satellite with a reaction wheel, whose torque follows the command with a delay of one and a half seconds. The command is a step of one degree. The rise time is sixteen seconds, the overshoot thirteen percent, and the settling time fifty-five seconds.
[step.4 | normal | FBS §6.3, p. 6-21]
For a linear system, these values don't depend on the size of the step. This is also a test for the valid range of the model. If a step of ten degrees gives a larger overshoot than a step of one degree, the system isn't linear, and a saturated actuator is a frequent reason.
[step.5 | normal | -]
The settling time can jump. We reduce the damping gain of the loop by six percent. The rise time and the overshoot change only slightly, but the settling time increases from fifty-five to seventy-five seconds. One more half period now leaves the band of two percent. A small margin to the requirement is therefore of little value.
[step.6 | normal | -]
The final value also needs attention. If the simulation ends after thirty-six seconds, the program uses the last sample as the final value. This sample is the peak itself, and the reported overshoot is zero. Calculate the final value from the zero frequency gain, or simulate much longer than the settling time.
[step.7 | normal | -]
In measured data, noise is added. A single noisy sample outside the band changes the settling time, and the largest sample is always larger than the true peak. The requirement should therefore define the filter, the sampling rate, and the size of the step for the test.
[step.8 | key | FBS §6.3, p. 6-21, Fig. 6.9]
Rise time, overshoot and settling time describe speed, damping and the end of the motion. They need a correct final value. The settling time isn't a smooth function of the parameters, so a requirement needs a clear margin.

## second | 8 · Second-order systems
[second.1 | normal | FBS §7.3, pp. 7-17 to 7-18, Eq. (7.22)]
Many loops behave approximately like a system of second order. Its standard form has two parameters. The natural frequency omega n determines the speed, and the damping ratio zeta determines the shape of the response. For a unit step, the final value is one.
[second.2 | normal | FBS §7.3, p. 7-18; p. 7-21]
In the complex plane, the poles of an oscillating system have a distance of omega n from the origin. The real part is minus zeta times omega n. Zeta is therefore the ratio of the distance from the imaginary axis to the distance from the origin. It can be read directly from the position of the poles.
[second.3 | normal | FBS §7.3, p. 7-18]
The figure shows the step response for four damping ratios. For small values the output oscillates for a long time. With a damping ratio of one, the overshoot disappears, and the system is called critically damped. Above one, both poles are real, and the response becomes slower.
[second.4 | normal | FBS §7.3]
The overshoot depends only on zeta. The natural frequency stretches the time axis, but it doesn't change the height of the peak. You derive the formula from the time at which the derivative of the output is zero for the first time after the step.
[second.5 | normal | FBS §7.3]
The settling time is approximately four divided by zeta times omega n. This estimate uses only the decay of the envelope. We compare it with the exact response for damping ratios between zero point zero five and zero point nine. The exact value lies between seventy and one hundred and eight percent of the estimate.
[second.6 | normal | -]
For our satellite with the damper, the estimate is twenty-four thousand seconds. This is almost seven hours, or a little more than four orbits. A disturbance that returns in every orbit therefore meets a motion that hasn't decayed. Passive damping alone is slow.
[second.7 | normal | FBS §7.3, p. 7-21]
Systems of higher order often behave like their dominant poles, which are the poles closest to the imaginary axis. In our attitude control loop, the dominant pair has a real part of minus zero point zero six. The third pole lies nine times further to the left, and its contribution decays quickly.
[second.8 | normal | -]
Zeros can change the result. We keep the three poles and apply the damping to the control error instead of the measured rate. This adds a zero. The overshoot increases from thirteen to thirty-three percent, although all poles are the same. The formula for the second-order system isn't valid in this case.
[second.9 | key | FBS §7.3, pp. 7-17 to 7-21]
The damping ratio determines the overshoot, and the product with the natural frequency determines the decay. Use these relations for the first design. Then measure the characteristic values from the response of the complete system, with all poles, zeros and limits.

## recap | Summary
[recap.1 | normal | FBS §6.4, p. 6-30, Eqs. (6.34)–(6.35)]
A nonlinear model is linearised about an equilibrium. The matrices A and B contain the derivatives of the equations of motion. They can be calculated on paper or with finite differences, where the step must balance truncation and rounding errors. The valid range must be tested with the nonlinear model.
[recap.2 | normal | FBS §5.3, p. 5-13, Theorem 5.1; M&C §12.1.3, p. 436]
Stability is decided with the eigenvalues. In continuous time all real parts must be negative, in discrete time all magnitudes must be less than one. For the nonlinear system this gives a local result.
[recap.3 | normal | FBS §9.5, pp. 9-23 to 9-24; FBS §6.3, p. 6-21]
The transfer function describes the path from one input to one output. Its poles are eigenvalues of A. The step response is evaluated with rise time, overshoot and settling time. Second-order systems give the first estimate, and zeros and additional poles change the result.
[recap.4 | key | -]
In the lesson you program these calculations for a cart with an inverted pendulum, and compare your derivatives with the numerical ones. The next lecture closes the loop. It treats the PID controller, the stability margins, and the implementation in a flight computer.
