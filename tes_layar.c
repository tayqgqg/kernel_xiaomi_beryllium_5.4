// SPDX-License-Identifier: GPL-2.0-only
/* Alat diagnosis: tulis log kernel langsung ke splash framebuffer */
#include <linux/console.h>
#include <linux/font.h>
#include <linux/init.h>
#include <linux/io.h>
#include <linux/kernel.h>
#include <linux/timer.h>

#define LEBAR	1080
#define TINGGI	2246
#define ATAS	120	/* hindari notch */
#define KOLOM	(LEBAR / 16)
#define BARIS	((TINGGI - ATAS - 60) / 32)

/* opsi font di Kconfig butuh fbcon, jadi data font disertakan langsung */
#include "../lib/fonts/font_ter16x32.c"

static void __iomem *fb;
static int kol, bar;

static void hapus_baris(int b)
{
	memset_io(fb + (ATAS + b * 32) * LEBAR * 4, 0, 32 * LEBAR * 4);
}

static void baris_baru(void)
{
	kol = 0;
	bar = (bar + 1) % BARIS;
	/* tanpa scroll: kembali ke atas, baris kosong menandai posisi terbaru */
	hapus_baris(bar);
	hapus_baris((bar + 1) % BARIS);
}

static void huruf(unsigned char c)
{
	const u8 *g = (const u8 *)font_ter_16x32.data + c * 64;
	void __iomem *p = fb + ((ATAS + bar * 32) * LEBAR + kol * 16) * 4;
	int x, y;

	for (y = 0; y < 32; y++, p += LEBAR * 4) {
		u16 bit = (g[y * 2] << 8) | g[y * 2 + 1];

		for (x = 0; x < 16; x++)
			writel_relaxed(bit & (0x8000 >> x) ? 0xffffffff : 0xff000000,
				       p + x * 4);
	}
}

static void tulis(struct console *con, const char *s, unsigned int n)
{
	while (n--) {
		char c = *s++;

		if (c == '\n') {
			baris_baru();
			continue;
		}
		if (kol >= KOLOM)
			baris_baru();
		huruf(c);
		kol++;
	}
	wmb();
}

static struct console tes_console = {
	.name	= "layar",
	.write	= tulis,
	.flags	= CON_PRINTBUFFER | CON_ENABLED | CON_ANYTIME,
	.index	= -1,
};

/* kotak kedip: tanda timer di kernel masih jalan */
static struct timer_list denyut;

static void berdenyut(struct timer_list *t)
{
	static bool nyala;
	int x, y;

	nyala = !nyala;
	for (y = 60; y < 100; y++)
		for (x = 120; x < 160; x++)
			writel_relaxed(nyala ? 0xff00ff00 : 0xff000000,
				       fb + (y * LEBAR + x) * 4);
	wmb();
	mod_timer(&denyut, jiffies + HZ / 2);
}

void __init tes_layar_init(void)
{
	fb = ioremap_wc(0x9d400000, LEBAR * TINGGI * 4);
	if (!fb)
		return;
	memset_io(fb, 0, LEBAR * TINGGI * 4);
	register_console(&tes_console);
	pr_emerg("tes: layar aktif\n");
	timer_setup(&denyut, berdenyut, 0);
	mod_timer(&denyut, jiffies + HZ / 2);
}
