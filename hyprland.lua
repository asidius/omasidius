-- Omasidius: pressed vinyl and cream print.
-- Your ~/.config/hypr/looknfeel.lua loads after this and wins.

local sleeve = { colors = { "rgba(f4ecd8ff)", "rgba(8a8372ff)", "rgba(f4ecd8ff)" }, angle = 45 }
local groove = "rgba(2b2a26cc)"

hl.config({
  general = {
    gaps_in = 6,
    gaps_out = 14,
    border_size = 2,
    col = { active_border = sleeve, inactive_border = groove },
  },
  decoration = {
    rounding = 14,
    shadow = { enabled = true, range = 28, render_power = 3, color = "rgba(000000aa)" },
    blur = {
      enabled = true,
      size = 6,
      passes = 3,
      noise = 0.03, -- paper grain
      contrast = 1.0,
      brightness = 0.7,
      vibrancy = 0.0,
      popups = true,
      popups_ignorealpha = 0.3,
    },
  },
  group = {
    col = { border_active = sleeve, border_inactive = groove },
    groupbar = {
      text_color = "rgb(0b0b0a)",
      text_color_inactive = "rgb(d6cdb8)",
      col = { active = "rgb(eadfc4)", inactive = "rgb(1a1916)" },
      gradient_rounding = 8,
    },
  },
})

-- Smoked glass on terminals only. Browsers stay untouched.
o.window({ tag = "terminal" }, { opacity = "0.92 0.84" })

-- Frost behind the bar, menus and notifications.
hl.layer_rule({ match = { namespace = "^(omarchy-bar|omarchy-notifications|omarchy-menu|omarchy-osd|omarchy-dock|omarchy-keyboard-panel|omarchy-clipboard|omarchy-emojis)$" }, blur = true, ignore_alpha = 0.3 })
