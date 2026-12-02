# Mobile apps

Adapted from Impeccable (Apache-2.0, © 2025 Paul Bakaus), whose platform notes are distilled from ehmo's platform-design-skills (MIT); modified and extended. See `../credits.md`.

For native apps: Jetpack Compose, Android Views, Flutter, React Native or Expo on phones and tablets.

## What changes on native

- **The platform governs structure, navigation and interaction** in every mode. The brand speaks through the layer the platform leaves open: color roles, the type scale, shape, motion and content.
- Where this file and the web floor in `SKILL.md` disagree, this file wins: 48dp or 44pt targets instead of 44px, the system face for UI text, platform components instead of custom ones.
- The reach-for-first font list doesn't apply to UI text here. Roboto and San Francisco are the platforms' own faces and the right default. A brand face may carry display moments, themed in through the type scale.
- A cross-platform app still owes each OS its guarantees on that hardware: safe areas and insets, the system Back or edge-swipe, and the reduce-motion setting.

## Android

**The Android slop test:** would a fluent Android user trust this app, or trip on off-spec components? The most common tell is an iOS app wearing Android's skin: bottom-only navigation copied from iPhone, a back arrow that ignores the system Back gesture, Cupertino-shaped switches and dialogs. Material 3 is the rulebook. Follow its components and theme the brand through them.

### Layout

- **Navigation matched to size:** a navigation bar (bottom, three to five destinations) on compact widths; a navigation rail or drawer on expanded widths. Never ship a phone's bottom bar untouched on a tablet.
- **System Back always works.** Honor the predictive Back gesture and the Back button. Never trap the user or hijack the gesture.
- **Edge-to-edge with window insets.** Apply the status bar, navigation bar, display cutout and keyboard (IME) insets so content never hides behind system bars. Apps targeting Android 15 (API 35) are edge-to-edge by default, so this isn't optional.
- A **top app bar** gives the screen its context. Pair it with a FAB when the screen has a single primary action.

### Touch targets

48×48dp minimum for every touch target, with at least 8dp between them.

### Type

- Use the **Material type scale** roles (Display, Headline, Title, Body and Label, each large, medium and small). Map text to roles; never hand-pick sizes per screen.
- **`sp`, never fixed px**, so type follows the system font size.

### Color and theming

- **Material color roles** (primary, on-primary, surface, surface-variant, secondary-container, outline, error). Role tokens resolve light, dark and contrast variants automatically; raw hex breaks there.
- **Dynamic Color** (Material You) where it fits: derive the scheme from the wallpaper on Android 12+, with a static brand scheme as the fallback.
- **Dark theme is a first-class scheme**, designed and tested, never a quick inversion.
- **Tonal elevation:** show elevation through the standard surface tone levels, with a shadow only where Material uses one.

### Components and motion

- **Material components:** filled, tonal, outlined and text buttons, the FAB, switches, chips, snackbars, bottom sheets, Material dialogs, and the navigation bar, rail and drawer. Never port iOS controls or invent equivalents.
- **One FAB, one primary action.** Never stack FABs or spend one on a secondary task.
- **Snackbars** for transient feedback, with an action when useful. Dialogs only for decisions that must interrupt.
- **Material motion patterns:** container transform, shared axis and fade-through, with standard easing and durations. When the system's "Remove animations" setting is on, use a crossfade or an instant cut.

### Launcher icon

- An **adaptive icon**: separate foreground and background layers of 108×108dp. Only the inner 72dp shows through the launcher's mask, so keep the mark inside the central 66dp safe zone.
- Add a **monochrome layer** so the icon follows themed icons on Android 13+.
- The icon is the subject's own mark, not a glyph in a gradient square.

## iOS and iPadOS

**The iOS slop test:** would a fluent iPhone user trust this app, or pause at off-spec controls? The tell is "ported from a website": reinvented navigation bars, custom back gestures, web-shaped buttons, hover-dependent affordances. Default to the platform's components, and depart only for a reason the user would thank you for.

- **Safe area:** lay out inside the safe-area insets, with no controls under the notch, the Dynamic Island, the home indicator or the rounded corners.
- **System navigation:** a tab bar for two to five top-level sections (sections, never actions), a navigation stack for hierarchy, a sheet for self-contained tasks. No custom global navigation, no mixed metaphors.
- **Edge-swipe back stays alive.** Never disable or cover it.
- **Large titles** on top-level screens, collapsing to inline on scroll. Deep detail screens stay inline.
- **Targets:** 44×44pt minimum, with room between neighbors.
- **Dynamic Type:** the system text styles (Large Title through Caption), no hard-coded point sizes. Body is 17pt, and nothing goes under 11pt.
- **San Francisco carries the UI.** A brand face may appear in display moments.
- **Semantic system colors** (label, secondaryLabel, systemBackground, separator, tint) adapt to Dark Mode and increased contrast; raw hex breaks there. **One tint color** drives interactive elements, and decoration isn't its job.
- **Dark Mode is a first-class appearance**, designed and tested.
- **System materials** for blur behind bars and sheets, never hand-rolled glass.
- **Platform controls:** switch, segmented control, stepper, system pickers, action sheets, alerts, context menus, swipe actions. Reinventing these for flavor is the most common native slop.
- **SF Symbols** for icons, never a web icon set mixed in.
- **Deliberate modality:** a sheet for a focused, dismissible sub-task, a full-screen cover for immersion, a clear Cancel and Done, and swipe-to-dismiss unless data loss needs a guard.
- **Grouped, inset lists** for settings-shaped content, not bespoke card stacks.
- **System transitions:** push slides, sheets rise, dismissal reverses the entrance. Honor Reduce Motion with a crossfade instead of large slides.

## Verifying the build

- **Screenshots come from an emulator or a device, never a browser.**
  - Android: build and install, then `adb exec-out screencap -p > shot.png`, with `adb -s <serial>` when several devices are attached.
  - iOS: `xcrun simctl io booted screenshot shot.png`, using the device's UDID when several simulators are running.
- **Capture every device class the app ships to:** at least one phone, and one tablet when tablets are a target.
- **Dark theme and large text belong in the pass.**
  - On Android, read the current values first (`adb shell cmd uimode night`, `adb shell settings get system font_scale`). Then flip them (`adb shell cmd uimode night yes`, `adb shell settings put system font_scale 1.3`), and restore both afterwards.
  - On iOS, use `xcrun simctl ui booted appearance dark`, plus a large Dynamic Type size.
- **Emulators give breadth.** Gestures, refresh rates and performance need real hardware, so say which one produced the evidence.
- **The user's own phone is not a test rig.** Prefer an emulator. Ask before capturing their real device, never leave its settings changed, and never screenshot their personal apps.
