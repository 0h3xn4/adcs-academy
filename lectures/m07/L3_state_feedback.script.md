# m07.L3 State feedback

## open | Introduction
[open.1 | normal | -]
This lecture is about state feedback. The controller uses not only one measured output but the complete state of the system, for example attitude, rate and wheel torque. We treat the test whether a system can be controlled, two methods to calculate the gains, and the estimation of the states that aren't measured.
[open.2 | normal | -]
A PID controller has three gains that are selected for one loop. A satellite with several axes, actuator dynamics and flexible modes has many states, and they influence each other. State feedback treats all of them in one calculation. The model of the system therefore becomes an essential part of the design.
[open.3 | normal | -]
State feedback is used for precise pointing, for formation flight, and for the landing of vehicles. The same mathematics leads to the Kalman filter of module five. The combination of both is the basis of many flight control systems.
[open.4 | normal | - | pause]
We assume that you know eigenvalues, the stability margins of the last lecture, and the idea of the Kalman filter. One result is your own work. You solve the optimal control problem for a system with a single state on paper, before you use a numerical solver.
[open.5 | normal | - | pause]
The lecture has eight sections. Section one defines state feedback, and section two controllability. Section three treats pole placement, and section four the linear quadratic regulator. Section five compares the robustness of both methods. Section six adds an integral action. Section seven describes the observer, and section eight the separation principle.
[open.6 | key | -]
After this lecture you can test the controllability of a system. You can calculate gains with pole placement and with the linear quadratic regulator, and add an integral state. You can design an observer, and you know which properties the separation principle guarantees and which it doesn't.

## state | 1 · State feedback
[state.1 | normal | FBS §7.2, p. 7-10, Eq. (7.10)]
The state contains all information that is necessary to predict the future behaviour of the system. A linear controller therefore multiplies the state by a gain matrix K. The negative sign is a convention, it shows that the feedback is negative. Some publications use the other sign, so check this before you copy a gain.
[state.2 | normal | FBS §7.2, pp. 7-10 to 7-11, Eq. (7.11)]
We insert this law into the linear model. The closed loop is again a linear system, and its matrix is A minus B times K. The eigenvalues of this matrix are the poles of the closed loop. The gain matrix K therefore changes the dynamics of the system directly.
[state.3 | normal | -]
As an example we use the pitch axis of the last two lectures. The inertia is thirty kilogram metres squared, and the wheel follows a command with a time constant of one point five seconds. The state has three elements, the attitude, the rate, and the torque of the wheel.
[state.4 | normal | -]
Without control, the poles are two values of zero and one value of minus zero point six seven per second. The double pole at zero belongs to the rotation of the satellite, and the third pole to the wheel. The satellite keeps every rotation that it once has, so a controller is necessary.
[state.5 | normal | -]
The first two gains correspond to the proportional and the derivative term of a PID controller. The third gain uses the torque that the wheel already produces. A PID design accepts the lag of the wheel as a loss of phase. State feedback includes the wheel in the model and uses its state.
[state.6 | normal | FBS §7.2, pp. 7-10 to 7-11]
A reference value is added with a feedforward term. Its gain is calculated from the model such that the output is equal to the reference in the steady state. If the model is wrong, a constant error remains. Section six solves this problem with an integral action.
[state.7 | key | FBS §7.2, pp. 7-10 to 7-11]
State feedback multiplies the complete state by a gain matrix. The poles of the closed loop are the eigenvalues of A minus B times K. Two questions remain. Can all poles be moved, and which values are a good choice?

