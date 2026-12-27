#!/usr/bin/env python3
"""The tool of the cFS drone lab (labs/m10_cfs_flight_computer.md).

It downloads and builds NASA's core Flight System (cFS), plays the drone if
you have none, and is a small ground station. It needs Linux (on Windows:
WSL), git, cmake and gcc, and only the Python standard library.

    python3 labs/cfs/lab.py setup      download cFS, make your folder labs/m10/cfs
    python3 labs/cfs/lab.py build      compile cFS and your app
    python3 labs/cfs/lab.py start      run cFS (add --port /dev/ttyACM0 for a real drone)
    python3 labs/cfs/lab.py drone      a simulated drone
    python3 labs/cfs/lab.py listen     show telemetry and events
    python3 labs/cfs/lab.py send ...   send a command, see "send --help"
    python3 labs/cfs/lab.py check      test your work, stage by stage

The code of cFS is NASA's (Apache License 2.0). It is downloaded from
github.com/nasa/cFS and not changed. NASA has not checked this lab.
"""

from __future__ import annotations

import argparse
import math
import os
import random
import shutil
import signal
import socket
import struct
import subprocess
import sys
import threading
import time
from pathlib import Path

if not sys.platform.startswith("linux"):
    raise SystemExit("lab.py: this lab needs Linux. On Windows, use WSL: see docs/setup-details.md.")

import pty
import termios
import tty

CFS_URL = "https://github.com/nasa/cFS"
CFS_TAG = "v7.0.1"
CFS_COMMIT = "088b2fa828db9ff7e00733f1908e0eeb59f66ce3"
CFS_PARTS = ("cfe", "osal", "psp", "apps/ci_lab", "apps/to_lab", "apps/sch_lab",
             "apps/lc", "apps/sc", "apps/sample_app", "tools/elf2cfetbl", "tools/tblCRCTool", "tools/commandline-tools")

KIT = Path(__file__).resolve().parent
COURSE = KIT.parents[1]
MINE = Path(os.environ.get("DRONE_LAB_MINE") or COURSE / "labs" / "m10" / "cfs")
HOME = Path(os.environ.get("DRONE_LAB_HOME") or Path.home() / "cfs-lab")
CFS = HOME / "cFS"
BUILD = CFS / "build-drone"
EXE = BUILD / "exe" / "cpu1"
FAKE_PORT = HOME / "simulated-drone"

CMD_PORT, TLM_PORT = 1234, 2234
STANDBY, ACTIVE, SAFE = 0, 1, 2
MODES = {STANDBY: "standby", ACTIVE: "active", SAFE: "safe"}

# Message IDs: drone_msgs.h, and the defaults of cFS v7.0.1
IO_CMD, ATT_CMD = 0x18D0, 0x18D2
IO_HK, IMU, ATT_HK, ATT = 0x08D0, 0x08D1, 0x08D2, 0x08D3
ES_CMD, TBL_CMD, TO_CMD, LC_CMD, SC_CMD, EVENT = 0x1806, 0x1804, 0x1880, 0x18A4, 0x18A9, 0x0808

GRAVITY = 9.80665


class LabError(Exception):
    """A problem with a message for the learner."""


# ---- Frames on the cable (the same as drone_frame.c) -------------------------

FRAME_IMU, FRAME_MODE = 1, 2
IMU_CONTENT = struct.Struct("<II3f3fB3x")


def crc16(data: bytes) -> int:
    crc = 0xFFFF
    for byte in data:
        crc ^= byte << 8
        for _ in range(8):
            crc = ((crc << 1) ^ 0x1021 if crc & 0x8000 else crc << 1) & 0xFFFF
    return crc


def frame(kind: int, content: bytes) -> bytes:
    body = bytes([kind, len(content)]) + content
    return b"\xA5\x5A" + body + struct.pack("<H", crc16(body))


def read_frames(buffer: bytearray) -> list[tuple[int, bytes]]:
    """Takes all complete good frames out of the buffer."""
    out = []
    while (at := buffer.find(b"\xA5\x5A")) >= 0:
        del buffer[:at]
        if len(buffer) < 4 or len(buffer) < buffer[3] + 6:
            return out
        end = buffer[3] + 6
        body = bytes(buffer[2:end - 2])
        if struct.unpack("<H", buffer[end - 2:end])[0] == crc16(body):
            out.append((body[0], body[2:]))
            del buffer[:end]
        else:
            del buffer[:2]
    return out


