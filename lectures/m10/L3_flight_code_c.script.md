# m10.L3 Flight code in C

## open | Introduction
[open.1 | normal | -]
This lecture is about the step from an algorithm to flight code. The control loop of the previous lecture works in a simulation, but it's written in a language for design and analysis. The flight computer needs a compiled program with a known behaviour, including the behaviour for inputs that should never occur.
[open.2 | normal | Holzmann P10, pp. 1–2]
We use the programming language C. It's an old language, but it's still common in safety-critical systems. There are many mature compilers and analysis tools, and most coding guidelines were written for it. The price is that the language permits many errors that a modern language would reject.
[open.3 | normal | -]
The central question of this lecture is the equivalence of two programs. How can we show that the C code calculates the same as the design model? The question sounds simple. But two correct programs usually differ in the last digits, and two different programs can agree for every normal input.
[open.4 | normal | - | pause]
We assume that you know the filter and the rate controller of the previous lecture, and the basic elements of C. Two derivations are left to you. The first is an approximation for the normalisation of a quaternion without a square root. The second is the discrete transfer function of the integral part.
[open.5 | normal | - | pause]
The lecture has eight sections. Section one compares the design model with the flight code. Section two presents rules for flight code, and section three the interface of a function. Section four treats invalid inputs, and section five the limitation of the output. Section six is about floating-point numbers, section seven about back-to-back tests, and section eight about the compiler.
[open.6 | key | -]
After this lecture you can write flight functions in C with fixed memory and status codes. You can explain integrator windup and one common remedy. And you can plan a comparison between the code and the model, with suitable inputs and a justified tolerance.

## code | 1 · From the design model to C
[code.1 | normal | -]
The design model and the flight code have different purposes. The design model must be easy to change and to plot. The flight code must have a bounded execution time and bounded memory, and it must react to every input in a defined way. Both contain the same algorithm.
[code.2 | normal | Gundy-Burlet 2013, p. 1]
There are two ways to obtain the code. It can be generated from the model automatically. The control software of the lunar spacecraft LADEE was developed in this way, with models in a graphical environment and generated C code. The other way is programming by hand, which we use here, because it shows every decision.
[code.3 | normal | Gundy-Burlet 2013, §§V–VI, pp. 4–5]
Generated code isn't automatically correct either. The LADEE team tested its code on processors similar to those of the spacecraft, and on engineering models of the avionics. In both cases, the question is the same, and so are the tests. The design model supplies the reference values.
[code.4 | normal | -]
Between the model and the code stands a contract. In C, this is the header file. It contains the data types, the signature of each function, the return codes and an exact description of the algorithm. The program and the tests are both written against this document, and not against each other.
[code.5 | normal | -]
How exact must the description be? A sentence such as, the controller has an integral part, isn't sufficient. The contract must state whether the integrator is updated before or after its use, when it's limited, and what happens at the limit. Each open point permits two programs with different results.
[code.6 | normal | -]
In this module, three parts move to C. These are the product and the normalisation of quaternions, one step of the complementary filter, and one step of the rate controller. In this lecture we use a different and simpler example. It's a function that limits the rate of change of a torque command.
[code.7 | normal | -]
Such a limiter protects the actuators and the structure from sudden changes. It receives the desired torque and the largest permitted change for one step. The output moves towards the command, but never faster than permitted. The function has one internal value, the last output. This is enough to show all problems of this lecture.
[code.8 | key | -]
Flight code implements the same algorithm as the design model, but with bounded resources and a defined reaction to every input. The header file is the contract. Code and tests are derived from the contract, and each detail in it prevents an ambiguity.

