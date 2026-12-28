# h01.L2 Safety concept and failsafes

## open | Introduction

[open.1 | normal | -]
This video derives the safety concept for the drone project. It treats a fifty gram quadrotor in the way that a space project treats a hazardous subsystem. The hazards come first, then the barriers against them, and then the proof that each barrier works.

[open.2 | normal | hardware guide, "Why a small whoop"]
The vehicle is small, and its propellers run inside ducts, which limits the consequences of most failures. Two hazards remain that size doesn't remove. One is a lithium battery that can burn. The other one is a set of propellers that are driven by flight software under development.

[open.3 | normal | ECSS-Q-ST-40C Rev.1, §6.4.2.1, p. 38]
The method follows the European space standard for safety. It asks which single failure can cause harm, and which barriers stop it. The same reasoning applies to the thruster valves of a satellite, to the deployment of its antennas, and to a hot fire test. To practise it on a low cost vehicle is one purpose of this project.

[open.4 | normal | - | pause]
We assume that you know the architecture from the first video. The content is a method and an example for this vehicle. It doesn't replace the instructions of the manufacturers, and it isn't a certification.

[open.5 | normal | - | pause]
The video has nine sections. They cover the hazards and their severity, independent barriers, the battery, the propellers, the kill switch, automatic failure responses, and the test area. The last two sections treat the legal framework in Germany and the test procedure.

[open.6 | key | -]
After this video, you can list the hazards of the vehicle and rate their severity, explain what makes two barriers independent, define a failsafe by its trigger, its response and its test, and write a procedure for a test session.

## haz | 1 · Hazards and severity

[haz.1 | normal | ECSS-Q-ST-40C Rev.1, Table 6-1, p. 37]
A hazard analysis starts with the consequence, and not with the component. The European standard distinguishes two safety relevant levels. A critical consequence includes a temporarily disabling injury, or major damage to property. A catastrophic consequence includes the loss of life, and also a permanently disabling injury.

[haz.2 | normal | Crahay et al. 2021, BMJ Case Reports 14(3), e238316]
Small drones can reach the higher level. A medical case report from twenty twenty one describes an experienced racing pilot who lost control of his own drone during the landing. The propellers injured his face and one eye, and his vision remained impaired. That vehicle was larger than ours, but the mechanism is the same.

[haz.3 | normal | University of Florida IFAS, AE560]
Statistics point to a second mechanism. In data from emergency rooms in the United States, about seventy two percent of the drone injuries were lacerations, and the fingers were affected most often.

[haz.4 | normal | -]
Fingers aren't in the flight path, so handling is a plausible cause. Somebody connects the battery, corrects a cable or picks up the vehicle, and a motor starts. For this project, the bench is therefore as relevant as the flight. A safety concept that covers only the flight misses a large part of the exposure.

[haz.5 | normal | -]
The hazard list has four entries. The first is a cut by a propeller during handling. The second is an impact or an ejected blade during flight, with an eye injury as the worst case. The third is a battery fire during charging, storage or after a crash. The fourth is an electrical short circuit with burns.

[haz.6 | key | -]
Rate a hazard by its worst credible consequence. For this vehicle, that's a permanent eye injury and a battery fire. Both can occur on the bench, and not only in flight.

## ind | 2 · Independent barriers

[ind.1 | normal | ECSS-Q-ST-40C Rev.1, §6.4.2.1, p. 38]
The standard translates severity into failure tolerance. No single failure, and no single operator error, may have critical or catastrophic consequences. In addition, no combination of two independent failures or errors may have catastrophic consequences.

[ind.2 | normal | ECSS-Q-ST-40C Rev.1, §6.5.2, p. 40]
For functions that must not start inadvertently, it uses the term inhibit. Two independent inhibits are required if the consequence is critical, and three if it's catastrophic.

[ind.3 | normal | CubeSat Design Specification Rev. 14.1, §2.3.7 and §2.3.8, pp. 15-16]
Small satellites follow the same rule. The CubeSat design specification requires at least three independent inhibits against an inadvertent radio transmission, and three against an inadvertent deployment. It adds a remark that is relevant for software developers. A timer isn't considered an independent inhibit.

[ind.4 | normal | ECSS-Q-ST-40C Rev.1, §6.4.2.1, p. 38]
Two inhibits collapse into one when they share a cause of failure. A timer and a mode check in the same processor depend on the same clock, the same supply and the same memory. The standard requires that failures with a common cause are analysed as a single failure. The relevant quantity is therefore the number of independent causes, and not the number of barriers on paper.

