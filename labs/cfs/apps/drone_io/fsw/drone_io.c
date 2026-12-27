/*
 * drone_io.c - DRONE_IO, the cFS app that talks to the drone.
 *
 * It is complete. Read it before you write your own app: it shows the parts
 * that every cFS app has.
 *
 *   drone --USB--> child task --> software bus: DRONE_IMU_TLM_MID
 *   software bus: DRONE_IO_CMD_MID --> main task --USB--> drone
 *
 * The serial port comes from the environment variable DRONE_PORT. That is
 * for the lab on Linux only. A satellite has no environment variables.
 */
#define _DEFAULT_SOURCE /* cfmakeraw() */

#include "drone_msgs.h"
#include "drone_frame.h"

#include <errno.h>
#include <fcntl.h>
#include <poll.h>
#include <stdlib.h>
#include <string.h>
#include <termios.h>
#include <unistd.h>

#define PIPE_DEPTH       10
#define CHILD_STACK_SIZE 65536
#define CHILD_PRIORITY   45
#define POLL_MS          200
#define SILENT_POLLS     10 /* 2 s without a byte: close the port and try again */

/* Event IDs */
#define EID_START      1
#define EID_NOOP       2
#define EID_RESET      3
#define EID_MODE       4
#define EID_CMD_ERR    5
#define EID_PORT_OPEN  6
#define EID_PORT_LOST  7
#define EID_DRONE_MODE 8

/* All data of the app is in one structure. */
static struct
{
    CFE_SB_PipeId_t  Pipe;
    DRONE_IO_HkTlm_t Hk;
    DRONE_ImuTlm_t   Imu;
    const char      *PortName;
    osal_id_t        PortLock; /* the main task writes, the child task opens and closes */
    int              Port;     /* -1 = closed */
    uint8            WantedMode;
    volatile bool    Stop;
    volatile bool    ChildDone;
} DroneIo;

/* ---- Serial port ---------------------------------------------------------- */

static void ClosePort(void)
{
    OS_MutSemTake(DroneIo.PortLock);
    if (DroneIo.Port >= 0)
    {
        close(DroneIo.Port);
    }
    DroneIo.Port        = -1;
    DroneIo.Hk.PortOpen = 0;
    OS_MutSemGive(DroneIo.PortLock);
}

static bool OpenPort(void)
{
    struct termios Tio;
    int            Fd = open(DroneIo.PortName, O_RDWR | O_NOCTTY | O_NONBLOCK);

    if (Fd < 0)
    {
        return false;
    }
    if (tcgetattr(Fd, &Tio) == 0)
    {
        cfmakeraw(&Tio);
        cfsetispeed(&Tio, B115200); /* USB ignores the speed */
        cfsetospeed(&Tio, B115200);
        tcsetattr(Fd, TCSANOW, &Tio);
    }
    OS_MutSemTake(DroneIo.PortLock);
    DroneIo.Port        = Fd;
    DroneIo.Hk.PortOpen = 1;
    OS_MutSemGive(DroneIo.PortLock);
    CFE_EVS_SendEvent(EID_PORT_OPEN, CFE_EVS_EventType_INFORMATION, "Port %s is open", DroneIo.PortName);
    return true;
}

static void SendModeToDrone(void)
{
    uint8  Content[DRONE_FRAME_MODE_LEN] = {0};
    uint8  Frame[DRONE_FRAME_MAX];
    size_t Len;

    Content[0] = DroneIo.WantedMode;
    Len        = drone_frame_build(DRONE_FRAME_MODE, Content, sizeof(Content), Frame);
    OS_MutSemTake(DroneIo.PortLock);
    if (DroneIo.Port >= 0 && write(DroneIo.Port, Frame, Len) != (ssize_t)Len)
    {
        DroneIo.Hk.CommandErrorCounter++;
    }
    OS_MutSemGive(DroneIo.PortLock);
}

/* ---- Child task: from the drone to the software bus ------------------------ */

