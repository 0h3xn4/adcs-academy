# h01.L2 Safety concept and failsafes

## open | Scope and method

[open.1 | normal | -]
This video derives the safety concept for the drone project. It treats a fifty gram quadrotor the way that a space project treats a hazardous subsystem. First the hazards, then the barriers against them, and then the proof that each barrier works.

[open.2 | normal | hardware guide, "Why a small whoop"]
The vehicle is small, and its propellers run inside ducts. That limits the consequences of most failures. Two hazards remain that size doesn't remove. A lithium battery that can burn, and propellers driven by flight software that you've just written.

[open.3 | normal | ECSS-Q-ST-40C Rev.1, §6.4.2.1, p. 38 | pause]
The method follows the European space standard for safety. It asks which single failure can cause harm, and which barriers stop it. The same reasoning applies to the thruster valves of a satellite, to the deployment of its antennas, and to a hot fire test. Practising it on a cheap vehicle is one purpose of this project.

[open.4 | normal | -]
The video covers seven topics. Hazards and their severity, independent barriers, the battery, the propellers, the kill switch, automatic failure responses, and the test area. It ends with the legal framework and a test procedure.

[open.5 | key | -]
After this video, you can list the hazards of the vehicle and rate their severity. You can explain what makes two barriers independent. You can define a failsafe by its trigger, its response and its test. And you can write a procedure for a test session.

## haz | Hazards and severity

[haz.1 | normal | ECSS-Q-ST-40C Rev.1, Table 6-1, p. 37]
A hazard analysis starts with the consequence, not with the component. The European standard distinguishes two safety relevant levels. A critical consequence includes a temporarily disabling injury, or major damage to property. A catastrophic consequence includes the loss of life, and also a permanently disabling injury.

[haz.2 | normal | Crahay et al. 2021, BMJ Case Reports 14(3), e238316]
Is that relevant for a drone? A medical case report from twenty twenty one describes an experienced racing pilot who lost control of his own drone during the landing. The propellers injured his face and one eye, and his vision remained impaired. That was a larger vehicle, but the mechanism is the same.

[haz.3 | normal | University of Florida IFAS, AE560]
Statistics point to a second mechanism. In data from emergency rooms in the United States, about seventy two percent of the drone injuries were lacerations, and the fingers were affected most often.

[haz.4 | question | -]
Fingers aren't in the flight path. In which phase of operation does such an injury typically occur?

[haz.5 | normal | -]
A plausible answer is handling. Somebody connects the battery, corrects a cable, or picks up the vehicle, and a motor starts. For this project, that means that the bench is as relevant as the flight. A safety concept that covers only the flight misses a large part of the exposure.

[haz.6 | normal | -]
So the hazard list has four entries. A cut by a propeller during handling. An impact or an ejected blade during flight, with an eye injury as the worst case. A battery fire during charging, storage or after a crash. And an electrical short circuit with burns.

[haz.7 | key | -]
Rate a hazard by its worst credible consequence. For this vehicle, that's a permanent eye injury and a battery fire. Both can occur on the bench, and not only in flight.

## ind | Independent barriers

[ind.1 | normal | ECSS-Q-ST-40C Rev.1, §6.4.2.1, p. 38]
The standard translates severity into failure tolerance. No single failure, and no single operator error, may have critical or catastrophic consequences. And no combination of two independent failures or errors may have catastrophic consequences.

[ind.2 | normal | ECSS-Q-ST-40C Rev.1, §6.5.2, p. 40]
For functions that must not start inadvertently, it uses the term inhibit. Two independent inhibits are required if the consequence is critical, and three if it's catastrophic.

[ind.3 | normal | CubeSat Design Specification Rev. 14.1, §2.3.7 and §2.3.8, pp. 15-16]
You find the same rule in small satellites. The CubeSat design specification requires at least three independent inhibits against an inadvertent radio transmission, and three against an inadvertent deployment. And it adds a remark that software developers should read twice. A timer isn't considered an independent inhibit.

[ind.4 | question | -]
Why would a timer not count? Under which condition do two inhibits collapse into one?

[ind.5 | normal | ECSS-Q-ST-40C Rev.1, §6.4.2.1, p. 38]
They collapse when they share a cause of failure. A timer and a mode check in the same processor depend on the same clock, the same supply and the same memory. The standard says that failures with a common cause are analysed as a single failure. So the number of barriers on paper is irrelevant. The number of independent causes counts.

[ind.6 | normal | -]
Apply that to this vehicle. The firmware limits the throttle, and the firmware also contains an emergency stop. If the scheduler hangs, both are lost. For the analysis, they're one barrier.

