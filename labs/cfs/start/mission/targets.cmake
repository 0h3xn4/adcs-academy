# targets.cmake - which apps are built for which computer.
#
# This is YOUR copy: lab.py never overwrites it. The full explanation of all
# settings is in the same file of NASA's example (sample_defs/targets.cmake).

SET(MISSION_NAME "DroneLab")
SET(SPACECRAFT_ID 0x42)
SET(MISSION_CPUNAMES cpu1)

# The labs of the cFS (command input, telemetry output, scheduler), the
# Limit Checker, the Stored Command app, and the app of the course.
list(APPEND MISSION_GLOBAL_APPLIST ci_lab to_lab sch_lab lc sc drone_io)

# Stage 2: add your app here.

SET(cpu1_PROCESSORID 1)
SET(cpu1_FILELIST cfe_es_startup.scr)
SET(cpu1_SYSTEM i686-linux-gnu)
