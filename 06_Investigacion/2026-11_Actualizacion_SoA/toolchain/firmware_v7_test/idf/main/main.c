/*
 * main.c — esqueleto FSM del trazador I-V V7 sobre ESP-IDF 5.5 (ESP32-S3).
 *
 * Misma FSM portable que la variante PlatformIO (../common/fsm_core.c), pero
 * con HAL nativa de ESP-IDF: driver i2c_master (nuevo), spi_master, y consola
 * por printf. Sin Arduino.
 */
#include <stdio.h>
#include <string.h>
#include <math.h>

#include "freertos/FreeRTOS.h"
#include "freertos/task.h"
#include "driver/gpio.h"
#include "driver/i2c_master.h"
#include "driver/spi_master.h"
#include "esp_rom_sys.h"
#include "esp_log.h"
#include "esp_chip_info.h"
#include "esp_psram.h"
#include "esp_heap_caps.h"

#include "fsm_core.h"

static const char *TAG = "V7";

#define PIN_I2C_SDA   5
#define PIN_I2C_SCL   6
#define PIN_SPI_SCK   7
#define PIN_SPI_MISO  8
#define PIN_SPI_MOSI  9
#define PIN_SPI_CS    44
#define PIN_LED       21

static fsm_t        g_fsm;
static int16_t      g_forced_mv = 0;
static i2c_master_bus_handle_t s_i2c_bus = NULL;
static spi_device_handle_t     s_spi_dev = NULL;

/* ---------------- HAL sobre ESP-IDF ---------------- */
static int hal_i2c_init(void)
{
    i2c_master_bus_config_t bus_cfg = {
        .i2c_port          = I2C_NUM_0,
        .sda_io_num        = PIN_I2C_SDA,
        .scl_io_num        = PIN_I2C_SCL,
        .clk_source        = I2C_CLK_SRC_DEFAULT,
        .glitch_ignore_cnt = 7,
        .flags.enable_internal_pullup = true,
    };
    esp_err_t err = i2c_new_master_bus(&bus_cfg, &s_i2c_bus);
    if (err != ESP_OK) {
        ESP_LOGE(TAG, "i2c_new_master_bus: %s", esp_err_to_name(err));
        return (int)err;
    }
    ESP_LOGI(TAG, "I2C up: SDA=%d SCL=%d @400kHz", PIN_I2C_SDA, PIN_I2C_SCL);
    return 0;
}

static int hal_spi_init(void)
{
    spi_bus_config_t buscfg = {
        .mosi_io_num     = PIN_SPI_MOSI,
        .miso_io_num     = PIN_SPI_MISO,
        .sclk_io_num     = PIN_SPI_SCK,
        .quadwp_io_num   = -1,
        .quadhd_io_num   = -1,
        .max_transfer_sz = 4096,
    };
    esp_err_t err = spi_bus_initialize(SPI2_HOST, &buscfg, SPI_DMA_CH_AUTO);
    if (err != ESP_OK) {
        ESP_LOGE(TAG, "spi_bus_initialize: %s", esp_err_to_name(err));
        return (int)err;
    }
    spi_device_interface_config_t devcfg = {
        .clock_speed_hz = 1000000,
        .mode           = 0,
        .spics_io_num   = PIN_SPI_CS,
        .queue_size     = 1,
    };
    err = spi_bus_add_device(SPI2_HOST, &devcfg, &s_spi_dev);
    if (err != ESP_OK) {
        ESP_LOGE(TAG, "spi_bus_add_device: %s", esp_err_to_name(err));
        return (int)err;
    }
    ESP_LOGI(TAG, "SPI up: SCK=%d MISO=%d MOSI=%d CS=%d @1MHz",
             PIN_SPI_SCK, PIN_SPI_MISO, PIN_SPI_MOSI, PIN_SPI_CS);
    return 0;
}

/* Sensor simulado: célula FV ideal + Rserie. I(V)=Isc*(1-exp((V-Voc)/a)) */
static int hal_sensor_read(int32_t *ua)
{
    const float isc_ma = 480.0f, voc_v = 3.3f, a_v = 0.45f;
    float v    = (float)g_forced_mv / 1000.0f;
    float i_ma = isc_ma * (1.0f - expf((v - voc_v) / a_v));
    if (i_ma < 0.0f) i_ma = 0.0f;
    *ua = (int32_t)(i_ma * 1000.0f);
    return 0;
}

static void hal_dac_set_mv(uint16_t mv) { g_forced_mv = (int16_t)mv; }
static void hal_serial_write(const char *s) { fputs(s, stdout); fflush(stdout); }
static void hal_led_set(bool on) { gpio_set_level(PIN_LED, on ? 1 : 0); }
static void hal_delay_us(uint32_t us) { esp_rom_delay_us(us); }

static const fsm_hw_t g_hw = {
    .i2c_init     = hal_i2c_init,
    .spi_init     = hal_spi_init,
    .sensor_read  = hal_sensor_read,
    .dac_set_mv   = hal_dac_set_mv,
    .serial_write = hal_serial_write,
    .led_set      = hal_led_set,
    .delay_us     = hal_delay_us,
};

void app_main(void)
{
    esp_chip_info_t info;
    esp_chip_info(&info);

    printf("\n=== Trazador I-V V7 — firmware_v7_test (ESP-IDF %s) ===\n", esp_get_idf_version());
    printf("=== chip=ESP32-S3 cores=%d psram=%u bytes heap=%u ===\n",
           info.cores,
           (unsigned)esp_psram_get_size(),
           (unsigned)heap_caps_get_free_size(MALLOC_CAP_8BIT));

    gpio_reset_pin(PIN_LED);
    gpio_set_direction(PIN_LED, GPIO_MODE_OUTPUT);

    fsm_init(&g_fsm, &g_hw);

    for (;;) {
        fsm_step(&g_fsm);
        hal_led_set((g_fsm.tick & 0x40u) != 0u);
        vTaskDelay(pdMS_TO_TICKS(2));
    }
}
