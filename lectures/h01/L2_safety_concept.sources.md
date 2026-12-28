# h01.L2 Safety concept and failsafes: claims table

Script: `L2_safety_concept.script.md` (91 passages, 48 with a source). Citation keys: [sources.md](sources.md).

A passage without a row explains, asks or computes. Its numbers are listed below the table.

| passage | claim (paraphrase) | source |
|---|---|---|
| open.2 | 50 g, ducted propellers | hardware guide, "Why a small whoop" |
| open.3 | Failure tolerance is the basic safety requirement to control hazards | ECSS-Q-ST-40C Rev.1, §6.4.2.1, p. 38 |
| haz.1 | Critical: temporarily disabling injury, major damage to public or private property. Catastrophic: loss of life, life-threatening or permanently disabling injury | ECSS-Q-ST-40C Rev.1, Table 6-1, p. 37 |
| haz.2 | Experienced drone racer, loss of control of his own drone while landing, lacerations of forehead and eyelids and an injury of the eye; vision later 6/30 | Crahay et al. 2021, BMJ Case Reports 14(3), e238316 |
| haz.3 | US emergency room data from January 2015 on (the page names both 2019 and 2020 as the end): 72 % lacerations, fingers most often (56 %) | University of Florida IFAS, AE560 |
| ind.1 | "No single system failure or single operator error shall have critical or catastrophic consequences"; "No combination of two independent system failures or operator errors shall have catastrophic consequences" | ECSS-Q-ST-40C Rev.1, §6.4.2.1, p. 38 |
| ind.2 | Inadvertent operation: two independent inhibits for critical, three for catastrophic consequences | ECSS-Q-ST-40C Rev.1, §6.5.2, p. 40 |
| ind.3 | At least three independent RF inhibits; at least three independent inhibits against an inadvertent release of deployables; "A timer is not considered an independent inhibit" | CubeSat Design Specification Rev. 14.1, §2.3.7 and §2.3.8, pp. 15-16 |
| ind.5 | Multiple failures from common-cause or common-mode mechanisms are analysed as single failures | ECSS-Q-ST-40C Rev.1, §6.4.2.1, p. 38 |
| ind.7 | The three layers: stand, tether, clear zone and eye protection; kill switch; failsafes in the firmware | labs, Module 7, "Safety rules"; labs, Module 10, "Safety rules" |
| bat.3 | Thermal runaway: heat speeds up the reaction; venting, smoke and fire | MIT EHS, "Lithium Battery Safety Guidance", pp. 8–9 |
| bat.4 | Causes: overcharge, short circuit, mechanical damage. A fire can start hours or days after the damage | MIT EHS, "Lithium Battery Safety Guidance", pp. 5, 6, 8 |
| bat.6 | A swollen cell is a sign of failure: do not charge it, do not puncture it | MIT EHS, "Lithium Battery Safety Guidance", p. 5 |
| bat.7 | Charge on a surface that does not burn, away from combustible things, attended; in the safety bag | MIT EHS, "Lithium Battery Safety Guidance", p. 6; labs, Module 7, "Safety rules" |
| bat.8 | High voltage cells: 4.35 V; use a charger that fits the cell chemistry | buying guide, "Before you order", point 8; MIT EHS, "Lithium Battery Safety Guidance", p. 6 |
| bat.9 | Store partly charged, contacts protected | MIT EHS, "Lithium Battery Safety Guidance", p. 7 |
| bat.10 | Batteries do not go into the normal waste; damaged ones are handled as hazardous waste | MIT EHS, "Lithium Battery Safety Guidance", p. 11 |
| bat.11 | Summary of the rows above | MIT EHS, "Lithium Battery Safety Guidance", pp. 5–7 |
| prop.2 | Remove the propellers before a battery is connected on the bench; Betaflight: remove the propellers before motor tests | hardware guide, "Test stands before free flight"; Betaflight docs, "Motors Tab" |
| prop.3 | Hazard reduction precedence: elimination, minimization, control | ECSS-Q-ST-40C Rev.1, §6.3.3, p. 31 |
| prop.6 | The bench stage checks motor number and direction; a swapped propeller can't be found without propellers | labs, Module 7, "Stage 0" |
| prop.7 | Propellers only on a stand or on the tether; low throttle cap at first, for example 30 % of full thrust | hardware guide, "Test stands before free flight"; labs, Module 7, "Safety rules" |
| prop.8 | Eye protection whenever propellers are on; the authors: helmet or safety goggles for pilots and persons nearby | hardware guide, "Rules and safety"; Crahay et al. 2021, BMJ Case Reports 14(3), e238316 |
| kill.1 | "if flying, the vehicle will start to fall!" | PX4 Guide, "Safety Configuration", Kill Switch |
| kill.4 | Kill switch test without propellers at the start of every session. "No kill switch, no test" | labs, Module 7, "Safety rules" |
| kill.7 | The safety pilot holds the transmitter with the kill switch | labs, Module 10, "Safety rules" |
| kill.9 | Summary | PX4 Guide, "Safety Configuration", Kill Switch |
| fdir.1 | A failsafe has a trigger and an action | PX4 Guide, "Safety Configuration", Failsafes |
| fdir.2 | Loss of the radio link, estimator fault, tilt beyond a limit: the firmware cuts the motors | labs, Module 7, "Safety rules" |
| fdir.3 | Question to the next passage | labs, Module 10, "Safety rules" |
| fdir.4 | Disarm only on the kill switch or when control is lost; otherwise a gentle descent with attitude hold | labs, Module 10, "Safety rules" |
| fdir.6 | No new range for 100 ms, ceiling of 1.5 m, loss of the radio link | labs, Module 9, "Safety rules"; labs, Module 10, "Safety rules" |
| fdir.8 | Never cut the throttle when the descent is already too fast: increase the thrust | labs, Module 9, "Safety rules" |
| fdir.9 | Test every fault on the bench without propellers and log the result | labs, Module 10, "Safety rules" |
| fdir.10 | Summary | labs, Module 10, "Safety rules" |
| area.1 | Clear area of at least 3 m × 3 m, indoors, soft surface, nobody inside the tether radius | labs, Module 9, "Safety rules" |
| area.2 | A thin string to a heavy object is enough for 50 g | hardware guide, "Test stands before free flight" |
| area.5 | White target (88 %), indoors: minimum 120 cm, typical 200 cm. Grey target (17 %): typical 80 cm, minimum 70 cm | ST VL53L0X datasheet, DS11555, §6.2, Table 12, p. 22 |
| area.8 | "One change per flight" | labs, Module 9, "Safety rules" |
| law.1 | The flight stages are indoors and tethered | hardware guide, "Rules and safety" |
| law.2 | Registration from 250 g, or with a sensor that can record personal data | LBA, "UAS-Betreiberregistrierung" |
| law.4 | The reading of the guide: no camera in the sense of the rule. The page of the authority doesn't treat the flow sensor | buying guide, "Rules in Germany"; LBA, "UAS-Betreiberregistrierung" |
| law.5 | The keeper of an aircraft must have liability insurance; the paragraph names no lower mass limit | § 43 (2) LuftVG; buying guide, "Rules in Germany" |
| law.6 | Privately built, below 250 g and below 19 m/s: subcategory A1 | EASA FAQ, "I build my own drones" |
| law.7 | Estonia: indoor flights are outside the EU rules. Germany: not verified | Transpordiamet (Estonian Transport Administration), drone FAQ; buying guide, "Rules in Germany" |
| proc.3 | Function test without propellers first | labs, Module 7, "Safety rules" |
| proc.4 | Propeller type against the direction of rotation | labs, Module 7, "Stage 0" |
| proc.5 | Write down what you expect before a session | labs, Module 10, "Safety rules" |

## Numbers computed for the video

| where | numbers | from |
|---|---|---|
| bat.1 | 0.58 Ah × 3.8 V = 2.2 Wh = 7.9 kJ | closed form |
| bat.2 | 3.8 V / 20 mΩ = 190 A | closed form; the resistance is an assumption, contacts and leads are neglected |
| bat.8 | 4.35 V − 4.20 V = 150 mV | closed form |
| prop.1 | π · 45 mm · 40 000 rpm = 94 m/s = 339 km/h | closed form; the speed is an example, not a measurement |
| kill.2 | fall from 1.2 m: 0.49 s, 4.9 m/s, 0.59 J for 50 g | closed form, no drag |
| kill.8 | 90° at 100 rad/s²: 0.18 s | closed form; the acceleration is an example |
| fdir.7 | ½ · 0.5 m/s² · t²: 2.5 mm after 0.1 s, 25 cm after 1 s | closed form; the acceleration error is an example |
| area.4 | tether of 1 m plus a margin of half a metre | advice |
