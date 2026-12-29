# m01.L2 Euler angles and gimbal lock

## open | Introduction
[open.1 | normal | -]
This lecture introduces Euler angles, which describe an attitude by three successive rotations about coordinate axes. They are the most widely used attitude description in requirements, operator displays and test reports, because each of the three numbers has a direct geometric meaning.
[open.2 | normal | M&C §2.9.6, pp. 54–55]
Euler angles also cause a large share of interface errors. There are twelve different rotation sequences, authors use different symbols for the same angle, and the three numbers are meaningless without the sequence that belongs to them. An attitude of ten degrees roll, five degrees pitch and three degrees yaw is therefore not a complete statement.
[open.3 | normal | M&C §2.9.2, p. 45]
There is a second and more fundamental problem. Every description of attitude by three numbers has singular points, where the numbers are not unique and their rates become unbounded. For Euler angles this is known as gimbal lock. It is a property of the description, and flight software has to be designed so that it never depends on it.
[open.4 | normal | -]
As an example of the magnitudes, consider a satellite at an altitude of five hundred and fifty kilometres that images a target to the side of its track, with thirty degrees of roll, ten degrees of pitch and four degrees of yaw. If the receiver of these three numbers applies them in the reverse sequence, the line of sight meets the ground almost eight kilometres away from the target.
[open.5 | normal | - | pause]
We build on the previous lecture. You need the elementary rotations R one, R two and R three, the passive convention, and the rule that the first rotation stands on the right. Quaternions, which avoid the singularity, follow in the next lecture.
[open.6 | normal | - | pause]
The lecture has six sections. We define the three, two, one sequence, compare the twelve sequences and their naming conventions, and extract the angles from an attitude matrix. Then we relate the angle rates to the body rates, analyse the singularity, and finish with recommendations for the use of Euler angles in flight systems.
[open.7 | key | -]
After this lecture you can convert between Euler angles and the attitude matrix in both directions, relate angle rates to gyro measurements, explain gimbal lock from the rate equation, and decide where Euler angles belong in a system and where they don't.

## seq | 1 · The 3-2-1 sequence
[seq.1 | normal | M&C §2.9.6, p. 52, Eq. (2.152)]
Euler angles decompose an attitude into three elementary rotations. Each rotation takes place about an axis of the frame that the previous rotation has reached, and not about an axis of the original frame. Between the reference frame and the body frame there are therefore two intermediate frames.
[seq.2 | normal | M&C §2.9.6, p. 55]
The axis names come from vehicles. Roll is the rotation about the axis closest to the direction of motion, and it has index one. Yaw is the rotation about the axis closest to the local vertical, with index three. Pitch is the rotation about the remaining axis, with index two.
[seq.3 | normal | M&C §2.9.6, p. 55]
For satellites that point to the Earth, the sequence three, two, one is the common choice. The first rotation is the yaw angle psi about the third axis. The second is the pitch angle theta about the new second axis. The third is the roll angle phi about the first axis, which is already the body axis.
[seq.4 | normal | M&C §2.9.6, p. 55, Eq. (2.164)]
The attitude matrix follows from the composition rule. The rotation that acts first stands on the right, so A B N is R one of roll, times R two of pitch, times R three of yaw. The multiplication itself is a paper exercise of this lesson, and we only use its structure here.
[seq.5 | normal | M&C §2.6.4, p. 36]
The angles also depend on the reference frame. For an Earth pointing satellite they are normally defined relative to the orbit frame, whose third axis points to the centre of the Earth. In that case all three angles are zero in nominal operation. Relative to the inertial frame, the same attitude would give angles that change continuously along the orbit.
[seq.6 | normal | -]
As a numerical case we take the imaging attitude of the introduction, with yaw four degrees, pitch ten degrees and roll thirty degrees. The product gives this matrix. Its third row is the line of sight of an instrument that looks along the third body axis, and it is tilted by thirty-one point five degrees from the vertical.
[seq.7 | key | -]
A set of Euler angles is a compact notation for a product of three elementary rotations. The sequence, the axes and the signs belong to the definition, and they have to be transmitted together with the numbers.

