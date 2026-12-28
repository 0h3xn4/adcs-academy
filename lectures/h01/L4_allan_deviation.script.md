# h01.L4 IMU logging and Allan deviation

## open | Introduction

[open.1 | normal | labs, Module 4, "Why this lab"]
This video covers the noise characterisation of a gyroscope with the Allan deviation. The output of the sensor is recorded at rest for one to three hours, and its noise parameters are determined from this log. It's the subject of the lab in Module four.

[open.2 | normal | labs, Module 4, "Why this lab"]
The result is used directly in the design. The attitude filter of Module six needs two numbers per axis, which are the density of the white noise, and the strength of the bias drift. A datasheet gives typical values for the first one, and often nothing for the second one.

[open.3 | normal | Nirmal et al. 2016, §§1 and 3.2, pp. 1–4]
The method is the usual one for inertial sensors in small payloads. A published example is the attitude sensor of a balloon-borne telescope payload, with flights of three to four hours. The authors placed the unit on an optical table, recorded it at rest, and identified the noise from the slope of the Allan deviation.

[open.4 | normal | -]
We assume that you know variance, standard deviation and white noise, and that your data path delivers complete logs with time stamps. The curves in this video come from a simulated gyroscope with the noise density of the datasheet. The analysis software itself isn't shown, because it's part of your work in the lab.

[open.5 | normal | - | pause]
The video has seven sections. The first three cover the definition of the Allan variance, the noise processes with their slopes, and the extraction of the parameters. The others cover the validation of the software, the design of the measurement, typical artefacts, and the confidence of the estimate.

[open.6 | key | labs, Module 4, "Acceptance criteria"]
After this video, you can explain what the Allan deviation measures, assign the slopes of the curve to noise processes, convert the parameters into datasheet units, plan a static measurement, and state how reliable each part of the curve is.

## def | 1 · Definition of the Allan variance

[def.1 | normal | -]
The first approach to noise is the mean and the standard deviation of a log at rest. For white noise, this is a complete description. For a real gyroscope, it isn't.

[def.2 | normal | -]
The reason is the drift. The bias changes slowly, so the mean of the first hour differs from the mean of the second one. The standard deviation then depends on the length of the log. A longer measurement gives a larger number, and it doesn't converge. It's therefore not a property of the sensor.

[def.3 | normal | Malkin 2016, abstract and §1, pp. 1–2]
The same problem was known from atomic frequency standards. In nineteen sixty six, David Allan proposed a different statistic for them. It doesn't compare the samples with the mean of the whole record. It compares averages over neighbouring intervals.

[def.4 | normal | labs, Module 4, "Background"; Malkin 2016, Eq. (6)]
The definition has three steps. Divide the record into clusters of the duration tau. Average the angular rate in each cluster. Then take the differences between consecutive averages, square them, and compute half of their mean. This is the Allan variance for this tau, and its square root is the Allan deviation.

[def.5 | normal | -]
The factor of one half follows from the difference of two values. If two averages are independent and have the same variance, the variance of their difference is twice as large, and the factor corrects this. For white noise, the Allan deviation therefore equals the ordinary standard deviation of the cluster average.

[def.6 | normal | labs, Module 5, "Model"]
The difference has a second effect. A constant bias is contained in both averages, so it cancels. The Allan deviation says nothing about the initial bias of the sensor. That has to be specified separately, and the filter has to estimate it.

[def.7 | normal | -]
The calculation is repeated for many values of tau, from one sampling interval up to a fraction of the record. The result is a curve, and it's plotted with logarithmic axes. Each point states how much an average over the time tau changes from one interval to the next.

[def.8 | key | labs, Module 4, "Background"; Malkin 2016, Eq. (6)]
The Allan variance is half the mean squared difference of consecutive cluster averages. It converges in the presence of a drift, a constant bias cancels, and as a function of tau, it separates processes with different time scales.