[ind.7 | normal | labs, Module 7, "Safety rules"; labs, Module 10, "Safety rules"]
The project therefore uses three layers with different causes of failure. The first layer is passive. Removed propellers, a stand, a tether, a clear zone and eye protection. The second is the operator with the kill switch. The third is failure detection in the firmware.

[ind.8 | normal | -]
The order is deliberate. The passive layer works without power, without software and without attention. The operator needs attention and time. The firmware is fast, but it's also the item under test. So the weakest evidence belongs to the layer that is easiest to extend with a few lines of code.

[ind.9 | key | -]
Count causes, and not barriers. Two protections in the same firmware are one barrier. Start with passive measures, add the operator, and treat the firmware as the last layer.

## bat | Lithium battery

[bat.1 | normal | -]
The battery stores five hundred and eighty milliampere hours at a nominal three point eight volts. That's two point two watt hours, or about eight kilojoules. The energy itself is moderate. The problem is the rate at which it can be released.

[bat.2 | normal | -]
Take an internal resistance of twenty milliohms as an assumption. A short circuit across the terminals then draws in the order of one hundred and ninety amperes. That's enough to weld a contact, to burn skin, and to heat the cell quickly. So the first measurement on a new assembly is a check for a short circuit between the battery pads, before a battery is connected.

[bat.3 | normal | MIT EHS, "Lithium Battery Safety Guidance", pp. 8–9]
Inside the cell, the relevant failure is thermal runaway. Above a certain temperature, exothermic reactions start. They heat the cell, and the higher temperature accelerates the reactions. The result is venting, smoke or fire, and it can't be stopped by disconnecting the load.

[bat.4 | normal | MIT EHS, "Lithium Battery Safety Guidance", pp. 5, 6, 8]
Three initiators matter here. Overcharge, an external or internal short circuit, and mechanical damage. Mechanical damage has a latency that is easy to underestimate. A cell that looks intact after a crash can still fail hours or even days later.

[bat.5 | question | -]
Which operational rule follows from such a latency?

[bat.6 | normal | MIT EHS, "Lithium Battery Safety Guidance", p. 5]
Quarantine. After a hard impact, the cell goes to a place where a fire does no damage, and it's observed there. A swollen cell is a failed cell. It isn't charged again, it isn't punctured, and it isn't used for bench tests either.

[bat.7 | normal | MIT EHS, "Lithium Battery Safety Guidance", p. 6; labs, Module 7, "Safety rules"]
Charging is the phase with the highest exposure, because energy flows into the cell while nobody looks at it. The controls are simple. Charge in a safety bag on a surface that can't burn, keep combustible material away, and stay present.

[bat.8 | normal | buying guide, "Before you order", point 8; MIT EHS, "Lithium Battery Safety Guidance", p. 6]
The charger setting is a configuration item. These cells are a high voltage type with an end of charge voltage of four point three five volts. A standard lithium polymer cell ends at four point two. The wrong setting overcharges a standard cell by one hundred and fifty millivolts, and overcharge is one of the three initiators. So check the setting before each charge.

[bat.9 | normal | MIT EHS, "Lithium Battery Safety Guidance", p. 7]
Cells aren't stored full. About three point eight volts is a common storage level, and it reduces both ageing and the energy that is available in a failure. Protect the contacts against metal parts.

[bat.10 | normal | MIT EHS, "Lithium Battery Safety Guidance", p. 11]
Disposal belongs to the concept as well. Batteries go to a collection point, and a damaged cell is declared as damaged, because it's handled as hazardous waste.

[bat.11 | key | MIT EHS, "Lithium Battery Safety Guidance", pp. 5–7]
The initiators are overcharge, short circuit and mechanical damage. The controls are the correct charger setting, supervised charging on a fireproof surface, storage at a partial charge, and quarantine after an impact.

## prop | Propellers

[prop.1 | normal | -]
The propeller has a diameter of forty five millimetres. At an assumed speed of forty thousand revolutions per minute, the blade tip moves at ninety four metres per second, or about three hundred and forty kilometres per hour. The mass of a blade is small, but at this speed it cuts, and a broken piece leaves the duct as a projectile.

[prop.2 | normal | hardware guide, "Test stands before free flight"; Betaflight docs, "Motors Tab"]
The strongest control is elimination. On the bench, the propellers are removed before a battery is connected. The manual of Betaflight, a widely used open flight software, gives the same instruction for motor tests.