## names | 2 · Sequences and naming conventions
[names.1 | normal | M&C §2.9.6, p. 54]
How many sequences exist? The first rotation can use any of three axes. The second axis must differ from the first, since two rotations about the same axis merge into one, and the third must differ from the second. This leaves three times two times two, so twelve valid sequences.
[names.2 | normal | M&C §2.9.6, pp. 54–55; Vallado §2.6, p. 119]
They form two groups of six. In an asymmetric sequence all three axes are different, as in three, two, one. These angles are also called Tait Bryan angles. In a symmetric sequence the first and the last axis have the same index. The sequence three, one, three is the important example. It is used for spinning spacecraft, and it relates the orbital plane to the inertial frame.
[names.3 | normal | -]
What happens if the sequence is misunderstood? We evaluate the same three numbers in the sequence three, two, one and in the sequence one, two, three. The two attitudes differ by five point six degrees. On the ground the lines of sight are seven point seven kilometres apart, so an image of ten by ten kilometres doesn't contain the target at all.
[names.4 | normal | M&C §2.10, p. 60, Eqs. (2.185)–(2.186)]
For small angles the sequence loses its importance. To first order the rotations commute, and the matrix becomes the identity minus the cross product matrix of roll, pitch and yaw. With one degree in each angle, the two sequences still differ by one hundred and nine arc seconds, and with zero point one degrees by about one arc second.
[names.5 | normal | M&C §2.9.6, p. 55]
The symbols need the same attention. We write phi for roll, theta for pitch and psi for yaw, as many authors do. Markley and Crassidis assign the symbols by the order of the rotations, so their phi is the first angle of the sequence. In the three, two, one sequence their phi is our yaw. A formula that is copied from one text into another without this check can be wrong.
[names.6 | key | -]
An interface that contains Euler angles must state five items. These are the two frames, the sequence, the assignment of the symbols to the axes, the unit, and the range of each angle. If one of them is missing, the data are ambiguous.

## extract | 3 · From the matrix to the angles
[extract.1 | normal | M&C §2.9.6, pp. 55 and 57, Eqs. (2.164) and (2.171)–(2.172)]
The inverse problem occurs whenever an attitude estimate has to be displayed. Given the matrix, we need the three angles. The product of the three rotations has a convenient structure. One element depends on the pitch angle only, and each of the other two angles appears in a pair of elements with a common factor, the cosine of pitch.
[extract.2 | normal | M&C §2.9.6, p. 57, Eqs. (2.171)–(2.172)]
The pitch angle therefore follows from one element with the inverse sine. The yaw angle and the roll angle each follow from two elements with the two-argument arc tangent, where the common factor cancels. Which elements these are is visible as soon as you have multiplied out the matrix, and this is part of the exercise.
[extract.3 | normal | M&C §2.9.6, p. 56]
Why two arguments? The quotient of sine and cosine loses the information about the quadrant. For a yaw angle of one hundred and fifty degrees the quotient is the same as for minus thirty degrees, and a simple arc tangent returns the wrong one. The two-argument function evaluates both signs and returns the angle over the full circle.
[extract.4 | normal | -]
The inverse sine has a different weakness. Rounding errors can produce a matrix element with a magnitude slightly above one, when the pitch angle is close to ninety degrees. The inverse sine then returns not a number, and this value propagates through all following calculations. The argument must be limited to the interval from minus one to plus one.
[extract.5 | normal | M&C §2.9.6, pp. 56–57]
The ranges make the result unique. Pitch is the principal value of the inverse sine and lies between minus ninety and plus ninety degrees. Yaw and roll cover the full circle. Without this agreement every attitude has two sets of angles, because a pitch beyond ninety degrees can always be replaced by a rotation of yaw and roll by half a turn.
[extract.6 | normal | -]
The range limits also create jumps in the telemetry. A yaw angle that passes one hundred and eighty degrees continues at minus one hundred and eighty, although the spacecraft moves smoothly. A monitoring function that compares two consecutive samples has to take the difference modulo a full turn, or it reports a false alarm.
[extract.7 | key | -]
Extraction is one inverse sine with a limited argument, and two evaluations of the two-argument arc tangent. The result is unique only within the agreed ranges, and only away from a pitch of plus or minus ninety degrees.