# ---- Attitude of the simulated drone (quaternions scalar last, as in gnc.h) ----

def quat_mult(q, p):
    """q (x) p with A(q (x) p) = A(q) A(p), as in Module 1."""
    x, y, z, w = q
    a, b, c, d = p
    return (w * a + d * x - (y * c - z * b), w * b + d * y - (z * a - x * c),
            w * c + d * z - (x * b - y * a), w * d - x * a - y * b - z * c)


def quat_from_angles(roll: float, pitch: float, yaw: float):
    """3-2-1 angles in degrees to the attitude quaternion."""
    q = (0.0, 0.0, 0.0, 1.0)
    for axis, angle in ((2, yaw), (1, pitch), (0, roll)):
        part = [0.0, 0.0, 0.0, math.cos(math.radians(angle) / 2)]
        part[axis] = math.sin(math.radians(angle) / 2)
        q = quat_mult(part, q)
    return q


def down_in_body(q):
    """World "down" in body axes, the third column of A(q)."""
    x, y, z, w = q
    return (2 * (x * z - w * y), 2 * (y * z + w * x), w * w - x * x - y * y + z * z)


def angle_between(q, p) -> float:
    """Angle of the rotation between two attitudes, in degrees."""
    dot = abs(sum(a * b for a, b in zip(q, p)))
    return math.degrees(2 * math.acos(min(1.0, dot)))


def tilt_deg(q) -> float:
    return math.degrees(math.acos(max(-1.0, min(1.0, down_in_body(q)[2]))))


