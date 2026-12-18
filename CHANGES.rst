..
    SPDX-FileCopyrightText: 2020-2024 CERN.
    SPDX-FileCopyrightText: 2026 TU Wien.
    SPDX-FileCopyrightText: 2026 KTH Royal Institute of Technology.
    SPDX-License-Identifier: MIT

Changes
=======

Version v1.3.1 (released 2026-12-18)

- fix(ci): skip catalog compilation on release

Version v1.3.0 (released 2026-12-18)

- fix: format intervals with open or unknown ends
- fix(workflows): add relevant extras for tests workflow

Version v1.2.2 (released 2026-07-16)

- chore(setup): migrate from setuptools to hatchling
- chore(workflows): use the centralized GitHub actions
- chore(licenses): update license headers to use SPDX

Version 1.2.1 (released 2024-11-07)

- fix: consider DD_MM_YYYY invalid

Version 1.2.0 (released 2024-10-28)

- setup: upgrade edtf to 5.0.0 and fix bug with dates and times with hour 23

Version 1.1.4 (released 2024-03-05)

- fix: fail parsing 29th of February on non-leap years

Version 1.1.3 (released 2023-11-01)

- global: use custom parse_edtf in parse_edtf_level0

Version 1.1.2 (released 2023-10-19)

- add leading zeros for precise month and day

Version 1.1.1 (released 2023-10-19)

- convert isoparse values to string

Version 1.1.0 (released 2023-10-19)

- Add parse_edtf isoparse backed method

Version 1.0.0 (released 2020-11-06)

- Initial public release.
