# Uji sementara: matikan HP (PSCI SYSTEM_OFF) setelah satu tingkat initcall selesai
LEVEL = 99  # 0 pure, 1 core, 2 postcore, 3 arch, 4 subsys, 5 fs, 6 device, 7 late
p = 'init/main.c'
s = open(p).read()
mark = '\t\tdo_initcall_level(level, command_line);\n'
assert s.count(mark) == 1
j = s.index(mark) + len(mark)
asm = '''		if (level == %d)
			asm volatile("mov x0, #0x0008\\n"
				     "movk x0, #0x8400, lsl #16\\n"
				     "smc #0\\n"
				     ::: "x0", "x1", "x2", "x3", "memory");
''' % LEVEL
open(p, 'w').write(s[:j] + asm + s[j:])

# Uji tahap 15: jangan matikan clock dan power domain yang dianggap tak terpakai
for f, v in (('drivers/clk/clk.c', 'clk_ignore_unused'),
             ('drivers/base/power/domain.c', 'pd_ignore_unused')):
    s = open(f).read()
    old = 'static bool %s;' % v
    assert s.count(old) == 1, f
    open(f, 'w').write(s.replace(old, 'static bool %s = true;' % v))

# Tahap 19: tampilkan log kernel di layar
def patch(f, old, new):
    s = open(f).read()
    assert s.count(old) == 1, (f, old)
    open(f, 'w').write(s.replace(old, new))

# bootloader memberi console=ttyMSM0, jadi tambahkan layar (tty0) sebagai console
patch('init/main.c', '\tconsole_init();\n',
      '\tadd_preferred_console("tty", 0, NULL);\n\tconsole_init();\n')
patch('init/main.c', '#include <linux/kernel.h>\n',
      '#include <linux/kernel.h>\n#include <linux/console.h>\n')
# tampilkan semua pesan, abaikan loglevel
patch('kernel/printk/printk.c', 'static bool __read_mostly ignore_loglevel;',
      'static bool __read_mostly ignore_loglevel = true;')
# kalau init minta reboot, tahan 10 menit supaya layar bisa difoto
patch('kernel/reboot.c', '\t/* For safety, we require "magic" arguments. */\n',
      '\tpr_emerg("beacon: %s minta reboot, ditahan 10 menit\\n", current->comm);\n'
      '\tschedule_timeout_uninterruptible(600 * HZ);\n\n'
      '\t/* For safety, we require "magic" arguments. */\n')