## proc | 2 · Noise processes and slopes

[proc.1 | normal | labs, Module 4, "Background"]
Each noise process has a characteristic slope in this diagram. Three of them matter for the lab.

[proc.2 | normal | labs, Module 4, "Background"; Wheeler et al. 2022, §II, pp. 3–4, Fig. 3]
The first one is white noise of the angular rate. The samples are independent, so the average improves with the square root of the number of samples. The Allan deviation is the noise density, divided by the square root of tau. With logarithmic axes, that's a straight line with a slope of minus one half.

[proc.3 | normal | -]
The slope follows from the integral of the white noise. The angle that accumulates over the time tau has the variance N squared, multiplied by tau. The average rate is this angle, divided by tau. Its variance is therefore N squared, divided by tau, and the square root gives the line.

[proc.4 | normal | ICM-42688-P datasheet, DS-000347, §3.1, Table 1]
The datasheet value of our sensor gives a numerical example. The noise density is two point eight thousandths of a degree per second per square root hertz. For a cluster time of one hundred seconds, the contribution of the white noise is ten times smaller than for one second, so it's about a quarter of a thousandth of a degree per second.

[proc.5 | normal | -]
A sensor with white noise only would reach any accuracy, if the averaging time is long enough. No real gyroscope behaves like this. Beyond a certain time, a longer average no longer helps, because the averaged quantity has changed in the meantime.

[proc.6 | normal | labs, Module 4, "Background"; Wheeler et al. 2022, §II, pp. 3–4, Fig. 3]
This is the second process, the rate random walk. The bias is the sum of many small random steps. The longer two clusters are, the more their averages differ. The Allan deviation increases with the square root of tau, so the slope is plus one half.

[proc.7 | normal | labs, Module 4, "Background"; Hu et al. 2026, §3, p. 5, Eq. (16); Greenhall 1987, Table 2]
Between the two, the curve has a minimum. In many sensors, it's not a sharp transition but a flat region with a slope of zero. This is called the bias instability. It's caused by flicker noise in the electronics, whose power density is proportional to one over the frequency.

[proc.8 | normal | -]
The variances of independent processes add up. The measured curve is therefore the root of the sum of the squares, and in each range of tau, one process dominates. This makes it possible to read several parameters from a single measurement.

[proc.9 | normal | -]
The minimum can be derived from the two outer processes, if the bias instability is neglected. The derivative of the variance with respect to tau is set to zero. The minimum then lies at the square root of three, multiplied by N, and divided by K. This relation is also a consistency check for fitted values of N and K.

[proc.10 | normal | -]
The minimum has a direct meaning for the design. In our simulated example, it lies at about four minutes, with three ten thousandths of a degree per second. If you determine the bias of this gyroscope at rest, an average over four minutes is the best that you can do. A longer one makes the estimate worse.

[proc.11 | key | labs, Module 4, "Background"]
White noise has a slope of minus one half, bias instability a slope of zero, and rate random walk a slope of plus one half. The minimum is the best bias estimate that averaging can provide.

## read | 3 · Extraction of the parameters

[read.1 | normal | labs, Module 4, "Background" and task 7]
The first parameter is the angle random walk, with the symbol N. You fit a line with a slope of exactly minus one half, only in the range where the curve really has this slope. The value of this line at one second is N.

[read.2 | normal | labs, Module 4, "Background" and task 7]
The rate random walk, with the symbol K, is determined in the same way on the right side. The line has a slope of exactly plus one half, and it's evaluated at three seconds.

[read.3 | normal | labs, Module 4, "Background" and "Review"]
The two evaluation times differ, and the lab asks you to explain why, so the answer stays open here. It needs nothing more than the two equations of the lines. The three seconds are far outside of the range in which the line was fitted. The value is an extrapolation, and not a point of the measured curve.

