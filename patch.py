# Alat diagnosis: log kernel di layar
def patch(f, old, new):
    s = open(f).read()
    assert s.count(old) == 1, (f, old)
    open(f, 'w').write(s.replace(old, new))

patch('init/main.c', '\tconsole_init();\n',
      '\tadd_preferred_console("tty", 0, NULL);\n\tconsole_init();\n')
patch('init/main.c', '#include <linux/kernel.h>\n',
      '#include <linux/kernel.h>\n#include <linux/console.h>\n')
patch('kernel/printk/printk.c', 'static bool __read_mostly ignore_loglevel;',
      'static bool __read_mostly ignore_loglevel = true;')
patch('drivers/clk/clk.c', 'static bool clk_ignore_unused;',
      'static bool clk_ignore_unused = true;')
patch('drivers/base/power/domain.c', 'static bool pd_ignore_unused;',
      'static bool pd_ignore_unused = true;')
patch('kernel/reboot.c', '\t/* For safety, we require "magic" arguments. */\n',
      '\tpr_emerg("tes: %s minta reboot, ditahan 10 menit\\n", current->comm);\n'
      '\tschedule_timeout_uninterruptible(600 * HZ);\n\n'
      '\t/* For safety, we require "magic" arguments. */\n')

# clang: vDSO 32-bit harus memakai assembler ARM, bukan /usr/bin/as milik host
patch('arch/arm64/kernel/vdso32/Makefile',
      'CC_COMPAT_CLANG_FLAGS += --prefix=$(COMPAT_GCC_TOOLCHAIN_DIR)\n',
      'CC_COMPAT_CLANG_FLAGS += --prefix=$(COMPAT_GCC_TOOLCHAIN_DIR)$(notdir $(CROSS_COMPILE_COMPAT))\n')

# Tahap 25: gambar balok di layar tiap titik boot terlewati (tanpa driver layar)
patch('init/main.c', 'asmlinkage __visible void __init start_kernel(void)',
      'static void __iomem *tes_fb;\n\n'
      'static void tes_balok(int n)\n{\n'
      '\tu32 warna = (n & 1) ? 0xff00ff00 : 0xffffffff;\n'
      '\tint x, y;\n\n'
      '\tif (!tes_fb)\n\t\ttes_fb = ioremap_wc(0x9d400000, 1080 * 2246 * 4);\n'
      '\tif (!tes_fb)\n\t\treturn;\n'
      '\tfor (y = 150 + n * 70; y < 190 + n * 70; y++)\n'
      '\t\tfor (x = 100; x < 980; x++)\n'
      '\t\t\twritel_relaxed(warna, tes_fb + (y * 1080 + x) * 4);\n'
      '\twmb();\n}\n\n'
      'asmlinkage __visible void __init start_kernel(void)')
patch('init/main.c', '#include <linux/kernel.h>\n',
      '#include <linux/kernel.h>\n#include <linux/io.h>\n')
# balok 1: sesudah console_init, balok 2-9: initcall level 0-7, balok 10: sebelum init
patch('init/main.c', '\tconsole_init();\n', '\tconsole_init();\n\ttes_balok(0);\n')
patch('init/main.c', '\t\tdo_initcall_level(level);\n',
      '\t{\n\t\tdo_initcall_level(level);\n\t\ttes_balok(level + 1);\n\t}\n')
patch('init/main.c', '\tif (ramdisk_execute_command) {\n\t\tret = run_init_process',
      '\ttes_balok(9);\n\n\tif (ramdisk_execute_command) {\n\t\tret = run_init_process')
