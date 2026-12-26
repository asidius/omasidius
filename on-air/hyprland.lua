-- Omasidius On Air: vinyl black, cream print, green means live.
-- Your ~/.config/hypr/looknfeel.lua loads after this and wins.

local sleeve = "rgba(8fca5cff)"
local groove = "rgba(2b2a26cc)"

hl.config({
  general = {
    gaps_in = 6,
    gaps_out = 14,
    border_size = 2,
    col = { active_border = sleeve, inactive_border = groove },
  },
  decoration = {
    rounding = 6,
    -- The shadow is the glow: green on the focused window, dark on the rest.
    shadow = {
      enabled = true,
      range = 12,
      render_power = 3,
      color = "rgba(8fca5c4d)",
      color_inactive = "rgba(00000088)",
    },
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
      gradient_rounding = 4,
    },
  },
})

-- Smoked glass on terminals only. Browsers stay untouched.
o.window({ tag = "terminal" }, { opacity = "0.92 0.84" })

-- Frost behind the bar, menus and notifications.
hl.layer_rule({ match = { namespace = "^(omarchy-bar|omarchy-notifications|omarchy-menu|omarchy-osd|omarchy-dock|omarchy-keyboard-panel|omarchy-clipboard|omarchy-emojis)$" }, blur = true, ignore_alpha = 0.3 })