## reach | 2 · Controllability
[reach.1 | normal | FBS §7.1, p. 7-2, Definition 7.1]
A system is controllable if the input can move the state from any initial value to any final value in a finite time. Åström and Murray use the word reachable for this property. For a linear system in continuous time, both words have the same meaning.
[reach.2 | normal | FBS §7.1, p. 7-4, Eq. (7.3) and Theorem 7.1]
The test uses the controllability matrix. Its first column is B, the next is A times B, and so on up to the power n minus one, for a system with n states. The system is controllable exactly if this matrix has the full rank n.
[reach.3 | normal | -]
The columns have a physical meaning. In our example, a command changes first the torque of the wheel, then the rate, and then the attitude. The input reaches each state through this chain. The matrix has rank three, so the pitch axis is controllable with one wheel.
[reach.4 | normal | FBS §7.1, p. 7-6]
A system isn't controllable if the input acts on two identical parts in the same way. A satellite with two equal solar arrays is such a case. The torque on the body moves both arrays together. If the arrays vibrate against each other, the body doesn't move, and no command can influence this vibration.
[reach.5 | normal | -]
We calculate a model with a body and two arrays. It has six states, and one torque acts on the body. With two equal arrays the rank of the controllability matrix is four. The two missing states are the deflection and the rate of the vibration against each other.
[reach.6 | normal | FBS §14.1, pp. 14-2 to 14-3]
State feedback can't change the poles of these two states. If they are stable, this is acceptable, and the system is called stabilizable. The arrays have a small damping, so the vibration decays by itself. If the uncontrollable part were unstable, no state feedback could stabilise the system.
[reach.7 | normal | -]
In reality, two arrays are never exactly equal. If the frequency of one array is ten percent higher, the rank is six. We calculate the torque that stops a vibration of zero point one degrees within one minute. It is six millinewton metres. With a difference of only two percent, twenty-six are necessary, more than the wheel can produce.
[reach.8 | normal | FBS §7.1, p. 7-4]
The rank only answers yes or no. It contains no information about the effort. The size of the input can become very large, especially if the available time is short. The singular values of the controllability matrix are more informative, but they depend on the units, so scale the states first.
[reach.9 | key | FBS §7.1, p. 7-4, Theorem 7.1; FBS §14.1, p. 14-3]
The rank of the controllability matrix shows whether the input reaches all states. An uncontrollable part must be stable. A system close to an uncontrollable one passes the test, but it needs very large commands in practice.

## place | 3 · Pole placement
[place.1 | normal | FBS §7.2, p. 7-15, Theorem 7.3]
If a system with one input is controllable, the poles of the closed loop can be placed at any position. The coefficients of the polynomial are real numbers, so complex poles must occur in conjugate pairs. The design begins with a list of desired poles.
[place.2 | normal | Müllhaupt 2023, §3, p. 15, Theorem 2; Müllhaupt 2023, §1, p. 4]
For one input there is exactly one gain matrix for these poles. Ackermann's formula calculates it from three factors, namely the last row of the unit matrix, the inverse of the controllability matrix, and the desired polynomial, in which the variable s is replaced by the matrix A.
[place.3 | normal | FBS §7.2, p. 7-15]
The inverse in this formula exists only for a controllable system. For systems of high order the inversion becomes inaccurate, because the columns of the matrix are almost parallel. Numerical libraries contain better algorithms for this case, for example the function place poles in SciPy. Always calculate the eigenvalues of the result as a check.
[place.4 | normal | -]
We place the poles of our example at minus zero point one with an imaginary part of zero point one, and at minus zero point three. An initial error of one degree then decays to two percent within forty-five seconds. The largest command is five millinewton metres, a quarter of the limit.
[place.5 | normal | FBS §7.3, p. 7-22]
Now we multiply all poles by two. The response is exactly twice as fast. The largest command, however, increases to thirty-eight millinewton metres, which is seven times the previous value and almost twice the limit. Fast poles generally require large commands, so the actuator limits the choice of the poles.
[place.6 | normal | FBS §7.3, p. 7-24]
It is difficult to select good positions. For three states the list is short. For a model with ten or twenty states, the effect of a single pole on the behaviour isn't obvious, and with several inputs the gain matrix isn't unique any more. The method also gives no information about robustness.
[place.7 | normal | -]
Pole placement is therefore used mainly for small systems, for observers, and if a specification prescribes the poles directly. A practical rule is to change the poles of the open loop only as much as necessary. Section five shows what happens if a fast pole of the plant is moved without need.
[place.8 | key | FBS §7.2, p. 7-15; FBS §7.3, p. 7-22]
Pole placement gives exactly the desired poles if the system is controllable. The size of the command and the stability margins are a result and not an input of the method. Both must be verified after the design.