## rules | 2 · Rules for flight code
[rules.1 | normal | Holzmann P10, p. 1]
Most coding guidelines contain more than one hundred rules. Gerard Holzmann of the Jet Propulsion Laboratory proposed only ten, with the argument that a small set of clear rules is more likely to be followed, and that tools can check it. We look at the rules that influence our functions directly.
[rules.2 | normal | Holzmann P10, p. 2, Rule 3]
The first is about memory. Dynamic memory allocation isn't permitted after the initialisation. The functions for memory allocation often have an unpredictable behaviour, and they're the origin of a whole class of errors, for example memory that's never released or used after its release.
[rules.3 | normal | Bagnara et al. 2021, pp. 7–8]
The guidelines MISRA C contain a similar directive. In a system that runs for weeks, the free memory can become fragmented. A request may then fail although enough memory is available in total. The time for an allocation also isn't constant. For these reasons, all arrays in our code have a fixed size.
[rules.4 | normal | Holzmann P10, pp. 2–3, Rules 1 and 3]
The second rule is that functions mustn't call themselves, directly or indirectly. Without recursion, the largest possible size of the stack can be calculated before the flight. Together with the first rule, this proves that the program always remains within the memory that was assigned to it.
[rules.5 | normal | Holzmann P10, p. 2, Rule 2]
The third rule is about loops. Every loop needs a fixed upper limit that a tool can prove. An iteration that runs until a result is accurate enough doesn't satisfy this. Such a loop can become infinite with an unexpected input. The remedy is a maximum number of iterations and an error code.
[rules.6 | normal | Holzmann P10, p. 4, Rule 7]
The fourth rule is about the communication between functions. Each function checks its parameters, and each caller checks the return value. According to the author, this is probably the rule that's violated most frequently. A status that nobody reads has no effect.
[rules.7 | normal | -]
These rules restrict the programmer, but they permit proofs. Without dynamic memory and recursion, the memory demand is known. With bounded loops, an upper limit for the execution time exists. A test shows the behaviour for some inputs. These properties are valid for all inputs, and a tool can verify them at every build.
[rules.8 | key | -]
Use no dynamic memory after the start, no recursion, and only loops with a fixed upper limit. Check parameters and return values. The purpose of these rules is a program whose memory and execution time are bounded, and can be verified by tools.

## iface | 3 · Interface and state
[iface.1 | normal | -]
The slide shows the interface of our limiter. The first parameter is a pointer to the state. Then follow the command and the largest permitted change, both in newton metres. The last parameter is a pointer to the output. The return value is reserved for the status.
[iface.2 | normal | -]
Status codes have a fixed meaning. Zero means that the output is a regular result. A negative number means that an input was invalid, and that the output is a fallback value. The caller must be able to distinguish the two cases, because both outputs look like normal numbers.
[iface.3 | normal | -]
Where is the last output stored? C offers the simple possibility of a static variable inside the function. It keeps its value between two calls. The program becomes shorter, and with one instance it works correctly. The problem appears as soon as the function is used a second time.
[iface.4 | normal | -]
A vehicle with several actuators calls the limiter once for each of them. With a static variable, all of them share a single memory. In our test with two channels, the outputs are wrong by up to twenty millinewton metres. That's as large as the signal itself. Each channel alone passes every test.
[iface.5 | normal | -]
The solution is a structure for the state, which belongs to the caller. The function receives a pointer and changes only this structure. Each instance has its own memory. The result then depends only on the parameters. The same state and the same inputs always give the same output, so every test can be repeated.
[iface.6 | normal | Holzmann P10, p. 4, Rule 6]
This also follows a general rule, according to which data should be declared at the smallest possible scope. If a variable isn't visible, no other part of the program can change it. If a wrong value occurs, only a few statements can be the cause.
[iface.7 | normal | -]
There is another trap with pointers, called aliasing. The caller may use the same array for input and output. Consider the rotation of a vector in the plane by ninety degrees. If the first output component is written immediately, the input for the second component is already lost. The vector one, zero becomes zero, zero.
[iface.8 | normal | -]
The remedy is simple. Calculate all results in local variables first, and copy them to the output at the end. The contract should state whether the same array is permitted. If it's permitted, a test must cover this case, because with separate arrays the error never occurs.
[iface.9 | key | -]
There's no hidden memory in the function. The state is a structure that belongs to the caller, the return value is a status, and the results are written at the end. This makes the function repeatable, usable for several instances, and simple to test.

