### AnyKernel3 - tes boot kernel 5.4 beryllium
properties() { '
kernel.string=TES 5.4 beryllium (tidak akan masuk sistem)
do.devicecheck=1
do.modules=0
do.systemless=0
do.cleanup=1
do.cleanuponabort=0
device.name1=beryllium
device.name2=
supported.versions=
supported.patchlevels=
supported.vendorpatchlevels=
'; }

BLOCK=/dev/block/bootdevice/by-name/boot;
IS_SLOT_DEVICE=0;
RAMDISK_COMPRESSION=auto;
PATCH_VBMETA_FLAG=auto;

. tools/ak3-core.sh;

# ganti kernel saja, ramdisk tidak disentuh
split_boot;
flash_boot;
