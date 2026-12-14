import { LEGACY_STORAGE_KEYS, LEGACY_STORAGE_VALUES, clearLegacyStorage } from "./legacyStorage";

// ST-17 (BLG-FE-319, v9.19).
function memoryStorage(initial) {
  const map = new Map(Object.entries(initial));
  return {
    getItem: (k) => (map.has(k) ? map.get(k) : null),
    setItem: (k, v) => map.set(k, String(v)),
    removeItem: (k) => map.delete(k),
    keys: () => [...map.keys()].sort(),
  };
}

// The exact strings src/utils/initializeData.js (deleted in v9.19) wrote,
// written out by hand from that file rather than from the module under test.
const SEEDED = {
  portfolio_data:
    '[{"id":"1","name":"Main Portfolio","total_value":10000,"cash_balance":5000,"open_positions_value":5000,"total_pnl":0,"currency":"GBP"}]',
  position_data: "[]",
  settings_data: "[]",
  marketregime_data: '[{"id":"1","market":"US","status":"risk_on"},{"id":"2","market":"UK","status":"risk_on"}]',
};

afterEach(() => window.localStorage.clear());

describe("clearLegacyStorage", () => {
  test("names exactly the four keys and values initializeData.js wrote", () => {
    expect(LEGACY_STORAGE_KEYS).toEqual(["portfolio_data", "position_data", "settings_data", "marketregime_data"]);
    expect(LEGACY_STORAGE_VALUES).toEqual(SEEDED);
  });

  test("removes all four seeded values and keeps every other key", () => {
    const store = memoryStorage({
      ...SEEDED,
      theme: "dark",
      "command-palette-tooltip-seen": "true",
      portfolio_data_v2: "keep", // a similar name is not a legacy key
    });
    clearLegacyStorage(store);
    expect(store.keys()).toEqual(["command-palette-tooltip-seen", "portfolio_data_v2", "theme"]);
  });

  test.each([
    ["another app's settings", "settings_data", '{"lang":"en"}'],
    ["another app's positions", "position_data", '[{"id":"x"}]'],
    ["a changed portfolio", "portfolio_data", '[{"id":"1","name":"Main Portfolio","total_value":12000}]'],
    ["a regime list with one market off", "marketregime_data", '[{"id":"1","market":"US","status":"risk_off"}]'],
  ])("the same key holding other data (%s) is kept", (_label, key, value) => {
    const store = memoryStorage({ ...SEEDED, [key]: value });
    clearLegacyStorage(store);
    expect(store.keys()).toEqual([key]);
    expect(store.getItem(key)).toBe(value);
  });

  test("some keys already absent: removes the rest", () => {
    const store = memoryStorage({ marketregime_data: SEEDED.marketregime_data, theme: "light" });
    clearLegacyStorage(store);
    expect(store.keys()).toEqual(["theme"]);
  });

  test("empty storage: nothing to do", () => {
    const store = memoryStorage({});
    clearLegacyStorage(store);
    expect(store.keys()).toEqual([]);
  });

  test("never writes", () => {
    const store = memoryStorage({ ...SEEDED, theme: "dark" });
    store.setItem = jest.fn();
    clearLegacyStorage(store);
    expect(store.setItem).not.toHaveBeenCalled();
  });

  test.each([
    ["storage whose methods throw", { getItem: () => { throw new Error("SecurityError"); }, removeItem: () => {} }],
    ["null storage", null],
  ])("%s does not throw", (_label, store) => {
    expect(() => clearLegacyStorage(store)).not.toThrow();
  });

  test("a window.localStorage getter that throws (blocked storage) does not throw", () => {
    const original = Object.getOwnPropertyDescriptor(window, "localStorage");
    Object.defineProperty(window, "localStorage", {
      configurable: true,
      get() {
        throw new DOMException("The operation is insecure.", "SecurityError");
      },
    });
    try {
      expect(() => clearLegacyStorage()).not.toThrow();
    } finally {
      Object.defineProperty(window, "localStorage", original);
    }
  });

  test("defaults to window.localStorage", () => {
    window.localStorage.setItem("portfolio_data", SEEDED.portfolio_data);
    window.localStorage.setItem("theme", "dark");
    clearLegacyStorage();
    expect(window.localStorage.getItem("portfolio_data")).toBeNull();
    expect(window.localStorage.getItem("theme")).toBe("dark");
  });
});
