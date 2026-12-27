/* Telemetry output: these messages go to the ground. */
#include "cfe_tbl_filedef.h"
#include "cfe_sb_api_typedefs.h"
#include "cfe_msgids.h"
#include "to_lab_tbl.h"
#include "drone_msgs.h"

/* {message, quality of service (not used), how many may wait} */
TO_LAB_Subs_t DroneTelemetry = {
    .Subs = {
        {CFE_SB_MSGID_WRAP_VALUE(CFE_EVS_LONG_EVENT_MSG_MID), {0, 0}, 16},
        {CFE_SB_MSGID_WRAP_VALUE(DRONE_IO_HK_TLM_MID), {0, 0}, 4},
        {CFE_SB_MSGID_WRAP_VALUE(DRONE_IMU_TLM_MID), {0, 0}, 16},
        {CFE_SB_MSGID_WRAP_VALUE(DRONE_ATT_HK_TLM_MID), {0, 0}, 4},
        {CFE_SB_MSGID_WRAP_VALUE(DRONE_ATT_TLM_MID), {0, 0}, 16},
        {CFE_SB_MSGID_RESERVED, {0, 0}, 0} /* end of the list */
    }};

CFE_TBL_FILEDEF(DroneTelemetry, TO_LAB.Subscriptions, Drone lab telemetry, to_lab_sub.tbl)
