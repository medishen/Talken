# Architecture

## Direction

TALKEN is intended to be a Linux-based smartphone. The current software direction is an embedded Linux system built with Yocto/OpenEmbedded. The prototype may use a virtual target first and move to a real development board when the software path is useful enough to test on hardware.

This is a practical direction, not a reason to build a large platform framework before the first prototype works.

## Main parts

At a high level, the system has:

- **Hardware and drivers:** processor, memory, storage, display, touch, audio, radios, battery, and their Linux drivers.
- **Operating system:** Linux kernel and a minimal userspace responsible for boot, devices, networking, storage, and power.
- **System functions:** only the background components needed for core device behavior, such as connectivity, telephony, audio, updates, and user data.
- **User experience:** the TALKEN shell, Settings, notifications, and essential built-in applications.
- **Applications:** software used by the owner, with permissions and access to sensitive hardware or data controlled by the system.

These are responsibility areas. They do not automatically require separate processes, daemons, APIs, or repositories.

## Architecture principles

- Start with a small, understandable system.
- Keep privileged operations and sensitive data out of ordinary applications.
- Use existing Linux facilities where they solve the problem well.
- Create a service or IPC boundary only when isolation, lifecycle, reuse, or hardware ownership makes it worthwhile.
- Avoid duplicating functionality already provided by the kernel or established system components.
- Keep hardware-specific behavior behind standard interfaces where practical.
- Make failure and recovery behavior understandable.
- Optimize from measurements on representative workloads.

## Prototype boundary

The first software prototype should prove one complete path:

**boot image → graphical session → TALKEN shell → Settings → saved preference → restart → restored preference.**

Do not build the complete service catalog, application store, compatibility layer, or production security infrastructure before this path works.

## Decisions

Keep major choices in this document until implementation provides enough evidence to make them. When a decision changes, update the relevant paragraph and briefly explain why. A separate ADR is unnecessary for routine or reversible choices.
