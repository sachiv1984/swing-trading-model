// What makes a ?section= jump unwelcome: the user is already scrolling or using
// the page (analytics.md §19.1; ST-30, BLG-FE-275, v9.22). Used by SectionIndex.

const SCROLL_KEYS = new Set(["PageDown", "PageUp", "ArrowDown", "ArrowUp", "Home", "End", " "]);
// Where those keys edit, choose or press instead of scrolling the page.
const KEY_CONSUMERS =
  'input, textarea, select, [contenteditable="true"], [role="combobox"], [role="listbox"], [role="menu"], [role="tablist"]';

const CONTROLS = 'button, a[href], input, textarea, select, [role="combobox"], [role="option"], [role="tab"]';
// These also open with the Up and Down arrows (Radix Select and menus).
const MENU_TRIGGERS = 'select, [role="combobox"], [aria-haspopup]';

const targetOf = (event) => (event.target?.closest ? event.target : null);

// Input that can scroll the page. The caller checks that the page then moved.
export function isUserScroll(event) {
  if (event.type === "wheel") return !event.ctrlKey; // ctrl + wheel zooms
  if (event.type !== "keydown") return true; // touchmove
  if (!SCROLL_KEYS.has(event.key)) return false;
  const target = targetOf(event);
  if (target?.closest(KEY_CONSUMERS)) return false;
  return !(event.key === " " && target?.closest('button, [role="button"]'));
}

// A press on the page's own scrollbar, which sits outside the document's client width.
const onPageScrollbar = (event) =>
  event.type === "pointerdown" && event.clientX >= document.documentElement.clientWidth;

// Using a control on the page, or its scrollbar: a jump would move the page under
// an open menu or a drag.
export function isControlUse(event) {
  if (onPageScrollbar(event)) return true;
  const target = targetOf(event);
  if (!target?.closest("main")) return false;
  if (event.type === "pointerdown" || event.key === "Enter" || event.key === " ") return !!target.closest(CONTROLS);
  return (event.key === "ArrowDown" || event.key === "ArrowUp") && !!target.closest(MENU_TRIGGERS);
}
