# m10.L4 Verification and validation

## open | Introduction
[open.1 | normal | -]
This lecture is about the evidence that a system fulfils its purpose. The control system of this module has been modelled, simulated and programmed. Before a flight, a review board has to decide whether all requirements are fulfilled, and how certain this statement is. A single successful simulation answers neither of these questions.
[open.2 | normal | -]
The answer needs three elements. The first is a set of requirements that can be verified at all. The second is a plan that connects each requirement with a method and a test. The third is a statistical evaluation, because the parameters of the real vehicle are never known exactly.
[open.3 | normal | Ariane 501 report, §§2.1–2.3]
How expensive a gap in this chain can be was shown by the first flight of Ariane five. A software module of the inertial reference system was taken over from Ariane four, where it had worked well. The new trajectory had a much higher horizontal velocity, a conversion failed, and the launcher was lost after about forty seconds.
[open.4 | normal | - | pause]
We assume that you know the closed-loop simulation and the comparison of code and model from the previous lectures, and the basic terms of probability. Two derivations are left to you. These are the number of runs that are needed without any failure, and the centre of the Wilson interval.
[open.5 | normal | - | pause]
The lecture has eight sections. Section one defines verification and validation. Section two is about requirements, and section three about methods and traceability. Section four plans a dispersion analysis, and section five evaluates it. Section six introduces confidence intervals, and section seven the number of runs. Section eight follows the way from the simulation to the flight.
[open.6 | key | -]
After this lecture you can write verifiable requirements and connect them with tests. You can plan a Monte Carlo campaign, and state its result with a confidence interval. You can also explain what each test level adds, from the simulation to the flight.

## terms | 1 · Verification and validation
[terms.1 | normal | NASA SE Handbook, §5.4, p. 116]
The two terms are often used as if they were equal, but they answer different questions. Verification asks whether the product was done right. It supplies objective evidence that every statement with the word shall in the requirements is met. The reference is the document, and not the opinion of the user.
[terms.2 | normal | NASA SE Handbook, §5.4, p. 116]
Validation asks whether the right product was done. The system has to work as expected in its intended environment, for its users. A system can fulfil all requirements and still be useless, if the requirements don't describe the real task. This error can't be found by verification.
[terms.3 | normal | Gundy-Burlet 2013, §III, p. 3]
For a simulation model, the terms have a related meaning. Verification examines how well the program solves the equations. Validation examines how well the results agree with reality in the range of interest. The first lecture of this module verified a simulator. Its validation needs measurements from the vehicle.
[terms.4 | normal | Ariane 501 report, §§2.1–2.3]
The example of Ariane five concerns both terms. The unit had been qualified on its own. But its specification didn't contain the trajectory data of the new launcher. The assumption about the environment was wrong, and no test on the level of the unit could show this.
[terms.5 | normal | Hanson & Beard 2010, §1.2, p. 5]
A dispersion analysis also has a limited meaning. It shows how the design behaves in the model. The result depends strongly on correct uncertainties of the inputs and on a correct model of the system. A report must keep these statements apart. A verified program, a validated model and a sufficient design are three different claims.
[terms.6 | key | NASA SE Handbook, §5.4, p. 116]
Verification supplies evidence for the fulfilment of the requirements. Validation supplies evidence that the system is suitable for its task and its environment. For a model, validation means the comparison with measurements. State for each result which of these claims it supports.

