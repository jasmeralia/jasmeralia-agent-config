## Desktop GUI automation on Typhoon (Wayland)

**Scope: Typhoon only.** Typhoon runs KDE Plasma on Wayland. To drive a desktop app
there, use Wayland-native tools and D-Bus, not X11 tools such as `xdotool`, `xwininfo`,
or ImageMagick `import`. Do not restart an app under X11 (`QT_QPA_PLATFORM=xcb`) to
make X11 tools work on it.

**Why:** While an agent was driving the MegaSync GUI with X11 tools, Morgan asked: "This
system runs wayland why are you trying x11?"

From an SSH, tmux, or agent shell, run these through
`~/bin/run-with-desktop-session.sh <command>`. What worked:

- **Windows:** `kdotool` (`search --class`, `getwindowname`, `getwindowgeometry`,
  `getmouselocation`, `getactivewindow`, `windowactivate`, `windowclose`).
- **Input:** `ydotool` (`click 0xC0` for a left click, `type`, `key`). `ydotoold` was
  already running. Pointer moves are not exact, and `mousemove --absolute` did not land
  where asked: move in relative steps and check each with `kdotool getmouselocation`.
- **Tray apps:** D-Bus often needs no clicking. Find the item through
  `org.kde.StatusNotifierWatcher`, call `org.kde.StatusNotifierItem.Activate`, and use
  `com.canonical.dbusmenu` on the item's `/MenuBar` object to list the menu
  (`GetLayout`) and choose an entry (`Event <id> clicked`).
- **Screenshots:** `spectacle -b -n -f -o <file.png>`.

Before each click, check that the pointer is over the target app's window; before
typing, check that the target window is active. The accessibility (AT-SPI) tree was not
usable because accessibility was not enabled.
