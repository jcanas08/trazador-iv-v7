/*
 * main.cpp — esqueleto FSM del trazador I-V V7 sobre Arduino/ESP32-S3.
 *
 * Demuestra que el entorno sirve para el V7: inicializa I2C y SPI reales,
 * lee un sensor simulado (curva I-V analítica), y saca resultados por Serial
 * usando el MISMO núcleo portable que la variante ESP-IDF.
 */
#include <Arduino.h>
#include <Wire.h>
#include <SPI.h>
#include <math.h>
#include "../../common/fsm_core.h"

#ifndef PIN_I2C_SDA
#define PIN_I2C_SDA 5
#define PIN_I2C_SCL 6
#define PIN_SPI_SCK  7
#define PIN_SPI_MISO 8
#define PIN_SPI_MOSI 9
#define PIN_SPI_CS   44
#define PIN_LED      21
#endif

static fsm_t g_fsm;
static int16_t g_forced_mv = 0;

/* --- HAL: implementación sobre Arduino --- */
static int hal_i2c_init(void)
{
    Wire.begin(PIN_I2C_SDA, PIN_I2C_SCL, 400000);
    /* sonda no destructiva: ¿hay algo en el bus? no es error si está vacío */
    Wire.beginTransmission(0x40);
    uint8_t rc = Wire.endTransmission();
    Serial.printf("[HAL] I2C up SDA=%d SCL=%d probe(0x40)=%u\n",
                  PIN_I2C_SDA, PIN_I2C_SCL, (unsigned)rc);
    return 0;
}

static int hal_spi_init(void)
{
    SPI.begin(PIN_SPI_SCK, PIN_SPI_MISO, PIN_SPI_MOSI, PIN_SPI_CS);
    pinMode(PIN_SPI_CS, OUTPUT);
    digitalWrite(PIN_SPI_CS, HIGH);
    Serial.printf("[HAL] SPI up SCK=%d MISO=%d MOSI=%d CS=%d\n",
                  PIN_SPI_SCK, PIN_SPI_MISO, PIN_SPI_MOSI, PIN_SPI_CS);
    return 0;
}

/*
 * Sensor simulado: célula fotovoltaica ideal + resistencia serie.
 * I(V) = Isc * (1 - exp((V - Voc)/a))  con Isc=480 mA, Voc=3.3 V, a=0.45 V
 * Devuelve corriente en uA.
 */
static int hal_sensor_read(int32_t *ua)
{
    const float isc_ma = 480.0f, voc_v = 3.3f, a_v = 0.45f;
    float v = g_forced_mv / 1000.0f;
    float i_ma = isc_ma * (1.0f - expf((v - voc_v) / a_v));
    if (i_ma < 0.0f) i_ma = 0.0f;
    *ua = (int32_t)(i_ma * 1000.0f);
    return 0;
}

static void hal_dac_set_mv(uint16_t mv) { g_forced_mv = (int16_t)mv; }
static void hal_serial_write(const char *s) { Serial.print(s); }
static void hal_led_set(bool on) { digitalWrite(PIN_LED, on ? HIGH : LOW); }
static void hal_delay_us(uint32_t us) { delayMicroseconds(us); }

static const fsm_hw_t g_hw = {
    .i2c_init     = hal_i2c_init,
    .spi_init     = hal_spi_init,
    .sensor_read  = hal_sensor_read,
    .dac_set_mv   = hal_dac_set_mv,
    .serial_write = hal_serial_write,
    .led_set      = hal_led_set,
    .delay_us     = hal_delay_us,
};

void setup()
{
    Serial.begin(115200);
    delay(300);
    pinMode(PIN_LED, OUTPUT);

    Serial.println();
    Serial.println("=== Trazador I-V V7 — firmware_v7_test (PlatformIO/Arduino) ===");
    Serial.printf("=== chip=%s psram=%u bytes ===\n",
                  ESP.getChipModel(), (unsigned)ESP.getPsramSize());

    fsm_init(&g_fsm, &g_hw);
}

void loop()
{
    fsm_step(&g_fsm);
    hal_led_set((g_fsm.tick & 0x40) != 0);
    delay(2);
}
