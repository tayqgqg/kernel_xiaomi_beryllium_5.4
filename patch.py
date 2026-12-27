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
