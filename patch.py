# Alat diagnosis: log kernel di layar
def patch(f, old, new):
    s = open(f).read()
    assert s.count(old) == 1, (f, old)
    open(f, 'w').write(s.replace(old, new))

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

# Tahap 26: log kernel ditulis langsung ke layar, plus nama tiap initcall
import shutil
shutil.copy('../repo/tes_layar.c', 'init/tes_layar.c')
open('init/Makefile', 'a').write('\nobj-y += tes_layar.o\n')
patch('init/main.c', 'asmlinkage __visible void __init start_kernel(void)',
      'void __init tes_layar_init(void);\n\n'
      'asmlinkage __visible void __init start_kernel(void)')
patch('init/main.c', '\tconsole_init();\n', '\tconsole_init();\n\ttes_layar_init();\n')
patch('init/main.c', 'bool initcall_debug;', 'bool initcall_debug = true;')

# Tahap 27: penanda di antara initcall awal dan menyalakan CPU lain
def tanda(f, baris, nama):
    patch(f, baris, '\tpr_emerg("tes: mulai %s\\n");\n' % nama + baris)

tanda('init/main.c', '\tlockup_detector_init();\n', 'lockup_detector_init')
tanda('init/main.c', '\tsmp_init();\n\tsched_init_smp();\n', 'smp_init')
tanda('kernel/smp.c', '\tidle_threads_init();\n', 'idle_threads_init')
tanda('kernel/smp.c', '\tcpuhp_threads_init();\n', 'cpuhp_threads_init')
patch('kernel/smp.c', '\t\t\tcpu_up(cpu);\n',
      '\t\t{\n\t\t\tpr_emerg("tes: cpu_up %u\\n", cpu);\n\t\t\tcpu_up(cpu);\n\t\t}\n')
tanda('init/main.c', '\tsched_init_smp();\n', 'sched_init_smp')
tanda('init/main.c', '\tpage_alloc_init_late();\n', 'page_alloc_init_late')
