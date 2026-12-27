# Options for the compiler: C99, and every warning is an error.
add_compile_options(-std=c99 -pedantic -Wall -Werror)

# So that all apps and tables find drone_msgs.h, and the message IDs of LC and SC.
include_directories(${drone_io_MISSION_DIR}/fsw ${lc_MISSION_DIR}/fsw/inc ${sc_MISSION_DIR}/fsw/inc)
