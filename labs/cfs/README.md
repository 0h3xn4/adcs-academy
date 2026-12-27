# Files of the cFS lab

The lab itself is on its page: [your filter as an app on NASA's core Flight
System](../m10_cfs_flight_computer.md).

| Here | What it is |
| --- | --- |
| `lab.py` | the tool: download, build, simulated drone, ground station, tests |
| `apps/drone_io/` | the cFS app that talks to the drone, with all messages (`drone_msgs.h`) and the frames on the cable (`drone_frame.h`) |
| `start/` | the first version of your own files. `lab.py setup` copies them to `labs/m10/cfs/` |

Do not work in this folder: a course update replaces it. Your folder is
`labs/m10/cfs/`.

Settings (environment variables), only if you need them:

| Setting | What it does | Default |
| --- | --- | --- |
| `DRONE_LAB_HOME` | where cFS is downloaded and built | `~/cfs-lab` |
| `DRONE_LAB_MINE` | your folder | `labs/m10/cfs` |
| `DRONE_GNC_DIR` | the folder of your `gnc.c` | `workspace/m10_c` |

cFS is software of NASA and its contributors, Apache License 2.0
([github.com/nasa/cFS](https://github.com/nasa/cFS)). It is downloaded and not
changed. NASA has not made, checked or approved this lab.