class SimulatedDrone:
    """Sends IMU frames at 100 Hz on a pseudo serial port, and obeys mode frames."""

    RATE = 100
    LINK_TIMEOUT = 3.0  # without a mode frame the drone goes to SAFE by itself

    def __init__(self, link: Path, start=(0.0, 0.0, 0.0), clock_us: int = 0, seed: int = 1):
        self.master, self.slave = pty.openpty()
        tty.setraw(self.slave, termios.TCSANOW)
        os.set_blocking(self.master, False)
        link.parent.mkdir(parents=True, exist_ok=True)
        link.unlink(missing_ok=True)
        link.symlink_to(os.ttyname(self.slave))
        self.link = link
        self.random = random.Random(seed)
        self.angles = self._from = self._to = tuple(start)
        self._move_start, self._move_secs = 0, 0.0
        self.clock_us, self.seq = clock_us, 0
        self.mode, self.mode_log = STANDBY, []
        self.on_mode = None    # called with the new mode and the reason
        self.truth: dict[int, tuple] = {}
        self.sent = 0
        self.drop = 0          # leave out the next n frames
        self.nan = False       # send one sample that is not a number
        self.noise_bytes = b""  # bytes of a disturbed cable before the next frame
        self.silent = False    # an unplugged cable
        self._last_command = None
        self._buffer = bytearray()
        self._q = quat_from_angles(*start)
        self._stop = threading.Event()
        self._thread = threading.Thread(target=self._run, daemon=True)

    def start(self) -> "SimulatedDrone":
        self._thread.start()
        return self

    def close(self) -> None:
        self._stop.set()
        self._thread.join(2)
        self.link.unlink(missing_ok=True)
        os.close(self.master)
        os.close(self.slave)

    def turn_to(self, roll: float, pitch: float, yaw: float, secs: float) -> None:
        """Turns smoothly, and returns when the attitude is reached."""
        self._from, self._to = self.angles, (roll, pitch, yaw)
        self._move_start, self._move_secs = self.seq, secs
        while self._move_secs:
            time.sleep(0.005)

    def _set_mode(self, mode: int, why: str) -> None:
        if mode != self.mode:
            self.mode = mode
            self.mode_log.append((time.monotonic(), mode, why))
            if self.on_mode:
                self.on_mode(mode, why)

    def _run(self) -> None:
        due = time.monotonic()
        while not self._stop.is_set():
            due += 1 / self.RATE
            time.sleep(max(0.0, due - time.monotonic()))
            self._receive()
            self._sample()

    def _receive(self) -> None:
        try:
            self._buffer += os.read(self.master, 4096)
        except (BlockingIOError, OSError):
            pass
        now = time.monotonic()
        for kind, content in read_frames(self._buffer):
            if kind == FRAME_MODE and len(content) == 4 and content[0] in MODES:
                self._last_command = now
                # Only a new power-on leaves SAFE, so that nothing starts again by itself.
                if self.mode != SAFE:
                    self._set_mode(content[0], "command")
        if self.mode == ACTIVE and now - self._last_command > self.LINK_TIMEOUT:
            self._set_mode(SAFE, "no sign of life from the flight computer")

    def _sample(self) -> None:
        self.seq += 1
        self.clock_us = (self.clock_us + 1_000_000 // self.RATE) % 2**32
        if self._move_secs:
            s = min(1.0, (self.seq - self._move_start) / self.RATE / self._move_secs)
            smooth = s * s * (3 - 2 * s)
            self.angles = tuple(a + (b - a) * smooth for a, b in zip(self._from, self._to))
            if s >= 1.0:
                self._move_secs = 0.0
        before, self._q = self._q, quat_from_angles(*self.angles)
        x, y, z, w = quat_mult(self._q, (-before[0], -before[1], -before[2], before[3]))
        if w < 0:
            x, y, z, w = -x, -y, -z, -w
        half = math.sqrt(x * x + y * y + z * z)
        scale = 2 * math.atan2(half, w) / half * self.RATE if half > 1e-12 else 0.0
        gauss = self.random.gauss
        gyro = [scale * v + gauss(0, 0.002) for v in (x, y, z)]
        accel = [-GRAVITY * v + gauss(0, 0.05) for v in down_in_body(self._q)]
        if self.nan:
            gyro[1], self.nan = math.nan, False
        self.truth[self.seq] = self._q
        if self.silent:
            return
        if self.drop:
            self.drop -= 1
            return
        data = self.noise_bytes + frame(
            FRAME_IMU, IMU_CONTENT.pack(self.seq, self.clock_us, *gyro, *accel, self.mode))
        self.noise_bytes = b""
        try:
            os.write(self.master, data)
            self.sent += 1
        except BlockingIOError:
            pass  # nobody reads the port


# ---- Ground station -----------------------------------------------------------

def command(mid: int, code: int, payload: bytes = b"") -> bytes:
    """A command packet: CCSDS header, function code, checksum, payload."""
    packet = bytearray(struct.pack(">HHHBB", mid, 0xC000, 1 + len(payload), code, 0) + payload)
    check = 0xFF
    for byte in packet:
        check ^= byte
    packet[7] = check
    return bytes(packet)


def text(value: str, length: int) -> bytes:
    return value.encode().ljust(length, b"\0")


def parse(packet: bytes) -> tuple[int, dict]:
    """Message ID and content of a telemetry packet of this lab."""
    mid = struct.unpack(">H", packet[:2])[0]
    body = packet[16:]
    if mid == EVENT:
        app, number, kind = struct.unpack_from("=20sHH", body)
        return mid, {"app": app.split(b"\0")[0].decode(), "id": number, "type": kind,
                     "text": body[32:154].split(b"\0")[0].decode(errors="replace")}
    layouts = {
        IMU: ("<II3f3fB", ("Seq", "Time", "Gx", "Gy", "Gz", "Ax", "Ay", "Az", "Mode")),
        IO_HK: ("<BBBBIII", ("Commands", "Errors", "PortOpen", "Mode", "Good", "Bad", "Lost")),
        ATT: ("<I4ff", ("Seq", "Q1", "Q2", "Q3", "Q4", "Tilt")),
        ATT_HK: ("<BB2xIIIff", ("Commands", "Errors", "Steps", "Lost", "BadSamples", "K", "Gate")),
    }
    if mid not in layouts:
        return mid, {}
    layout, names = layouts[mid]
    if len(body) < struct.calcsize(layout):
        return mid, {}
    return mid, dict(zip(names, struct.unpack_from(layout, body)))


class Ground:
    """Sends commands and collects telemetry."""

    def __init__(self, listen: bool = True):
        self.out = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.last: dict[int, dict] = {}
        self.attitudes: list[tuple[float, dict]] = []
        self.imu_count = 0
        self.heard = -math.inf  # time of the last packet
        self.events: list[dict] = []
        self.show = None
        if not listen:
            return
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        try:
            self.sock.bind(("127.0.0.1", TLM_PORT))
        except OSError as e:
            raise LabError(f"UDP port {TLM_PORT} is in use. Stop the other 'listen' or 'check' first.") from e
        threading.Thread(target=self._receive, daemon=True).start()

    def _receive(self) -> None:
        while True:
            mid, data = parse(self.sock.recv(4096))
            self.heard = time.monotonic()
            if not data:
                continue
            self.last[mid] = data
            if mid == ATT:
                self.attitudes.append((time.monotonic(), data))
            elif mid == IMU:
                self.imu_count += 1
            elif mid == EVENT:
                self.events.append(data)
            if self.show:
                self.show(mid, data)

    def send(self, mid: int, code: int, payload: bytes = b"") -> None:
        self.out.sendto(command(mid, code, payload), ("127.0.0.1", CMD_PORT))

    def enable_telemetry(self) -> None:
        self.send(TO_CMD, 6, text("127.0.0.1", 16))

    def mode(self, mode: int) -> None:
        self.send(IO_CMD, 2, struct.pack("<B3x", mode))

    def restart(self, app: str) -> None:
        self.send(ES_CMD, 6, text(app, 20))

    def load(self, file: str) -> None:
        self.send(TBL_CMD, 2, text(file, 64))

    def validate(self, table: str) -> None:
        self.send(TBL_CMD, 4, struct.pack("<H", 0) + text(table, 40))

    def activate(self, table: str) -> None:
        self.send(TBL_CMD, 5, text(table, 40))

    def abort(self, table: str) -> None:
        self.send(TBL_CMD, 9, text(table, 40))

    def arm(self) -> None:
        """Limit Checker active, command sequence (RTS) 3 enabled."""
        self.send(LC_CMD, 2, struct.pack("<HH", 1, 0))
        self.send(SC_CMD, 7, struct.pack("<HH", 3, 0))


# ---- Set up, build, start -------------------------------------------------------

def run(*cmd, cwd=None, env=None) -> None:
    print("$", " ".join(str(c) for c in cmd), flush=True)
    if subprocess.run([str(c) for c in cmd], cwd=cwd, env=env).returncode:
        raise LabError("this command failed, see the lines above: " + " ".join(str(c) for c in cmd))


def cmd_setup(_args) -> None:
    missing = [t for t in ("git", "cmake", "make", "gcc") if shutil.which(t) is None]
    if missing:
        raise LabError(f"missing: {', '.join(missing)}. On Ubuntu: sudo apt install git cmake build-essential")
    if not (CFS / ".git").is_dir():
        HOME.mkdir(parents=True, exist_ok=True)
        run("git", "-c", "advice.detachedHead=false", "clone", "--depth", "1", "--branch", CFS_TAG, CFS_URL, CFS)
    commit = subprocess.run(["git", "rev-parse", "HEAD"], cwd=CFS, capture_output=True, text=True).stdout.strip()
    if commit != CFS_COMMIT:
        raise LabError(f"{CFS} is not cFS {CFS_TAG} ({commit or 'no commit'}). Delete the folder and try again.")
    run("git", "submodule", "update", "--init", "--depth", "1", "--", *CFS_PARTS, cwd=CFS)
    for source in sorted((KIT / "start").rglob("*")):
        target = MINE / source.relative_to(KIT / "start")
        if source.is_file() and not target.exists():
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source, target)
            print("new file:", target)
    print(f"\ncFS {CFS_TAG} is in {CFS}\nYour files are in {MINE}\nNext: python3 labs/cfs/lab.py build")


