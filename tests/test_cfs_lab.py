"""Tests of the cFS drone lab (labs/cfs): the parts that need no cFS.

The workflow cfs-lab.yml downloads and builds the real cFS and runs stage 1.
"""

import ctypes
import importlib.util
import math
import os
import re
import shutil
import struct
import subprocess
import sys
import time
from pathlib import Path

import pytest
from scipy.spatial.transform import Rotation

ROOT = Path(__file__).resolve().parent.parent
KIT = ROOT / "labs" / "cfs"
START = KIT / "start"
MESSAGES = (KIT / "apps" / "drone_io" / "fsw" / "drone_msgs.h").read_text(encoding="utf-8")
PAGE = (ROOT / "labs" / "m10_cfs_flight_computer.md").read_text(encoding="utf-8")

linux = pytest.mark.skipif(not sys.platform.startswith("linux"), reason="cFS and lab.py need Linux")


@pytest.fixture
def lab(monkeypatch, tmp_path):
    monkeypatch.setenv("DRONE_LAB_HOME", str(tmp_path / "home"))
    monkeypatch.setenv("DRONE_LAB_MINE", str(tmp_path / "mine"))
    spec = importlib.util.spec_from_file_location("cfs_lab", KIT / "lab.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@pytest.mark.skipif(sys.platform.startswith("linux"), reason="only for other systems")
def test_other_systems_get_a_clear_message():
    out = subprocess.run([sys.executable, str(KIT / "lab.py"), "setup"], capture_output=True, text=True)
    assert out.returncode and "needs Linux" in out.stderr


# ---- The frames on the cable: C and Python agree --------------------------------

@pytest.fixture(scope="module")
def c_frames(tmp_path_factory):
    if shutil.which("gcc") is None:
        pytest.skip("no gcc")
    out = tmp_path_factory.mktemp("frames") / "frames.so"
    subprocess.run(["gcc", "-std=c99", "-pedantic", "-Wall", "-Wextra", "-Werror", "-shared", "-fPIC", "-o", str(out),
                    str(KIT / "apps" / "drone_io" / "fsw" / "drone_frame.c")], check=True)
    return ctypes.CDLL(str(out))


class Receiver(ctypes.Structure):
    _fields_ = [("type", ctypes.c_uint8), ("len", ctypes.c_uint8), ("content", ctypes.c_uint8 * 64),
                ("state", ctypes.c_uint8), ("pos", ctypes.c_uint8), ("crc", ctypes.c_uint16)]


@linux
def test_c_and_python_build_the_same_frames(lab, c_frames):
    assert lab.crc16(b"123456789") == 0x29B1  # the check value of CRC-16/CCITT-FALSE
    out = ctypes.create_string_buffer(80)
    for kind, content in ((1, bytes(range(36))), (2, b"\x02\0\0\0"), (7, b""), (9, b"\xA5\x5A" * 32)):
        n = c_frames.drone_frame_build(kind, content, ctypes.c_size_t(len(content)), out)
        assert out.raw[:n] == lab.frame(kind, content)
    assert c_frames.drone_frame_build(1, bytes(65), ctypes.c_size_t(65), out) == 0


@linux
def test_both_receivers_find_the_good_frames_in_noise(lab, c_frames):
    good = [lab.frame(1, bytes([k] * 36)) for k in range(3)]
    damaged = bytearray(good[1])
    damaged[10] ^= 1
    stream = b"\x00\xA5" + good[0] + b"noise\xA5" + bytes(damaged) + good[2]
    want = [(1, bytes([k] * 36)) for k in (0, 2)]

    rx, got, bad = Receiver(), [], 0
    for byte in stream:
        result = c_frames.drone_frame_rx(ctypes.byref(rx), ctypes.c_uint8(byte))
        bad += result == -1
        if result == 1:
            got.append((rx.type, bytes(rx.content[:rx.len])))
    assert (got, bad) == (want, 1)

    buffer, got = bytearray(), []
    for at in range(0, len(stream), 7):  # in pieces, as a serial port gives them
        buffer += stream[at:at + 7]
        got += lab.read_frames(buffer)
    assert got == want


# ---- The simulated drone ----------------------------------------------------------

@linux
def test_attitude_agrees_with_scipy(lab):
    for angles in ((0, 0, 0), (30, 0, 0), (0, 20, 0), (0, 0, 90), (-20, 15, 135), (170, -80, 10)):
        body_to_world = Rotation.from_euler("ZYX", angles[::-1], degrees=True)
        q = lab.quat_from_angles(*angles)
        # A(q) of the course turns world vectors into body vectors; its quaternion
        # (scalar last) has the same numbers as scipy's body-to-world rotation.
        assert lab.angle_between(q, body_to_world.as_quat()) < 1e-5
        down = body_to_world.inv().apply([0, 0, 1])
        assert lab.down_in_body(q) == pytest.approx(down, abs=1e-12)
        assert lab.tilt_deg(q) == pytest.approx(math.degrees(math.acos(down[2])), abs=1e-6)


@linux
def test_simulated_drone_sends_100_hz_and_goes_safe_alone(lab):
    drone = lab.SimulatedDrone(lab.FAKE_PORT, clock_us=2**32 - 300_000)
    drone.LINK_TIMEOUT = 0.3
    drone.start()
    port = os.open(lab.FAKE_PORT, os.O_RDWR | os.O_NONBLOCK)
    try:
        os.write(port, lab.frame(lab.FRAME_MODE, bytes([lab.ACTIVE, 0, 0, 0])))
        drone.drop = 3
        time.sleep(0.8)
        frames = lab.read_frames(bytearray(os.read(port, 1 << 16)))
        os.write(port, lab.frame(lab.FRAME_MODE, bytes([lab.ACTIVE, 0, 0, 0])))
        time.sleep(0.1)
    finally:
        os.close(port)
        drone.close()
    assert [m for _, m, _ in drone.mode_log] == [lab.ACTIVE, lab.SAFE]  # and SAFE stays
    samples = [lab.IMU_CONTENT.unpack(content) for kind, content in frames if kind == lab.FRAME_IMU]
    assert len(samples) > 50
    steps = [(b[0] - a[0], (b[1] - a[1]) % 2**32) for a, b in zip(samples, samples[1:])]
    assert all(us == 10_000 * n for n, us in steps)       # also over the overflow of the clock
    assert max(n for n, _ in steps) in (1, 4)             # the three frames can be the first ones
    assert samples[-1][1] < samples[0][1]
    assert sum(s[7] for s in samples) / len(samples) == pytest.approx(-lab.GRAVITY, abs=0.05)


@linux
def test_simulated_gyro_gives_the_attitude(lab):
    """The gyro samples, integrated, turn the first attitude into the last one."""
    drone = lab.SimulatedDrone(lab.FAKE_PORT)
    drone.random.gauss = lambda mean, sigma: 0.0
    port, buffer = os.open(lab.FAKE_PORT, os.O_RDONLY | os.O_NONBLOCK), bytearray()
    drone._from, drone._to, drone._move_start, drone._move_secs = (0, 0, 0), (-20, 15, 90), 0, 1.0
    for _ in range(110):
        drone._sample()
        buffer += os.read(port, 4096)
    q = lab.quat_from_angles(0, 0, 0)
    for _, content in lab.read_frames(buffer):
        gyro = lab.IMU_CONTENT.unpack(content)[2:5]
        rate = math.hypot(*gyro)
        half = rate / lab.SimulatedDrone.RATE / 2
        s = math.sin(half) / rate if rate else 0.0
        q = lab.quat_mult((*(g * s for g in gyro), math.cos(half)), q)
    assert lab.angle_between(q, lab.quat_from_angles(-20, 15, 90)) < 0.01
    os.close(port)
    drone._thread.start()
    drone.close()


# ---- The contract, the start files and the page -------------------------------------

@linux
def test_message_ids_of_the_tool_are_those_of_the_header(lab):
    ids = {name: int(value, 16) for name, value in
           re.findall(r"#define DRONE_(\w+)_MID .*?/\* (0x[0-9A-F]{4})", MESSAGES)}
    topics = {name: int(value, 16) for name, value in re.findall(r"#define DRONE_(\w+)_MID .*?MIDV\((0x..)\)", MESSAGES)}
    assert len(ids) == 8 and all(value & 0xFF == topics[name] for name, value in ids.items())
    assert (lab.IO_CMD, lab.ATT_CMD) == (ids["IO_CMD"], ids["ATT_CMD"])
    assert (lab.IO_HK, lab.IMU, lab.ATT_HK, lab.ATT) == tuple(
        ids[n] for n in ("IO_HK_TLM", "IMU_TLM", "ATT_HK_TLM", "ATT_TLM"))


@linux
def test_command_packets(lab):
    packet = lab.command(lab.IO_CMD, 2, struct.pack("<B3x", lab.SAFE))
    check = 0
    for byte in packet:
        check ^= byte
    assert check == 0xFF and packet[:2] == b"\x18\xD0" and len(packet) == 12
    assert struct.unpack(">H", packet[4:6])[0] == len(packet) - 7  # length field of CCSDS


@linux
def test_setup_never_overwrites_the_learners_files(lab, monkeypatch):
    (lab.CFS / ".git").mkdir(parents=True)
    monkeypatch.setattr(lab, "run", lambda *a, **k: None)
    monkeypatch.setattr(lab.shutil, "which", lambda name: name)
    monkeypatch.setattr(lab.subprocess, "run",
                        lambda *a, **k: subprocess.CompletedProcess(a, 0, stdout=lab.CFS_COMMIT + "\n"))
    own = lab.MINE / "drone_att" / "fsw" / "drone_att.c"
    own.parent.mkdir(parents=True)
    own.write_text("my work")
    lab.cmd_setup(None)
    assert own.read_text() == "my work"
    copied = {p.relative_to(lab.MINE) for p in lab.MINE.rglob("*") if p.is_file()}
    assert copied == {p.relative_to(START) for p in START.rglob("*") if p.is_file()}


@linux
def test_wrong_cfs_version_is_refused(lab, monkeypatch):
    (lab.CFS / ".git").mkdir(parents=True)
    monkeypatch.setattr(lab.shutil, "which", lambda name: name)
    with pytest.raises(lab.LabError, match="is not cFS v7.0.1"):
        lab.cmd_setup(None)


def test_the_start_contains_no_solution():
    app = (START / "drone_att" / "fsw" / "drone_att.c").read_text(encoding="utf-8")
    code = re.sub(r"/\*.*?\*/", "", app, flags=re.S)
    for word in ("gnc_cf_step", "CFE_TBL_", "CDS", "IMU", "DroneTimeUs", "TiltDeg", "SamplesLost"):
        assert word not in code
    names = {p.name for p in START.rglob("*") if p.is_file()}
    assert not {n for n in names if n.startswith(("lc_", "sc_", "drone_att_gains"))}
    for name in ("targets.cmake", "cpu1_cfe_es_startup.scr"):
        assert "drone_att" not in (START / "mission" / name).read_text(encoding="utf-8").lower()


def test_page_and_tool_agree():
    tool = (KIT / "lab.py").read_text(encoding="utf-8")
    for command in set(re.findall(r"lab\.py (\w+)", PAGE)):
        assert f'("{command}", cmd_{command},' in tool
    for word in set(re.findall(r"`send (\w+)", PAGE)):
        assert f'"{word}"' in tool
    assert "cFS 7.0.1" in PAGE and 'CFS_TAG = "v7.0.1"' in tool
    for path in set(re.findall(r"`(labs/cfs/[\w./]+)`", PAGE)):
        assert (ROOT / path).exists(), path
    for name in re.findall(r"^\| `((?:drone_att|mission)/[\w./]*)`", PAGE, flags=re.M):
        assert (START / name).exists(), name
