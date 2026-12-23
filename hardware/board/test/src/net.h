// Wi-Fi: joins the network of wifi_secrets.h if that file exists, otherwise (or after a timeout) makes its own access point.
#pragma once

#include <stdint.h>

void netStart();
void netUpdate(uint32_t now);
const char *netAddress();     // "" while connecting
const char *netMode();        // "station", "access point", "connecting"
int netRssi();                // dBm, 0 if not a station