[ind.5 | normal | -]
The rule applies directly to this vehicle. The firmware limits the throttle, and the same firmware contains an emergency stop. If the scheduler hangs, both are lost. For the analysis, they are one barrier.

[ind.6 | normal | labs, Module 7, "Safety rules"; labs, Module 10, "Safety rules"]
The project therefore uses three layers with different causes of failure. The first layer is passive, and it consists of removed propellers, a stand, a tether, a clear zone and eye protection. The second layer is the operator with the kill switch. The third layer is failure detection in the firmware.

[ind.7 | normal | -]
The order is deliberate. The passive layer works without power, without software and without attention. The operator needs attention and time. The firmware is fast, but it's also the item under test, so it can't be the evidence for its own safety.

[ind.8 | key | -]
The analysis counts causes, and not barriers. Two protections in the same firmware are one barrier. Start with passive measures, add the operator, and treat the firmware as the last layer.

## bat | 3 · Lithium battery

[bat.1 | normal | -]
The battery stores five hundred and eighty milliampere hours at a nominal three point eight volts. That's two point two watt hours, or about eight kilojoules. The energy itself is moderate. The hazard comes from the rate at which it can be released.

[bat.2 | normal | -]
For an estimate, we assume an internal resistance of twenty milliohms. A short circuit across the terminals then draws in the order of one hundred and ninety amperes. That's enough to weld a contact, to burn skin, and to heat the cell quickly. The first measurement on a new assembly is therefore a check for a short circuit between the battery pads, before a battery is connected.

[bat.3 | normal | MIT EHS, "Lithium Battery Safety Guidance", pp. 8–9]
Inside the cell, the relevant failure is thermal runaway. Above a certain temperature, exothermic reactions start and heat the cell, and the higher temperature accelerates the reactions. The result is venting, smoke or fire. It can't be stopped by disconnecting the load.

[bat.4 | normal | MIT EHS, "Lithium Battery Safety Guidance", pp. 5, 6, 8]
Three initiators are relevant here. They are overcharge, an external or internal short circuit, and mechanical damage. Mechanical damage has a latency that is easy to underestimate. A cell that looks intact after a crash can still fail hours or even days later.

[bat.5 | normal | MIT EHS, "Lithium Battery Safety Guidance", p. 5]
The operational rule that follows is quarantine. After a hard impact, the cell goes to a place where a fire does no damage, and it's observed there. A swollen cell is a failed cell. It isn't charged again, it isn't punctured, and it isn't used for bench tests either.

[bat.6 | normal | MIT EHS, "Lithium Battery Safety Guidance", p. 6; labs, Module 7, "Safety rules"]
Charging is the phase with the highest exposure, because energy flows into the cell, often without supervision. The controls are simple. Charge in a safety bag on a surface that can't burn, keep combustible material away, and stay present.

[bat.7 | normal | buying guide, "Before you order", point 8; MIT EHS, "Lithium Battery Safety Guidance", p. 6]
The charger setting is a configuration item. These cells are a high voltage type with an end of charge voltage of four point three five volts, and a standard lithium polymer cell ends at four point two. The wrong setting overcharges a standard cell by one hundred and fifty millivolts, and overcharge is one of the three initiators. The setting is checked before each charge.

[bat.8 | normal | MIT EHS, "Lithium Battery Safety Guidance", p. 7]
Cells aren't stored full. About three point eight volts is a common storage level, and it reduces both ageing and the energy that is available in a failure. Protect the contacts against metal parts.

[bat.9 | normal | MIT EHS, "Lithium Battery Safety Guidance", p. 11]
Disposal is part of the concept as well. Batteries go to a collection point, and a damaged cell is declared as damaged, because it's handled as hazardous waste.

[bat.10 | key | MIT EHS, "Lithium Battery Safety Guidance", pp. 5–7]
The initiators are overcharge, short circuit and mechanical damage. The controls are the correct charger setting, supervised charging on a fireproof surface, storage at a partial charge, and quarantine after an impact.

## prop | 4 · Propellers

[prop.1 | normal | -]
The propeller has a diameter of forty five millimetres. At an assumed speed of forty thousand revolutions per minute, the blade tip moves at ninety four metres per second, or about three hundred and forty kilometres per hour. The mass of a blade is small, but at this speed it cuts, and a broken piece leaves the duct as a projectile.