def copy_if_changed(source: Path, target: Path) -> None:
    if not target.is_file() or target.read_bytes() != source.read_bytes():
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, target)


def build(quiet: bool = False) -> None:
    if not (CFS / "cfe" / "cmake").is_dir() or not (MINE / "mission").is_dir():
        raise LabError("run 'python3 labs/cfs/lab.py setup' first")
    # The mission folder: NASA's small example, with your files over it.
    mission = CFS / "drone_defs"
    names = set()
    for layer in (CFS / "simple_defs", MINE / "mission"):
        for source in layer.rglob("*"):
            if source.is_file():
                names.add(source.relative_to(layer))
    for old in [p for p in mission.rglob("*") if p.is_file()] if mission.is_dir() else []:
        if old.relative_to(mission) not in names:
            old.unlink()
    for name in sorted(names):
        mine = MINE / "mission" / name
        copy_if_changed(mine if mine.is_file() else CFS / "simple_defs" / name, mission / name)
    env = dict(os.environ, CFS_APP_PATH=f"{KIT / 'apps'}:{MINE}",
               DRONE_GNC_DIR=os.environ.get("DRONE_GNC_DIR") or str(COURSE / "workspace" / "m10_c"))
    # cmake remembers where the apps are. After a move of a folder, build all again.
    folders = "\n".join((env["CFS_APP_PATH"], env["DRONE_GNC_DIR"]))
    marker = BUILD / "drone_folders.txt"
    if BUILD.is_dir() and (not marker.is_file() or marker.read_text(encoding="utf-8") != folders):
        shutil.rmtree(BUILD)
    BUILD.mkdir(exist_ok=True)
    marker.write_text(folders, encoding="utf-8")
    log = HOME / "build.log"
    with open(log, "w", encoding="utf-8") as out:
        for cmd in (["cmake", "-DMISSIONCONFIG=drone", "-DSIMULATION=native", "-DCMAKE_BUILD_TYPE=debug",
                     "-DCMAKE_INSTALL_PREFIX=/exe", str(CFS / "cfe")],
                    ["make", f"-j{os.cpu_count() or 1}", f"DESTDIR={BUILD}", "mission-install"]):
            if subprocess.run(cmd, cwd=BUILD, env=env, stdout=out, stderr=subprocess.STDOUT).returncode:
                out.flush()
                lines = [line for line in log.read_text(encoding="utf-8", errors="replace").splitlines()
                         if not line.startswith(("[", "-- "))]
                bad = [i for i, line in enumerate(lines) if "error" in line.lower()]
                first = max(0, bad[0] - 4) if bad else max(0, len(lines) - 25)
                print("\n".join(lines[first:first + 25]))
                raise LabError(f"the build failed. All lines: {log}")
    if not quiet:
        print(f"The build is ready: {EXE}\nNext: python3 labs/cfs/lab.py start")


