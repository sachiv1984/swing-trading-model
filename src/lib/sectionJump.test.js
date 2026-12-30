import { isControlUse, isUserScroll } from "./sectionJump";

// An element that matches the given simple selectors, itself or by an ancestor.
const el = (...matches) => ({
  closest: (list) => (list.split(",").some((s) => matches.includes(s.trim())) ? {} : null),
});
const key = (k, target = el("main")) => ({ type: "keydown", key: k, target });

describe("isUserScroll", () => {
  test.each([
    ["wheel", { type: "wheel" }, true],
    ["ctrl + wheel (zoom)", { type: "wheel", ctrlKey: true }, false],
    ["touchmove", { type: "touchmove" }, true],
    ["PageDown on the page", key("PageDown"), true],
    ["ArrowDown on the page", key("ArrowDown"), true],
    ["a letter", key("a"), false],
    ["Tab", key("Tab"), false],
    ["ArrowDown in a combobox", key("ArrowDown", el("main", '[role="combobox"]')), false],
    ["Space on a button", key(" ", el("main", "button")), false],
    ["Space on the page", key(" "), true],
    ["a target with no closest()", { type: "keydown", key: "End", target: {} }, true],
  ])("%s", (_name, event, expected) => expect(isUserScroll(event)).toBe(expected));
});

describe("isControlUse", () => {
  const combo = el("main", "button", '[role="combobox"]');
  const button = el("main", "button");
  test.each([
    ["press on a button", { type: "pointerdown", target: button }, true],
    ["press on plain text", { type: "pointerdown", target: el("main") }, false],
    ["press on a sidebar link", { type: "pointerdown", target: el("a[href]") }, false],
    ["Enter on a button", key("Enter", button), true],
    ["Space on a combobox", key(" ", combo), true],
    ["ArrowDown on a combobox", key("ArrowDown", combo), true],
    ["ArrowUp on a combobox", key("ArrowUp", combo), true],
    ["ArrowDown on a menu button", key("ArrowDown", el("main", "button", "[aria-haspopup]")), true],
    ["ArrowDown on a plain button", key("ArrowDown", button), false],
    ["Tab on a button", key("Tab", button), false],
    ["a target with no closest()", { type: "pointerdown", target: {} }, false],
  ])("%s", (_name, event, expected) => expect(isControlUse(event)).toBe(expected));

  test("press on the page's scrollbar", () => {
    const width = jest.spyOn(document.documentElement, "clientWidth", "get").mockReturnValue(1265);
    const press = (clientX) => isControlUse({ type: "pointerdown", clientX, target: el() });
    expect([press(1264), press(1265)]).toEqual([false, true]);
    width.mockRestore();
  });
});