## rates | 4 · Angle rates and body rates
[rates.1 | normal | M&C §3.2.5, p. 74, Eq. (3.34); §4.7, p. 140]
Gyros are fixed to the spacecraft and measure the angular velocity in body components. The derivatives of the Euler angles are different quantities, because each angle rotates about its own axis, and these three axes are not mutually perpendicular. The relation between both sets is needed for simulation and for control laws in Euler angles.
[rates.2 | normal | M&C §3.2.5, pp. 74–75, Eqs. (3.34) and (3.43)]
Angular velocities of successive rotations add as vectors, provided that all of them are expressed in the same frame. The roll rate is already along a body axis. The pitch rate must be transformed by the roll rotation, and the yaw rate by pitch and roll. Every rate passes through the rotations that come after it.
[rates.3 | normal | M&C §3.2.5, p. 74, Eqs. (3.35) and (3.38)]
The sum is linear in the three rates, so we can write it as a matrix M multiplied by the vector of the angle rates. The matrix depends on pitch and roll, but not on yaw. For simulation we need the opposite direction, from gyro rates to angle rates, and that requires the inverse of M. The derivation of the yaw rate is the second paper exercise.
[rates.4 | normal | -]
A short example shows the coupling. The satellite has a pitch of thirty degrees and a roll of twenty degrees, and only the yaw angle changes, by one degree per second. The gyros then measure minus zero point five degrees per second about the roll axis, zero point three about the pitch axis and zero point eight one about the yaw axis. A pure yaw motion is visible on all three sensors.
[rates.5 | normal | M&C §2.6.4, p. 36]
A satellite that points to the Earth gives a practical example. In a circular orbit at five hundred and fifty kilometres, one revolution takes ninety-five point six minutes. To follow the vertical, the satellite must rotate about the negative orbit normal at zero point zero six three degrees per second, even when all three Euler angles relative to the orbit frame are constant.
[rates.6 | normal | -]
Now assume a constant yaw error of five degrees. The orbital rate is then no longer aligned with the pitch axis of the body. A component of zero point zero zero five five degrees per second appears on the roll axis. A controller that interprets this measurement as a roll motion makes a systematic error. The orbital rate must be transformed into the body frame and subtracted.
[rates.7 | key | -]
Body rates and Euler angle rates are related by a matrix that depends on the attitude. They are equal only when pitch and roll are small, and when the rate of the reference frame has been taken into account.

## lock | 5 · Gimbal lock
[lock.1 | normal | M&C §3.2.5, p. 74, Eqs. (3.36)–(3.37)]
The inverse of the rate matrix exists only if its determinant isn't zero. For the three, two, one sequence the magnitude of the determinant is the cosine of pitch. At a pitch of plus or minus ninety degrees the determinant vanishes, and the angle rates can no longer be computed from the body rates.
[lock.2 | normal | M&C §2.9.6, pp. 56–58]
The geometric reason becomes visible when we draw the rotation axes. Yaw rotates about the vertical axis, and roll about the longitudinal axis of the body. As pitch approaches ninety degrees, the longitudinal axis moves towards the vertical. At ninety degrees the first and the third rotation axis are collinear, and both angles describe the same motion.
[lock.3 | normal | M&C §2.9.6, pp. 57–58, Eq. (2.173)]
The attitude matrix then contains only one combination of yaw and roll. The two angles can't be determined separately, and an extraction algorithm has to assign a value to one of them. The combination that remains observable is a good question for the notebook, where you can move both angles at this pitch.
[lock.4 | normal | M&C §3.2.5, p. 75]
In practice the neighbourhood of the singularity matters more than the point itself. We take a constant body rate of zero point one degrees per second on each axis and a roll angle of twenty degrees. At sixty degrees pitch the yaw rate is about zero point two six degrees per second. At eighty-nine degrees it is seven point three, and at eighty-nine point nine degrees it reaches seventy-three degrees per second.
[lock.5 | normal | -]
The spacecraft still turns slowly. Only the description moves fast. Noise is amplified in the same way. The condition number of the rate matrix is about eleven at eighty degrees and about one hundred and fifteen at eighty-nine degrees, so gyro noise that is harmless in the body frame dominates the angle rates.
[lock.6 | normal | -]
The same amplification affects the angles in the telemetry. Assume an attitude estimate with a noise of ten arc seconds about each axis. At a pitch of eighty-nine point nine degrees this noise appears in the yaw angle as one point six degrees, although the attitude is known as well as before. An operator who sees only the yaw plot would suspect a failed sensor.
[lock.7 | normal | -]
Numerical integration suffers as well. In this simulation the true attitude passes the singularity at a distance of zero point one degrees. The integration of the Euler angles uses a fourth order method with a step of one second. Shortly before the singularity its error is negligible. Immediately after it the computed attitude is wrong by zero point six five degrees, and this error remains. A smaller step only moves the problem closer to the singular point.
[lock.8 | normal | M&C §3.2.5, p. 75; NASA TN D-8227, p. 5]
On a platform with mechanical gimbals the problem is physical. There the Euler angles are the angles of the gimbals, and no motor can follow an unbounded rate. The guidance system of Apollo used a platform with three gimbals and accepted this limitation in exchange for lower mass and complexity. Attitudes near the singularity were avoided by procedures and announced by a warning.
[lock.9 | key | -]
Gimbal lock is a singularity of the description and not of the motion. It appears as an undetermined combination of two angles, as unbounded angle rates, and as amplified noise, and all three effects begin well before ninety degrees.