def start_cfs(port: str, output=None) -> subprocess.Popen:
    if not (EXE / "core-cpu1").is_file():
        raise LabError("run 'python3 labs/cfs/lab.py build' first")
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as probe:
        try:
            probe.bind(("", CMD_PORT))
        except OSError as e:
            raise LabError(f"UDP port {CMD_PORT} is in use. Is another cFS running?") from e
    # -R PO: a power-on reset, so nothing is left from the last run.
    return subprocess.Popen(["./core-cpu1", "-R", "PO"], cwd=EXE, stdin=subprocess.DEVNULL, stdout=output,
                            stderr=subprocess.STDOUT if output else None, env=dict(os.environ, DRONE_PORT=port))


def stop_cfs(process: subprocess.Popen) -> None:
    if process.poll() is None:
        process.send_signal(signal.SIGINT)
        try:
            process.wait(8)
        except subprocess.TimeoutExpired:
            process.kill()
            process.wait()


def cmd_build(_args) -> None:
    build()


def cmd_start(args) -> None:
    if hasattr(os, "geteuid") and os.geteuid() == 0:
        print("Note: start cFS as a normal user. As root it can ask for more than this Linux allows.")
    process = start_cfs(args.port)
    try:
        process.wait()
    except KeyboardInterrupt:
        stop_cfs(process)


def cmd_drone(_args) -> None:
    drone = SimulatedDrone(FAKE_PORT)
    drone.on_mode = lambda mode, why: print(f"mode: {MODES[mode]} ({why})", flush=True)
    drone.start()
    print(f"The simulated drone is on {FAKE_PORT}, level and at rest.\n"
          "Type: roll pitch yaw [seconds], in degrees. Example: 30 0 0 2\n"
          "Other inputs: drop 10 (lose 10 samples), unplug, plug, quit")
    try:
        for line in sys.stdin:
            words = line.split()
            if words[:1] == ["quit"]:
                break
            try:
                if words[:1] == ["drop"]:
                    drone.drop = int(words[1])
                elif words[:1] in (["unplug"], ["plug"]):
                    drone.silent = words[0] == "unplug"
                elif words:
                    values = [float(w) for w in words]
                    drone.turn_to(*values[:3], max(0.1, values[3]) if len(values) > 3 else 2.0)
            except (ValueError, IndexError, TypeError):
                print("not understood. Example: 30 0 0 2")
    except KeyboardInterrupt:
        pass
    finally:
        drone.close()


