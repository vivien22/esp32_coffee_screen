// Adafruit AW9523 alone, wired to a XIAO ESP32-S3 Plus: 3V3 - VIN, GND - GND, D4 - SDA, D5 - SCL (docs/bare_board_test_plan.md,
// appendix). Serial, 115200: 'i' = the 16 pins as inputs, 'o' = one pin high at a time. Starts with the inputs.
// Registers: AW9523B data sheet V1.1.1, tables 4 and 10. Compiled, not tried on hardware.
#include <Arduino.h>
#include <Wire.h>

static const uint8_t ADDRESS = 0x58;
static const uint8_t REG_INPUT = 0x00, REG_OUTPUT = 0x02, REG_CONFIG = 0x04 /* 1 = input */, REG_ID = 0x10,
                     REG_CONTROL = 0x11, PUSH_PULL_P0 = 0x10, REG_RESET = 0x7F;

static bool ready = false, outputs = false;
static uint16_t last = 0;
static uint8_t pin = 15;
static uint32_t since = 0;

static bool write8(uint8_t reg, uint8_t value) {
  Wire.beginTransmission(ADDRESS);
  Wire.write(reg);
  Wire.write(value);
  return Wire.endTransmission() == 0;
}
static bool write16(uint8_t reg, uint16_t value) { return write8(reg, value & 0xFF) && write8(reg + 1, value >> 8); }

static bool read(uint8_t reg, uint8_t *data, uint8_t count) {
  Wire.beginTransmission(ADDRESS);
  Wire.write(reg);
  if (Wire.endTransmission(false) != 0 || Wire.requestFrom(ADDRESS, count) != count) return false;
  for (uint8_t i = 0; i < count; i++) data[i] = Wire.read();
  return true;
}

static void lost() {
  ready = false;
  Serial.println("The expander does not answer: check the four wires.");
}

static void start() {
  uint8_t found = 0;
  for (uint8_t a = 0x08; a < 0x78; a++) {
    Wire.beginTransmission(a);
    if (Wire.endTransmission() == 0) {
      Serial.printf("I2C device at 0x%02X\n", a);
      found++;
    }
  }
  if (!found) Serial.println("Nothing on the I2C bus (expected: 0x58)");
  uint8_t id = 0;
  if (!read(REG_ID, &id, 1)) return lost();
  Serial.printf("Chip ID 0x%02X (expected 0x23)\n", id);
  write8(REG_RESET, 0);
  delay(5);
  ready = write16(REG_OUTPUT, 0) && write16(REG_CONFIG, 0xFFFF) && write8(REG_CONTROL, PUSH_PULL_P0);
  outputs = false;
  last = 0;
  if (ready) Serial.println("Inputs. Type 'o' for the outputs, 'i' for the inputs.");
}

void setup() {
  Serial.begin(115200);
  Wire.begin(D4, D5, 100000);
  delay(2000);   // time to open the serial monitor
}

void loop() {
  if (!ready) {
    start();
    delay(ready ? 0 : 3000);
    return;
  }
  const int key = Serial.read();
  if (key == 'i' || key == 'o') {
    outputs = key == 'o';
    pin = 15;
    since = millis() - 2000;
    // all the levels at 0 before the direction changes
    if (!write16(REG_OUTPUT, 0) || !write16(REG_CONFIG, outputs ? 0x0000 : 0xFFFF)) return lost();
    Serial.println(outputs ? "Outputs: nothing may be wired to the pins." : "Inputs.");
  }
  if (outputs) {
    if (millis() - since < 2000) return;
    since = millis();
    pin = (pin + 1) % 16;
    if (!write16(REG_OUTPUT, 1u << pin)) return lost();
    Serial.printf("P%u_%u high\n", pin / 8, pin % 8);
    return;
  }
  uint8_t data[2];
  if (!read(REG_INPUT, data, 2)) return lost();
  const uint16_t now = data[0] | (data[1] << 8);
  for (uint8_t i = 0; i < 16; i++) {
    if ((now ^ last) & (1u << i)) Serial.printf("P%u_%u = %u\n", i / 8, i % 8, (now >> i) & 1u);
  }
  last = now;
  delay(50);
}
