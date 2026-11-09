/*
 * fsm_core.c — implementación portable de la FSM del trazador I-V V7.
 * Sin HAL, sin libc de sistema salvo snprintf (que ESP-IDF y newlib proveen).
 */
#include "fsm_core.h"
#include <stdio.h>
#include <string.h>

const char *fsm_state_name(fsm_state_t s)
{
    switch (s) {
    case FSM_INIT:   return "INIT";
    case FSM_IDLE:   return "IDLE";
    case FSM_SWEEP:  return "SWEEP";
    case FSM_REPORT: return "REPORT";
    case FSM_FAULT:  return "FAULT";
    default:         return "?";
    }
}

const char *fsm_err_name(fsm_err_t e)
{
    switch (e) {
    case FSM_OK:         return "OK";
    case FSM_ERR_I2C:    return "ERR_I2C";
    case FSM_ERR_SPI:    return "ERR_SPI";
    case FSM_ERR_SENSOR: return "ERR_SENSOR";
    default:             return "?";
    }
}

static void emit(const fsm_hw_t *hw, const char *msg)
{
    if (hw->serial_write) hw->serial_write(msg);
}

void fsm_init(fsm_t *f, const fsm_hw_t *hw)
{
    memset(f, 0, sizeof(*f));
    f->state = FSM_INIT;
    f->err   = FSM_OK;
    f->hw    = hw;
    emit(hw, "[FSM] init\r\n");
}

static void enter(fsm_t *f, fsm_state_t s)
{
    f->state = s;
    f->state_entries++;
}

static void do_report(fsm_t *f, const fsm_hw_t *hw)
{
    char line[128];
    int n = snprintf(line, sizeof(line),
                     "[FSM] REPORT Voc=%d mV  Isc=%ld uA  Pmax=%lu uW @ %lu mV\r\n",
                     f->voc_mv, (long)f->isc_ua,
                     (unsigned long)f->pmax_uw, (unsigned long)f->pmax_mv);
    if (n > 0) emit(hw, line);

    /* volcado de la curva en CSV por Serial */
    emit(hw, "[FSM] CSV mv,ua\r\n");
    for (uint8_t i = 0; i < FSM_POINTS; i++) {
        n = snprintf(line, sizeof(line), "[FSM] %u,%ld\r\n",
                     (unsigned)f->curve[i].mv, (long)f->curve[i].ua);
        if (n > 0) emit(hw, line);
    }
}

void fsm_step(fsm_t *f)
{
    const fsm_hw_t *hw = f->hw;
    char line[96];
    f->tick++;

    switch (f->state) {
    case FSM_INIT: {
        int rc = hw->i2c_init ? hw->i2c_init() : 0;
        if (rc != 0) { f->err = FSM_ERR_I2C; enter(f, FSM_FAULT); break; }
        rc = hw->spi_init ? hw->spi_init() : 0;
        if (rc != 0) { f->err = FSM_ERR_SPI; enter(f, FSM_FAULT); break; }
        emit(hw, "[FSM] I2C+SPI OK\r\n");
        enter(f, FSM_IDLE);
        break;
    }
    case FSM_IDLE:
        if ((f->tick % 100u) == 0u) {   /* arranca un barrido cada 100 ticks */
            f->idx = 0;
            f->sweep_done = false;
            f->pmax_uw = 0;
            f->pmax_mv = 0;
            f->voc_mv = 0;
            f->isc_ua = 0;
            enter(f, FSM_SWEEP);
        }
        break;

    case FSM_SWEEP: {
        uint16_t mv = (uint16_t)(f->idx * FSM_STEP_MV);
        int32_t  ua = 0;
        if (hw->dac_set_mv) hw->dac_set_mv(mv);
        if (hw->delay_us)   hw->delay_us(FSM_SETTLE_US);
        if (hw->sensor_read && hw->sensor_read(&ua) != 0) {
            f->err = FSM_ERR_SENSOR;
            enter(f, FSM_FAULT);
            break;
        }
        f->curve[f->idx].mv = mv;
        f->curve[f->idx].ua = ua;

        /* P = V*I  (mV * uA = nW; /1000 -> uW) */
        int32_t p_uw = ((int32_t)mv * ua) / 1000;
        if (p_uw > (int32_t)f->pmax_uw) {
            f->pmax_uw = (uint32_t)p_uw;
            f->pmax_mv = mv;
        }
        if (mv == 0) f->isc_ua = ua;
        f->voc_mv = (int16_t)mv;

        if (++f->idx >= FSM_POINTS) {
            f->sweep_done = true;
            enter(f, FSM_REPORT);
        }
        break;
    }
    case FSM_REPORT:
        do_report(f, hw);
        (void)snprintf(line, sizeof(line), "[FSM] cycle=%ld\r\n",
                       (long)f->state_entries);
        emit(hw, line);
        enter(f, FSM_IDLE);
        break;

    case FSM_FAULT:
        (void)snprintf(line, sizeof(line), "[FSM] FAULT %s\r\n",
                       fsm_err_name(f->err));
        emit(hw, line);
        /* reintento: vuelve a INIT */
        enter(f, FSM_INIT);
        break;

    default:
        enter(f, FSM_INIT);
        break;
    }
}
