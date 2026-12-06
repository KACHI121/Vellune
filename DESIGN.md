# Design System

## Direction

The UI is a calm desktop workbench: a warm white work surface, graphite navigation rail, blue action state, and coral recording state. It feels precise and quiet in daylight, with enough contrast for long sessions. The interface uses the platform system font and native control proportions rather than a display face or decorative texture.

## Tokens

| Role | Value | Use |
|---|---|---|
| Ink | `#17202A` | Primary text and dark rail |
| Muted ink | `#5E6873` | Supporting labels and diagnostics |
| Canvas | `#F4F6F8` | Window background |
| Surface | `#FFFFFF` | Panels and dialogs |
| Surface tint | `#EAF0F7` | Selected or informational surface |
| Border | `#D7DEE6` | Control and panel boundaries |
| Accent blue | `#245BDB` | Selection and primary action |
| Accent blue tint | `#E6EEFF` | Selected display and focus background |
| Audio teal | `#167E73` | Audio enabled status |
| Recording coral | `#C84B45` | Active recording and stop action |
| Warning amber | `#9A6414` | Missing or unavailable source |

## Typography

- Use the platform system UI font.
- Use 28 px semibold for the main task heading.
- Use 16 px semibold for section headings.
- Use 14 px regular for body labels.
- Use 12 px medium for supporting metadata and status labels.
- Keep labels specific and action-oriented.

## Layout

- Main window target: 960 × 680 px.
- Minimum window: 760 × 560 px.
- Rail width: 208 px.
- Main content gutter: 28 px.
- Panel padding: 20 px.
- Control height: at least 40 px.
- Panel radius: 12 px; buttons radius: 8 px; pills only for compact status.

## Interaction

- The monitor map is the signature move: selected displays use a blue outline and a tinted interior; unselected displays stay visible so the scope is understandable.
- Recording state uses coral plus text and an elapsed timer; color is never the only signal.
- Audio sources are toggles with a persistent label and source status.
- Preferences use progressive disclosure for quality, device, appearance, and shortcut choices without crowding the capture surface.
- Recording details name the selected displays and active audio sources; storage and dropped-frame metrics stay secondary until recording begins.
- Dialogs are modal only for source permission and audio choices that need protected focus.
- Motion is short and interruptible; reduced-motion users receive state and opacity changes without movement.

## Accessibility contract

- All controls have visible text or an accessible name.
- Keyboard focus is visible and follows the same order as the visual layout.
- Dialogs focus their first actionable control and restore focus when closed.
- Text and control boundaries meet WCAG 2.2 AA contrast targets.
- Missing, loading, recording, completed, and error states are visible without relying on color alone.
- Light, dark, high-DPI, long-label, and reduced-motion variants must preserve the primary action and visible focus.