## lqr | 4 · Linear quadratic regulator
[lqr.1 | normal | FBS §7.5, p. 7-28, Eq. (7.29)]
The linear quadratic regulator uses an optimisation. A cost function integrates two quadratic terms over time. The matrix Q weights the deviation of the state, and the matrix R weights the command. The controller with the minimum cost is the best compromise between accuracy and effort for these weights.
[lqr.2 | normal | FBS §7.5, pp. 7-28 to 7-29, Eqs. (7.30) and (7.33)]
For an infinite time interval, the solution is a constant state feedback. The gain follows from a symmetric matrix P, which solves the algebraic Riccati equation. It is a quadratic matrix equation, so several solutions exist. The correct one is the solution that makes the closed loop stable.
[lqr.3 | normal | Kashyap and Lessard 2023, §2, p. 2, Proposition 1]
This stabilising solution exists and is unique under two conditions. The first is that the system is stabilizable. The second is that the pair of Q and A is detectable. It means that no unstable motion is invisible for the cost function. R must be positive definite.
[lqr.4 | normal | FBS Exercise 7.17, p. 7-36]
The matrix P has another meaning. The minimum cost is equal to the initial state multiplied by P from both sides. P therefore shows how expensive an initial error is. For any other stable gain, the cost follows from a linear Lyapunov equation, so two controllers can be compared without a simulation.
[lqr.5 | normal | FBS Exercise 7.16, p. 7-36]
How are the weights selected? A good first choice is Bryson's rule. Both matrices are diagonal, and each element is one divided by the square of the largest acceptable value. After that, all terms have no unit and a similar size, and the weights are adjusted with simulations.
[lqr.6 | normal | -]
In our example, we accept an error of one degree and a command of twenty millinewton metres. The rate and the wheel torque have no weight. For an initial error of one degree, the largest command is exactly twenty millinewton metres, and the error decays to two percent within thirty-two seconds.
[lqr.7 | normal | FBS §7.5, p. 7-30, Fig. 7.13]
The figure shows the effect of the weight on the command. If R is one hundred times larger, the largest command is ten times smaller, and the response is three times slower. If R is one hundred times smaller, the command is ten times larger. The engineer changes one number and moves along this curve.
[lqr.8 | normal | -]
We compare the cost with pole placement. The poles of the last section cost twenty-five percent more than the optimum. With all poles faster by a factor of one point five, the difference is below one percent. The optimum is flat, so small changes of the gains have little effect on the cost.
[lqr.9 | normal | FBS §7.5, p. 7-29]
The word optimal refers only to this cost function. Q and R are chosen by the designer, and the limits of the actuator aren't part of the problem. A design with unsuitable weights is optimal in the mathematical sense, and it can still violate the requirements.
[lqr.10 | key | FBS §7.5, pp. 7-28 to 7-29; FBS Exercise 7.16, p. 7-36]
The linear quadratic regulator minimises a weighted sum of deviation and effort. The gain follows from the stabilising solution of the Riccati equation. Begin with Bryson's rule, vary the weights, and check the response, the command and the margins.

## robust | 5 · Robustness
[robust.1 | normal | -]
The loop is opened at the input of the plant to calculate the margins. The loop transfer function goes from the command through the plant to all states, and through the gain matrix back to the command. For one input this is a single function, so the margins of the last lecture can be used directly.
[robust.2 | normal | Kashyap and Lessard 2023, §2, p. 2, Eq. (2)]
The linear quadratic regulator has a remarkable property. For one input, the Nyquist curve never enters the circle with a radius of one around the critical point. The sensitivity function is therefore nowhere greater than one, and disturbances at the input of the plant aren't amplified at any frequency.
[robust.3 | normal | Kashyap and Lessard 2023, §2, p. 2; FBS §13.4, p. 13-23]
The guaranteed margins follow from this circle. The phase margin is at least sixty degrees. The gain may increase without a limit, or decrease to one half. In our example the phase margin is sixty-five degrees. With several inputs, the statement is valid for each channel if R is diagonal.
[robust.4 | normal | FBS §14.5, pp. 14-20 to 14-21]
Pole placement has no such guarantee. The design with the poles at minus zero point one and minus zero point three has a phase margin of thirty-eight degrees. If we divide all poles by two to obtain a more careful controller, the phase margin is only twenty-two degrees, and the gain margin is one point five.
[robust.5 | normal | FBS §14.5, p. 14-21]
The reason is the pole of the wheel. The plant has a stable pole at minus zero point six seven. The list of desired poles contains only slower values, so the controller must slow the wheel down artificially. The optimal regulator leaves this pole at its position and spends no effort on it.
[robust.6 | normal | -]
The guarantee has conditions. It is valid for a continuous controller with all states measured, and for a correct model order. A delay also reduces the margin. In our example, the regulator tolerates a delay of three point eight seconds. With a weight R one hundred times smaller, the limit is only one point three seconds.
[robust.7 | key | Kashyap and Lessard 2023, §2, p. 2; FBS §14.5, pp. 14-20 to 14-21]
With complete state measurement, the linear quadratic regulator has a phase margin of at least sixty degrees. Pole placement can give a stable but fragile loop, particularly if a fast stable pole is made slower. Calculate the margins for every design.

