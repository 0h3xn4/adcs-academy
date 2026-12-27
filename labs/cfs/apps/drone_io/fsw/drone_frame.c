/* drone_frame.c - see drone_frame.h. */
#include "drone_frame.h"

enum
{
    WAIT_A5 = 0,
    WAIT_5A,
    WAIT_TYPE,
    WAIT_LEN,
    WAIT_CONTENT,
    WAIT_CRC_LOW,
    WAIT_CRC_HIGH
};

static uint16_t crc_step(uint16_t crc, uint8_t byte)
{
    int bit;
    crc = (uint16_t)(crc ^ ((uint16_t)byte << 8));
    for (bit = 0; bit < 8; bit++)
    {
        crc = (uint16_t)(((unsigned)crc << 1) ^ ((crc & 0x8000u) ? 0x1021u : 0u));
    }
    return crc;
}

uint16_t drone_frame_crc(const uint8_t *data, size_t n)
{
    uint16_t crc = 0xFFFF;
    size_t   i;
    for (i = 0; i < n; i++)
    {
        crc = crc_step(crc, data[i]);
    }
    return crc;
}

size_t drone_frame_build(uint8_t type, const uint8_t *content, size_t n, uint8_t *out)
{
    uint16_t crc;
    size_t   i;
    if (n > DRONE_FRAME_MAX_CONTENT)
    {
        return 0;
    }
    out[0] = 0xA5;
    out[1] = 0x5A;
    out[2] = type;
    out[3] = (uint8_t)n;
    for (i = 0; i < n; i++)
    {
        out[4 + i] = content[i];
    }
    crc        = drone_frame_crc(&out[2], n + 2);
    out[4 + n] = (uint8_t)(crc & 0xFF);
    out[5 + n] = (uint8_t)(crc >> 8);
    return n + 6;
}

int drone_frame_rx(drone_frame_rx_t *rx, uint8_t byte)
{
    switch (rx->state)
    {
        case WAIT_A5:
            rx->state = (byte == 0xA5) ? WAIT_5A : WAIT_A5;
            return 0;
        case WAIT_5A:
            rx->state = (byte == 0x5A) ? WAIT_TYPE : ((byte == 0xA5) ? WAIT_5A : WAIT_A5);
            return 0;
        case WAIT_TYPE:
            rx->type  = byte;
            rx->crc   = crc_step(0xFFFF, byte);
            rx->state = WAIT_LEN;
            return 0;
        case WAIT_LEN:
            if (byte > DRONE_FRAME_MAX_CONTENT)
            {
                rx->state = WAIT_A5;
                return -1;
            }
            rx->len   = byte;
            rx->pos   = 0;
            rx->crc   = crc_step(rx->crc, byte);
            rx->state = (byte == 0) ? WAIT_CRC_LOW : WAIT_CONTENT;
            return 0;
        case WAIT_CONTENT:
            rx->content[rx->pos++] = byte;
            rx->crc                = crc_step(rx->crc, byte);
            if (rx->pos == rx->len)
            {
                rx->state = WAIT_CRC_LOW;
            }
            return 0;
        case WAIT_CRC_LOW:
            rx->crc   = (uint16_t)(rx->crc ^ byte);
            rx->state = WAIT_CRC_HIGH;
            return 0;
        default: /* WAIT_CRC_HIGH */
            rx->state = WAIT_A5;
            return (rx->crc == ((uint16_t)byte << 8)) ? 1 : -1;
    }
}
