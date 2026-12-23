#include "net.h"
#include <Arduino.h>
#include <ESPmDNS.h>
#include <WiFi.h>
#include "board_config.h"
#include "display.h"
#include "event_log.h"
#if __has_include("wifi_secrets.h")
#include "wifi_secrets.h"
#endif

static const uint32_t CONNECT_MS = 15000;   // per network

struct Network {
  const char *ssid;
  const char *password;
};
static const Network NETWORKS[] = {
#ifdef WIFI_SSID
    {WIFI_SSID, WIFI_PASSWORD},
#endif
#ifdef WIFI_SSID_2
    {WIFI_SSID_2, WIFI_PASSWORD_2},
#endif
    {nullptr, nullptr},   // end
};

enum class Mode : uint8_t { CONNECTING, STATION, ACCESS_POINT };
static Mode mode = Mode::CONNECTING;
static uint8_t network = 0;
static uint32_t since = 0;
static bool linkUp = false;
static char address[20] = "";
static char password[12] = "";              // of the access point
static uint32_t saidAt = 0;

static void online(const IPAddress &ip) {
  snprintf(address, sizeof(address), "%u.%u.%u.%u", ip[0], ip[1], ip[2], ip[3]);
  MDNS.end();
  if (MDNS.begin(cfg::HOST_NAME)) {
    MDNS.addService("http", "tcp", 80);
  }
  logf("Page: http://%s or http://%s.local", address, cfg::HOST_NAME);
}

static void accessPoint() {
  mode = Mode::ACCESS_POINT;
  WiFi.mode(WIFI_AP);
  // The page switches 230 V loads: the access point is never open. A new password at each start, given on the serial port and on
  // the display, so that none is written in the repository.
  snprintf(password, sizeof(password), "%08lu", static_cast<unsigned long>(esp_random() % 100000000UL));
  if (!WiFi.softAP(cfg::HOST_NAME, password)) {
    logf("FAULT: the access point did not start");
    return;
  }
  online(WiFi.softAPIP());
  char line[48];
  snprintf(line, sizeof(line), "Wi-Fi %s  %s", cfg::HOST_NAME, password);
  displayAddress(address, line);
}

static void join(uint32_t now) {
  since = now;
  logf("Wi-Fi: trying network %d", network + 1);
  WiFi.disconnect();
  WiFi.begin(NETWORKS[network].ssid, NETWORKS[network].password);
}

void netStart() {
  WiFi.persistent(false);   // nothing is written in the flash
  WiFi.setHostname(cfg::HOST_NAME);
  if (NETWORKS[0].ssid == nullptr) {
    accessPoint();
    return;
  }
  WiFi.mode(WIFI_STA);
  WiFi.setSleep(false);     // with the modem sleep the heartbeats of the page come late
  WiFi.setAutoReconnect(true);
  join(millis());
}

// Again and again: the serial monitor is often opened after the start. The password never goes to the log of the page.
static void sayAddress(uint32_t now) {
  if (address[0] == 0 || now - saidAt < 10000) {
    return;
  }
  saidAt = now;
  if (mode == Mode::ACCESS_POINT) {
    Serial.printf("Access point \"%s\", password %s, page http://%s\n", cfg::HOST_NAME, password, address);
  } else {
    Serial.printf("Page http://%s\n", address);
  }
}

void netUpdate(uint32_t now) {
  sayAddress(now);
  if (mode == Mode::ACCESS_POINT) {
    return;
  }
  const bool up = WiFi.status() == WL_CONNECTED;
  if (mode == Mode::STATION) {
    if (up != linkUp) {
      linkUp = up;
      logf(up ? "Wi-Fi: connected again" : "Wi-Fi: connection lost");
      if (up) {
        online(WiFi.localIP());
        displayAddress(address, "coffee-board-test.local");
      }
    }
    return;
  }
  if (up) {
    mode = Mode::STATION;
    linkUp = true;
    online(WiFi.localIP());
    displayAddress(address, "coffee-board-test.local");
  } else if (now - since >= CONNECT_MS) {
    network++;
    if (NETWORKS[network].ssid != nullptr) {
      join(now);
    } else {
      logf("Wi-Fi: no known network answers, starting the access point");
      WiFi.disconnect();
      accessPoint();
    }
  }
}

const char *netAddress() { return address; }
const char *netMode() {
  return mode == Mode::STATION ? "station" : mode == Mode::ACCESS_POINT ? "access point" : "connecting";
}
int netRssi() { return mode == Mode::STATION && linkUp ? WiFi.RSSI() : 0; }
