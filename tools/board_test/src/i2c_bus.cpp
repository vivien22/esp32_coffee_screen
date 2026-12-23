#include "i2c_bus.h"
#include <Arduino.h>
#include <Wire.h>
#include <driver/gpio.h>
#include "pins.h"

static bool started = false;

// The weak pull-down (about 45 k) loses against R15 / R16 (4.7 k) when 3V3P is there, and gives a clear low when nothing is
// connected at all (XIAO alone on the table), where a plain input would float.
void busPinsRelease() {
  pinMode(pin::I2C_SDA_, INPUT_PULLDOWN);
  pinMode(pin::I2C_SCL_, INPUT_PULLDOWN);
}

bool busLinesHigh() { return digitalRead(pin::I2C_SDA_) == HIGH || digitalRead(pin::I2C_SCL_) == HIGH; }

static bool bothHigh() { return digitalRead(pin::I2C_SDA_) == HIGH && digitalRead(pin::I2C_SCL_) == HIGH; }

// 9 clocks on SCL then a STOP (spec "Dimmer power switch: removed", Bus recovery). The lines are only pulled low or released.
static bool clearBus() {
  pinMode(pin::I2C_SDA_, INPUT);
  pinMode(pin::I2C_SCL_, INPUT);
  delayMicroseconds(10);
  if (bothHigh()) {
    return true;
  }
  digitalWrite(pin::I2C_SCL_, HIGH);
  digitalWrite(pin::I2C_SDA_, HIGH);
  pinMode(pin::I2C_SDA_, OUTPUT_OPEN_DRAIN);
  pinMode(pin::I2C_SCL_, OUTPUT_OPEN_DRAIN);
  for (uint8_t i = 0; i < 9; i++) {
    digitalWrite(pin::I2C_SCL_, LOW);
    delayMicroseconds(5);
    digitalWrite(pin::I2C_SCL_, HIGH);
    delayMicroseconds(5);
  }
  digitalWrite(pin::I2C_SCL_, LOW);
  delayMicroseconds(5);
  digitalWrite(pin::I2C_SDA_, LOW);
  delayMicroseconds(5);
  digitalWrite(pin::I2C_SCL_, HIGH);
  delayMicroseconds(5);
  digitalWrite(pin::I2C_SDA_, HIGH);
  delayMicroseconds(10);
  return bothHigh();
}

bool busBegin() {
  const bool clear = clearBus();
  started = Wire.begin(static_cast<int>(pin::I2C_SDA_), static_cast<int>(pin::I2C_SCL_), 100000UL);
  Wire.setTimeOut(I2C_TIMEOUT_MS);
  // Wire turns the internal pull-ups on: they would feed the modules when 3V3P goes away, and hide its absence
  gpio_pullup_dis(static_cast<gpio_num_t>(pin::I2C_SDA_));
  gpio_pullup_dis(static_cast<gpio_num_t>(pin::I2C_SCL_));
  return clear && started;
}

void busEnd() {
  if (started) {
    Wire.end();
    started = false;
  }
  busPinsRelease();
}

bool busRecoverIfStuck() {
  if (bothHigh()) {
    return true;
  }
  busEnd();
  return busBegin();
}

bool busProbe(uint8_t address) {
  Wire.beginTransmission(address);
  return Wire.endTransmission() == 0;
}

bool busWrite(uint8_t address, const uint8_t *data, size_t size) {
  Wire.beginTransmission(address);
  Wire.write(data, size);
  return Wire.endTransmission() == 0;
}

static bool readBytes(uint8_t address, uint8_t *data, size_t size) {
  if (Wire.requestFrom(address, size) != size) {
    return false;
  }
  for (size_t i = 0; i < size; i++) {
    data[i] = static_cast<uint8_t>(Wire.read());
  }
  return true;
}

bool busReadRegister(uint8_t address, uint8_t reg, uint8_t *data, size_t size) {
  Wire.beginTransmission(address);
  Wire.write(reg);
  return Wire.endTransmission(false) == 0 && readBytes(address, data, size);
}

bool busReadByte(uint8_t address, uint8_t &value) { return readBytes(address, &value, 1); }
