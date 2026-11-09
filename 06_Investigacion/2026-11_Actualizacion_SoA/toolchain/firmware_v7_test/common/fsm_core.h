/*
 * fsm_core.h — Núcleo portable del trazador I-V (V7)
 *
 * FSM mínima y sin dependencias de HAL: la usan tanto la envoltura Arduino
 * (PlatformIO) como la de ESP-IDF. Toda la E/S (I2C, SPI, Serial, LED) se
 * inyecta desde fuera mediante fsm_hw_t, de modo que el mismo código compila
 * para host (test unitario) y para ESP32-S3.
 *
 * Estados: INIT -> IDLE -> SWEEP -> REPORT -> IDLE (cíclico)
 * Autor: verificación de toolchain V7 (2026-11)
 */
#ifndef FSM_CORE_H
#define FSM_CORE_H

#include <stdint.h>
#include <stdbool.h>
#include <stddef.h>

#ifdef __cplusplus
extern "C" {
#endif

/* ---------- Configuración del trazador ---------- */
#define FSM_VMAX_MV        3300   /* techo de barrido (mV) */
#define FSM_STEP_MV        300    /* escalón de barrido (mV) -> 12 puntos */
#define FSM_SETTLE_US      2000   /* asentamiento por punto (us) */
#define FSM_POINTS         ((FSM_VMAX_MV / FSM_STEP_MV) + 1)

/* ---------- Estados ---------- */
typedef enum {
    FSM_INIT = 0,
    FSM_IDLE,
    FSM_SWEEP,
    FSM_REPORT,
    FSM_FAULT
} fsm_state_t;

typedef enum {
    FSM_OK = 0,
    FSM_ERR_I2C,
    FSM_ERR_SPI,
    FSM_ERR_SENSOR
} fsm_err_t;

/* Un punto de la curva I-V */
typedef struct {
    uint16_t mv;      /* tensión forzada, mV */
    int32_t  ua;      /* corriente medida, uA (hasta 500000) */
} iv_point_t;

/* ---------- HAL inyectable (definida antes de fsm_t) ---------- */
struct fsm_hw_s {
    int  (*i2c_init)(void);            /* 0 = OK */
    int  (*spi_init)(void);            /* 0 = OK */
    int  (*sensor_read)(int32_t *ua);  /* 0 = OK */
    void (*dac_set_mv)(uint16_t mv);
    void (*serial_write)(const char *s);
    void (*led_set)(bool on);
    void (*delay_us)(uint32_t us);
};
typedef struct fsm_hw_s fsm_hw_t;

/* ---------- Contexto completo de la FSM (sin malloc) ---------- */
typedef struct {
    fsm_state_t      state;
    fsm_err_t        err;
    int32_t          state_entries;
    uint32_t         tick;
    uint8_t          idx;              /* punto actual del barrido */
    iv_point_t       curve[FSM_POINTS];
    int16_t          voc_mv;
    int32_t          isc_ua;
    uint32_t         pmax_uw;
    uint32_t         pmax_mv;
    bool             sweep_done;
    const fsm_hw_t  *hw;               /* HAL inyectada */
} fsm_t;

/* ---------- API ---------- */
void        fsm_init(fsm_t *f, const fsm_hw_t *hw);
void        fsm_step(fsm_t *f);      /* una iteración, no bloqueante */
const char *fsm_state_name(fsm_state_t s);
const char *fsm_err_name(fsm_err_t e);

#ifdef __cplusplus
}
#endif

#endif /* FSM_CORE_H */
