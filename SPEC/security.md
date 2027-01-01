# Security

Security is part of the product from the beginning, but the implementation should remain proportionate to the prototype and its real risks.

## Minimum principles

- **Secure boot and updates:** establish a trustworthy boot and update path before treating a device as release-ready.
- **User data:** protect stored personal data and provide a reliable way to recover or erase it.
- **Least privilege:** ordinary applications must not receive unrestricted access to system functions, hardware, or other applications' data.
- **Isolation:** use Linux permissions, service boundaries, and application sandboxing where they provide real protection.
- **Secrets:** keep device credentials and cryptographic keys out of ordinary application storage and logs.
- **Network safety:** use authenticated, encrypted communication where the protocol and use case require it.
- **Recovery:** failed updates or damaged system state must not leave the device permanently unusable.
- **Privacy:** collect and retain only the data needed for a clear device function.

## Build security in stages

For the early virtual prototype, keep development access practical and do not claim production security. As hardware and core workflows become real, implement and test the boot chain, data protection, permissions, update verification, recovery, and debug restrictions.

Security claims must match tested behavior. A policy file or design note alone does not prove that a control is enforced.