[prop.2 | normal | hardware guide, "Test stands before free flight"; Betaflight docs, "Motors Tab"]
The strongest control is elimination. On the bench, the propellers are removed before a battery is connected. The manual of Betaflight, a widely used open flight software, gives the same instruction for motor tests.

[prop.3 | normal | ECSS-Q-ST-40C Rev.1, §6.3.3, p. 31]
Elimination has the first priority in the standard as well. Only what can't be eliminated is minimised, and only what remains is controlled. A concept that starts with a software limit inverts this order.

[prop.4 | normal | -]
The removal also simplifies the fault analysis of the firmware on the bench. An uninitialised variable, a wrong timer channel or a stack overflow may command full throttle on all four motors. Without propellers, the consequence is noise. The correctness of the firmware doesn't have to be proven before somebody works next to it.

[prop.5 | normal | labs, Module 7, "Stage 0"]
The price is a reduced test coverage. A bench test without propellers verifies the motor number and the direction of rotation. It can't verify that the right propeller sits on the right motor. This gap is closed by an inspection when the propellers are mounted, and the inspection is a line in the procedure.

[prop.6 | normal | hardware guide, "Test stands before free flight"; labs, Module 7, "Safety rules"]
Propellers are mounted only when the vehicle is constrained, on the hinge stand, on the ball joint, or on the tether. During the first powered tests, the firmware also limits the throttle, for example to thirty percent of full thrust.

[prop.7 | normal | hardware guide, "Rules and safety"; Crahay et al. 2021, BMJ Case Reports 14(3), e238316]
Whenever propellers are mounted, everybody in the room wears eye protection. This addresses the consequence with the highest severity, the permanent eye injury. The authors of the case report recommend helmets or safety goggles for pilots and for persons nearby.

[prop.8 | key | -]
On the bench, the hazard is eliminated by removing the propellers. With propellers, the vehicle is constrained, the throttle is limited, and everybody wears eye protection.

## kill | 5 · Kill switch

[kill.1 | normal | PX4 Guide, "Safety Configuration", Kill Switch]
The kill switch stops all motor outputs immediately. Its effect in flight has to be stated explicitly, as the documentation of the autopilot P X four does. If the vehicle is flying, it will start to fall.

[kill.2 | normal | -]
From a height of one point two metres, the fall lasts half a second, and the vehicle reaches the floor at just under five metres per second. The impact energy is about zero point six joules. Over a soft surface, that's an acceptable outcome for the vehicle, and it's far better than an uncontrolled flight towards a person.

[kill.3 | plain | -]
The decision rule is therefore asymmetric. An unnecessary activation costs a propeller. An activation that comes too late can cost an eye. In case of doubt, the switch is activated.

[kill.4 | normal | labs, Module 7, "Safety rules"]
A protective function that isn't tested has no known state. At the start of every session, with the propellers removed, the motors are armed and the switch is activated. All four motors must stop at once. If one of them doesn't, the session ends there.

[kill.5 | normal | -]
The test is repeated even if it passed on the day before, because the statement that nothing was changed can't be verified. The firmware may have been rebuilt, the battery of the transmitter may be low, or the receiver may have lost its binding. The test takes one minute, and it covers the complete path from the switch to the motor.

[kill.6 | normal | labs, Module 10, "Safety rules"]
In the later labs, the role is assigned. One person holds the transmitter and has no other task. This is the safety pilot. The same separation exists in test operations, where the person who can stop the test doesn't analyse the data at the same time.

[kill.7 | normal | -]
One limitation can't be removed by a procedure. An operator needs a good part of a second to perceive, to decide and to act. If a fault accelerates the vehicle at one hundred radians per second squared, it has rotated by ninety degrees in less than two tenths of a second. The operator can't be the protection against such a fault.

[kill.8 | key | PX4 Guide, "Safety Configuration", Kill Switch]
The kill switch removes the energy, and the vehicle falls. It's tested at the start of every session, it's assigned to one person, and it's too slow for faults in the attitude loop.

## fdir | 6 · Failure detection and response

[fdir.1 | normal | PX4 Guide, "Safety Configuration", Failsafes]
Faults that are faster than the operator need an automatic response. In drones, it's called a failsafe. In spacecraft, the corresponding function is called failure detection, isolation and recovery. Both consist of a trigger that can be measured and a defined response.

[fdir.2 | normal | labs, Module 7, "Safety rules"]
On the test stand, the list is short. The triggers are the loss of the radio link, a fault of the estimator, and a tilt beyond a limit. The response is identical in all three cases. The motors are switched off, because the stand carries the vehicle and the unpowered state is safe.