## req | 2 · Verifiable requirements
[req.1 | normal | NASA SE Handbook, App. C, pp. 236–239]
A requirement is only useful if one can decide whether it's fulfilled. It states what the product shall do, with a measurable value and a tolerance. It also states the conditions. Each statement contains only one requirement, because otherwise a test could be passed and failed at the same time.
[req.2 | normal | NASA SE Handbook, App. C.4, p. 239]
Some words make a requirement unverifiable. The handbook of NASA lists examples such as easy, fast, safe and robust, and adverbs such as quickly and clearly. The sentence, the satellite shall point precisely, can't be verified. Two engineers can look at the same measurement and reach opposite conclusions.
[req.3 | normal | -]
The example of this lecture is a small satellite with reaction wheels. The requirement is as follows. During a rotation of fifty degrees, the pointing error shall be at most zero point one five degrees, from seventy seconds after the command on. The conditions are the listed ranges of the parameters.
[req.4 | normal | -]
Each part of this sentence has a purpose. The number makes the result measurable. The time makes clear that the motion itself isn't assessed. The angle of the rotation and the parameter ranges define the cases. If one part is missing, the test engineer has to add it, and a different person may choose a different value.
[req.5 | normal | -]
A limit also needs a reason. It should follow from the mission, for example from the permitted motion of an image during the exposure, and not from the performance of the present design. Record the source of the number with the requirement. It's the first question when a test fails by a small amount.
[req.6 | normal | -]
Finally, the requirement needs a statement about probability. With random parameters, it can't be fulfilled in every imaginable case. A complete requirement therefore states which fraction of the cases has to succeed, and with which confidence this has to be shown. Section six explains the second number.
[req.7 | key | NASA SE Handbook, App. C, pp. 236–239]
A verifiable requirement has a measurable value, a tolerance and conditions, and it contains one statement only. Avoid adjectives and adverbs without a number. For dispersed parameters, add the required probability and the confidence.

## meth | 3 · Methods and traceability
[meth.1 | normal | NASA SE Handbook, §5.3, p. 108]
The NASA handbook distinguishes four methods of verification. Analysis uses mathematical models and simulations. Demonstration shows a capability, without detailed measurements. Inspection is a visual examination of the product or its documents. A test uses the product under controlled conditions and supplies detailed data.
[meth.2 | normal | NASA SE Handbook, §5.3, p. 108; §6.1, p. 142]
A simulation is therefore an analysis and not a test, even if it runs the real flight software. A common approach is the combination of both. The analysis covers a large number of cases, and a few key cases are repeated as a real test. The agreement in these cases supports the analysis for all others.
[meth.3 | normal | -]
The table shows examples. The pointing error with dispersed parameters is verified by analysis. The absence of dynamic memory allocation is verified by an inspection of the source code. The execution time needs a test on the flight processor. The method is selected when the requirement is written, and not shortly before the review.
[meth.4 | normal | NASA SE Handbook, §6.2.1.2.2, p. 152]
The connection between requirements and tests is called traceability. It has to work in both directions. For each requirement, one can find the tests that verify it. For each test, one can find the requirement that it belongs to. The usual form is a table, the traceability matrix.
[meth.5 | normal | -]
The matrix shows two kinds of errors. An empty row is a gap, which means a requirement without any verification. An empty column is a test without a requirement. Such a test costs time, or it shows that a requirement hasn't been written down. Both cases are visible only if the matrix is complete.
[meth.6 | normal | Gundy-Burlet 2013, §VI, p. 5]
Such a table shouldn't be maintained by hand, because it would soon be out of date. The LADEE project used names. Each model, its test program and its script had a common identifier, and a tool generated the list of the expected tests. The state of the verification was then available at any time.
[meth.7 | key | -]
Select one of four methods for each requirement, analysis, demonstration, inspection or test. Connect requirements and tests in both directions. A gap is a requirement without evidence. Generate the matrix automatically from the project files.

