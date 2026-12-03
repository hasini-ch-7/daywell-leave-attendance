---
name: Daywell
description: A calm pine green workspace for leave and attendance.
colors:
  pine: "#163e35"
  pine-dark: "#102f28"
  pine-hover: "#24584b"
  moss: "#d3e7a8"
  ground: "#f3f6f4"
  white: "#fff"
  ink: "#203d34"
  muted: "#5d7168"
  line: "#dce5df"
  soft: "#edf3ee"
  annual: "#447d61"
  sick: "#95703b"
  personal: "#76659a"
  focus: "#56846b"
  field-border: "#b9c9bf"
  approved-bg: "#e3f0e7"
  approved-text: "#2a6343"
  pending-bg: "#faf0d9"
  pending-text: "#805d20"
  rejected-bg: "#fae8e6"
  rejected-text: "#a23d35"
  neutral-bg: "#eef1ee"
  neutral-text: "#586b61"
typography:
  display:
    fontFamily: "Lora, Georgia, serif"
    fontSize: "clamp(1.8rem, 2.5vw, 2.5rem)"
    fontWeight: 500
    lineHeight: 1.25
    letterSpacing: "-0.025em"
  headline:
    fontFamily: "Lora, Georgia, serif"
    fontSize: "1.25rem"
    fontWeight: 500
    lineHeight: 1.35
  title:
    fontFamily: "Manrope, Arial, sans-serif"
    fontSize: "0.9375rem"
    fontWeight: 700
  body:
    fontFamily: "Manrope, Arial, sans-serif"
    fontSize: "0.9375rem"
    lineHeight: 1.6
  label:
    fontFamily: "Manrope, Arial, sans-serif"
    fontSize: "0.875rem"
    fontWeight: 650
rounded:
  surface: "12px"
  control: "7px"
  badge: "5px"
  mark: "3px"
  round: "50%"
spacing:
  compact: "8px"
  control-x: "17px"
  mobile-gutter: "18px"
  surface-inset: "25px"
  desktop-gutter: "42px"
components:
  button-primary:
    backgroundColor: "{colors.pine}"
    textColor: "{colors.white}"
    typography: "{typography.label}"
    rounded: "{rounded.control}"
    padding: "11px 17px"
  button-primary-hover:
    backgroundColor: "{colors.pine-hover}"
  button-secondary:
    backgroundColor: "{colors.white}"
    textColor: "{colors.ink}"
    rounded: "{rounded.control}"
    padding: "11px 17px"
  field:
    backgroundColor: "{colors.white}"
    textColor: "{colors.ink}"
    rounded: "{rounded.control}"
    padding: "11px 13px"
  nav-active:
    backgroundColor: "{colors.moss}"
    textColor: "{colors.pine-dark}"
    rounded: "{rounded.control}"
    padding: "12px 13px"
  surface:
    backgroundColor: "{colors.white}"
    rounded: "{rounded.surface}"
  badge-approved:
    backgroundColor: "{colors.approved-bg}"
    textColor: "{colors.approved-text}"
    rounded: "{rounded.badge}"
    padding: "4px 9px"
---

# Design System: Daywell

## Overview

**Creative North Star: "Pine green workspace"**

A calm, practical people workspace with botanical field-guide clarity. A deep pine navigation rail anchors white work surfaces on a cool green ground. Restrained serif headings introduce a human voice while sans-serif controls and aligned data support daily work.

The material is quiet and mostly flat: fine rules, measured spacing, moss highlights, and compact text labels. Working views prioritize readable dates, balances, states, and controls. Illustration is not part of the implemented system; the app uses SVG interface icons and an SVG favicon.

**Key Characteristics:**
- Pine navigation with a moss current-page highlight.
- Lora headings paired with Manrope controls and data.
- White bordered surfaces with restrained corners.
- Explicit text states and horizontally scrollable dense views.

## Colors

Pine and moss provide the identity; muted botanical neutrals carry most of the workspace.

### Primary
- **Pine:** navigation and primary actions; darker pine supports high-contrast selected navigation text, while pine hover signals interaction.
- **Moss:** current-page navigation and selection highlights.

### Secondary
- **Annual green, sick ochre, and personal violet:** stable leave-type markers and balance tracks, always paired with a written type.
- **Approved, pending, rejected, and neutral pairs:** semantic backgrounds and text for compact status badges. Rejection uses warm red; pending uses muted amber.

### Neutral
- **Ground / White / Soft:** page canvas, work surfaces, and supporting icon or estimate backgrounds.
- **Ink / Muted:** primary data and supporting descriptions.
- **Line / Field border:** structural dividers and stronger editable-field boundaries.
- **Focus:** the visible keyboard outline.

**The Written State Rule.** Color supports a visible status or leave-type label; it never carries the meaning alone.

## Typography

**Display Font:** self-hosted variable Lora, with Georgia and serif fallbacks.
**Body Font:** self-hosted variable Manrope, with Arial and sans-serif fallbacks.

