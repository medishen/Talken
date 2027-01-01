# Product

## What TALKEN is

TALKEN is a Linux-based smartphone project for everyday users and technical users alike. It combines a simple, coherent smartphone experience with meaningful control and customization for the device owner.

TALKEN is a real phone project, not a feature-phone concept or a desktop Linux distribution squeezed onto a handset. Its first useful release is intended to provide the essential capabilities of a smartphone while avoiding unnecessary complexity and feature growth.

**Product direction:** A simple, efficient smartphone for everyday use, with strong control and customization for its owner.

## Target users

- **Everyday users:** want a dependable, responsive, easy-to-understand phone for communication, connectivity, and daily tasks.
- **Technical users and developers:** want greater visibility, control, customization, and maintainability without having to sacrifice the everyday phone experience.

The default experience should work well for ordinary daily use. Advanced controls should be available without making the basic experience complicated.

## Product principles

1. **Simplicity:** clear, predictable interactions and no unnecessary complexity.
2. **Balanced experience:** a clean interface with enough useful features and customization for daily use.
3. **Responsiveness:** fast interaction and predictable system behavior.
4. **Efficiency:** deliberate use of memory, CPU, energy, storage, and background activity.
5. **Owner control:** meaningful customization and control over the device and its software.
6. **Open-first software:** prefer open-source software, open interfaces, and reproducible components. Proprietary components may be used when genuinely required for practical hardware or product support; they should not be the default where a viable open alternative exists.
7. **Privacy and reliability:** protect user data and make essential phone functions dependable.
8. **Coherent design:** hardware, operating system, and user experience should feel like parts of one product.

## First-version scope: Phone First

The first useful TALKEN release is intended to be a smartphone, not merely a graphical shell prototype. Its essential capabilities are:

- Bootable operating system and a usable touch-based graphical interface.
- TALKEN shell and essential system navigation.
- Settings and owner-facing device controls.
- Persistent local user data and preferences, with a safe recovery path.
- Network connectivity.
- Cellular connectivity and basic calls and SMS, subject to modem, carrier, regional, and hardware feasibility.
- Audio and the supporting device functions required for communication and daily use.
- Essential power, storage, and device-management behavior.

The software prototype may use QEMU to prove the Linux image, graphical session, shell, and settings path. QEMU is a development milestone, not the definition of the final product; cellular and other hardware-dependent phone functions must ultimately be validated on suitable real hardware.

## Later or optional capabilities

Camera, advanced sensors, broad third-party application compatibility, application distribution, and advanced developer tooling are not automatically first-release requirements. Include them when they support an agreed user need and can be delivered without undermining the product principles.

## Open product constraints

The following remain undecided and must not be invented as requirements:

- Target launch market and supported regions/carriers.
- Device dimensions, industrial design, price, and repairability targets.
- Exact processor, board, modem, display, and other hardware.
- RAM and storage capacities.
- Battery-life, thermal, boot-time, and performance targets.
- Supported radio bands and certification requirements.
- Final application model and compatibility strategy.

These decisions should be made using user needs, hardware availability, and measurements from real prototypes.

## Product test

A feature belongs in TALKEN when it supports an agreed everyday or technical-user workflow and can be implemented without undermining simplicity, responsiveness, efficiency, owner control, privacy, reliability, or coherent design.
