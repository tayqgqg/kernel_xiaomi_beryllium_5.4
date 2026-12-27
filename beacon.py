# Uji sementara: restart HP (PSCI SYSTEM_RESET) setelah satu tingkat initcall selesai
LEVEL = 2  # 0 pure, 1 core, 2 postcore, 3 arch, 4 subsys, 5 fs, 6 device, 7 late
p = 'init/main.c'
s = open(p).read()
mark = '\t\tdo_initcall_level(level, command_line);\n'
assert s.count(mark) == 1
j = s.index(mark) + len(mark)
asm = '''		if (level == %d)
			asm volatile("mov x0, #0x0009\\n"
				     "movk x0, #0x8400, lsl #16\\n"
				     "smc #0\\n"
				     ::: "x0", "x1", "x2", "x3", "memory");
''' % LEVEL
open(p, 'w').write(s[:j] + asm + s[j:])
