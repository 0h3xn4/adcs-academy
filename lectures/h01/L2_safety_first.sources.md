# h01.L2 Safety first: claims table

Script: `L2_safety_first.script.md` (89 passages, 44 with a source). Citation keys: [sources.md](sources.md).

A passage without a row explains, asks or computes. Its numbers are listed below the table.

| passage | claim (paraphrase) | source |
|---|---|---|
| open.1 | 60-year-old experienced drone racer, eye injury while landing his own drone | Crahay et al. 2021, BMJ Case Reports 14(3), e238316 |
| open.2 | He lost control of the drone; lacerations of forehead and eyelids, partial-thickness laceration of the sclera | Crahay et al. 2021, BMJ Case Reports 14(3), e238316 |
| open.3 | Vision of the eye first "hand movements", later 6/30; he knew the safety distance and had not kept it | Crahay et al. 2021, BMJ Case Reports 14(3), e238316 |
| open.5 | 50 g, ducted props | hardware guide, "Why a small whoop" |
| swiss.6 | The three layers: stand, tether and glasses; kill switch; failsafes in the firmware | labs, Module 7, "Safety rules"; labs, Module 10, "Safety rules" |
| battery.3 | Thermal runaway: heat speeds up the reaction, smoke and fire | MIT EHS, "Lithium Battery Safety Guidance", pp. 8–9 |
| battery.5 | Causes: overcharge, short circuit, mechanical damage. A fire can start hours or days after the damage | MIT EHS, "Lithium Battery Safety Guidance", pp. 5, 6, 8 |
| battery.6 | A swollen cell is a sign of failure; do not charge it, do not puncture it | MIT EHS, "Lithium Battery Safety Guidance", p. 5 |
| battery.7 | Charge on a surface that does not burn, away from combustible things, attended; in the safety bag | MIT EHS, "Lithium Battery Safety Guidance", p. 6; labs, Module 7, "Safety rules" |
| battery.8 | LiHV 4.35 V per cell; use a charger that fits to the cell chemistry | buying guide, "Before you order", point 8; MIT EHS, "Lithium Battery Safety Guidance", p. 6 |
| battery.10 | Store partly charged, contacts protected | MIT EHS, "Lithium Battery Safety Guidance", p. 7 |
| battery.11 | Batteries do not go into the normal waste; damaged ones are handled as hazardous waste | MIT EHS, "Lithium Battery Safety Guidance", p. 11 |
| battery.12 | Summary of the rows above | MIT EHS, "Lithium Battery Safety Guidance", pp. 5–7 |
| props.3 | US emergency-room data from January 2015 on (the page names both 2019 and 2020 as the end): 72 % lacerations, fingers most often (56 %) | University of Florida IFAS, AE560 |
| props.6 | Remove the props before you connect a battery at the desk; Betaflight: remove the props before motor tests | hardware guide, "Test stands before free flight"; Betaflight docs, "Motors Tab" |
| props.8 | Props go on only when the drone is fixed to a stand or tethered | hardware guide, "Test stands before free flight"; labs, Module 7, "Safety rules" |
| props.9 | Eye protection whenever props are on; the authors: helmet or safety goggles for pilots and persons nearby | hardware guide, "Rules and safety"; Crahay et al. 2021, BMJ Case Reports 14(3), e238316 |
| kill.3 | "if flying, the vehicle will start to fall!" | PX4 Guide, "Safety Configuration", Kill Switch |
| kill.5 | Kill-switch test with props off at the start of every session | labs, Module 7, "Safety rules" |
| kill.8 | "No kill switch, no test." | labs, Module 7, "Safety rules"; hardware guide, "Rules and safety" |
| kill.9 | The safety pilot holds the transmitter with the kill switch | labs, Module 10, "Safety rules" |
| kill.10 | Summary | PX4 Guide, "Safety Configuration", Kill Switch |
| alone.2 | A failsafe has a trigger and an action | PX4 Guide, "Safety Configuration", Failsafes |
| alone.3 | RC link loss, estimator fault, tilt beyond a limit: the firmware cuts the motors | labs, Module 7, "Safety rules" |
| alone.4 | Question to the next passage | labs, Module 10, "Safety rules" |
| alone.5 | Disarm only on the kill switch or a tilt above 35°; otherwise a gentle descent with attitude hold | labs, Module 10, "Safety rules" |
| alone.7 | No new range for 100 ms, ceiling 1.5 m, loss of the RC link | labs, Module 9, "Safety rules"; labs, Module 10, "Safety rules" |
| alone.8 | Never cut the throttle when the descent is already too fast | labs, Module 9, "Safety rules" |
| alone.9 | Test every fault on the bench, props off, and log the result | labs, Module 10, "Safety rules" |
| alone.10 | Summary | labs, Module 10, "Safety rules" |
| room.1 | Clear area of at least 3 m × 3 m, soft surface | labs, Module 9, "Safety rules" |
| room.2 | A thin string to a heavy object is enough for 50 g | hardware guide, "Test stands before free flight" |
| room.5 | White target 88 %, indoor: minimum 120 cm, typical 200 cm | ST VL53L0X datasheet, DS11555, §6.2, Table 12, p. 22 |
| room.6 | Grey target 17 %, indoor: typical 80 cm, minimum 70 cm | ST VL53L0X datasheet, DS11555, §6.2, Table 12, p. 22 |
| room.8 | "One change per flight." | labs, Module 9, "Safety rules" |
| law.1 | The flight stages are indoors and tethered | hardware guide, "Rules and safety" |
| law.2 | Registration from 250 g, or with a sensor that can record personal data | LBA, "UAS-Betreiberregistrierung" |
| law.4 | The guide's reading: no camera in the sense of the rule. The flow sensor is not treated by the authority's page, so the video says "ask" | buying guide, "Rules in Germany"; LBA, "UAS-Betreiberregistrierung" |
| law.5 | The keeper of an aircraft must have liability insurance; the paragraph names no lower mass limit | § 43 (2) LuftVG; buying guide, "Rules in Germany" |
| law.6 | Privately built, below 250 g and below 19 m/s: subcategory A1 | EASA FAQ, "I build my own drones" |
| law.7 | Estonia: indoor flights are outside the EU rules. Germany: not verified | Transpordiamet (Estonian Transport Administration), drone FAQ; buying guide, "Rules in Germany" |
| list.3 | Props-off test first | labs, Module 7, "Safety rules" |
| list.4 | Prop type against spin direction; a props-off check cannot find a swapped prop | labs, Module 7, "Stage 0" |
| list.5 | Write down what you expect before a session | labs, Module 10, "Safety rules" |

## Numbers computed for the video

| where | numbers | from |
|---|---|---|
| battery.2 | 0.58 Ah × 3.8 V = 2.2 Wh = 7.9 kJ; 7.9 kJ / (0.05 kg · g) = 16 km | closed form |
| props.2 | π · 45 mm = 141 mm; 40 000 rpm: 94 m/s = 339 km/h. The speed is an example, not a measurement | closed form |
| kill.3 | fall from 1.2 m: 0.49 s, 4.9 m/s | closed form, no drag |
| room.4 | tether plus a margin of half a metre | advice |