[prop.3 | normal | ECSS-Q-ST-40C Rev.1, §6.3.3, p. 31]
Elimination has the first priority in the standard as well. Only what can't be eliminated is minimised, and only what remains is controlled. Many projects invert this order. They start with a software limit, because it costs nothing.

[prop.4 | question | -]
What does the removal of the propellers do to the fault analysis of the firmware on the bench?

[prop.5 | normal | -]
It makes the analysis unnecessary for this hazard. An uninitialised variable, a wrong timer channel or a stack overflow may command full throttle on all four motors. Without propellers, the consequence is noise. You don't have to prove that the firmware is correct in order to work next to it.

[prop.6 | normal | labs, Module 7, "Stage 0"]
The removal has a cost in test coverage. A bench test without propellers verifies the motor number and the direction of rotation. It can't verify that the right propeller sits on the right motor. This gap is closed by an inspection when the propellers are mounted, and the inspection is a line in the procedure.

[prop.7 | normal | hardware guide, "Test stands before free flight"; labs, Module 7, "Safety rules"]
Propellers are mounted only when the vehicle is constrained, on the hinge stand, on the ball joint, or on the tether. During the first powered tests, the firmware also limits the throttle, for example to thirty percent of full thrust.

[prop.8 | normal | hardware guide, "Rules and safety"; Crahay et al. 2021, BMJ Case Reports 14(3), e238316]
Whenever propellers are mounted, everybody in the room wears eye protection. This addresses the consequence with the highest severity, the permanent eye injury. The authors of the case report recommend helmets or safety goggles for pilots and for persons nearby.

[prop.9 | key | -]
On the bench, the hazard is eliminated by removing the propellers. With propellers, the vehicle is constrained, the throttle is limited, and everybody wears eye protection.

## kill | Kill switch

[kill.1 | normal | PX4 Guide, "Safety Configuration", Kill Switch]
The kill switch stops all motor outputs immediately. It's worth stating what that means in flight. The documentation of the autopilot P X four is explicit. If the vehicle is flying, it will start to fall.

[kill.2 | normal | -]
From a height of one point two metres, the fall lasts half a second, and the vehicle reaches the floor at just under five metres per second. The impact energy is about zero point six joules. Over a soft surface, that's an acceptable outcome for the vehicle, and it's far better than an uncontrolled flight towards a person.

[kill.3 | plain | -]
So the decision rule is asymmetric. An unnecessary activation costs a propeller. An activation that comes too late can cost an eye. When in doubt, activate.

[kill.4 | normal | labs, Module 7, "Safety rules"]
A protective function that isn't tested has no known state. At the start of every session, with the propellers removed, the motors are armed and the switch is activated. All four motors must stop at once. If one doesn't, the session ends there.

[kill.5 | question | -]
The test passed yesterday, and the hardware wasn't touched. Is a new test justified?

[kill.6 | normal | -]
Yes, because the statement that nothing was touched can't be verified. The firmware may have been rebuilt. The battery of the transmitter may be low. The receiver may have lost its binding. The test takes one minute, and it covers the complete path from the switch to the motor, including all the changes that nobody remembers.

[kill.7 | normal | labs, Module 10, "Safety rules"]
In the later labs, the role is assigned. One person holds the transmitter and has no other task. This is the safety pilot. The same separation exists in test operations, where the person who can stop the test doesn't analyse the data at the same time.

[kill.8 | normal | -]
There's one limitation that no procedure removes. An operator needs a good part of a second to perceive, to decide and to act. Suppose that a fault accelerates the vehicle at one hundred radians per second squared. It has then rotated by ninety degrees in less than two tenths of a second. The operator can't be the protection against such a fault.

[kill.9 | key | PX4 Guide, "Safety Configuration", Kill Switch]
The kill switch removes the energy, and the vehicle falls. It's tested at the start of every session, it's assigned to one person, and it's too slow for faults in the attitude loop.

## fdir | Failure detection and response

[fdir.1 | normal | PX4 Guide, "Safety Configuration", Failsafes]
Faults that are faster than the operator need an automatic response. In drones, it's called a failsafe. In spacecraft, the corresponding function is called failure detection, isolation and recovery. The structure is the same. There's a trigger that can be measured, and a defined response.

[fdir.2 | normal | labs, Module 7, "Safety rules"]
On the test stand, the list is short. Loss of the radio link, a fault of the estimator, or a tilt beyond a limit. The response is identical in all three cases. The motors are switched off, because the stand carries the vehicle and the unpowered state is safe.

