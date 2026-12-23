// The web server: the page, the state as JSON, the commands.
#pragma once

#include <stdint.h>

void webStart();
void webUpdate();
void webSetResetReason(const char *text);
void webLoopTime(uint32_t now, uint32_t us);   // the duration of a pass of the loop