static void PublishImu(const uint8 *Content)
{
    DRONE_ImuTlm_t *Imu  = &DroneIo.Imu;
    uint32          Last = Imu->Seq;

    /* The frame is little endian, and so are the computers of this lab. */
    memcpy(&Imu->Seq, &Content[0], 4);
    memcpy(&Imu->DroneTimeUs, &Content[4], 4);
    memcpy(Imu->Gyro, &Content[8], 12);
    memcpy(Imu->Accel, &Content[20], 12);
    Imu->Mode = Content[32];

    if (DroneIo.Hk.FramesGood > 0 && Imu->Seq > Last + 1)
    {
        DroneIo.Hk.SamplesLost += Imu->Seq - Last - 1;
    }
    if (DroneIo.Hk.FramesGood == 0 || Imu->Mode != DroneIo.Hk.Mode)
    {
        CFE_EVS_SendEvent(EID_DRONE_MODE, CFE_EVS_EventType_INFORMATION, "The drone reports mode %u",
                          (unsigned int)Imu->Mode);
    }
    DroneIo.Hk.Mode = Imu->Mode;
    DroneIo.Hk.FramesGood++;

    CFE_SB_TimeStampMsg(CFE_MSG_PTR(Imu->TelemetryHeader));
    CFE_SB_TransmitMsg(CFE_MSG_PTR(Imu->TelemetryHeader), true);
}

static void ChildTask(void)
{
    drone_frame_rx_t Rx;
    uint8            Bytes[256];
    struct pollfd    Poll;
    ssize_t          Got;
    ssize_t          i;
    int              Silent = 0;
    int              Result;

    memset(&Rx, 0, sizeof(Rx));
    while (!DroneIo.Stop)
    {
        if (DroneIo.Port < 0)
        {
            Silent = 0;
            if (!OpenPort())
            {
                OS_TaskDelay(500);
            }
            continue;
        }

        Poll.fd      = DroneIo.Port;
        Poll.events  = POLLIN;
        Poll.revents = 0;
        Got          = -1;
        errno        = EIO; /* for a port that only reports a hang-up */
        if (poll(&Poll, 1, POLL_MS) == 0)
        {
            Got = 0;
            Silent++;
        }
        else if (Poll.revents & POLLIN)
        {
            Got    = read(DroneIo.Port, Bytes, sizeof(Bytes));
            Silent = 0;
        }

        if ((Got < 0 && errno != EAGAIN && errno != EINTR) || (Got == 0 && Silent == 0) || Silent >= SILENT_POLLS)
        {
            CFE_EVS_SendEvent(EID_PORT_LOST, CFE_EVS_EventType_ERROR, "No data from %s", DroneIo.PortName);
            ClosePort();
            OS_TaskDelay(500);
            continue;
        }

        for (i = 0; i < Got; i++)
        {
            Result = drone_frame_rx(&Rx, Bytes[i]);
            if (Result == 1 && Rx.type == DRONE_FRAME_IMU && Rx.len == DRONE_FRAME_IMU_LEN)
            {
                PublishImu(Rx.content);
            }
            else if (Result != 0)
            {
                DroneIo.Hk.FramesBad++;
            }
        }
    }
    DroneIo.ChildDone = true;
    CFE_ES_ExitChildTask();
}

/* ---- Main task: commands and housekeeping ----------------------------------- */

static void HandleCommand(const CFE_SB_Buffer_t *Buf)
{
    CFE_MSG_FcnCode_t Code = 0;
    CFE_MSG_Size_t    Size = 0;
    uint8             Mode;

    CFE_MSG_GetFcnCode(&Buf->Msg, &Code);
    CFE_MSG_GetSize(&Buf->Msg, &Size);

    if (Code == DRONE_IO_NOOP_CC && Size == sizeof(CFE_MSG_CommandHeader_t))
    {
        CFE_EVS_SendEvent(EID_NOOP, CFE_EVS_EventType_INFORMATION, "No-op");
    }
    else if (Code == DRONE_IO_RESET_COUNTERS_CC && Size == sizeof(CFE_MSG_CommandHeader_t))
    {
        DroneIo.Hk.CommandCounter      = 0;
        DroneIo.Hk.CommandErrorCounter = 0;
        CFE_EVS_SendEvent(EID_RESET, CFE_EVS_EventType_DEBUG, "Counters are zero");
        return;
    }
    else if (Code == DRONE_IO_SET_MODE_CC && Size == sizeof(DRONE_IO_SetModeCmd_t) &&
             ((const DRONE_IO_SetModeCmd_t *)Buf)->Mode <= DRONE_MODE_SAFE)
    {
        Mode               = ((const DRONE_IO_SetModeCmd_t *)Buf)->Mode;
        DroneIo.WantedMode = Mode;
        SendModeToDrone();
        CFE_EVS_SendEvent(EID_MODE, CFE_EVS_EventType_INFORMATION, "Mode %u sent to the drone", (unsigned int)Mode);
    }
    else
    {
        DroneIo.Hk.CommandErrorCounter++;
        CFE_EVS_SendEvent(EID_CMD_ERR, CFE_EVS_EventType_ERROR, "Bad command: code %u, length %u",
                          (unsigned int)Code, (unsigned int)Size);
        return;
    }
    DroneIo.Hk.CommandCounter++;
}

