# Where the data sheets added on 2026-12-29 come from

Unchanged copies of the makers' documents, which stay theirs. The older files are cited where they are used (`docs/carrier_spec.md`, `docs/decisions.md`).

| File | Source | Read it for |
|---|---|---|
| `sensors/RCWL-9610_V3.0_translated.pdf` | Wuxi Richen, machine translation, https://www.mikrocontroller.net/attachment/618319/RCWL-9610-V3.0.pdf | the chip of the level sensor (J11): Trig longer than 10 µs, Echo about 20 ms later, 120 ms for a measurement, I2C at 0x57, mode resistors |
| `sensors/RCWL-9610_V1.0_translated.pdf` | Wuxi Richen, translation, https://make.net.za/wp-content/datasheets/RCWL-9610%20Datasheet%20v1.0%20-%20Translated.pdf | the same, older version: clearer tables, but shorter times (50 ms cycle, 100 ms wait in I2C). Where the two differ, take the slower one |
| `sensors/MAX31865_datasheet.pdf` | Maxim (now Analog Devices), edition of 2015; current one: https://www.analog.com/media/en/technical-documentation/data-sheets/max31865.pdf | registers, conversion times and faults of the PT100 converter (the Adafruit file beside it is the guide of the module) |
| `modules/ADS1115_datasheet_TI_SBAS444E.pdf` | Texas Instruments, rev. E, https://www.ti.com/lit/ds/symlink/ads1115.pdf | conversion time and its tolerance, registers (the Joy-it file is the manual of the module) |
| `xiao/ESP32-S3_datasheet_Espressif_V2.2.pdf` | Espressif, https://documentation.espressif.com/esp32-s3_datasheet_en.pdf | logic levels (VIH, VIL), strapping pins, state of the pins at reset |
| `xiao/XIAO_ESP32S3_Plus_product_datasheet.pdf` | Seeed, https://files.seeedstudio.com/Bazaar/product_pdf/102010671.pdf | the module |
| `xiao/XIAO_ESP32S3_Plus_V1.1_260115_schematic.pdf` | Seeed, https://files.seeedstudio.com/wiki/SeeedStudio-XIAO-ESP32S3/res/XIAO_ESP32S3_Plus_V1.1_SCH_260115.pdf | the newer version of the module. The boards were checked against V1.0 (file beside it); V1.1 was NOT compared in detail |
| `pump/Olab_SilentGreen_K09541L.pdf` | Olab, page of the general catalogue 2025 | pressure / flow curve (±15 %) and coil of the pump |

The level sensor in hand is marked **RCWL-9610A, 2022**. No data sheet of the "A" was found: these are for the RCWL-9610.
