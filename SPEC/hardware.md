# Hardware

## Status

No final SoC, modem, board, display, battery, or mechanical design is selected. Hardware choices must follow the product needs and be validated on real equipment.

## Main areas

The hardware work will eventually cover:

- Application processor, memory, and persistent storage.
- Display, touch controller, and physical controls.
- Cellular modem, SIM/eSIM, antennas, Wi-Fi, and Bluetooth.
- Audio codec, microphones, earpiece, and loudspeaker.
- Battery, charging, power management, and thermal design.
- Camera, GNSS, and other sensors if they are included in the first product.
- PCB, enclosure, connectors, and repairability.

## Choosing the first development platform

Prefer a platform that has:

- Maintained Linux kernel support and a usable BSP.
- Public documentation and an accessible development workflow.
- Working display, touch, storage, audio, and networking support.
- A feasible path to cellular integration.
- Usable power-management support and available measurement points.
- Parts and accessories that can realistically be obtained.

A platform that boots Linux is not automatically suitable for a smartphone. Modem integration, suspend/resume, audio routing, display support, thermal behavior, and power use need practical testing.

## Measurements before claims

Do not set arbitrary RAM, storage, battery-life, or thermal numbers. First define representative workloads, then measure on the selected platform. Record the hardware revision, software revision, test conditions, and result so measurements can be compared.

## Prototype versus product

A development board is a learning and integration platform, not the final industrial design. Keep temporary board-specific code and assumptions identifiable so they do not silently become product requirements.
