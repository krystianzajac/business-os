# Common architecture pin

This package requires the Common Architecture v0.1 as released in core 0.1.2: the contract and its two modules.

- Pinned file: the contract ([core/COMMON_ARCHITECTURE.md](https://github.com/krystianzajac/business-os/blob/main/core/COMMON_ARCHITECTURE.md), not in the download)
- SHA-256: 89f2ecaba43142a575ea8f4ff2661387ddc58f441eaba6624df033ed74d9f34b
- Pinned file: the durable memory module ([core/DURABLE_MEMORY.md](https://github.com/krystianzajac/business-os/blob/main/core/DURABLE_MEMORY.md), not in the download)
- SHA-256: 4708d3abd03abbb74ab3aa3619ce52590dcdf7861e34a3cc9ed18f252c60f757
- Pinned file: the stops and approval gates module ([core/STOPS_AND_GATES.md](https://github.com/krystianzajac/business-os/blob/main/core/STOPS_AND_GATES.md), not in the download)
- SHA-256: 0bf2b37b9ffeacafeb2a290c680e405c53248a035b40eb0bd065c4f9ba9a234d

Adopting this contract for version 0.1.0 of this playbook is a recorded decision, given in the compatibility matrix linked below. Version 0.2.0 pins the same three files. The texts were compared rule by rule; the tables are in the [compatibility matrix](https://github.com/krystianzajac/business-os/blob/main/COMPATIBILITY_MATRIX.md). Where this playbook is stricter than the contract, the playbook wins. This is a reading of texts, not a test of running teams. To verify a copy of the contract, compare its SHA-256 with the one above (`shasum -a 256 <file>`; Linux: `sha256sum <file>`): any difference means that it is not the pinned contract. The package does not carry its own copy.