Lora gives page and section headings an unhurried, editorial tone. Manrope keeps the operational content precise. The root size is 16px; the normative role values are in the frontmatter.

- **Display:** page headings, reducing to 1.8rem at the mobile breakpoint. Login storytelling uses a larger responsive display treatment.
- **Headline:** section headings; mobile surface headings reduce to 1.125rem.
- **Title:** compact headings and named records.
- **Body:** general copy; tables and key working labels use 0.875rem after the final readability overrides.
- **Label:** primary controls and working labels. Supporting detail is generally 0.8125rem; mobile balances preserve 0.75rem secondary text.

Balances, times, and tables use tabular numerals. Preserve the distinction between serif headings and sans-serif data.

## Layout

The desktop shell has a fixed 232px left rail and an 80px top bar. Main content begins with 37px top and 42px horizontal padding, is centered within a 1600px maximum width, and fills the remaining shell. Surface headers use 25px horizontal insets. The overview pairs workday and holiday surfaces in a 1.1:1 grid with a 25px gap; balances use three ruled columns. The weekly availability strip is the signature shared-time pattern.

- **At 1600px and above:** main top padding becomes 45px; the overview grid becomes 1.15:1 with taller workday and weekly cells.
- **At 1150px and below:** rail width becomes 210px, horizontal shell padding becomes 26px, and the overview gap becomes 18px.
- **At 850px and below:** overview, attendance, and form layouts stack. Weekly cells have a 135px minimum width and scroll within their surface; calendars have an 840px minimum grid width.
- **At 680px and below:** the rail becomes a toggle-controlled drawer below a 65px header. Main padding is 27px 18px. Heading actions wrap; balances become three full-width stacked rows with right-aligned amounts and hidden tracks. Tables retain a 500px minimum width and scroll internally. Calendar and weekly grids also scroll internally. Attendance controls may wrap.

The footer follows the content and wraps on small screens. Print hides shell navigation and action/filter chrome, removes canvas color and main padding, and avoids splitting surfaces where possible.

## Elevation & Depth

Surfaces are flat at rest. White fill, a fine border, and the cool ground define hierarchy without card shadows. The only structural shadow is the open mobile navigation drawer (`8px 0 30px #153e3526`).

## Shapes

Work surfaces have gently curved 12px corners; buttons, fields, navigation rows, and date tiles use tighter 7px corners. Status badges use 5px corners. Circular avatars and workday icons distinguish people and attendance from rectangular data. Fine one-pixel borders separate rows, columns, and editing surfaces.

## Components

### Buttons

Primary actions use pine fill and white text with a pine-hover state. Secondary actions use white, an understated border, and a soft hover fill. Destructive review actions have red text and an outlined warm-red boundary. Standard buttons have 11px by 17px padding and a 44px minimum height; compact variants have a 40px minimum. Disabled submitted buttons become 65% opaque with a waiting cursor.

### Inputs / Fields

White fields have a stronger border than surfaces, 7px corners, 11px by 13px padding, and a 44px minimum height. Textareas are at least 120px tall and resize vertically. Selects retain a compact inline SVG chevron. Errors appear beside fields or in a warm tinted summary with text.

### Navigation

The pine rail uses pale green text, a darker green hover fill, and a moss active row marked with `aria-current`. The small-screen toggle exposes its expanded state; Escape closes the drawer. Keyboard focus uses a 3px outline with a 4px offset. The skip link becomes visible on focus.

### Chips

Status badges use bold text, 4px by 9px padding, and distinct semantic background/text pairs. Approved, pending, rejected, cancelled, and attendance states all include written labels. Badges are informational rather than clickable.

### Cards / Containers

White surfaces have a fine line border and no resting shadow. Headers combine a Lora title with optional supporting copy or a text link. Header insets reduce to 18px on mobile. Empty states combine a small icon, short explanation, and a relevant action when available.

### Availability and balances

Weekly cells combine date, initials or an availability check, and a written count or state. Today has a soft green cell fill. Keep overflow inside the strip at narrow widths. Balance rows combine a leave-type marker, tabular amount, total, and written used/pending details; their compact progress track is omitted on mobile.

### Interaction and motion

Buttons transition background and border color over 0.16s. The drawer slides over 0.2s with ease-out. Reduced-motion preferences disable transitions and animation. Focus remains visibly outlined across links, buttons, fields, and summaries. Table rows use a very subtle hover fill; text links underline on hover.

## Do's and Don'ts

### Do:
- **Do** keep written state labels beside semantic colors.
- **Do** use Lora for headings and Manrope for controls, tables, and data.
- **Do** preserve visible keyboard focus and reduced-motion behavior.
- **Do** contain wide weekly, calendar, and table content within horizontal scroll regions.

### Don't:
- **Don't** add resting card shadows to the flat workspace surfaces.
- **Don't** shrink operational dates and states to recover desktop density on mobile.
- **Don't** turn the leave-type markers into unlabeled status indicators.