## guard | 4 · Invalid inputs
[guard.1 | normal | -]
Sensors and interfaces fail sometimes. A bus error can supply a number that isn't valid, and an error in the time measurement can give an interval of zero. A function in the control loop can't stop with an error message. It must supply a usable output in every cycle, even if the inputs are wrong.
[guard.2 | normal | N1256 §7.12.14, p. 240]
Floating-point numbers have special values. After an overflow, the result can be infinite, and an undefined operation gives a value called not a number. This value has an unusual property. It's neither greater than a limit, nor smaller, nor equal, not even to itself. All of these comparisons are false.
[guard.3 | normal | -]
A limiter without a check therefore isn't a protection. The two comparisons with the upper and the lower limit are both false, so the value passes. In our example, it's then stored in the state. One invalid command makes this output and all later outputs invalid, in our test one thousand five hundred in total.
[guard.4 | normal | N1256 §7.12.3.2, p. 216]
The standard library offers a function for the check. It's called isfinite, and it's true for all ordinary numbers including zero. It's false for infinite values and for not a number. One check at the beginning of the function covers all of these cases, before the value can reach the state.
[guard.5 | normal | -]
Finite values can be invalid too. A permitted change of zero or less has no meaning for our limiter. The normalisation of a quaternion fails if its length is zero, and a sampling interval of zero leads to a division by zero. The contract lists these cases with their status and their fallback value.
[guard.6 | normal | -]
What's a suitable fallback value? It depends on the function. For the limiter, it's the last valid output, so the torque remains constant for one step. For a torque controller, it may be zero. The decision belongs to the design and not to the programming, so it has to be made in the contract.
[guard.7 | normal | -]
Not every unusual input is an error. In the attitude filter, an accelerometer sample may fail the gate. It's then simply not used, and the prediction with the gyro is a regular result. The status remains zero. If normal events are reported as errors, the caller soon ignores the real ones.
[guard.8 | normal | -]
How long may a fallback value be used? A single invalid sample has little effect. If the sensor fails permanently, the output remains frozen, and the vehicle flies without control. The function can't decide this. The caller has to count the errors and change to another sensor or to a safe mode.
[guard.9 | key | -]
Check all inputs before they reach a calculation or the state. Comparisons with limits don't detect the value not a number. For every invalid input, the contract states a status, a fallback value and the treatment of the state. The caller reacts to the status.

## wind | 5 · Output limits and integrator windup
[wind.1 | normal | FBS §11.4, p. 11-15]
Every actuator has a limit. If the controller requires more, the output is saturated. The control loop is then open, because a change of the command no longer moves the actuator. The controller doesn't notice this, unless the limit is part of its own calculation.
[wind.2 | normal | FBS §11.4, p. 11-15]
The integral part is a problem in this situation. The error remains large, so the integral continues to grow. When the error finally changes its sign, the integral is so large that the output stays at the limit. A long time passes before it returns to normal values. This effect is called integrator windup.
[wind.3 | normal | -]
The diagram shows a simulation of one axis with our vehicle data. The commanded rate changes from zero to three radians per second, and the torque is limited to eighty millinewton metres. With the simple integral part, the rate exceeds the command by forty-six percent. It takes almost two seconds to settle.
[wind.4 | normal | Caparroz et al. 2026, §3, p. 8]
A common remedy is conditional integration, also called integrator clamping. The integration is switched off when a certain condition is fulfilled. In our controller, there are two conditions. The output is saturated, and the error would drive it further into the saturation. Then the integral keeps its value.
[wind.5 | normal | -]
The second condition is important. If the error has the opposite sign, the integration must continue, because it leads out of the saturation. With this method, the overshoot in our example is less than one percent, and the rate settles after about six tenths of a second. The gains are the same in both cases.
[wind.6 | normal | Caparroz et al. 2026, §3, pp. 7–8]
Other methods exist. In the method called back-calculation, the difference between the unlimited and the limited output is fed back to the integrator, with an additional parameter. Conditional integration needs no additional parameter. For a comparison of two programs, the method must be the same in the model and in the code.
[wind.7 | normal | FBS §11.5, p. 11-20]
The derivative part has a different problem. If it uses the control error, a jump of the command produces a large peak of the output. The usual solution is to apply the derivative only to the measured value. While the command is constant, the result is the same. In the literature this is called setpoint weighting.
[wind.8 | normal | -]
The size of this effect depends on the sampling interval. In our example, a jump of only one tenth of a radian per second takes place within one step of four milliseconds. The derivative part of the error would require one hundred millinewton metres. That's more than the actuator can supply, for a very small command.
[wind.9 | key | FBS §11.4, p. 11-15]
A saturated actuator opens the control loop, and a simple integral part winds up. Conditional integration stops the integral while the error drives the output further into the limit. The derivative acts on the measurement. All of these details are part of the contract.

