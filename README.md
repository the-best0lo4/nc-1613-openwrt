# Netcraze NC-1613 OpenWrt bring-up

This repository is for a **device-specific, test-only OpenWrt port** for Netcraze Air NC-1613 EAEU.

## Safety status

**Do not flash an image from this repository yet.** The current work is an engineering build candidate, not a validated release. A successful compile and a correctly formed image footer do not prove that the router's bootloader will accept the image or that all board peripherals are mapped correctly.

The port is derived from the upstream Keenetic KN-1613 support because the SoC, flash size, RAM, radio hardware and flash partition offsets match the NC-1613 self-test. The NC-specific image ID is taken from the official NC-1613 firmware files, not copied from the KN-1613 profile.

## Confirmed NC-1613 facts

- SoC: MediaTek MT7628A/AN, 580 MHz, MIPS.
- RAM: 128 MiB.
- SPI NOR: EON EN25QH256A, 32 MiB.
- Wi-Fi: integrated 2.4 GHz MT7628 and PCIe MT7613/MT7663 5 GHz.
- Ethernet: four 10/100 ports.
- Official NDMS flash map: same offsets as KN-1613 except the partition at 0x1030000 is named `D-State` by NC-1613 rather than `u-config_res`.
- Both official NC-1613 firmware files contain a Zyxel-style `ZNBG` footer with device ID `0x00c01613`, model string `NC-1613`, and a CRC32 that matches the OpenWrt `zyimage` algorithm.
- The router's U-Boot TFTP recovery request was observed asking for the exact filename `NC-1613_recovery.bin`.

## Build

GitHub Actions has a manual workflow named **Build NC-1613 candidate**. It builds an image using the NC-specific DTS and image ID, then checks the image footer, device ID and CRC. The result is uploaded as a workflow artifact.

The workflow is a build/test step only. It does not write to the router.

## Release gate before flashing

A candidate may be considered for a controlled recovery test only after:

1. DTS, partition layout, calibration EEPROM offsets, MAC address source and switch mapping are reviewed.
2. The image is checked for the NC-specific footer and exact size limit.
3. The recovery path and stock recovery image remain available on the PC.
4. The user explicitly decides to perform the flash.

Do not use a KN-1613 image or rename a KN-1613 image to the NC recovery filename.