[fdir.3 | normal | labs, Module 10, "Safety rules"]
In free flight, the safe state is a different one. If the radio link is lost at a height of one metre, switching off converts a loss of communication into a crash. The failures are therefore divided into two classes. If control is lost, or if the pilot demands it, the motors are switched off. For all other faults, the vehicle keeps its attitude, reduces the thrust slightly, and descends.

[fdir.4 | normal | -]
Satellites show the same dependence on the mode. After a failure, a satellite normally enters a safe mode that keeps the solar arrays towards the Sun and the receiver on. Switching everything off would remove the ability to recover. During a landing burn, however, no safe mode exists, and the design must continue through the failure.

[fdir.5 | normal | labs, Module 9, "Safety rules"; labs, Module 10, "Safety rules"]
The second class has three triggers in the labs. These are no new range measurement for one hundred milliseconds, a height above a ceiling, for example one point five metres, and the loss of the radio link. Each trigger has a threshold and a time, and both are design decisions. A short time reacts to a single lost sample, and a long time lets the error grow.

[fdir.6 | normal | -]
An upper limit of such a time can be estimated. Without a height measurement, an acceleration error of half a metre per second squared produces a position error of two and a half millimetres after one hundred milliseconds. After one second, it's twenty five centimetres. The interval is chosen where the prediction is still trustworthy.

[fdir.7 | normal | labs, Module 9, "Safety rules"]
One response is counterintuitive. If the descent is too fast, the thrust must increase. A general rule, such as a reduction of power on any violation, makes this failure worse. The response is therefore derived for each trigger from the dynamics.

[fdir.8 | normal | labs, Module 10, "Safety rules"]
The verification takes place on the bench, without propellers. Cover the range sensor, switch off the transmitter, and tilt the vehicle beyond the limit. In each case, record the motor commands and compare them with the expected response. This is fault injection, and it's the only evidence that a failsafe works.

[fdir.9 | key | labs, Module 10, "Safety rules"]
A failsafe consists of a trigger, a threshold, a time and a response. The safe state depends on the mode. Loss of control switches the motors off, and all other faults lead to a controlled descent. Each case is verified by fault injection.

## area | 7 · Test area and tether

[area.1 | normal | labs, Module 9, "Safety rules"]
The test area is part of the passive layer. The labs require a clear area of at least three by three metres, indoors, with a soft surface. Nobody stays within the radius of the tether.

[area.2 | normal | hardware guide, "Test stands before free flight"]
The tether is a thin line to a heavy object. For fifty grams, that's sufficient. It defines a hemisphere that the vehicle can't leave, whatever the software commands. It's therefore a barrier that is independent of power, firmware and operator.

[area.3 | normal | -]
The length of the tether follows from the distance to persons, to walls and to the ceiling, minus the size of the vehicle and a margin. With a tether of one metre, a keep out radius of one and a half metres is reasonable. The vertical direction must be included, because a stuck throttle drives the vehicle upwards, and not sideways.

[area.4 | normal | ST VL53L0X datasheet, DS11555, §6.2, Table 12, p. 22]
The floor also belongs to the measurement system. The range sensor evaluates the reflected light. For a white target indoors, the manufacturer specifies a typical range of two metres, and a minimum of one metre twenty. For a grey target with a reflectance of seventeen percent, the typical value drops to eighty centimetres.

[area.5 | normal | -]
The planned hover height is also eighty centimetres. On a dark surface, the vehicle would operate at the limit of its range sensor, and the loss of the measurement would trigger the failsafe. The floor covering is therefore a requirement with a number.

[area.6 | normal | -]
The optical flow sensor adds a second requirement, which is a visible texture. A light surface with a pattern satisfies both sensors. It's verified in the lab for Module nine, before the first flight.

[area.7 | normal | labs, Module 9, "Safety rules"]
The last rule concerns the configuration. Only one change is made per flight. If two parameters change at once, a different behaviour can't be attributed to either of them, and the flight produces no usable result.

[area.8 | key | -]
The test area needs a clear space of three by three metres, a tether that is shorter than the distance to persons, walls and ceiling, and a light and textured floor. Only one change is made per flight.

## law | 8 · Legal framework

[law.1 | normal | hardware guide, "Rules and safety"]
The flights of this project take place indoors and on a tether. The legal framework becomes relevant when you leave this configuration. This section describes the state of December twenty twenty six for Germany. It isn't legal advice.

