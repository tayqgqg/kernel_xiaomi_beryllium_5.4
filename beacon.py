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

# Tahap 18: jalankan init, lalu panic setelah 30 detik agar log tersimpan di ramoops
f = 'init/main.c'
s = open(f).read()
func = 'static int __ref kernel_init(void *unused)\n'
mark = '\tif (ramdisk_execute_command) {\n\t\tret = run_init_process(ramdisk_execute_command);\n'
assert s.count(func) == 1 and s.count(mark) == 1
work = """#include <linux/workqueue.h>

static void beacon_panic(struct work_struct *w)
{
\tpanic("beacon: 30 detik setelah init");
}
static DECLARE_DELAYED_WORK(beacon_work, beacon_panic);

"""
s = s.replace(func, work + func)
s = s.replace(mark, '\tschedule_delayed_work(&beacon_work, 30 * HZ);\n' + mark)
open(f, 'w').write(s)