[read.4 | normal | -]
For this reason, the slope is prescribed and not fitted. If the slope is free, a small error in it is multiplied by the distance of the extrapolation. The range of the fit may lie at one thousand seconds. An error of five hundredths in the slope then changes K by about a third.

[read.5 | normal | labs, Module 4, "Background"; Hu et al. 2026, §3, p. 5, Eq. (16)]
The third parameter is the bias instability, with the symbol B. It's the minimum of the curve, divided by zero point six six four. This factor follows from the theory of flicker noise. It's valid if the curve has a flat region. If the minimum is only the intersection of the two other lines, B isn't identified by the measurement.

[read.6 | normal | labs, Module 4, "Rules" and "Background"]
Most of the mistakes come from the units. The calculation uses SI units. Datasheets use degrees, and frequently hours. The angle random walk is given in degrees per square root hour, and the bias instability in degrees per hour.

[read.7 | normal | ICM-42688-P datasheet, DS-000347, §3.1, Table 1]
The conversion is shown for the white noise. One hour has three thousand six hundred seconds, and the square root is sixty. Two point eight thousandths of a degree per second per square root hertz therefore correspond to zero point one seven degrees per square root hour.

[read.8 | normal | -]
The second form has a useful interpretation. If you integrate the white noise for one hour, the standard deviation of the angle is zero point one seven degrees. It increases with the square root of the time. After ten minutes, it's seven hundredths of a degree.

[read.9 | normal | -]
On a satellite, this is the attitude error during an outage of the star tracker, as far as the white noise is concerned. For this gyroscope and ten minutes, it's four minutes of arc. The error of the bias comes in addition, and it's usually larger. This separation shows which parameter limits the design.

[read.10 | key | labs, Module 4, "Background"]
The lines have a prescribed slope, and they're fitted in the range where it's valid. N is read at one second, K at three seconds, and B from a flat minimum. Each value is stated in SI units and in datasheet units.

## val | 4 · Validation of the software

[val.1 | normal | labs, Module 4, task 1]
The lab requires your own implementation of the Allan deviation. Before it processes any measurement, it has to be validated. With real data, the correct result isn't known. With synthetic data, it is.

[val.2 | normal | labs, Module 4, task 1]
Two test signals are required. The first one is white noise with a known standard deviation. The second one is a random walk with a known variance of its increments. Both have the length and the sampling rate of the planned measurement.

[val.3 | normal | labs, Module 4, "Acceptance criteria"]
The acceptance criteria are quantitative. The fitted slope must agree with the theory within five hundredths, and the recovered parameters within five percent.

[val.4 | normal | -]
A correct slope with a wrong parameter indicates an error in the scaling. Examples are a forgotten factor of one half, a confusion of variance and standard deviation, or a wrong relation between the density and the standard deviation of one sample. Such an error only shifts the curve. The slope alone isn't sufficient as a criterion.

[val.5 | normal | labs, Module 4, "Rules"]
Established libraries for this calculation exist. The lab allows them as an independent cross-check, but not as a replacement. Two independent implementations that agree on the same data are strong evidence.

[val.6 | normal | labs, Module 4, "Background"; Wheeler et al. 2022, §II, Eq. (4)]
The lab uses the version with overlapping clusters. The clusters start at every sample, and not only at the end of the previous one. The review of the lab asks what this changes, and what it doesn't change.

[val.7 | normal | -]
The run time has to be considered as well. Three hours at one kilohertz are ten point eight million samples per axis. If each cluster is averaged separately, the calculation takes very long. The averages can be computed from the integrated signal, which is the angle. Each average then needs only two values.

[val.8 | key | labs, Module 4, task 1 and "Acceptance criteria"]
The function is validated with white noise and with a random walk of known strength. The criteria are the slope and the magnitude. The tests stay in the repository, so that they run again after every change.

## setup | 5 · Design of the measurement

