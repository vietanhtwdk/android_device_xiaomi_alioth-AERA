# AERA Recovery for Xiaomi Alioth

> **Branch `hyperos-a13`:** for Xiaomi.eu HyperOS 1.0 (Android 13), tested on a
> Redmi K40 running HyperOS 1.0.10.0 with `fastboot boot` only. Differences
> from `aera-16.0`:
>
> - Boot header 13.0.0 / 2024-03 (`ALIOTH_RECOVERY_*` in `BoardConfig.mk`),
>   kept at or below the installed ROM so decryption works.
> - `/etc/firmware/wlan/qca_cld/WCNSS_qcom_cfg.ini`: HyperOS's `/vendor`
>   hides the ramdisk copy, so Wi-Fi failed to start without it.
> - `tools/patch-aw8697-kernel.py` patches `prebuilt/Image` at build time: the
>   HyperOS dtbo has `vib_effect_max` 193 but only 175 `vib_rtp_time`
>   entries, which the AW8697 driver rejected, so the vibrator never probed.
>   The patch clamps `effect_max` instead.
> - `patches/bootable_recovery/` is applied to `bootable/recovery`: centres
>   icon-only toolbar buttons.
> - The GitHub Actions workflow builds `eng` by default (adb runs as root) and
>   applies the two patches above. Local builds must run the same commands as
>   its "Apply HyperOS fixes" step.
>
> Working on that device: display, touch, decryption, MTP, adb (root), Wi-Fi,
> vibration.

Android 16 recovery userspace for POCO F3 / Redmi K40 (alioth) and Mi 11X
(aliothin), using the maintained Linux 4.19 kernel and Android 17-compatible
wrapped-key decryption services. Device-specific source is independent of Evo.

## Build

```sh
repo init -u https://github.com/AERA-Recovery-Alioth/android_manifest.git -b aera-16.0
repo sync -c --no-clone-bundle --no-tags -j8
source build/envsetup.sh
export AERA_BUILD_TYPE=Alpha AERA_USE_BUSYBOX_BINARY=1
lunch twrp_alioth-bp2a-user
m -j8 adbd bootimage sepolicy_neverallows sepolicy_test sepolicy_dev_type_test
```

Build in a separate checkout. Use AERA's native image/installer packaging.
Alioth uses recovery-as-boot: `out/target/product/alioth/boot.img` is the Boot
image. Temporary testing uses `fastboot boot`; no placeholder vendor_boot image
is distributed. Boot metadata is Android 17 / October 2026 and must match the
installed ROM for decryption. The maintained kernel hashes are in
`prebuilt/SHA256SUMS`; original authorship and licenses remain intact.

## Device integration

- QCA6390/CNSS, QRTR and recovery-local factory WLAN identity service.
- Factory MAC read from persist mounted read-only without journal replay;
  firmware preparation and supplicant configuration stay in RAM.
- Native ConfigFS/FunctionFS USB/MTP, AW8697 input force-feedback haptics and PM8150 RTC/LED paths.
- Android 16 AIDL Health service and Adreno 650 native-buffer allocation.
- Native recovery snapuserd and virtual A/B metadata support.
- Density 440, spacious adaptive UI, text 125% and independently scaled controls 150%.

See AERA_COMPATIBILITY.md for compatibility decisions. Runtime acceptance and
frame-rate measurements belong to the release verification report, not source
configuration claims. Recovery currently retains the user's requested permissive
mode; enforcing support must be established by runtime tests.

## Local validation

After building, run `python3 device/xiaomi/alioth/tools/audit-recovery-drivers.py`.
It validates init/imports, staged firmware and service files, built-in kernel
features and compiled policy permissions without accessing the phone. The
recovery core's CMake tests cover layouts, transaction recovery and hardware
input behavior. Never disable Android policy checks to produce a build.
