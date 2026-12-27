/* The scheduler: it sends these messages at a fixed rate. */
#include "cfe_tbl_filedef.h"
#include "cfe_sb.h"
#include "sch_lab_tbl.h"
#include "lc_msgids.h"
#include "sc_msgids.h"
#include "drone_msgs.h"

/* {message, every n ticks, function code, length and content of the command} */
SCH_LAB_ScheduleTable_t DroneSchedule = {
    .TickRate = 10, /* ticks per second */
    .Config   = {
        {CFE_SB_MSGID_WRAP_VALUE(DRONE_IO_SEND_HK_MID), 10, 0, 0, {0}},
        {CFE_SB_MSGID_WRAP_VALUE(DRONE_ATT_SEND_HK_MID), 10, 0, 0, {0}},
        {CFE_SB_MSGID_WRAP_VALUE(CFE_TBL_SEND_HK_MID), 10, 0, 0, {0}}, /* also does the table checks */
        {CFE_SB_MSGID_WRAP_VALUE(SC_WAKEUP_MID), 10, 0, 0, {0}},
        /* Limit Checker: look at the actionpoints 0 to 3, update the age of the watchpoints */
        {CFE_SB_MSGID_WRAP_VALUE(LC_SAMPLE_AP_MID), 5, 0, 8, {0, 3, 1, 0}},
    }};

CFE_TBL_FILEDEF(DroneSchedule, SCH_LAB.Schedule, Drone lab schedule, sch_lab_table.tbl)