def cmd_listen(_args) -> None:
    ground = Ground()

    def show(mid: int, data: dict) -> None:
        if mid == EVENT:
            print(f"event  {data['app']}: {data['text']}")
        elif mid == IO_HK:
            print(f"drone  mode {MODES.get(data['Mode'], data['Mode'])}, port {'open' if data['PortOpen'] else 'closed'}, "
                  f"{data['Good']} good frames, {data['Bad']} bad, {data['Lost']} samples lost")
        elif mid == ATT_HK:
            a = ground.last.get(ATT)
            print(f"att    {data['Steps']} steps, K {data['K']:g}, gate {data['Gate']:g}"
                  + (f", tilt {a['Tilt']:.1f} deg, q {a['Q1']:.3f} {a['Q2']:.3f} {a['Q3']:.3f} {a['Q4']:.3f}"
                     if a else ", no attitude yet"))

    ground.show = show
    print("Waiting for cFS. Stop with Ctrl+C.")
    try:
        while True:
            if time.monotonic() - ground.heard > 2:
                ground.enable_telemetry()  # cFS starts later, or it started again
            time.sleep(0.5)
    except KeyboardInterrupt:
        pass


def cmd_send(args) -> None:
    ground, words = Ground(listen=False), args.words
    app_command = {"DRONE_IO": IO_CMD, "DRONE_ATT": ATT_CMD}
    modes = {name: number for number, name in MODES.items()}
    try:
        what, rest = words[0], words[1:]
        if what == "noop":
            ground.send(app_command[rest[0].upper()], 0)
        elif what == "mode":
            ground.mode(modes[rest[0]])
        elif what in ("load", "validate", "activate", "abort", "restart"):
            getattr(ground, what)(rest[0])
        elif what == "arm":
            ground.arm()
        else:
            raise KeyError(what)
    except (IndexError, KeyError) as e:
        raise LabError("commands: noop DRONE_IO | noop DRONE_ATT | mode standby|active|safe | load /cf/FILE.tbl | "
                       "validate TABLE | activate TABLE | abort TABLE | restart APP | arm") from e
    print("sent:", " ".join(words))


# ---- Check --------------------------------------------------------------------

