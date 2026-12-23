// The sensors read directly by the XIAO: the two flow sensors (pulse counter), the encoder (interrupts), the HC-SR04P.
#pragma once

#include <stdint.h>

struct FlowView {
  uint32_t pulses;
  float hertz;           // over the last second
  bool level;
};
struct EncoderView {
  bool ga, gb;
  int32_t steps;         // quarter steps, bounces included
  int32_t detents;       // whole detents, right = +
  int8_t direction;      // of the last detent: -1 left, +1 right, 0 none yet
  bool pushed;
  uint32_t pushes;
  uint32_t missed;       // both lines changed at once: an edge was lost
};
struct LevelView {
  enum class State : uint8_t { NEVER, OK, NO_ECHO, TOO_LONG } state;   // NO_ECHO: Echo never went high; TOO_LONG: never came back low
  uint32_t echoUs;
  float mm;
  uint32_t good, failed;
};

void sensorsStart();     // 3V3P is there
void sensorsStop();
void sensorsUpdate(uint32_t now);

FlowView flowView(uint8_t which);   // 0: In, 1: Out
void flowReset();
EncoderView encoderView();
void encoderReset();
const LevelView &levelView();
