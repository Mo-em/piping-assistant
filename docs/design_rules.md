# AI Engineering Application - Design Rules

## 1. Design Philosophy

The application should feel like a professional AI engineering workspace.

Design goals:

- Clean
- Technical
- Modern
- Minimal distraction
- Easy to use for engineering workflows
- Similar interaction quality to modern AI assistants

The interface should feel like a professional engineering tool, not a generic website.

---

# 2. General UI Principles

## Simplicity

Prefer:
- Clear layouts
- Few visible controls
- Logical grouping
- Minimal clutter

Avoid:
- Excessive buttons
- Decorative elements without purpose
- Complex menus

---

## Consistency

Before creating a new component:

1. Check if a similar component already exists.
2. Reuse existing styles.
3. Follow existing spacing, colors, and typography.

Do not introduce a new design style.

---

# 3. Layout Rules

## Page Structure

Default layout:

- Header/navigation area
- Main workspace/content area
- Optional fixed interaction panels

Avoid layouts where important controls move unexpectedly.

---

## Fixed Elements

For fixed UI components:

- Ensure they do not cover content.
- Add appropriate spacing/margins.
- Maintain responsive behavior.

Example:

A fixed chat input should have:
- page padding compensation
- proper z-index
- mobile adaptation

---

# 4. AI Chat Interface Rules

## Chat Composer

The chat input should follow a modern AI assistant pattern.

Requirements:

- Floating container style
- Rounded corners
- Subtle shadow
- Clear separation from background
- Comfortable internal padding

The composer should NOT look like:

- a normal HTML form
- a contact form
- a search bar

---

## Chat Input

Preferred:

- Multi-line textarea
- Auto-growing height
- Rounded container
- Clear placeholder text

Behavior:

- Enter → send message
- Shift + Enter → new line

---

## Chat Controls

Only include controls that are necessary.

Preferred:

- Send button

Avoid unless explicitly required:

- Microphone button
- Attachment button
- Plus button
- Excessive icons

---

# 5. Components

## Buttons

Buttons should:

- Have clear purpose
- Use consistent sizing
- Have rounded corners
- Provide hover feedback

Avoid:

- Random button styles
- Multiple visual priorities

---

## Cards

Cards should:

- Group related information
- Use subtle borders/shadows
- Have consistent padding

Avoid:
- Too many nested cards
- Card overload

---

# 6. Forms and Inputs

Inputs should:

- Have clear labels
- Have enough spacing
- Provide validation feedback

Avoid:

- Dense forms
- Tiny input fields
- Unclear placeholders

---

# 7. Tables and Engineering Data

Engineering data should prioritize readability.

Tables:

- Clear headers
- Proper spacing
- Horizontal scrolling on small screens
- Consistent number formatting

For technical calculations:

Show:

- Input values
- Units
- Results
- Warnings/errors

---

# 8. Typography

Typography should be:

- Clean
- Readable
- Professional

Hierarchy:

- Page title
- Section title
- Component title
- Body text

Avoid:
- Excessive font sizes
- Decorative fonts

---

# 9. Responsive Design

All components must work on:

- Desktop
- Tablet
- Mobile

Do not assume fixed screen size.

---

# 10. AI Coding Instructions

Before creating UI:

1. Inspect existing components.
2. Identify existing styling system.
3. Reuse existing patterns.
4. Explain affected files before coding.

Do not:

- Create unnecessary components
- Duplicate existing UI
- Introduce new libraries without approval

---

# 11. Visual Quality Checklist

Before considering UI complete:

[ ] Component follows existing design language

[ ] Spacing is consistent

[ ] Mobile behavior considered

[ ] No unnecessary buttons/icons

[ ] Component looks like a professional application

[ ] User workflow is clear

[ ] No visual clutter