class Check:
    """Runs your cFS against the simulated drone and looks at the telemetry."""

    TABLE = "DRONE_ATT.Gains"

    def __init__(self, stage: int):
        self.stage, self.failed = stage, 0

    def result(self, ok: bool, what: str, detail: str = "") -> bool:
        print(f"  {'ok  ' if ok else 'FAIL'}  {what}{'' if ok or not detail else ': ' + detail}", flush=True)
        self.failed += not ok
        return ok

    @staticmethod
    def wait(condition, secs: float) -> bool:
        end = time.monotonic() + secs
        while time.monotonic() < end:
            if condition():
                return True
            time.sleep(0.02)
        return bool(condition())

    def saw(self, app: str, words: str, since: int = 0) -> bool:
        return any(e["app"] == app and words.lower() in e["text"].lower() for e in self.ground.events[since:])

    def errors(self, since: float) -> list[tuple[float, float]]:
        """(attitude error, error of the tilt field) of each attitude message after a time."""
        out = []
        for at, a in list(self.ground.attitudes):
            truth = self.drone.truth.get(a["Seq"])
            if at >= since and truth:
                q = (a["Q1"], a["Q2"], a["Q3"], a["Q4"])
                good = all(math.isfinite(v) for v in (*q, a["Tilt"])) and abs(sum(v * v for v in q) - 1) < 1e-3
                out.append((angle_between(q, truth), abs(a["Tilt"] - tilt_deg(truth))) if good else (999.0, 999.0))
        return out

    def run(self) -> int:
        log = HOME / "check.log"
        FAKE_PORT.parent.mkdir(parents=True, exist_ok=True)
        # The clock of the drone overflows after 22 s. Stage 2 waits for it.
        self.drone = SimulatedDrone(FAKE_PORT, start=(10.0, 0.0, 0.0), clock_us=2**32 - 22_000_000).start()
        self.ground = Ground()
        with open(log, "w", encoding="utf-8") as output:
            self.process = start_cfs(str(FAKE_PORT), output)
            try:
                for number, test in enumerate((self.stage1, self.stage2, self.stage3, self.stage4, self.stage5), 1):
                    if number > self.stage:
                        break
                    print(f"Stage {number}")
                    if not test():
                        print(f"\nStage {number} is not complete. Output of cFS: {log}")
                        return 1
            finally:
                stop_cfs(self.process)
                self.drone.close()
        print("\nAll checked stages are complete.")
        return 0

    def stage1(self) -> bool:
        ground, drone = self.ground, self.drone

        def connected() -> bool:
            ground.enable_telemetry()
            time.sleep(0.2)
            return IMU in ground.last
        if not self.result(self.wait(connected, 25), "cFS runs, and the IMU data of the drone is on the software bus"):
            return False
        ground.send(IO_CMD, 0)
        self.result(self.wait(lambda: self.saw("DRONE_IO", "no-op"), 3), "DRONE_IO answers a no-op command")
        count = ground.imu_count
        time.sleep(2)
        self.result(ground.imu_count - count > 180, "100 samples a second arrive on the ground",
                    f"{(ground.imu_count - count) / 2:.0f} a second")
        ground.mode(ACTIVE)
        self.result(self.wait(lambda: drone.mode == ACTIVE, 2), "the drone obeys the mode command")
        return not self.failed

    def stage2(self) -> bool:
        ground, drone = self.ground, self.drone
        ground.send(ATT_CMD, 0)
        if not self.result(self.wait(lambda: self.saw("DRONE_ATT", "no-op"), 3), "DRONE_ATT answers a no-op command"):
            return False
        if not self.result(self.wait(lambda: ATT in ground.last, 5), "DRONE_ATT sends attitude messages"):
            return False
        time.sleep(4)
        begin, sent, first = time.monotonic(), drone.sent, len(ground.attitudes)
        drone.turn_to(-20, 15, 0, 2)
        time.sleep(0.5)
        errors = self.errors(begin)
        self.result(bool(errors) and max(e[0] for e in errors) < 2, "the attitude follows a slow turn within 2 degrees",
                    f"largest error {max((e[0] for e in errors), default=999):.1f} degrees")
        self.result(bool(errors) and max(e[1] for e in errors) < 2, "TiltDeg is the angle to the vertical",
                    f"largest error {max((e[1] for e in errors), default=999):.1f} degrees")
        got, want = len(ground.attitudes) - first, drone.sent - sent
        self.result(abs(got - want) <= 5, "one attitude message for each IMU sample", f"{got} for {want} samples")

        bad, begin = ground.last.get(ATT_HK, {}).get("BadSamples", 0), time.monotonic()
        drone.nan = True
        time.sleep(2.2)
        errors = self.errors(begin)
        self.result(bool(errors) and max(e[0] for e in errors) < 3, "a sample that is not a number does no harm")
        self.result(ground.last.get(ATT_HK, {}).get("BadSamples", 0) == bad + 1, "BadSamples counts it")

        # Lost samples in a fast turn. The clock of the drone overflows in the gap.
        def before_overflow() -> float:
            return (2**32 - drone.clock_us) / 1e6
        if before_overflow() > 100:
            print("  note  this computer was slow, so the overflow of the drone's clock was not tested")
        else:
            self.wait(lambda: before_overflow() < 0.5, 60)
        lost = ground.last.get(ATT_HK, {}).get("Lost", 0)

        def gap() -> None:
            self.wait(lambda: before_overflow() < 0.045, 0.45)
            drone.drop = 8
        gap_thread = threading.Thread(target=gap)
        gap_thread.start()
        drone.turn_to(-20, 15, 90, 1)
        gap_thread.join()
        begin = time.monotonic() + 0.3
        time.sleep(2)
        errors = self.errors(begin)
        self.result(bool(errors) and max(e[0] for e in errors) < 3,
                    "lost samples and an overflow of the drone's clock do no harm",
                    f"error {max((e[0] for e in errors), default=999):.1f} degrees after a fast turn with a gap")
        self.result(ground.last.get(ATT_HK, {}).get("Lost", 0) == lost + 8, "SamplesLost counts the lost samples",
                    f"{ground.last.get(ATT_HK, {}).get('Lost', 0) - lost} instead of 8")
        return not self.failed

    def _table(self, k: float, gate: float, name: str) -> str:
        """A table file with other gains, made from the header of your own file."""
        own = (EXE / "cf" / "drone_att_gains.tbl").read_bytes()
        (EXE / "cf" / name).write_bytes(own[:-16] + struct.pack("<dd", k, gate))
        return f"/cf/{name}"

    def _gains(self) -> tuple[float, float]:
        hk = self.ground.last.get(ATT_HK, {})
        return hk.get("K", math.nan), hk.get("Gate", math.nan)

    def _load(self, k: float, gate: float) -> None:
        """Load, validate, activate, and abort: after a refused table the way is free again."""
        ground = self.ground
        ground.load(self._table(k, gate, "check_gains.tbl"))
        time.sleep(0.3)
        ground.validate(self.TABLE)
        time.sleep(1.5)
        ground.activate(self.TABLE)
        time.sleep(2.5)
        ground.abort(self.TABLE)
        time.sleep(0.2)

    def stage3(self) -> bool:
        if not self.result((EXE / "cf" / "drone_att_gains.tbl").is_file(), "the build makes drone_att_gains.tbl"):
            return False
        own = struct.unpack("<dd", (EXE / "cf" / "drone_att_gains.tbl").read_bytes()[-16:])
        self.result(all(abs(a - b) < 1e-6 for a, b in zip(self._gains(), own)),
                    "K and Gate in the housekeeping are the values of the table", f"{self._gains()}, table {own}")
        new = (0.015625, 1.5)
        self._load(*new)
        self.result(self._gains() == new, "new gains work without a restart", f"{self._gains()} instead of {new}")
        for k, gate in ((1.5, 1.0), (-0.25, 1.0), (math.nan, 1.0), (0.25, 0.0), (0.25, math.inf)):
            self._load(k, gate)
            if not self.result(self._gains() == new, f"the app refuses the table K = {k}, Gate = {gate}",
                               f"now in use: {self._gains()}"):
                return False
        return not self.failed

    def stage4(self) -> bool:
        ground, drone = self.ground, self.drone
        ground.arm()
        time.sleep(1.5)
        drone.turn_to(35, 0, 90, 1)
        time.sleep(3)
        if not self.result(drone.mode == ACTIVE, "35 degrees of tilt: the drone stays active", f"it is {MODES[drone.mode]}"):
            return False
        drone.turn_to(55, 0, 90, 0.3)
        begin = time.monotonic()
        safe = self.wait(lambda: drone.mode == SAFE, 5)
        self.result(safe and drone.mode_log[-1][0] - begin < 4, "55 degrees of tilt: the drone is safe within 4 s",
                    f"it is {MODES[drone.mode]}")
        drone.turn_to(0, 0, 90, 1.5)
        return not self.failed

    def stage5(self) -> bool:
        ground, drone = self.ground, self.drone
        time.sleep(2)
        steps, since = ground.last.get(ATT_HK, {}).get("Steps", 0), len(ground.events)
        ground.restart("DRONE_ATT")
        back = self.wait(lambda: self.saw("DRONE_ATT", "", since) and
                         ground.last.get(ATT_HK, {}).get("Steps", steps) < steps, 20)
        if not self.result(back, "cFS restarts DRONE_ATT, and it works again within 20 s"):
            return False
        begin = time.monotonic()
        time.sleep(1.5)
        errors = self.errors(begin)
        self.result(bool(errors) and max(e[0] for e in errors) < 3, "the heading is still right after the restart",
                    f"error {max((e[0] for e in errors), default=999):.1f} degrees")
        return not self.failed


