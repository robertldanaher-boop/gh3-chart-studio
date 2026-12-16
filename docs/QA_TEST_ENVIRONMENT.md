# Master gameplay test environment — Bob's working setup

Recorded December 11, 2026, from Bob's confirmed configuration. This is the reference environment used for manual GH3 Wii gameplay acceptance, distinct from automated Windows CI.

## Build and test topology

- Host: Windows 11, running VMware Workstation, GH3 Chart Studio and Dolphin.
- Guest: Windows 7 installed from a verified Windows 7 ISO, running TheGHOST (legacy Wii custom-song importer and ISO-building tool).
- VMware Tools/driver installation media is mounted as an ISO in the guest's virtual CD/DVD drive to install the drivers required for USB storage access.
- A virtual network drive has been established between the Windows 7 guest and Windows 11 host to transfer the resulting game ISOs for Dolphin testing. The actual share path and drive letter are not recorded; use the existing configured drive.
- Gameplay input: Mayflash DolphinBar and original Nintendo Wii Remote connected to the Wii Guitar Hero guitar. The guitar is a Wii Remote extension, not a separately paired Bluetooth controller.

## Normal workflow

1. Prepare or clean song folders using GH3 Chart Studio on Windows 11. Retain the source folders and export the GH3-ready chart, Ogg audio and metadata.
2. Make the exported folders accessible to the Windows 7 virtual machine; use the established transfer setup as appropriate.
3. Bulk import the selected songs into TheGHOST on Windows 7 and build a game ISO. For current QA, use HOPO measure 2.95 and zero song delay where specified by the test.
4. Transfer the resulting ISO using the established virtual network drive to Windows 11.
5. Launch the resulting ISO in Dolphin on Windows 11 and perform the manual acceptance tests with the original Wii guitar.

## Controller pairing

1. Plug the DolphinBar into the Windows 11 host (not the Windows 7 guest). Select Mode 4.
2. Press SYNC on the DolphinBar and the red SYNC button on the Wii Remote fitted in the guitar (under its battery cover; this is the guitar-side pairing control).
3. In Dolphin Controllers, use Emulate the Wii's Bluetooth adapter, Wii Remote 1 = Real Wii Remote, and Continuous Scanning; refresh if needed. Do not pair the guitar separately through Windows Bluetooth.
4. Verify the guitar extension cable is connected to the Wii Remote. Confirm fret buttons, strum, whammy and tilt in the game before running QA.
5. Keep the same controller, emulator settings and calibration between comparisons; record any change that might affect latency or note registration.

## Reproducibility and safety

- Keep the legacy Windows 7 environment isolated from the public internet where practical; use the established local transfer mechanism, trusted media and appropriate backups.
- Use a lawfully obtained game image and legitimate Windows installation media. Do not commit or distribute Windows/game ISOs or proprietary VMware Tools media in the repository.
- Exact VMware Workstation, Windows 7 edition/build, VMware Tools, TheGHOST, Dolphin and DolphinBar firmware versions, ISO checksums, VM configuration, network drive path and calibration values have not been supplied. Do not invent them; record them when available.
- User-reported setup and gameplay acceptance are separate from automated tests. A successful ISO build or CI run does not prove gameplay correctness.

Reference: [QA 08 density testing](qa/QA08.md), [master development handoff](../AGENT_HANDOFF.md).