[fdir.3 | question | labs, Module 10, "Safety rules"]
In free flight, the vehicle hovers at one metre, and the radio link is lost. Is switching off still the safe state?

[fdir.4 | normal | labs, Module 10, "Safety rules"]
No. The safe state depends on the mode. In flight, switching off converts a loss of communication into a crash. So the failures are divided into two classes. If control is lost, or if the pilot demands it, the motors are switched off. For all other faults, the vehicle keeps its attitude, reduces the thrust slightly, and descends.

[fdir.5 | normal | -]
Satellites show the same dependence. After a failure, a satellite normally enters a safe mode that keeps the solar arrays towards the Sun and the receiver on. Switching everything off would remove the ability to recover. During a landing burn, however, there's no safe mode at all, and the design must continue through the failure.

[fdir.6 | normal | labs, Module 9, "Safety rules"; labs, Module 10, "Safety rules"]
The second class has three triggers in the labs. No new range measurement for one hundred milliseconds. A height above a ceiling, for example one point five metres. And loss of the radio link. Each trigger has a threshold and a time, and both are design decisions. A short time reacts to a single lost sample, and a long time lets the error grow.

[fdir.7 | normal | -]
You can estimate the upper limit of such a time. Without a height measurement, an acceleration error of half a metre per second squared produces a position error of two and a half millimetres after one hundred milliseconds. After one second, it's twenty five centimetres. So the interval is chosen where the prediction is still trustworthy.

[fdir.8 | normal | labs, Module 9, "Safety rules"]
One response is counterintuitive. If the descent is too fast, the thrust must increase. Developers who implement a general rule, such as reduce power on any violation, make this failure worse. So a response is derived for each trigger, from the dynamics, and not from a general rule.

[fdir.9 | normal | labs, Module 10, "Safety rules"]
The verification happens on the bench, without propellers. Cover the range sensor. Switch off the transmitter. Tilt the vehicle beyond the limit. In each case, record the motor commands and compare them with the expected response. This is fault injection, and it's the only evidence that a failsafe exists.

[fdir.10 | key | labs, Module 10, "Safety rules"]
A failsafe consists of a trigger, a threshold, a time and a response. The safe state depends on the mode. Loss of control switches the motors off, and all other faults lead to a controlled descent. Each case is verified by fault injection.

## area | Test area and tether

[area.1 | normal | labs, Module 9, "Safety rules"]
The test area is part of the passive layer. The labs require a clear area of at least three by three metres, indoors, with a soft surface. Nobody stays within the radius of the tether.

[area.2 | normal | hardware guide, "Test stands before free flight"]
The tether is a thin line to a heavy object. For fifty grams, that's sufficient. It defines a hemisphere that the vehicle can't leave, whatever the software commands. That makes it a barrier that is independent of power, firmware and operator.

[area.3 | question | -]
Which quantities determine the length of the tether?

[area.4 | normal | -]
The distance to persons, to walls and to the ceiling, minus the size of the vehicle and a margin. With a tether of one metre, a keep out radius of one and a half metres is reasonable. Remember the vertical direction. A stuck throttle drives the vehicle upwards, not sideways.

[area.5 | normal | ST VL53L0X datasheet, DS11555, §6.2, Table 12, p. 22]
The floor also belongs to the measurement system. The range sensor evaluates the reflected light. For a white target indoors, the manufacturer specifies a typical range of two metres, and a minimum of one metre twenty. For a grey target with a reflectance of seventeen percent, the typical value drops to eighty centimetres.

[area.6 | normal | -]
The planned hover height is also eighty centimetres. On a dark surface, the vehicle would operate at the limit of its range sensor, and the loss of the measurement would trigger the failsafe. So the choice of the floor covering is a requirement with a number, and not a question of taste.

[area.7 | normal | -]
The optical flow sensor adds a second requirement. It needs a visible texture. A light surface with a pattern satisfies both sensors. You verify it in the lab for Module nine, before the first flight.

[area.8 | normal | labs, Module 9, "Safety rules"]
The last rule concerns the configuration. Only one change is made per flight. If two parameters change at once, a different behaviour can't be attributed to either of them, and the flight produces no usable result.

[area.9 | key | -]
A clear area of three by three metres, a tether that is shorter than the distance to persons, walls and ceiling, a light and textured floor, and one change per flight.

## law | Legal framework

[law.1 | normal | hardware guide, "Rules and safety"]
The flights of this project take place indoors and on a tether. The legal framework becomes relevant when you leave this configuration. This chapter describes the state of December twenty twenty six for Germany. It isn't legal advice.