[setup.1 | normal | labs, Module 4, task 2]
The measurement takes hours, and a mistake costs the complete run, so it's planned in advance. The board lies on a heavy surface without vibration, away from fans, doors and foot traffic.

[setup.2 | normal | labs, Module 4, task 2 and "Safety"]
The supply is U S B only. A lithium battery must never remain connected without supervision, and this log runs unattended. Place the board on a surface that doesn't burn, and don't cover it.

[setup.3 | normal | labs, Module 4, task 3]
After power on, wait for at least fifteen minutes before the log starts. The board heats itself, and the bias depends on the temperature.

[setup.4 | normal | ICM-42688-P datasheet, DS-000347, comparison table]
The size of this effect can be compared with the noise. The datasheet gives a typical value of about five thousandths of a degree per second per kelvin. If the board warms up by ten kelvin, the bias changes by five hundredths of a degree per second. The minimum of our example curve is more than one hundred times smaller. Without the warm-up, the log contains the temperature, and not the noise.

[setup.5 | normal | labs, Module 4, tasks 2 and 3; ICM-42688-P datasheet, DS-000347, §3.3.2, Table 4]
For this reason, the temperature is recorded together with the rates. The sensor has a thermometer on the chip. With this channel, you can decide later whether a slow change has a thermal cause.

[setup.6 | normal | labs, Module 4, task 4]
The duration follows from the parameter that you want to identify. For the white noise, minutes are sufficient. The rate random walk appears only at long cluster times. The lab requires one hour, and it recommends three.

[setup.7 | normal | -]
The recommendation can be derived from the example. At three times the cluster time of the minimum, the variance of the random walk is nine times larger than the variance of the white noise, so its slope is visible. That's twelve minutes. If the curve is evaluated up to one tenth of the record, the log needs at least two hours.

[setup.8 | normal | labs, Module 4, task 5 and "Acceptance criteria"]
After the log, the data are checked before the analysis. Count the missing sequence numbers. At most one sample in one thousand may be lost, and each gap is listed with its time. An interpolation across a gap has to be documented.

[setup.9 | normal | -]
Qualification campaigns use the same elements. A thermal chamber replaces the warm-up, and a seismic block the heavy table. The test report contains the same information, which is the setup, the environment, the configuration of the unit, and all deviations from the plan.

[setup.10 | key | labs, Module 4, tasks 2 to 5]
The measurement needs a stable surface, a supply over U S B, fifteen minutes of warm-up, a temperature channel, and three hours of data. The completeness of the data is checked before any computation.

## art | 6 · Artefacts in the curve

[art.1 | normal | Greenhall 1987, §II.B, p. 203]
The Allan deviation is a compact statistic, and it can mislead. A paper by Charles Greenhall from nineteen eighty seven lists several cases. Two of them are relevant here.

[art.2 | normal | Greenhall 1987, §II.B, p. 203, item (iv); labs, Module 4, task 5]
The first one is a single spike in the angular rate. It can come from a shock to the table, or from lost samples that were integrated incorrectly. In the angle, it's a step. In the Allan deviation, this one event produces a slope of minus one half, exactly like white noise.

[art.3 | normal | -]
A simulation shows the effect. It contains a quiet gyroscope with one large spike in three hours. The curve is a straight line, and the fit gives a plausible value for N. This value describes the spike, and not the sensor.

[art.4 | normal | Greenhall 1987, §II.C, p. 203]
This case can't be detected from the curve. The paper recommends to look at the raw data first, and this is the correct order of work. In a plot of the rate over the whole record, a spike is visible immediately, and so is a step or a gap.

[art.5 | normal | Greenhall 1987, §II.B, p. 203, item (ii); labs, Module 4, task 5]
The second case is a linear drift of the rate, for example when the room gets warmer over the afternoon. It produces a slope of plus one at long cluster times. It isn't a random process. A line with a slope of plus one half must therefore not be fitted there, because it would give a wrong value for K.