## integ | 6 · Integral action
[integ.1 | normal | FBS §7.4, p. 7-24]
State feedback alone doesn't remove a constant error. In our example, a constant disturbance torque of one hundred micronewton metres leaves an attitude error of twenty-five arcseconds. A feedforward term could compensate it, but only if the disturbance and the model are known exactly.
[integ.2 | normal | FBS §7.4, p. 7-25, Eq. (7.26)]
The solution is an additional state in the controller. It is the integral of the difference between output and reference. The state vector of the plant is extended by this new state, and the design method is applied to the extended system. You write the extended matrices yourself in the lesson.
[integ.3 | normal | FBS §7.4, p. 7-25, Eq. (7.27)]
The control law receives a second term, the integral state multiplied by its own gain. If the closed loop is stable, all states reach constant values. The derivative of the integral state is then zero, and this means that the output is equal to the reference.
[integ.4 | normal | FBS §7.4, p. 7-25]
This argument uses neither the values of the matrices nor the size of the disturbance. The only condition is stability. The inertia may be wrong by twenty percent, the error in the steady state is still zero. This robustness is the reason for the integral action.
[integ.5 | normal | -]
For the linear quadratic regulator, the integral state receives a weight in Q. We accept an integral of twenty degree seconds. After the start of the disturbance the attitude error rises to eighteen arcseconds, and it is below two percent of this value after about ninety seconds.
[integ.6 | normal | -]
The integral has the same disadvantages as in the PID controller. The overshoot after an initial error of one degree increases from five to thirty percent, and the integral grows during saturation. Protection against windup is necessary here as well. A smooth reference profile reduces both effects.
[integ.7 | key | FBS §7.4, pp. 7-24 to 7-25]
An integral state removes the constant error for every constant disturbance, as long as the closed loop is stable. The extended system is designed with the same methods. The additional weight determines how fast the error disappears.

## obs | 7 · Observer
[obs.1 | normal | FBS §8.2, p. 8-7]
Usually not all states are measured. A star tracker gives the attitude, but not the rate and not the torque of the wheel. The missing states must be calculated from the measured output and from the known command. The algorithm for this task is called an observer.
[obs.2 | normal | FBS §8.2, p. 8-7, Eq. (8.8)]
The observer is a copy of the model that runs in the flight computer. It receives the same command as the plant. In addition, the difference between the measured and the predicted output is multiplied by a gain matrix L and corrects the estimate. Without this correction, the estimate of an unstable plant would diverge.
[obs.3 | normal | FBS §8.2, p. 8-7]
The estimation error follows a simple equation. The known command cancels, and the matrix of the error is A minus L times C. If all eigenvalues of this matrix have a negative real part, the error decays, for every initial value and for every command.
[obs.4 | normal | FBS §8.2, pp. 8-7 to 8-8, Eq. (8.9) and Theorem 8.2]
This is the same problem as in pole placement, with transposed matrices. The matrix A transposed replaces A, and C transposed replaces B. The property is called duality, and the same program can calculate both gains. The counterpart of controllability is observability.
[obs.5 | normal | FBS §8.1, pp. 8-2 to 8-3, Theorem 8.1]
A system is observable if the state can be calculated from the output and the input within a finite time. The observability matrix must have the full rank. For the satellite with two equal arrays, a star tracker on the body doesn't see the vibration of the arrays against each other.
[obs.6 | normal | -]
How fast should the observer be? A common starting point is two to six times the speed of the controller. We multiply the poles of our regulator by three. An initial error of the rate estimate then decays to two percent within ten seconds. With a factor of six, five seconds are enough.
[obs.7 | normal | -]
A fast observer follows the measurement closely, including its noise. With a star tracker noise of five arcseconds and ten measurements per second, the noise of the rate estimate is half an arcsecond per second for a factor of three. For a factor of ten it is thirteen times larger.
[obs.8 | normal | FBS §13.4, p. 13-23]
The Kalman filter has the same structure as this observer. The difference is the method for the gain. It is calculated from the noise of the sensor and of the process, and it minimises the variance of the estimate. The selection of poles is then replaced by a noise model.
[obs.9 | normal | -]
An observer relies on its model. If a disturbance torque isn't part of the model, the estimate has a constant error. In our example with a factor of three, the attitude error under the constant torque increases from twenty-five to thirty-five arcseconds. A usual remedy is to estimate the disturbance as an additional state.
[obs.10 | key | FBS §8.2, pp. 8-7 to 8-8]
An observer combines a model of the plant with a correction from the measurement. Its error decays with the eigenvalues of A minus L times C. The speed of the observer is a compromise between fast convergence and noise.

