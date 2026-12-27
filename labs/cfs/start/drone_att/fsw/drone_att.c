/*
 * drone_att.c - DRONE_ATT, your attitude app.
 *
 * This is a start: the app runs and answers a no-op command, and nothing
 * else. The lab page (labs/m10_cfs_flight_computer.md) says what it must do.
 * The messages are in labs/cfs/apps/drone_io/fsw/drone_msgs.h.
 */
#include "drone_msgs.h"
#include "gnc.h"

#include <string.h>

#define PIPE_DEPTH 10

/* Event IDs */
#define EID_START   1
#define EID_NOOP    2
#define EID_CMD_ERR 3

static struct
{
    CFE_SB_PipeId_t   Pipe;
    DRONE_ATT_HkTlm_t Hk;
} DroneAtt;

static void HandleCommand(const CFE_SB_Buffer_t *Buf)
{
    CFE_MSG_FcnCode_t Code = 0;

    CFE_MSG_GetFcnCode(&Buf->Msg, &Code);
    if (Code == DRONE_ATT_NOOP_CC)
    {
        DroneAtt.Hk.CommandCounter++;
        CFE_EVS_SendEvent(EID_NOOP, CFE_EVS_EventType_INFORMATION, "No-op");
    }
    else
    {
        DroneAtt.Hk.CommandErrorCounter++;
        CFE_EVS_SendEvent(EID_CMD_ERR, CFE_EVS_EventType_ERROR, "Unknown command %u", (unsigned int)Code);
    }
}

static CFE_Status_t Init(void)
{
    CFE_Status_t Status;

    memset(&DroneAtt, 0, sizeof(DroneAtt));
    Status = CFE_EVS_Register(NULL, 0, CFE_EVS_EventFilter_BINARY);
    if (Status == CFE_SUCCESS)
    {
        Status = CFE_SB_CreatePipe(&DroneAtt.Pipe, PIPE_DEPTH, "DRONE_ATT_PIPE");
    }
    if (Status == CFE_SUCCESS)
    {
        Status = CFE_SB_Subscribe(CFE_SB_ValueToMsgId(DRONE_ATT_CMD_MID), DroneAtt.Pipe);
    }
    if (Status == CFE_SUCCESS)
    {
        CFE_EVS_SendEvent(EID_START, CFE_EVS_EventType_INFORMATION, "DRONE_ATT started");
    }
    return Status;
}

void DRONE_ATT_Main(void)
{
    uint32           RunStatus = CFE_ES_RunStatus_APP_RUN;
    CFE_SB_Buffer_t *Buf;
    CFE_SB_MsgId_t   MsgId;

    if (Init() != CFE_SUCCESS)
    {
        CFE_ES_WriteToSysLog("DRONE_ATT: start failed\n");
        RunStatus = CFE_ES_RunStatus_APP_ERROR;
    }

    while (CFE_ES_RunLoop(&RunStatus))
    {
        if (CFE_SB_ReceiveBuffer(&Buf, DroneAtt.Pipe, 1000) != CFE_SUCCESS)
        {
            continue;
        }
        CFE_MSG_GetMsgId(&Buf->Msg, &MsgId);
        if (CFE_SB_MsgIdToValue(MsgId) == DRONE_ATT_CMD_MID)
        {
            HandleCommand(Buf);
        }
    }
    CFE_ES_ExitApp(RunStatus);
}
