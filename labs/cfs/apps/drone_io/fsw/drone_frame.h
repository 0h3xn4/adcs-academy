/*
 * drone_frame.h - the frames on the USB cable between the drone and cFS.
 *
 * Plain C99 without cFS and without an operating system, so you can compile
 * the same two files into the firmware of your flight controller.
 *
 *   byte 0, 1   0xA5 0x5A
 *   byte 2      type
 *   byte 3      n, the length of the content
 *   byte 4 ...  content, n bytes, little endian
 *   2 bytes     CRC-16/CCITT-FALSE over type, n and content, low byte first
 */
#ifndef DRONE_FRAME_H
#define DRONE_FRAME_H

#include <stddef.h>
#include <stdint.h>

#define DRONE_FRAME_MAX_CONTENT 64
#define DRONE_FRAME_MAX         (DRONE_FRAME_MAX_CONTENT + 6)

/* Drone to computer, 100 Hz, 36 bytes: seq (uint32), time in us (uint32),
 * gyro[3] in rad/s (float), accel[3] in m/s^2 (float), mode (uint8), 3 x 0. */
#define DRONE_FRAME_IMU     1
#define DRONE_FRAME_IMU_LEN 36

/* Computer to drone, 4 bytes: mode (uint8), 3 x 0. It comes once a second and
 * after each change. If it stays away for 3 s, the drone must go to SAFE. */
#define DRONE_FRAME_MODE     2
#define DRONE_FRAME_MODE_LEN 4

typedef struct
{
    uint8_t  type;
    uint8_t  len;
    uint8_t  content[DRONE_FRAME_MAX_CONTENT];
    uint8_t  state; /* internal, start with zero */
    uint8_t  pos;
    uint16_t crc;
} drone_frame_rx_t;

uint16_t drone_frame_crc(const uint8_t *data, size_t n);

/* Writes a frame to out (at least n + 6 bytes). Returns its length, or 0 if
 * n is larger than DRONE_FRAME_MAX_CONTENT. */
size_t drone_frame_build(uint8_t type, const uint8_t *content, size_t n, uint8_t *out);

/* Give it the received bytes one by one. Returns 1 when a good frame is
 * complete (then read type, len and content), -1 when a frame was damaged,
 * and 0 in all other cases. */
int drone_frame_rx(drone_frame_rx_t *rx, uint8_t byte);

#endif /* DRONE_FRAME_H */