## float | 6 · Floating-point numbers
[float.1 | normal | Benner & Liu 2026, Table 1.1, p. 3]
C has two common types of real numbers. The type float has a significand of twenty-four bits, which corresponds to about seven decimal digits. The type double has fifty-three bits, or about sixteen digits. Some flight processors calculate quickly only with the smaller type, so the choice has consequences for the software.
[float.2 | normal | -]
Most decimal fractions have no exact binary form. One tenth is stored with a small error in both types. Each operation rounds its result again. The sum of one tenth, two tenths and three tenths depends on the order of the additions, even with double precision. The difference is in the sixteenth digit after the decimal point.
[float.3 | normal | -]
In a single calculation this is unimportant. It becomes important if errors accumulate. A typical example is a clock that adds the sampling interval in every cycle. With the type float and steps of four milliseconds, the clock is twenty-six seconds slow after one hour. After ten hours, it's thirteen minutes slow.
[float.4 | normal | Bagnara et al. 2021b, §1.3, p. 6]
After twenty-eight hours the clock stops completely. The sum is then so large that the added step is smaller than half of the distance to the next number. The result of the addition is equal to the old value. This effect is called absorption. The program continues without any error message.
[float.5 | normal | GAO/IMTEC-92-26, pp. 5–6, 15]
Errors of this kind have had serious consequences. An air defence system counted the time in tenths of a second as an integer. For the conversion into seconds, it was multiplied by one tenth, stored with twenty-four bits. After one hundred hours of operation, the error was about one third of a second.
[float.6 | normal | GAO/IMTEC-92-26, pp. 1, 9, 15]
At the speed of the approaching missile, this corresponds to almost seven hundred metres. In February nineteen ninety-one, the system therefore searched at the wrong place, and twenty-eight soldiers died. The error had been known, and the corrected software arrived one day later. The users had been warned of very long operating times, but the warning contained no number.
[float.7 | normal | -]
The remedy for a clock is an integer. Count the cycles, and convert the difference of two times into seconds only where it's needed. A counter with sixty-four bits doesn't overflow in any mission. A counter with thirty-two bits and steps of one millisecond overflows after fifty days, so this must be considered.
[float.8 | normal | -]
In the contract of this module, all real numbers have the type double. If the target processor requires float, this is a change of the algorithm and not only a change of the type. The tolerances, the filter with its small increments, and all accumulated quantities must then be examined again.
[float.9 | key | -]
Floating-point numbers have a relative accuracy, and each operation rounds. Accumulated quantities are critical, and a large sum can absorb a small increment. Use integers for the time. Test a program for at least as long as it will operate without a restart.

## btb | 7 · Back-to-back tests
[btb.1 | normal | -]
A back-to-back test supplies the same inputs to the model and to the code, and compares the outputs step by step. The C code is compiled into a library, which the test program loads. No expected values have to be calculated by hand. The method finds every difference that the selected inputs make visible.
[btb.2 | normal | Bagnara et al. 2021b, §1, p. 2]
An exact agreement can't be expected. The order of the operations may be different, compilers can rearrange calculations, and mathematical libraries give different last digits. The test therefore needs a tolerance. For the same program with the same inputs on the same computer, however, the results must agree in every bit.
[btb.3 | normal | -]
How large should the tolerance be? It must be larger than the accumulated rounding errors, and smaller than the effect of any real error. Our limiter works with torques of up to fifty millinewton metres. In two thousand steps, the version with double precision agrees with the model in all digits.
[btb.4 | normal | -]
A version in which one variable has the type float differs by up to five nanonewton metres. With a tolerance of ten to the minus twelve newton metres, this error is found. With a tolerance of ten to the minus six, it isn't. Never choose the tolerance after the test, so that the test passes.
[btb.5 | normal | -]
The selection of the inputs is more important than their number. Four groups are necessary. Normal signals, signals that reach the limits, invalid values, and several instances at the same time. For functions with pointers, there's also the case in which input and output share the same array.
[btb.6 | normal | -]
We've inserted four errors into the limiter to examine the test. These are a variable with the type float, a wrong sign at the lower limit, a missing check of the inputs, and a static variable instead of the state structure. Each version compiles without a warning.
[btb.7 | normal | -]
The table shows the result. The normal signals find only the reduced precision. The wrong sign appears only when the limit is reached, the missing check only with invalid values, and the static variable only with two instances. A test with a million normal inputs would have accepted three of the four wrong versions.
[btb.8 | normal | -]
Two further checks don't need the model. The first is repeatability. The same sequence is calculated twice from the same initial state, and the results must agree in every bit. The second is an inspection of the compiled file. It must not contain writable global data, or calls of functions that aren't permitted.
[btb.9 | normal | -]
The method has a limit. The model is the reference, so an error in the model is copied into the code, and the test passes. The back-to-back test shows equivalence and not correctness. The correctness of the model has to be shown separately, with the methods of the two previous lectures.
[btb.10 | key | -]
Compare the code and the model step by step with a tolerance that was justified before. Use normal, saturated and invalid inputs, and several instances. Verify the test with inserted errors. The result is a statement about the equivalence of two programs.