def cmd_check(args) -> None:
    build(quiet=True)
    raise SystemExit(Check(args.stage).run())


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="what", required=True, metavar="command")
    for name, function, about in (("setup", cmd_setup, "download cFS and make your folder"),
                                  ("build", cmd_build, "compile cFS and your app"),
                                  ("start", cmd_start, "run cFS"),
                                  ("drone", cmd_drone, "a simulated drone"),
                                  ("listen", cmd_listen, "show telemetry and events"),
                                  ("send", cmd_send, "send a command"),
                                  ("check", cmd_check, "test your work")):
        part = sub.add_parser(name, help=about)
        part.set_defaults(function=function)
        if name == "start":
            part.add_argument("--port", default=str(FAKE_PORT),
                              help="serial port of the drone (default: the simulated drone)")
        elif name == "send":
            part.add_argument("words", nargs="+", metavar="word",
                              help="noop APP | mode MODE | load FILE | validate TABLE | activate TABLE | "
                                   "abort TABLE | restart APP | arm")
        elif name == "check":
            part.add_argument("--stage", type=int, choices=range(1, 6), default=5,
                              help="check only up to this stage")
    args = parser.parse_args(argv)
    try:
        args.function(args)
    except LabError as e:
        raise SystemExit(f"lab.py: {e}") from e


if __name__ == "__main__":
    main()
