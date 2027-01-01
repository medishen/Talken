# Software

## Current direction

TALKEN is planned as a Linux-based smartphone. The current build direction is Yocto/OpenEmbedded so the system image can be tailored to the device and built from controlled inputs.

The first prototype should run in QEMU or another practical virtual target. A real board is introduced when it can answer hardware questions that emulation cannot.

## Initial software target

Build only what is needed to demonstrate:

1. A reproducible development image.
2. Successful boot into a graphical session.
3. A minimal TALKEN shell.
4. A basic Settings screen.
5. One setting stored locally and restored after restart.

This vertical slice is the first meaningful software milestone.

## Stack and implementation choices

Use established Linux components when they are a good fit. The existing project direction has considered systemd, Wayland, Qt 6/Qt Quick, D-Bus, and NetworkManager, but the complete stack is not frozen by this document. Confirm each dependency through a working prototype and keep the initial image small.

Prefer native, straightforward components for the shell and system functions. Do not introduce a custom framework, a large abstraction layer, a separate daemon for every feature, Flatpak integration, or a broad application compatibility promise until a concrete requirement justifies it.

## Build and development

- A new contributor should be able to follow the build instructions and produce the same kind of image.
- Keep configuration and project-owned code in version control.
- Make build failures actionable, but do not confuse CI success with a finished feature.
- Keep experiments small and record the hardware, software revision, and result.
- Test important behavior after changes, especially boot, persistence, connectivity, and recovery.

## Performance

Responsiveness and low memory use are product requirements. Measure startup time, idle and active memory, CPU use, wakeups, and power as the prototype grows. Remove unnecessary work before adding optimization layers.
