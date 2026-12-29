# Hardware series h01: sources and citation keys

The third field of a passage in the `h01.LN_*.script.md` files uses these keys. The web pages were read in December 2026,
partly as text copies (see "Limits"), the product and legal pages a second time on 26 December. Product pages and rules change.

## Course files

| key | file |
|---|---|
| hardware guide | `hardware/drone.md` |
| buying guide | `hardware/sourcing-germany.md` |
| labs, Module N | `labs/mNN_*.md`, with the section or the task |
| mNN.LN | an earlier lecture of the course (its claims table is next to its script) |

## Books and papers

| key | source |
|---|---|
| M&C | F. L. Markley, J. L. Crassidis, *Fundamentals of Spacecraft Attitude Determination and Control*, Springer 2014 (printed page numbers) |
| Vallado, 4th ed. | D. A. Vallado, *Fundamentals of Astrodynamics and Applications*, 4th ed., Microcosm 2013 |
| Kok et al. 2017 | M. Kok, J. D. Hol, T. B. Schön, "Using Inertial Sensors for Position and Orientation Estimation", arXiv:1704.06053 |
| Nirmal et al. 2016 | K. Nirmal et al., "Noise modeling and analysis of an IMU-based attitude sensor", arXiv:1608.07053 |
| Hu et al. 2026 | Q. Hu et al., "The Setting of IMU Parameters in Kalman Filtering-based Information Fusion", arXiv:2608.21433 |
| Wheeler et al. 2022 | "Analytic Method for Estimating Aircraft Fix Displacement from Gyroscope's Allan-Deviation Parameters", arXiv:2202.09360 |
| Malkin 2016 | Z. Malkin, "Application of the Allan Variance to Time Series Analysis in Astrometry and Geodesy: A Review", arXiv:1607.04712 |
| Greenhall 1987 | C. A. Greenhall, "Frequency Stability Review", TDA Progress Report 42-88, NTRS 19870008536 |
| Chen et al. 2018 | Z. Chen et al., arXiv:1807.08855 (filter tuning) |
| De Silva & Mann 2016 | O. De Silva, G. K. I. Mann, "The Right Invariant Nonlinear Complementary Filter for Low Cost Attitude and Heading Estimation of Platforms", arXiv:1611.10346v2 |
| Shi et al. 2019 | G. Shi et al., "Neural Lander", arXiv:1811.08027 |
| Grip et al. 2017 | H. F. Grip et al., "Flight Dynamics of a Mars Helicopter", European Rotorcraft Forum 2017 |
| Grip et al. 2018 | H. F. Grip et al., AIAA 2018-1849 (guidance and control of the Mars helicopter) |
| Kraft et al. 1970 | C. C. Kraft Jr. et al., "Development of Guidance-Monitoring Techniques and Guidance-Monitoring Experience During the Apollo 11 Lunar Descent", NASA TM X-58038, NTRS 19700023940 |
| ECSS-Q-ST-40C Rev.1 | European Cooperation for Space Standardization, *Space product assurance: Safety*, 15 February 2017 |
| CubeSat Design Specification Rev. 14.1 | The CubeSat Program, Cal Poly SLO, CP-CDS-R14.1, February 2022 |
| Crahay et al. 2021 | *BMJ Case Reports* 14(3), e238316 (PMC7978067) |

## Data sheets and web pages

| key | source |
|---|---|
| STM32F405 datasheet | ST, DS8626 |
| STM32F405 product page | st.com, "STM32F405/415" |
| Arm, "Beginner guide on interrupt latency" | community.arm.com, "A Beginner's Guide on Interrupt Latency - and Interrupt Latency of the Arm Cortex-M processors" |
| ICM-42688-P datasheet | TDK InvenSense, DS-000347 |
| ST VL53L0X datasheet | ST, DS11555 Rev 6 |
| Matek 3901-L0X product page | mateksys.com, "Optical Flow & LIDAR Sensor 3901-L0X" |
| BetaFPV | betafpv.com, product page of the Meteor75 Pro |
| GetFPV | getfpv.com/learn, "All About Multirotor Drone FPV Motors" |
| ArduPilot docs | ardupilot.org/copter |
| Betaflight docs | betaflight.com/docs |
| ExpressLRS docs | expresslrs.org |
| PX4 Guide | docs.px4.io (main branch), with the page title |
| JPL news, 19 April 2021 | "NASA's Ingenuity Mars Helicopter Succeeds in Historic First Flight" |
| MIT EHS | "Lithium Battery Safety Guidance" (PDF) |
| University of Florida IFAS, AE560 | ask.ifas.ufl.edu/publication/AE560, drone injuries. Its text gives two end years and a confidence interval that does not fit, so the video names no years |
| LBA | lba.de, "UAS-Betreiberregistrierung" |
| § 43 (2) LuftVG | gesetze-im-internet.de |
| EASA FAQ | easa.europa.eu, "I build my own drones (privately built)" |
| Transpordiamet | Estonian Transport Administration, drone FAQ |

## Check

| check | how | result |
|---|---|---|
| labs and guides | the scripts of 28 December were written from the lab texts and the guides | agree |
| outside sources | read when the scripts were written; the passages on injuries, on the first flight on Mars, on PX4, on the VL53L0X and on Apollo were compared a second time for the first version of the videos | one number was removed (years of the injury data) |
| numbers | `verification/h01/numbers_check.py` in the private `gnclab-sources` repository; it imports nothing from adcs_academy and repeats the simulations with another program | all passed; one statement about simulated landings (h01.L8, sil.5) was corrected |

Limits: the writer of the scripts also did this check. It was not done by a second person. The pages of betafpv.com,
betaflight.com, ardupilot.org, easa.europa.eu, lba.de and MIT EHS, and the ICM-42688-P data sheet, were read as text copies,
not in a browser. No hardware was used: nothing in the scripts is a measurement of ours.