[law.2 | normal | LBA, "UAS-Betreiberregistrierung"]
In Germany, the operator must register with the aviation authority from a take off mass of two hundred and fifty grams. Below this mass, registration is required if the drone carries a sensor that can record personal data. This vehicle has a mass of fifty grams.

[law.3 | normal | buying guide, "Rules in Germany"; LBA, "UAS-Betreiberregistrierung"]
The optical flow sensor contains a small camera, so the question arises whether it can record personal data. It sees a small patch of the ground, and it outputs a displacement and not an image. It's reasonable to conclude that the rule doesn't apply. The page of the authority doesn't treat this case, so clarify it with the authority before you fly outdoors.

[law.4 | normal | § 43 (2) LuftVG; buying guide, "Rules in Germany"]
Liability insurance is mandatory. The German aviation act requires it from the keeper of an aircraft, and the paragraph contains no lower limit for the mass. So it also covers a drone of fifty grams. Some private liability policies include drones, and others exclude them.

[law.5 | normal | EASA FAQ, "I build my own drones"]
For privately built drones, the European rules define a category with low requirements, the subcategory A one. It applies below two hundred and fifty grams, and only if the maximum speed is below nineteen metres per second. As the manufacturer, you have to know this speed.

[law.6 | normal | Transpordiamet (Estonian Transport Administration), drone FAQ; buying guide, "Rules in Germany"]
For indoor flights, the situation is less documented. The Estonian authority states that the European drone rules don't cover flights inside buildings. For Germany, we didn't find an equally clear statement. That point is open, and the buying guide marks it as not verified.

[law.7 | key | -]
Liability insurance has no lower mass limit in Germany. Registration starts at two hundred and fifty grams, or with a sensor for personal data. Rules change, so read the official pages again before an outdoor flight.

## proc | 9 · Test procedure

[proc.1 | normal | -]
All of these controls become effective only through a procedure. A procedure is a short document with steps, expected results and stop criteria. It's written before the session, and it's followed during the session.

[proc.2 | normal | -]
The first block is the inspection. The area is clear, and the tether is fixed. The battery is flat, without swelling and without marks. The eye protection is worn. The firmware version is recorded, so that each log can be assigned to a build.

[proc.3 | normal | labs, Module 7, "Safety rules"]
The second block is the function test without propellers. Arm the vehicle, observe all four motors, activate the kill switch, and confirm that all four stop. Then disconnect the battery. The propellers are mounted only after this step.

[proc.4 | normal | labs, Module 7, "Stage 0"]
The third block is the inspection of the propellers. For each motor, compare the type of the propeller with the direction of rotation. This is the check that no test without propellers can replace.

[proc.5 | normal | labs, Module 10, "Safety rules"]
The fourth block is the prediction. The expected behaviour is written down with numbers, for example a climb to eighty centimetres and a hover for thirty seconds. A deviation from the prediction is a stop criterion, and not an occasion for observation.

[proc.6 | normal | -]
The last block follows the landing, and it's often omitted. Disconnect the battery. While it's connected, the vehicle is energised, and every hazard of the bench is present, now with propellers mounted. After that, check the temperature of the cell, wait until it has reached room temperature before charging, and save the log.

[proc.7 | plain | -]
Keep the procedure to one page. If a step is skipped twice, either the step is unnecessary, or the procedure isn't followed. Both cases require a decision, and not a silent exception.

[proc.8 | key | -]
The procedure contains the inspection, the function test without propellers, the propeller check, the prediction, the flight, the disconnected battery and the saved log. Any deviation from the prediction stops the session.

## recap | Summary

[recap.1 | normal | -]
The hazards of this vehicle are cuts, eye injuries, and a battery fire. The severity determines the number of barriers, and only barriers with different causes of failure count.

[recap.2 | normal | -]
The battery is controlled by the charger setting, by supervision and by quarantine. The propellers are removed on the bench. With propellers, the vehicle is constrained, and everybody wears eye protection.

[recap.3 | normal | -]
The kill switch makes the vehicle fall, and it's tested in every session. Failsafes handle the faults that are too fast for the operator, and their response depends on the mode.

[recap.4 | plain | -]
As preparation for the lab of Module seven, write your own hazard table. For each hazard, note the severity, the barriers, the common causes, and the test that proves each barrier. Then derive your procedure of one page from this table.

[recap.5 | plain | -]
The next video starts the practical work with the inertial measurement unit. It covers the serial interface, the data ready interrupt, and the time stamps on which every later estimate depends. No propellers are involved.