[law.2 | normal | LBA, "UAS-Betreiberregistrierung"]
In Germany, the operator must register with the aviation authority from a take off mass of two hundred and fifty grams. Below this mass, registration is required if the drone carries a sensor that can record personal data. This vehicle has a mass of fifty grams.

[law.3 | question | -]
The optical flow sensor contains a small camera. Is it a sensor that can record personal data?

[law.4 | normal | buying guide, "Rules in Germany"; LBA, "UAS-Betreiberregistrierung"]
The sensor sees a small patch of the ground, and it outputs a displacement and not an image. It's reasonable to conclude that the rule doesn't apply. But the page of the authority doesn't treat this case, so clarify it with the authority before you fly outdoors.

[law.5 | normal | § 43 (2) LuftVG; buying guide, "Rules in Germany"]
Liability insurance is mandatory. The German aviation act requires it from the keeper of an aircraft, and the paragraph contains no lower limit for the mass. So it also covers a drone of fifty grams. Some private liability policies include drones, and others exclude them.

[law.6 | normal | EASA FAQ, "I build my own drones"]
For privately built drones, the European rules define a category with low requirements, the subcategory A one. It applies below two hundred and fifty grams, and only if the maximum speed is below nineteen metres per second. As the manufacturer, you have to know this speed.

[law.7 | normal | Transpordiamet (Estonian Transport Administration), drone FAQ; buying guide, "Rules in Germany"]
For indoor flights, the situation is less documented. The Estonian authority states that the European drone rules don't cover flights inside buildings. For Germany, we didn't find an equally clear statement. That point is open, and the buying guide marks it as not verified.

[law.8 | key | -]
Liability insurance has no lower mass limit in Germany. Registration starts at two hundred and fifty grams, or with a sensor for personal data. Rules change, so read the official pages again before an outdoor flight.

## proc | Test procedure

[proc.1 | normal | -]
All of these controls become effective only through a procedure. A procedure is a short document with steps, expected results and stop criteria. It's written before the session, and it's followed during the session.

[proc.2 | normal | -]
The first block is the inspection. The area is clear, and the tether is fixed. The battery is flat, without swelling and without marks. The eye protection is worn. The firmware version is recorded, so that each log can be assigned to a build.

[proc.3 | normal | labs, Module 7, "Safety rules"]
The second block is the function test without propellers. Arm, observe all four motors, activate the kill switch, and confirm that all four stop. Then disconnect the battery. Only now are the propellers mounted.

[proc.4 | normal | labs, Module 7, "Stage 0"]
The third block is the inspection of the propellers. For each motor, compare the type of the propeller with the direction of rotation. This is the check that no test without propellers can replace.

[proc.5 | normal | labs, Module 10, "Safety rules"]
The fourth block is the prediction. Write down what you expect, with numbers. For example, a climb to eighty centimetres and a hover for thirty seconds. A deviation from the prediction is a stop criterion, and not an occasion for observation.

[proc.6 | question | -]
Which step belongs after the landing, and is omitted most often?

[proc.7 | normal | -]
Disconnect the battery. While it's connected, the vehicle is energised, and every hazard of the bench is present, now with propellers mounted. After that, check the temperature of the cell, let it cool down before charging, and save the log.

[proc.8 | plain | -]
Keep the procedure to one page. If a step is skipped twice, either the step is unnecessary, or the procedure isn't followed. Both cases require a decision, and not a silent exception.

[proc.9 | key | -]
Inspection, function test without propellers, propeller check, prediction, flight, battery disconnected, log saved. Any deviation from the prediction stops the session.

## recap | Summary

[recap.1 | normal | -]
Let's summarise. The hazards of this vehicle are cuts, eye injuries, and a battery fire. The severity determines the number of barriers, and only barriers with different causes of failure count.

[recap.2 | normal | -]
The battery is controlled by the charger setting, by supervision and by quarantine. The propellers are removed on the bench. With propellers, the vehicle is constrained, and everybody wears eye protection.

[recap.3 | normal | -]
The kill switch makes the vehicle fall, and it's tested in every session. Failsafes handle the faults that are too fast for the operator, and their response depends on the mode.

[recap.4 | plain | -]
As preparation for the lab of Module seven, write your own hazard table. For each hazard, note the severity, the barriers, the common causes, and the test that proves each barrier. Then derive your one page procedure from this table.

[recap.5 | plain | -]
The next video starts the practical work with the inertial measurement unit. It covers the serial interface, the data ready interrupt, and the time stamps on which every later estimate depends. No propellers are involved.
