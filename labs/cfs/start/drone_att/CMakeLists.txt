project(DRONE_ATT C)

# lab.py sets DRONE_GNC_DIR to workspace/m10_c, the folder of your gnc.c.
set(GNC_DIR $ENV{DRONE_GNC_DIR})
include_directories(${GNC_DIR})

add_cfe_app(drone_att fsw/drone_att.c ${GNC_DIR}/gnc.c)
target_link_libraries(drone_att m)

# Stage 3: add your table here.
# add_cfe_tables(drone_att tables/drone_att_gains.c)