static CFE_Status_t Init(void)
{
    CFE_ES_TaskId_t Child;
    CFE_Status_t    Status;

    memset(&DroneIo, 0, sizeof(DroneIo));
    DroneIo.Port     = -1;
    DroneIo.PortName = getenv("DRONE_PORT");
    if (DroneIo.PortName == NULL)
    {
        DroneIo.PortName = "/dev/ttyACM0";
    }

    /* 1. Events: the app can write messages for the ground. */
    Status = CFE_EVS_Register(NULL, 0, CFE_EVS_EventFilter_BINARY);

    /* 2. The headers of our own messages. */
    CFE_MSG_Init(CFE_MSG_PTR(DroneIo.Hk.TelemetryHeader), CFE_SB_ValueToMsgId(DRONE_IO_HK_TLM_MID),
                 sizeof(DroneIo.Hk));
    CFE_MSG_Init(CFE_MSG_PTR(DroneIo.Imu.TelemetryHeader), CFE_SB_ValueToMsgId(DRONE_IMU_TLM_MID),
                 sizeof(DroneIo.Imu));

    /* 3. A pipe, and the messages that we want in it. */
    if (Status == CFE_SUCCESS)
    {
        Status = CFE_SB_CreatePipe(&DroneIo.Pipe, PIPE_DEPTH, "DRONE_IO_PIPE");
    }
    if (Status == CFE_SUCCESS)
    {
        Status = CFE_SB_Subscribe(CFE_SB_ValueToMsgId(DRONE_IO_CMD_MID), DroneIo.Pipe);
    }
    if (Status == CFE_SUCCESS)
    {
        Status = CFE_SB_Subscribe(CFE_SB_ValueToMsgId(DRONE_IO_SEND_HK_MID), DroneIo.Pipe);
    }

    /* 4. Only this app: a second task, because reading the port waits for bytes. */
    if (Status == CFE_SUCCESS && OS_MutSemCreate(&DroneIo.PortLock, "DRONE_IO_LOCK", 0) != OS_SUCCESS)
    {
        Status = CFE_STATUS_EXTERNAL_RESOURCE_FAIL;
    }
    if (Status == CFE_SUCCESS)
    {
        Status = CFE_ES_CreateChildTask(&Child, "DRONE_IO_READ", ChildTask, CFE_ES_TASK_STACK_ALLOCATE,
                                        CHILD_STACK_SIZE, CHILD_PRIORITY, 0);
    }
    if (Status == CFE_SUCCESS)
    {
        CFE_EVS_SendEvent(EID_START, CFE_EVS_EventType_INFORMATION, "DRONE_IO started, port %s", DroneIo.PortName);
    }
    return Status;
}

void DRONE_IO_Main(void)
{
    uint32           RunStatus = CFE_ES_RunStatus_APP_RUN;
    CFE_SB_Buffer_t *Buf;
    CFE_SB_MsgId_t   MsgId;
    CFE_Status_t     Status;
    int              i;

    Status = Init();
    if (Status != CFE_SUCCESS)
    {
        CFE_ES_WriteToSysLog("DRONE_IO: start failed, status 0x%08X\n", (unsigned int)Status);
        RunStatus = CFE_ES_RunStatus_APP_ERROR;
    }

    while (CFE_ES_RunLoop(&RunStatus))
    {
        Status = CFE_SB_ReceiveBuffer(&Buf, DroneIo.Pipe, 1000);
        if (Status != CFE_SUCCESS)
        {
            continue; /* time-out: look again if the app should stop */
        }
        CFE_MSG_GetMsgId(&Buf->Msg, &MsgId);
        if (CFE_SB_MsgIdToValue(MsgId) == DRONE_IO_SEND_HK_MID)
        {
            SendModeToDrone(); /* the sign of life for the drone */
            CFE_SB_TimeStampMsg(CFE_MSG_PTR(DroneIo.Hk.TelemetryHeader));
            CFE_SB_TransmitMsg(CFE_MSG_PTR(DroneIo.Hk.TelemetryHeader), true);
        }
        else
        {
            HandleCommand(Buf);
        }
    }

    /* A restart unloads this code, so the child task must end first. */
    DroneIo.Stop = true;
    for (i = 0; i < 20 && !DroneIo.ChildDone; i++)
    {
        OS_TaskDelay(100);
    }
    ClosePort();
    CFE_ES_ExitApp(RunStatus);
}
