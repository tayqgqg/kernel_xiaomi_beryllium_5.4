# Uji sementara: matikan HP (PSCI SYSTEM_OFF) di akhir start_kernel
p = 'init/main.c'
s = open(p).read()
mark = '\tarch_call_rest_init();\n'
assert s.count(mark) == 1
j = s.index(mark)
asm = '''
	asm volatile("mov x0, #0x0008\\n"
		     "movk x0, #0x8400, lsl #16\\n"
		     "smc #0\\n"
		     ::: "x0", "x1", "x2", "x3", "memory");
'''
open(p, 'w').write(s[:j] + asm + s[j:])
