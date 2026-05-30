# Dark Mode Class Replacements for Dashboard Components

Apply these class updates to all dashboard components:

## Background Colors
- `bg-white` → `bg-white dark:bg-gray-900`
- `bg-gray-50` → `bg-gray-50 dark:bg-gray-800`
- `bg-gray-100` → `bg-gray-100 dark:bg-gray-800`
- `bg-gray-900` → `bg-gray-900 dark:bg-gray-900` (terminal/code blocks stay dark)

## Text Colors
- `text-gray-800` → `text-gray-800 dark:text-white`
- `text-gray-700` → `text-gray-700 dark:text-gray-300`
- `text-gray-600` → `text-gray-600 dark:text-gray-400`
- `text-gray-900` → `text-gray-900 dark:text-white`

## Border Colors
- `border-gray-300` → `border-gray-300 dark:border-gray-600`
- `border-gray-200` → `border-gray-200 dark:border-gray-700`

## Input/Select Fields
- Add `dark:bg-gray-800 dark:text-white dark:border-gray-600`
- Placeholders: `placeholder-gray-400 dark:placeholder-gray-500`

## Disabled States
- `disabled:bg-gray-100` → `disabled:bg-gray-100 dark:disabled:bg-gray-800`

## Status Badges
- Keep existing color schemes (green, yellow, red) - they work in both modes
