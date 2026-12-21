#define HEX_COLOR(hex)				\
	{ .red   = ((hex >> 24) & 0xff) * 257,	\
	  .green = ((hex >> 16) & 0xff) * 257,	\
	  .blue  = ((hex >> 8) & 0xff) * 257,	\
	  .alpha = (hex & 0xff) * 257 }

/* VMWM lab - lightweight dwlb bar for the minimal dwl session.
 * Reads dwl's status stream on stdin; the clock is pushed with
 * `dwlb -status all ...` from vmwm-dwl-start. */

// use ipc functionality (dwl is unpatched, so stdin mode)
static bool ipc = false;
// initially hide all bars
static bool hidden = false;
// initially draw all bars at the top
static bool bottom = false;
// hide vacant tags
static bool hide_vacant = false;
// vertical pixel padding above and below text
static uint32_t vertical_padding = 3;
// allow in-line color commands in status text
static bool status_commands = true;
// center title text
static bool center_title = false;
// use title space as status text element
static bool custom_title = false;
// title color use active colors
static bool active_color_title = false;
// scale
static uint32_t buffer_scale = 1;
// font (matches the lab look, small)
static char *fontstr = "JetBrainsMono Nerd Font:size=11";
// tag names - TAGCOUNT in dwl/config.h is 4
static char *tags_names[] = { "1", "2", "3", "4" };

// slate + cyan palette matching the rest of the lab
static pixman_color_t active_fg_color = HEX_COLOR(0x0b1220ff);
static pixman_color_t active_bg_color = HEX_COLOR(0x45aed1ff);
static pixman_color_t occupied_fg_color = HEX_COLOR(0xe2e8f0ff);
static pixman_color_t occupied_bg_color = HEX_COLOR(0x16233bff);
static pixman_color_t inactive_fg_color = HEX_COLOR(0x94a3b8ff);
static pixman_color_t inactive_bg_color = HEX_COLOR(0x0f172aff);
static pixman_color_t urgent_fg_color = HEX_COLOR(0x0b1220ff);
static pixman_color_t urgent_bg_color = HEX_COLOR(0xa78bfaff);
static pixman_color_t middle_bg_color = HEX_COLOR(0x0f172aff);
static pixman_color_t middle_bg_color_selected = HEX_COLOR(0x0f172aff);