## use | 6 · Euler angles in flight systems
[use.1 | normal | M&C §2.9.6, pp. 56–57; §2.9.2, p. 45]
Can another sequence avoid the problem? Each of the twelve sequences has its singularity at particular values of the middle angle, so a different choice only moves it. More generally, no set of three parameters can describe all attitudes without singular points. The answer is therefore not a better sequence but a fourth parameter.
[use.2 | normal | M&C §7.6, p. 313; §6.1.2, p. 237]
This leads to a clear division of work. Estimation, propagation and control on board use the quaternion, which has no singularity. Euler angles are used at the interfaces with people. That includes requirements, displays, plots and reports, and they are computed from the quaternion as late as possible.
[use.3 | normal | M&C §2.9.6, p. 55; §2.10, p. 60, Eq. (2.185)]
There is one important exception. If a satellite keeps its attitude close to a reference frame, for instance to the orbit frame, then roll, pitch and yaw relative to that frame are small. The singularity is far away, the sequence hardly matters, and the three angles are independent errors about three axes. Linear control design uses this formulation.
[use.4 | normal | -]
In this range the three angles have separate effects on the payload, which is why pointing requirements are written in roll, pitch and yaw. For an instrument that looks to the nadir from five hundred and fifty kilometres, zero point one degrees of roll or pitch moves the image centre by nine hundred and sixty metres. The same yaw error only rotates the image. At the edge of a forty kilometre swath it causes thirty-five metres, so the yaw requirement can often be relaxed.
[use.5 | normal | -]
If Euler angles can't be avoided over a larger range, choose the sequence from the mission profile. The middle angle should be the one with the smallest excursion. For a launch vehicle that ascends vertically, a pitch angle measured from the local horizontal starts exactly at the singularity. A reference frame that is rotated by ninety degrees removes the problem.
[use.6 | normal | -]
Tests should include the difficult region on purpose. Convert random attitudes to angles and back and compare the matrices, never the angles, because different angles can describe the same attitude. Add cases with a pitch of exactly ninety degrees, cases that are one rounding error away from it, and cases on both sides of the range limits of yaw and roll.
[use.7 | key | -]
Use quaternions for computation, and Euler angles for communication and for small errors about a reference. When you exchange them, state the frames, the sequence, the symbols, the units and the ranges.

## recap | Summary
[recap.1 | normal | -]
Let us summarise the results. Three Euler angles describe an attitude as a product of three elementary rotations about the axes of successive frames. The three, two, one sequence starts with the yaw angle, then follow the pitch angle and the roll angle. The matrix is R one of roll, times R two of pitch, times R three of yaw.
[recap.2 | normal | -]
The angles are recovered with one inverse sine, whose argument must be limited, and with two evaluations of the two-argument arc tangent. The body rates follow from the angle rates through a matrix that depends on pitch and roll, and each rate passes through the rotations that come after it.
[recap.3 | normal | -]
The determinant of that matrix is proportional to the cosine of pitch. At plus or minus ninety degrees yaw and roll are no longer separable, their rates are unbounded, and errors are amplified long before this point. No set of three parameters avoids such singular points.
[recap.4 | normal | -]
In the lesson you implement both conversions and the rate equation, and automatic tests check them, also at the singularity. Two derivations on paper belong to it, one element of the product matrix and the yaw rate as a function of the body rates.
[recap.5 | plain | -]
The next lecture introduces the quaternion. It uses four parameters and one constraint, has no singularity, and is the standard representation of attitude in flight software.
