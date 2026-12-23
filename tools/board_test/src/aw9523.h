// AW9523B (U4): the inputs operated by hand, the spares, and the two spare outputs TB9 / TB10. Directions from PIN_TABLE.
#pragma once

#include <stdint.h>

class Aw9523 {
  public:
    enum class Result : uint8_t { OK, BUS_ERROR, WRONG_ID, LOST_CONFIG };

    Result begin();                  // soft reset (every pin an output at 0), then outputs at 0, then the directions
    Result update(uint16_t outputs, uint32_t now);   // writes the outputs if they changed, reads the inputs
    void setAbsent() { present_ = false; }

    bool present() const { return present_; }
    uint16_t levels() const { return levels_; }      // the level of the 16 pins, outputs included
    uint32_t changes(uint8_t bit) const { return changes_[bit & 15]; }
    void clearChanges() { for (uint32_t &c : changes_) c = 0; }

  private:
    bool present_ = false;
    uint16_t written_ = 0;
    uint16_t levels_ = 0;
    uint32_t changes_[16] = {};
    uint32_t checkedAt_ = 0;
};
