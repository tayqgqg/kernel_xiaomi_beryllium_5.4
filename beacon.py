# Uji sementara: matikan HP (PSCI SYSTEM_OFF) saat kernel masuk start_kernel
p = 'init/main.c'
s = open(p).read()
mark = 'char *after_dashes;\n'
i = s.index('void __init start_kernel(void)')
j = s.index(mark, i) + len(mark)
asm = '''
	asm volatile("mov x0, #0x0008\\n"
		     "movk x0, #0x8400, lsl #16\\n"
		     "smc #0\\n"
		     ::: "x0", "x1", "x2", "x3", "memory");
'''
open(p, 'w').write(s[:j] + asm + s[j:])