## disp | 4 · Dispersion analysis
[disp.1 | normal | Hanson & Beard 2010, §1.2, p. 5]
The inputs of a real system are never completely deterministic. The mass properties have tolerances, the sensors have alignment errors, and the disturbances vary. The combinations are too numerous for a calculation by hand. An analysis with only the worst values for all parameters is often too difficult or too expensive.
[disp.2 | normal | Hanson & Beard 2010, §1.1, p. 4, Fig. 1]
The Monte Carlo method uses random samples instead. For each run, all uncertain parameters are drawn from their distributions. The complete simulation is executed, and the result is compared with the requirement. After many runs, the statistics of the results are evaluated. The simulation itself doesn't have to be changed for this.
[disp.3 | normal | Hanson & Beard 2010, §2.4, p. 14]
The distributions should come from the people who know the subsystem. If only the limits of a parameter are known, but not its distribution, a uniform distribution is normally the cautious assumption. It gives the values near the limits the same probability as the values in the middle.
[disp.4 | normal | -]
In our example, the moments of inertia vary by up to fifteen percent, and the largest wheel torques by ten percent. The alignment of the star tracker has an error of up to zero point zero five five degrees per axis. A disturbance torque of up to one tenth of a millinewton metre acts on each axis. All distributions are uniform.
[disp.5 | normal | -]
As in the previous lectures, the flight software receives only the nominal values. The plant receives the dispersed values. If the controller had access to the dispersed parameters, the campaign would examine a different system. The result would look excellent, and it would be worthless.
[disp.6 | normal | Hanson & Beard 2010, §4.5, p. 29]
Each run must be repeatable. The random generator is started with a known seed, and the parameters are stored together with the number of the run. With the same seed, the complete sequence is generated again. If run number one hundred and two fails, it can be examined alone, with additional recordings.
[disp.7 | normal | -]
Before the campaign, the nominal case is calculated. The error is zero point zero seven degrees at the evaluation time, less than half of the permitted value. In addition, each group of parameters is varied alone. In these four campaigns, all runs fulfil the requirement. An engineer might stop here.
[disp.8 | key | Hanson & Beard 2010, §1.2, p. 5]
A dispersion analysis draws all uncertain parameters at random and repeats the complete simulation many times. The ranges come from the specialists. The software uses the nominal values. Seed and parameters of each run are stored. The result is only as good as the assumed uncertainties.

## res | 5 · Evaluation of the campaign
[res.1 | normal | -]
Now all parameters are varied together, in four hundred runs. The diagram shows the pointing error over time. The grey area contains all runs. Three hundred and eighty-nine runs fulfil the requirement, which is ninety-seven point three percent. Eleven runs fail. The largest error is zero point one seven degrees.
[res.2 | normal | -]
So combinations fail, although no parameter causes a failure alone. This is the purpose of the method. If the parameters are varied one after the other, their interaction remains invisible. The number of possible combinations grows rapidly with the number of parameters, but the number of random runs doesn't have to.
[res.3 | normal | -]
The next step is the examination of every failed run. The diagram shows the four hundred runs with two quantities, the deviation of the inertia about the axis of rotation, and the alignment error about the same axis. The failed runs lie on one side. The alignment error is positive in all of them, and in nine of eleven the inertia is higher than nominal. A higher inertia delays the motion, and the alignment error adds to the remaining error.
[res.4 | normal | -]
A failed run must not be replaced by a new one with other random numbers. It's a result, and it belongs to the statistics. Perhaps the cause is an error in the simulation, and perhaps it's a weakness of the design. Both have to be known before the next decision.
[res.5 | normal | -]
Because the mechanism is known, a specific improvement is possible. The alignment of the star tracker can be calibrated in orbit. We assume a remaining error of zero point zero two degrees per axis. After such a change, the complete campaign is repeated and not only the failed runs. Now all four hundred runs fulfil the requirement.
[res.6 | normal | Hanson & Beard 2010, §1.5, p. 8]
A warning belongs to this result. If the assumed ranges are too small, the variation of the results is usually too small as well. We've repeated the original campaign with half of all ranges. All four hundred runs pass, although the design hasn't been improved. The campaign can't detect this error itself.
[res.7 | normal | -]
How much does the result depend on chance? We divide the four hundred runs into eight campaigns with fifty runs each. The number of successful runs varies between forty-six and fifty. A team that made only the first campaign would report one hundred percent, for exactly the same design.
[res.8 | key | -]
Vary all parameters together, because failures often result from combinations. Examine every failed run, and look for the mechanism. After a change, repeat the complete campaign. A fraction of successful runs without a statement about its uncertainty is incomplete.

