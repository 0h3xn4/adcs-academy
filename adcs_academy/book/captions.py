"""Captions of the printed figures, and the slider settings they are drawn with.

A figure on paper does not move, so its caption says what the picture shows.
Key: the function that draws the figure, or the lesson id for a figure that
the lesson code draws itself. One entry per printed figure, in page order.
``sliders`` replaces slider defaults that make a poor printed figure.
"""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class Print:
    caption: str
    sliders: dict = field(default_factory=dict)


CAPTIONS: dict[str, list[Print]] = {
    "axis_angle_explorer": [Print(
        "Frame N (grey, dashed) turned by 60° about the axis e (black, dashed) gives frame B "
        "(coloured). The axis has the azimuth 30° and the elevation 40° in N.")],
    "euler_explorer": [Print(
        "Frame B (coloured) after the 3-2-1 sequence yaw 30°, pitch 20°, roll 10° from frame N "
        "(grey, dashed).")],
    "gimbal_lock_rates": [Print(
        "Largest 3-2-1 Euler angle rate that a constant body rate needs, versus pitch. The body "
        "rate (dashed) stays the same; the Euler rate grows without limit towards 90°.")],
    "double_cover": [Print(
        "Quaternion components for a rotation from 0° to 720° about one fixed axis. After 360° "
        "the frame is back, but each component has changed its sign.")],
    "inertia_explorer": [Print(
        "Principal moments of a satellite with one solar panel, versus the panel angle about the "
        "boom (boom length 1 m). The numbers below the figure belong to the panel angle 0°, "
        "marked with dots.")],
    "polhode_explorer": [Print(
        "Paths of the angular momentum vector on the momentum sphere, seen in the body, for "
        "one $\\|\\mathbf H\\|$ and several energies (principal moments 4, 6 and 8 kg m²). Solid: around "
        "the major axis 3. Dashed: around the minor axis 1.")],
    "intermediate_axis_demo": [Print(
        "Body rates of a torque-free spin about the intermediate axis with a perturbation of "
        "0.001 rad/s. The spin axis flips again and again.")],
    "nutation_cones": [
        Print("Oblate body (transverse moment 10, axial moment 14 kg m²): paths of the symmetry "
              "axis $\\mathbf b_3$ and of the direction of $\\boldsymbol\\omega$ around the fixed angular momentum $\\mathbf H$, in "
              "inertial space."),
        Print("The same for a prolate body (transverse moment 10, axial moment 4 kg m²). "
              "Compare the order of $\\mathbf b_3$, $\\boldsymbol\\omega$ and $\\mathbf H$ with the oblate body.")],
    "conic_explorer": [Print(
        "Orbit of a satellite that leaves the radius 7000 km horizontally with 1.2 times "
        "the circular speed. The Earth is drawn to scale.", {"speed_ratio": 1.2})],
    "elements_explorer": [Print(
        "Orbit with e = 0.3, i = 50°, RAAN 40° and argument of perigee 60°; the satellite is at "
        "the true anomaly 30°. Semi-major axis 20,000 km. The grey circle lies in the equator "
        "plane.")],
    "kepler_equation_plot": [Print(
        "Left: mean anomaly M versus eccentric anomaly E for four eccentricities. Right: the "
        "slope dM/dE.")],
    "eci_vs_ecef": [Print(
        "Six hours of a circular orbit at 420 km altitude and 51.6° inclination. Left: in ECI, "
        "seen from the north. Centre: the same orbit in ECEF. Right: its ground track.")],
    "j2_osculating_elements": [Print(
        "Osculating semi-major axis, RAAN and argument of perigee under J2 for two days "
        "(altitude 700 km, e = 0.01, i = 50°).")],
    "energy_two_ways": [Print(
        "Relative change of the specific energy under J2. The two-body energy oscillates; the "
        "energy with the J2 potential stays constant.")],
    "sun_sync_curve": [Print(
        "Inclination of a circular Sun-synchronous orbit versus altitude. The dot marks "
        "550 km.")],
    "atmosphere_plot": [Print(
        "Density of the course atmosphere versus altitude on a logarithmic scale. Each band has "
        "its own scale height.")],
    "ground_track_iss": [Print(
        "Ground track of the ISS for three hours after the epoch of the example TLE, computed "
        "with SGP4.")],
    "sampling_explorer": [Print(
        "2000 samples of a two-dimensional Gaussian with the standard deviations 2 and 1 and "
        "the correlation coefficient 0.6, with its 1-sigma and 2-sigma ellipses.")],
    "conditioning_demo": [Print(
        "Relative error of a polynomial fit to exact data, versus the condition number of H. "
        "The error of the normal equations grows with the square of the condition number, the "
        "error of the orthogonal method (QR or SVD) only in proportion to it.")],
    "kf_batch_demo": [Print(
        "Estimates of a random constant from k measurements. The Kalman filter with Q = 0 and "
        "the batch least-squares solution agree at every step.")],
    "discretization_demo": [Print(
        "Left: elements of the discrete process noise covariance of the constant-velocity model "
        "versus the time step. Right: the correlation of position and velocity noise, which does "
        "not depend on the time step.")],
    "consistency_demo": [Print(
        "Average NEES and NIS of 100 Monte Carlo runs of a constant-velocity tracker with the "
        "correct process noise. Green: the 95 % chi-square bounds.")],
    "smoother_demo": [Print(
        "Position errors of a Kalman filter and of the RTS smoother on the same data, with "
        "their 2-sigma bands. At the last step the two agree.")],
    "linearization_banana": [Print(
        "Range and bearing fix at 100 m with a range noise of 2 m and a bearing noise of 15° "
        "(1 sigma): the samples lie on an arc. Green: their mean and 2-sigma ellipse. Red, "
        "dashed: the linearised result.")],
    "wahba_geometry": [Print(
        "Attitude error about each body axis from two vector measurements 90° apart, each with "
        "a noise of 0.5° (1 sigma) per axis.")],
    "second_order_explorer": [Print(
        "Unit step response and poles of a second-order system with $\\zeta$ = 0.4 and "
        "$\\omega_n$ = 2 rad/s. Grey: the 2 % band.")],
    "loop_plots": [Print(
        "Bode plot with the gain and phase crossover, and Nyquist plot near the point −1, of "
        "L(s) = 4/(s(s + 1)(s + 2)). The circle around −1 has the radius $1/M_s$.")],
    "windup_demo": [Print(
        "PI control of the plant 1/(s + 0.5) with the limit $|u| \\le 1$, so y cannot exceed 2. "
        "The setpoint 3 is out of reach. Without anti-windup the output leaves the limit long "
        "after the setpoint has dropped to 1.")],
    "m07.L3": [Print(
        "LQR for the double integrator from x = 1: position (left) and input (right) for four "
        "control weights R.")],
    "unwinding_demo": [Print(
        "Slew about one axis from 300°. Without the sign of $\\delta q_4$ the controller turns the "
        "body back by 300°; with it, the body turns the short way, by 60°, to 360°.")],
    "cascade_steps": [Print(
        "Attitude step response of a cascade with an inner crossover of 40 rad/s. The ratio is "
        "the inner divided by the outer crossover frequency; PM is the phase margin of the "
        "outer loop.")],
    "transfer_compare": [Print(
        "Total delta-v of the Hohmann transfer and of bi-elliptic transfers, in units of the "
        "initial circular speed, versus $R = r_2/r_1$. Where $r_2 > r_b$, the bi-elliptic "
        "curve uses $r_b = r_2$ and equals the Hohmann transfer.")],
    "pass_geometry": [Print(
        "Range, range rate and elevation of a satellite at 500 km altitude during its passes "
        "over one ground station in 24 hours. The station rotates with the Earth.")],
    "cw_explorer": [Print(
        "Relative motion in the orbit plane over three orbits, for a start 100 m above the "
        "target with zero relative velocity. The crosses mark each completed orbit.")],
    "gravity_turn_fan": [Print(
        "Gravity turns over a flat Moon from the same start speed with different initial "
        "flight-path angles. Left: path. Right: flight-path angle versus time.")],
    "descent_tgo_explorer": [Print(
        "Left: thrust acceleration of a minimum-energy descent with a flight time of 70 s. "
        "Right: the delta-v of the descent versus the flight time; the line marks 70 s.")],
    "open_loop_hover": [Print(
        "Quadrotor with exact hover thrust and no control, released with a roll angle of 1°. "
        "Left: position versus time. Right: path in the east-up plane.")],
    "complementary_filter_bode": [Print(
        "Frequency response of the linearised complementary filter for one tilt axis "
        "(k = 0.003, 250 Hz).")],
    "pass_count_spread": [Print(
        "Distribution of the observed pass fraction for campaigns of 30, 100 and 300 runs of "
        "a vehicle with the true pass probability 0.97.")],
}