## build | 8 · Compiler and regression
[build.1 | normal | Holzmann P10, p. 5, Rule 10]
The compiler is the first test tool. All warnings should be switched on from the first day, and the code must compile without any warning. If a warning seems to be wrong, the code should be written more clearly. In addition, a static analysis tool should examine the code every day.
[build.2 | normal | Bagnara et al. 2021b, §1, p. 2]
The options of the compiler are part of the program. An optimisation may change the order of floating-point operations and therefore the result. Some compilers have an option that prevents this. The tested options must be the same as those of the flight version. Otherwise, the test examines a different program.
[build.3 | normal | GCC manual, Optimize Options]
One option of the compiler G C C shows how large the effect can be. It's called fast math. It permits the compiler to assume that no value is infinite or not a number. The compiler can then remove the checks for these values, because according to this assumption they're never needed.
[build.4 | normal | -]
We've tested this with a small program that passes the value not a number to the function isfinite. With the normal optimisation, the answer is correct. With fast math, the function reports a finite value. The source code is the same, and there's no warning. The complete protection from section four would have no effect.
[build.5 | normal | Gundy-Burlet 2013, §VI, p. 5]
Tests are only useful if they're repeated. The LADEE project kept its unit tests permanently as a regression suite. After every change, all tests run again, automatically. An error that has been corrected once receives its own test. It then can't return without being noticed.
[build.6 | normal | Gundy-Burlet 2013, §V, pp. 4–5]
The tests on the workstation are followed by tests on the target. In processor-in-the-loop tests, the code runs on a processor similar to that of the spacecraft. They show the timing, the communication and the influence of delays. Hardware-in-the-loop tests use engineering models of the real avionics.
[build.7 | normal | -]
The same inputs and reference values can be used on all levels. If a function passes on the workstation and fails on the target, the cause must be the compiler, the processor or the libraries. This is a great advantage of a fixed set of test vectors. It limits the search to a small area.
[build.8 | key | -]
Compile without warnings, and test with the options of the flight version. Avoid options that change the rules of floating-point arithmetic. Keep all tests as a regression suite, and repeat them on the target processor with the same reference values.

## recap | Summary
[recap.1 | normal | Holzmann P10, pp. 2–4]
Flight code needs bounded memory, bounded execution time and a defined reaction to every input. Arrays of fixed size, loops with an upper limit and the absence of recursion make this verifiable. The state belongs to the caller, and each function returns a status, which must be checked.
[recap.2 | normal | -]
Invalid numbers have to be stopped before they reach the state, and the integral part must not grow in saturation. Real numbers have a limited accuracy, so the time is counted with integers. The back-to-back test compares the code with the model, and its strength depends on the selected inputs.
[recap.3 | normal | -]
In the exercise for this lecture, you implement the functions of the header file in C. You derive the approximation for the normalisation and the transfer function of the integral part. Before you run the automatic check, write your own test vectors for all four groups of inputs.
[recap.4 | key | -]
The next and last lecture of this module is about verification and validation. It connects requirements with tests, and it answers the question of how many simulation runs are needed for a statement about the probability of success.