## conf | 6 · Confidence intervals
[conf.1 | normal | -]
The fraction of successful runs is an estimate. The quantity of interest is the true probability of success, which would result from an infinite number of runs. In our case, a very large campaign of sixty thousand runs gives ninety-seven and a half percent. In practice, this value is unknown, and it has to be bounded.
[conf.2 | normal | Thulin 2013, §2.1, p. 3]
A confidence interval contains all values of the probability that are compatible with the observation. For the lower limit, one asks a question. How small can the true probability be, so that a result as good as the observed one or better still occurs with a probability of two and a half percent?
[conf.3 | normal | Thulin 2013, §2.1, p. 3]
The upper limit is defined in the corresponding way, with a result as bad as the observed one or worse. Together, two and a half percent remain on each side, and the confidence is ninety-five percent. This is the interval of Clopper and Pearson. It's also called the exact interval.
[conf.4 | normal | -]
For three hundred and eighty-nine successes in four hundred runs, the interval reaches from ninety-five point one to ninety-eight point six percent. The statement for the review is therefore as follows. Under the assumed ranges, the probability of success is at least ninety-five percent, with the stated confidence.
[conf.5 | normal | Thulin 2013, abstract and §1, pp. 1–2]
What does the confidence mean? If the campaign is repeated many times, the interval contains the true value in at least ninety-five percent of the cases. For the exact interval this is valid for every true value. The price is a slightly larger interval than with approximate methods.
[conf.6 | normal | Thulin 2013, §2.3, p. 6]
Textbooks often present a simpler formula, with the estimate plus and minus a multiple of the standard deviation. This is the Wald interval, and it isn't recommended for general use. Its actual confidence is irregular. If all runs are successful, its width is zero, as if nothing were uncertain.
[conf.7 | normal | -]
The diagram shows the actual confidence for campaigns with fifty runs. With a true probability of ninety-seven percent, the Wald interval contains the true value only in seventy-eight percent of the cases instead of ninety-five. The exact interval stays above ninety-five percent everywhere. For high probabilities of success, the simple formula is misleading.
[conf.8 | normal | Thulin 2013, §2.3, p. 6; O'Neill 2021, §1]
A good approximation is the interval of Wilson. It uses the standard deviation that belongs to the assumed probability and not to the estimate. This leads to a quadratic equation with two solutions, which are the two limits. The interval always remains between zero and one. The centre of this interval is your derivation.
[conf.9 | key | -]
State the result of a campaign as an interval with its confidence. The exact interval of Clopper and Pearson keeps the confidence for every true probability. Don't use the simple Wald formula for high probabilities of success. The confidence describes the influence of chance, and not the quality of the model.

## size | 7 · The number of runs
[size.1 | normal | Hanson & Beard 2010, §1.6, p. 8]
How many runs are necessary? This has to be decided before the campaign. The requirement contains a probability of success and a confidence. If the true probability were only just below the required value, the campaign should fail in most cases. The remaining risk of a wrong acceptance is one minus the confidence.
[size.2 | normal | -]
The simplest plan permits no failure. The probability that all runs succeed decreases with their number. The plan needs so many runs that a design with an insufficient probability would hardly pass. The formula is your derivation. The table shows some numbers for a confidence of ninety percent.
[size.3 | normal | -]
For a probability of ninety-five percent, forty-five runs without a failure are sufficient. For ninety-nine percent, two hundred and thirty runs are necessary, and for ninety-nine point nine percent more than two thousand three hundred. From ninety-nine to ninety-nine point nine percent, the effort increases by a factor of ten.
[size.4 | normal | Hanson & Beard 2010, §4.1, p. 24, Table 2]
A plan can also permit failures. With one permitted failure, ninety-nine percent requires three hundred and eighty-eight runs instead of two hundred and thirty. The advantage is a smaller risk that a good design is rejected by chance. The report of NASA contains tables for such plans, with two thousand runs as a typical practice.
[size.5 | normal | Hanson & Beard 2010, §4.1, p. 25]
One procedure is not permitted. The campaign shows a failure, so further runs are added, until the result is sufficient. The number of runs is then no longer independent of the result. In every extension, chance receives another opportunity, and the stated confidence is no longer correct.
[size.6 | normal | -]
We've calculated the effect. The true probability is exactly at the limit of ninety-nine percent. A planned campaign accepts this design in ten percent of the cases. If the campaign may be extended up to three times, it's twenty percent. With ten extensions, it's twenty-eight percent. The risk has almost tripled, although the report still states ninety percent confidence.
[size.7 | normal | -]
What can be done if the number of runs is limited by the computing time? The simulation can be made faster, or the requirement can be examined near its limits, with specific cases. But the statement must fit the effort. A campaign with one hundred runs can't support a claim of ninety-nine point nine percent.
[size.8 | key | -]
Determine the number of runs and permitted failures before the campaign, from the required probability and the confidence. Higher probabilities require many more runs. Don't extend a campaign because its result is unwelcome. A changed design needs a new campaign.

## level | 8 · From the simulation to the flight
[level.1 | normal | Gundy-Burlet 2013, §V, pp. 4–5]
The simulation is the first of several levels. In processor-in-the-loop tests, the code runs on a processor similar to that of the spacecraft. The LADEE project used them for the integration of the software, for timing and communication, and for the effect of delays on the control algorithms.
[level.2 | normal | Gundy-Burlet 2013, §V, p. 5]
Hardware-in-the-loop tests add engineering models of the avionics. The flight computer receives simulated sensor signals through its real interfaces, and its commands return to the simulation. For LADEE, these were the tests with the highest fidelity, with definite answers about the integrated performance and the use of the resources.
[level.3 | normal | -]
The environment remains simulated on all of these levels. The real dynamics, the real sensor errors and the real disturbances appear only in flight. Each level therefore answers questions that the previous one couldn't answer. In the opposite direction, each lower level is faster and cheaper, and permits more cases.
[level.4 | normal | -]
Use the same scenarios and the same criteria on every level. If a case passes in the simulation and fails with the hardware, the investigation starts with the elements that were added. Without a common set of scenarios, two results can't be compared, and the investigation starts from zero on each level.
[level.5 | normal | Ariane 501 report, §2.3; §4, R2]
The report on Ariane five contains a similar recommendation. The inertial units had been replaced by a simulation in the closed-loop tests. The board recommended test facilities with as much real equipment as feasible, realistic input data and complete closed-loop tests before every mission.
[level.6 | normal | Hanson & Beard 2010, §3, p. 19]
After the first flight, the model can be validated. The recorded commands are supplied to the simulation, and the calculated motion is compared with the measured one. Differences lead to corrected parameters and to new ranges. Afterwards, the campaign is repeated, because its assumptions have changed.
[level.7 | normal | -]
All results end in a test report. It names the requirement, the versions of the software and the model, the configuration with rates and seeds, the results with their intervals, and all deviations. Failed runs and corrected errors belong to the report as well. Another engineer must be able to repeat the campaign with this information.
[level.8 | key | -]
Each test level adds real elements and removes assumptions. Use the same scenarios and criteria on all levels. Validate the model with flight data as soon as they're available. The report must permit an exact repetition, and it contains the failures too.

## recap | Summary
[recap.1 | normal | NASA SE Handbook, §5.4, p. 116]
Verification shows that the requirements are fulfilled, and validation shows that the system is suitable for its task. Both need requirements with numbers, conditions and a method. The traceability matrix connects requirements and tests, and it makes gaps visible.
[recap.2 | normal | -]
A dispersion analysis varies all uncertain parameters together. In our example, single parameters caused no failure, but combinations did. The result is stated as a confidence interval. The number of runs is determined before the campaign, and the result is valid only for the assumed ranges.
[recap.3 | normal | -]
In the exercise for this lecture, you program the intervals, the samples, the campaign and the traceability matrix for your own quadrotor. You derive the number of runs without a failure and the centre of the Wilson interval. The project of the module is a complete verification campaign with a report.
[recap.4 | key | -]
This is the last lecture of the course. It began with the description of an attitude, and it ends with the evidence that a complete control system works. The methods of these ten modules are the same for a satellite, a launch vehicle and a lander. The next step is their application in your own project.