[art.6 | normal | -]
There are two legitimate ways to handle it. Either the measurement is repeated in a more stable environment, or the trend is removed with the measured temperature, and this step is documented. Removing a trend without a physical reason isn't legitimate, because the random walk itself looks like a trend.

[art.7 | normal | labs, Module 4, "Acceptance criteria"]
A third effect appears at the opposite end, at very short cluster times. There, the curve lies below the line of the white noise. The reason is the low-pass filter on the chip, which was configured in the last lab. It smooths the signal, so consecutive samples aren't independent.

[art.8 | normal | -]
The fit for N therefore starts clearly above the time constant of this filter. In the example, with a bandwidth of forty two hertz, the curve follows the line from about one tenth of a second upwards. The report has to name the range of each fit.

[art.9 | key | labs, Module 4, task 5 and "Acceptance criteria"]
A spike looks like white noise, a linear drift has a slope of plus one, and the filter on the chip bends the curve at short cluster times. The raw data and the temperature are therefore examined first.

## conf | 7 · Confidence of the estimate

[conf.1 | normal | labs, Module 4, task 6]
The uncertainty of the curve depends on the cluster time. At short cluster times, each point is an average over millions of differences. At long cluster times, only a few clusters remain, and the curve becomes unreliable.

[conf.2 | normal | labs, Module 4, task 6; Greenhall 1987, §II.A, p. 202, Eq. (5)]
A simple estimate of the relative error depends only on the number n of independent clusters. It's one divided by the square root of two times n minus one. Greenhall calls it naive, and he warns against using it for fewer than four clusters.

[conf.3 | normal | -]
With ten clusters, the relative error is twenty four percent. With three clusters, it would be fifty percent. In the second case, the error bar itself has no meaning anymore.

[conf.4 | normal | labs, Module 4, task 6; Nirmal et al. 2016, §3.2, p. 4]
A common limit for the evaluation is one tenth of the length of the record. The lab uses it, and the balloon payload as well. For a log of three hours, that's eighteen minutes. The curve may be computed beyond this limit, but no parameter should be derived from it.

[conf.5 | normal | -]
A simulation demonstrates the effect. We generated twelve records of three hours with identical parameters. Up to one minute, the curves are practically the same. At eighteen minutes, they differ considerably, although it's always the same sensor model. A wave on the right side of a curve is therefore not a feature of the sensor.

[conf.6 | normal | labs, Module 4, task 7]
This has a consequence for K. If the log doesn't show a clear slope of plus one half, then K can't be determined. The correct statement is an upper bound. K is at most as large as a line through the last reliable point permits.

[conf.7 | normal | -]
An upper bound is a useful result for the filter design, because it's conservative. A number without a visible slope looks more precise, but it has no basis in the data. A review will ask for the range of the fit, and there would be no answer.

[conf.8 | key | labs, Module 4, tasks 6 and 7]
The uncertainty increases with the cluster time. The curve is evaluated up to one tenth of the record and drawn with error bars. If the slope of plus one half isn't visible, the result for K is an upper bound.

## recap | Summary

[recap.1 | normal | -]
The Allan deviation compares the averages of consecutive clusters. It separates the white noise, the bias instability and the rate random walk by their slopes.

[recap.2 | normal | -]
The parameters N, B and K come from lines with a prescribed slope and from a flat minimum. They're valid only together with the range of the fit, the temperature record and the error bars.

[recap.3 | normal | -]
The order of work is part of the method. The validated software comes first, then the planned measurement, then the check of the raw data, and only then the curve.

[recap.4 | plain | labs, Module 4]
The lab in Module four takes five to eight hours, and during most of this time, the board records without supervision. Start with the synthetic tests, because the first long log should meet a function that already works.

[recap.5 | plain | -]
The next video turns these parameters into a simulation model of your gyroscope. It covers the discretisation of the noise, the comparison of the model with the measurement, and the interface to the Kalman filter.