## sep | 8 · Separation principle
[sep.1 | normal | FBS §8.3, p. 8-12, Eqs. (8.15) and (8.16)]
Now we combine both parts. The controller uses the estimated state instead of the true one. The closed loop contains the plant and the observer, so the number of states doubles from three to six. Is this system stable, although both parts were designed separately?
[sep.2 | normal | FBS §8.3, pp. 8-12 to 8-13, Eq. (8.18) and Theorem 8.3]
We use the estimation error as the second half of the state. The error acts on the plant, but the plant doesn't act on the error. The poles of the complete system are therefore the poles of the state feedback together with the poles of the observer. Neither part moves the poles of the other.
[sep.3 | normal | FBS §8.3, p. 8-13]
This result is called the separation principle. The gain K depends only on A and B, and the gain L only on A and C. Two teams can design the controller and the estimator independently. The combination of an optimal regulator and a Kalman filter is called linear quadratic Gaussian control.
[sep.4 | normal | -]
In our example the six poles are the three poles of the regulator and three times these values for the observer. The numerical calculation confirms this. The poles alone suggest a good design, because all of them are well damped, and the slowest belongs to the regulator.
[sep.5 | normal | Kashyap and Lessard 2023, §2, p. 3; FBS §13.4, p. 13-23]
The margins, however, are different. The guarantee of the optimal regulator is valid only for measured states. With an observer in the loop there is no guaranteed margin, not even with an optimal regulator and an optimal filter. John Doyle showed this with a counterexample in a very short paper.
[sep.6 | normal | -]
We calculate the loop at the input of the plant again. With complete state measurement, the phase margin is sixty-five degrees. With an observer that is three times faster than the regulator, it is thirty-nine degrees, and the gain margin is three point three. With a factor of one, only thirty degrees remain.
[sep.7 | normal | -]
A faster observer recovers a part of the margin. With a factor of ten the phase margin is fifty-three degrees. At the same time, the noise of the command increases from zero point zero five to zero point seven millinewton metres. The design therefore has a compromise between robustness and noise.
[sep.8 | normal | FBS §8.3, p. 8-13]
The verification follows from these results. Calculate the poles and the margins of the complete loop, including the observer, the sampling and all delays. Vary the parameters of the plant while the observer keeps its nominal model. Then simulate the nonlinear system with saturation and a realistic initial error of the estimate.
[sep.9 | key | FBS §8.3, p. 8-13; Kashyap and Lessard 2023, §2, p. 3]
The separation principle guarantees the poles of the nominal system. It doesn't guarantee robustness. The margins of the loop with the observer can be much smaller than those of the state feedback, and they must be calculated separately.

## recap | Summary
[recap.1 | normal | FBS §7.1, p. 7-4, Theorem 7.1; FBS §7.2, p. 7-15]
State feedback places the poles of a controllable system. The rank of the controllability matrix is the test. Ackermann's formula gives the gain for one input, but it considers neither the effort nor the robustness.
[recap.2 | normal | FBS §7.5, p. 7-28; Kashyap and Lessard 2023, §2, p. 2; FBS §7.4, p. 7-25]
The linear quadratic regulator balances the deviation against the effort. With measured states it has a phase margin of at least sixty degrees. An integral state removes the error that a constant disturbance causes.
[recap.3 | normal | FBS §8.3, p. 8-13]
An observer estimates the states that aren't measured. Regulator and observer can be designed separately, and the poles of both remain unchanged. The margins of the combined loop must be verified separately.
[recap.4 | key | -]
In the lesson you program all these functions and apply them to an unstable system. The next lecture returns to the attitude in three dimensions. It treats the quaternion controller, the unwinding problem, and the gyroscopic torque of a rotating satellite.
