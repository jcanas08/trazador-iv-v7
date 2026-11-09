/*
 * main.cpp — prueba mínima de toolchain: blink + Serial + PSRAM
 * Board: esp32-s3-devkitc-1 (framework Arduino, PlatformIO)
 *
 * Salida esperada a 115200 baudios:
 *   [BOOT] Trazador V7 toolchain check
 *   [BOOT] chip=ESP32-S3 cores=2 psram=8388608 bytes
 *   [BLINK] n=1 heap=... psram_free=...
 */
#include <Arduino.h>
#include "esp_heap_caps.h"

#ifndef LED_BUILTIN
#define LED_BUILTIN 2          /* devkitc-1: GPIO2; XIAO S3: GPIO21 */
#endif

static uint32_t n = 0;

void setup()
{
    Serial.begin(115200);
#if ARDUINO_USB_CDC_ON_BOOT
    // Con USB-CDC el begin() no bloquea; esperamos al host un momento.
#endif
    delay(300);

    Serial.println();
    Serial.println("[BOOT] Trazador V7 toolchain check");
    Serial.printf("[BOOT] chip=%s cores=%d revision=%d\n",
                  ESP.getChipModel(), ESP.getChipCores(), ESP.getChipRevision());
    Serial.printf("[BOOT] cpu=%u MHz flash=%u MB psram=%u bytes\n",
                  (unsigned)getCpuFrequencyMhz(),
                  (unsigned)(ESP.getFlashChipSize() / (1024 * 1024)),
                  (unsigned)ESP.getPsramSize());
    Serial.printf("[BOOT] idf=%s\n", ESP.getSdkVersion());

#ifdef BOARD_HAS_PSRAM
    Serial.printf("[BOOT] BOARD_HAS_PSRAM definido; psram_free=%u\n",
                  (unsigned)ESP.getFreePsram());
#endif

    pinMode(LED_BUILTIN, OUTPUT);
}

void loop()
{
    digitalWrite(LED_BUILTIN, HIGH);
    delay(200);
    digitalWrite(LED_BUILTIN, LOW);
    delay(800);

    n++;
    Serial.printf("[BLINK] n=%lu heap=%u psram_free=%u\n",
                  (unsigned long)n,
                  (unsigned)ESP.getFreeHeap(),
                  (unsigned)ESP.getFreePsram());
}
