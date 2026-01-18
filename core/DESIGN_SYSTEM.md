# Antigravity Design System (v2.0 - Phase D)
*Design Guidelines adapted from High-Fidelity Professional Standards.*

## ⛔ HARD CONSTRAINTS (Phase D Supervisor)
1. **Token Enforcement**: AI Agents MUST use semantic tokens (e.g., `primary`, `text-lg`) instead of raw values (`#3b82f6`, `18px`).
2. **Visual Audit**: The Visual QA Agent deals with "Visual Drifts" by comparing rendered output against these tokens.
3. **No Magic Numbers**: Pixel values for margin/padding are forbidden. Use the `space` scale.

## 1. Color System (OKLCH Semantic Tokens)
- **Primary**: Brand identity & CTAs (`--primary`)
- **Background**: Page base (`--background`)
- **Foreground**: Primary text (`--foreground`)
- **Rules**: Max 5 colors. No opposing-temperature gradients. OKLCH contrast-aware variables only.

## 2. Typography Hierarchy
- **H1**: 48-64px | Bold (700) | Line-height 1.1
- **H2**: 36-48px | Semibold (600) | Line-height 1.2
- **Body**: 16-18px | Regular (400) | Line-height 1.5
- **Fonts**: Max 2 families. Headers use `text-balance`. Body uses `text-pretty`.

## 3. Spacing & Layout
- **Tailwind-Only**: Use `gap-*`/`p-*` scale (4, 8, 16, 24, 32, 48, 64, 96).
- **Patterns**:
    - **Card Grid**: `grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6`
    - **Sidebar**: `grid grid-cols-[250px_1fr] gap-8`
    - **Container**: Default to `max-w-4xl` for content, `max-w-7xl` for apps.

## 4. Interaction Principles
- **Transitions**: 150ms for micro-interactions, 200ms standard.
- **Buttons**: Use semantic variants (`primary`, `secondary`, `outline`, `ghost`).
- **Hierarchy**: Priority 1 = Large/Bold/Primary; Priority 4 = Small/Muted/Light.
