# m00.L1 Introduction to ADCS Academy

## open | Introduction
[open.1 | normal | -]
ADCS Academy is a free course on attitude determination and control of spacecraft, and on guidance, navigation and control. This video explains what the course covers, why it exists, how it works, and which sources it is based on.

## subject | 1 · Subject
[subject.1 | normal | M&C Ch. 1, p. 1]
Attitude is the orientation of a spacecraft. A camera has to look at its target, an antenna at its ground station, and the solar arrays at the Sun. Attitude determination estimates the orientation from sensor data, and attitude control turns the spacecraft in the desired direction.
[subject.2 | normal | Hanson et al. 1995, p. 308]
Guidance, navigation and control is the wider term. Navigation estimates the state of motion, guidance calculates the path to the target, and control makes the vehicle follow it. Together with the sensors and the actuators, these functions form a closed loop.

## purpose | 2 · Purpose and audience
[purpose.1 | normal | Ariane 501 report, §§2.1–2.3]
The loss of a launcher shows why the complete loop matters. In nineteen ninety-six, the first Ariane five used a software module from Ariane four, where it had worked well. The new trajectory had a much higher horizontal velocity, a conversion failed, and the launcher was lost after about forty seconds.
[purpose.2 | normal | -]
Such faults lie between the subjects, here between trajectory and software. The course therefore treats dynamics, estimation, control and flight software as one subject, with one set of conventions.
[purpose.3 | normal | -]
It is made for engineers and software developers who work on satellites, and for master's students in aerospace engineering. The aim is that you can design, implement and test these functions yourself. You need engineering mathematics and basic Python, but no experience with spacecraft.

## content | 3 · Content
[content.1 | normal | -]
The course has ten modules. The first four describe the motion, which means attitude, rigid body dynamics and orbits. Modules five and six cover estimation and the Kalman filter, and module seven covers control.
[content.2 | normal | -]
Module eight is about manoeuvres and orbit determination, and module nine about the guidance of ascent and powered landing. Module ten connects all parts in one simulation, with flight code in C and its verification.

## method | 4 · Method
[method.1 | normal | -]
Each of the forty-two lessons begins with a video lecture and a text. They contain the theory, an example with realistic numbers, and the limits of the method.
[method.2 | normal | -]
Then you program the method yourself. Automatic checks compare your code with physical laws and independent references. Derivations on paper and short problems complete the lesson, and each module ends with a project and an exam.
[method.3 | normal | -]
There is an app for Windows and Linux, an app for Android, and a printable textbook. In an optional hardware project, your own code flies a small drone.

## basis | 5 · Sources
[basis.1 | normal | M&C; Vallado; FBS; NFBP]
The content is based on published literature. The main sources are three textbooks and a NASA report on navigation filters. Markley and Crassidis cover attitude, Vallado covers astrodynamics, and Åström and Murray cover feedback systems. The lectures show the source of a statement at the top right of the screen.
[basis.2 | normal | -]
The course was made with the help of artificial intelligence and checked against these sources. The narrator is an artificial voice. Errors are still possible, so use the course for learning only, and not as the only basis for decisions about real hardware or flights.

## recap | Summary
[recap.1 | key | -]
The course and its code are open and free of charge. If the subject is new to you, begin with module one. Its first lecture treats reference frames and direction cosine matrices, the basis of everything that follows.
