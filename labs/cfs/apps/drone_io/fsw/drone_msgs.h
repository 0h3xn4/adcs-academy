/*
 * drone_msgs.h - the messages of the drone lab on NASA's cFS.
 *
 * This file is the contract between the apps, the ground tool (lab.py) and
 * your tables. It belongs to the course: do not edit it.
 *
 * Every message begins with a cFE header. A command header has 8 bytes, a
 * telemetry header has 16 bytes. The numbers after it are in the byte order
 * of the computer (little endian on a PC and on a Raspberry Pi).
 *
 * Units: SI. Body frame FRD (forward, right, down), world frame NED.
 * Quaternion: scalar last, attitude of the body relative to the world, as
 * in workspace/m10_c/gnc.h.
 */
#ifndef DRONE_MSGS_H
#define DRONE_MSGS_H

#include "cfe.h"
#include "cfe_core_api_base_msgids.h"

/* ---- Message IDs -------------------------------------------------------- */

#define DRONE_IO_CMD_MID      CFE_PLATFORM_CMD_TOPICID_TO_MIDV(0xD0) /* 0x18D0 */
#define DRONE_IO_SEND_HK_MID  CFE_PLATFORM_CMD_TOPICID_TO_MIDV(0xD1) /* 0x18D1, 1 Hz */
#define DRONE_ATT_CMD_MID     CFE_PLATFORM_CMD_TOPICID_TO_MIDV(0xD2) /* 0x18D2 */
#define DRONE_ATT_SEND_HK_MID CFE_PLATFORM_CMD_TOPICID_TO_MIDV(0xD3) /* 0x18D3, 1 Hz */

#define DRONE_IO_HK_TLM_MID  CFE_PLATFORM_TLM_TOPICID_TO_MIDV(0xD0) /* 0x08D0 */
#define DRONE_IMU_TLM_MID    CFE_PLATFORM_TLM_TOPICID_TO_MIDV(0xD1) /* 0x08D1, 100 Hz */
#define DRONE_ATT_HK_TLM_MID CFE_PLATFORM_TLM_TOPICID_TO_MIDV(0xD2) /* 0x08D2 */
#define DRONE_ATT_TLM_MID    CFE_PLATFORM_TLM_TOPICID_TO_MIDV(0xD3) /* 0x08D3, 100 Hz */

/* ---- DRONE_IO: the app that talks to the drone (from the course) -------- */

#define DRONE_IO_NOOP_CC           0
#define DRONE_IO_RESET_COUNTERS_CC 1
#define DRONE_IO_SET_MODE_CC       2 /* DRONE_IO_SetModeCmd_t */

#define DRONE_MODE_STANDBY 0 /* after power-on */
#define DRONE_MODE_ACTIVE  1
#define DRONE_MODE_SAFE    2 /* motors off */

typedef struct
{
    CFE_MSG_CommandHeader_t CommandHeader;
    uint8                   Mode; /* DRONE_MODE_... */
    uint8                   Spare[3];
} DRONE_IO_SetModeCmd_t;

/* One sample of the drone's IMU. */
typedef struct
{
    CFE_MSG_TelemetryHeader_t TelemetryHeader;
    uint32                    Seq;         /* counts the samples on the drone         */
    uint32                    DroneTimeUs; /* clock of the drone. It overflows after
                                              2^32 us, which is 71.6 minutes          */
    float                     Gyro[3];     /* rad/s, body frame                       */
    float                     Accel[3];    /* specific force, m/s^2, body frame       */
    uint8                     Mode;        /* mode that the drone reports             */
    uint8                     Spare[3];
} DRONE_ImuTlm_t;

typedef struct
{
    CFE_MSG_TelemetryHeader_t TelemetryHeader;
    uint8                     CommandCounter;
    uint8                     CommandErrorCounter;
    uint8                     PortOpen;   /* 1 = the serial port is open              */
    uint8                     Mode;       /* mode that the drone reports              */
    uint32                    FramesGood;
    uint32                    FramesBad;  /* wrong checksum or length                 */
    uint32                    SamplesLost; /* gaps in Seq                             */
} DRONE_IO_HkTlm_t;

/* ---- DRONE_ATT: the attitude app (you write it) ------------------------- */

#define DRONE_ATT_NOOP_CC           0
#define DRONE_ATT_RESET_COUNTERS_CC 1

/* One attitude for each IMU sample. */
typedef struct
{
    CFE_MSG_TelemetryHeader_t TelemetryHeader;
    uint32                    Seq;     /* Seq of the IMU sample that it belongs to    */
    float                     Q[4];    /* attitude quaternion, scalar last            */
    float                     TiltDeg; /* angle between the body "down" axis and the
                                          world "down" axis, 0 to 180 degrees         */
} DRONE_AttTlm_t;

typedef struct
{
    CFE_MSG_TelemetryHeader_t TelemetryHeader;
    uint8                     CommandCounter;
    uint8                     CommandErrorCounter;
    uint8                     Spare[2];
    uint32                    Steps;       /* filter steps done                       */
    uint32                    SamplesLost; /* gaps in Seq                             */
    uint32                    BadSamples;  /* samples that the filter refused         */
    float                     K;           /* gain that is in use now                 */
    float                     Gate;        /* gate that is in use now, m/s^2          */
} DRONE_ATT_HkTlm_t;

/* Table DRONE_ATT.Gains, file /cf/drone_att_gains.tbl */
typedef struct
{
    double K;    /* correction gain per step, 0 <= K <= 1        */
    double Gate; /* gate of the accelerometer, m/s^2, Gate > 0   */
} DRONE_ATT_Gains_t;

#endif /* DRONE_MSGS_H */
