// Temporary firmware that serves the stock OTA slot over Wi-Fi.
#include <Arduino.h>
#include <WebServer.h>
#include <WiFi.h>
#include <esp_ota_ops.h>
#include <esp_partition.h>
#include <esp_task_wdt.h>

// Keep the dumper unconfirmed so a power cycle boots stock.
extern "C" bool verifyRollbackLater() { return true; }

static const char AP_SSID[] = "Radar360Dumper";
static const size_t CHUNK_SIZE = 4096;

static WebServer server(80);
static const esp_partition_t *stock = nullptr;
static uint8_t buffer[CHUNK_SIZE];

static void handleIndex() {
  if (stock == nullptr) {
    server.send(500, "text/plain", "No usable stock slot\n");
    return;
  }
  String html = "<!doctype html><meta charset=\"utf-8\"><title>Radar360Dumper</title>";
  html += "<h1>Radar 360 stock slot</h1>";
  html += "<p><a href=\"/installed-firmware-radar21en.bin\">installed-firmware-radar21en.bin</a> (";
  html += String((unsigned long)stock->size);
  html += " bytes)</p>";
  html += "<p>Download it, then power cycle the radar to boot stock.</p>";
  server.send(200, "text/html", html);
}

static void handleStock() {
  if (stock == nullptr) {
    server.send(500, "text/plain", "No usable stock slot\n");
    return;
  }

  server.setContentLength(stock->size);
  server.sendHeader("Content-Disposition",
                    "attachment; filename=\"installed-firmware-radar21en.bin\"");
  server.send(200, "application/octet-stream", "");
  server.setContentLength(CONTENT_LENGTH_NOT_SET);

  auto &client = server.client();
  size_t offset = 0;
  esp_task_wdt_reset();
  while (offset < stock->size && client.connected()) {
    size_t chunk = stock->size - offset;
    if (chunk > CHUNK_SIZE) {
      chunk = CHUNK_SIZE;
    }
    if (esp_partition_read(stock, offset, buffer, chunk) != ESP_OK) {
      break;
    }
    size_t written = client.write(buffer, chunk);
    esp_task_wdt_reset();
    if (written != chunk) {
      break;
    }
    offset += chunk;
  }
  if (offset < stock->size) {
    client.stop();
  }
}

void setup() {
  const esp_partition_t *running = esp_ota_get_running_partition();
  const esp_partition_t *other = esp_ota_get_next_update_partition(NULL);
  if (running != nullptr && other != nullptr && other != running) {
    if (esp_ota_set_boot_partition(other) == ESP_OK) {
      stock = other;
    }
  }

  WiFi.persistent(false);
  WiFi.mode(WIFI_AP);
  WiFi.softAP(AP_SSID);

  server.on("/", HTTP_GET, handleIndex);
  server.on("/installed-firmware-radar21en.bin", HTTP_GET, handleStock);
  server.onNotFound([]() { server.send(404, "text/plain", "Not found\n"); });
  server.begin();
}

void loop() { server.handleClient(); }
