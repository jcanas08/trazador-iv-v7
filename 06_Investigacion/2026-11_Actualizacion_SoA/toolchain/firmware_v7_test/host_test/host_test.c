/*
 * host_test.c — ejecuta la FSM portable en el PC (sin ESP32) como test
 * unitario de humo. Valida lógica y aritmética antes de flashear.
 *
 *   gcc -std=c11 -Wall -Wextra -I../common ../common/fsm_core.c host_test.c \
 *       -o host_test -lm && ./host_test
 *
 * Criterio: el barrido debe completarse (REPORT->IDLE) con Isc ~ 480 mA y
 * Pmax ~ Isc*Voc*FF = 0.48*3.3*0.63 ~ 1.0 W.
 */
#include <stdio.h>
#include <string.h>
#include <math.h>
#include "fsm_core.h"

static int32_t g_mv = 0;

static int  i2c_ok(void)       { return 0; }
static int  spi_ok(void)       { return 0; }
static void dac(uint16_t mv)   { g_mv = mv; }
static void ser(const char *s) { fputs(s, stdout); }
static void led(bool on)       { (void)on; }
static void dly(uint32_t us)   { (void)us; }

static int sensor(int32_t *ua)
{
    /* misma curva que el firmware: Isc=480mA, Voc=3.3V, a=0.45V */
    float v = (float)g_mv / 1000.0f;
    float i = 480.0f * (1.0f - expf((v - 3.3f) / 0.45f));
    if (i < 0.0f) i = 0.0f;
    *ua = (int32_t)(i * 1000.0f);
    return 0;
}

static const fsm_hw_t hw = {
    .i2c_init = i2c_ok, .spi_init = spi_ok, .sensor_read = sensor,
    .dac_set_mv = dac, .serial_write = ser, .led_set = led, .delay_us = dly,
};

int main(void)
{
    static fsm_t f, snap;
    int captured = 0;

    fsm_init(&f, &hw);

    for (int i = 0; i < 600 && !captured; i++) {
        fsm_state_t prev = f.state;
        fsm_step(&f);
        if (prev == FSM_REPORT && f.state == FSM_IDLE) {
            snap = f;          /* copia del ciclo recién terminado */
            captured = 1;
        }
    }

    if (!captured) {
        printf("\n[TEST] RESULTADO: FAIL — no se completó ningún barrido (estado=%s)\n",
               fsm_state_name(f.state));
        return 1;
    }

    printf("\n[TEST] ciclo completo: estado=%s puntos=%d Voc=%d mV Isc=%ld uA Pmax=%lu uW @ %lu mV\n",
           fsm_state_name(snap.state), FSM_POINTS, snap.voc_mv,
           (long)snap.isc_ua, (unsigned long)snap.pmax_uw,
           (unsigned long)snap.pmax_mv);

    int fails = 0;
    if (snap.isc_ua < 470000 || snap.isc_ua > 490000) {
        printf("[FAIL] Isc fuera de 470-490 mA: %ld uA\n", (long)snap.isc_ua); fails++;
    }
    if (snap.pmax_uw < 900000 || snap.pmax_uw > 1100000) {
        printf("[FAIL] Pmax fuera de 0.90-1.10 W: %lu uW\n", (unsigned long)snap.pmax_uw); fails++;
    }
    if (snap.curve[0].mv != 0) {
        printf("[FAIL] primer punto != 0 mV\n"); fails++;
    }
    if (snap.curve[0].ua != snap.isc_ua) {
        printf("[FAIL] curva[0].ua != Isc\n"); fails++;
    }
    if (snap.curve[FSM_POINTS - 1].mv != (FSM_POINTS - 1) * FSM_STEP_MV) {
        printf("[FAIL] último punto de tensión incorrecto\n"); fails++;
    }
    if (snap.curve[FSM_POINTS - 1].ua > 1000) {
        printf("[FAIL] corriente en Voc no es ~0: %ld uA\n",
               (long)snap.curve[FSM_POINTS - 1].ua); fails++;
    }
    /* monotonía: la corriente no puede crecer al subir tensión */
    for (int i = 1; i < FSM_POINTS; i++) {
        if (snap.curve[i].ua > snap.curve[i - 1].ua + 1) {
            printf("[FAIL] curva no monótona en i=%d\n", i); fails++;
            break;
        }
    }

    printf(fails ? "[TEST] RESULTADO: FAIL (%d)\n" : "[TEST] RESULTADO: PASS (6 checks)\n",
           fails);
    return fails ? 1 : 0;
}
