// ST-17 (BLG-FE-319, EPIC-02, v9.19): src/utils/initializeData.js wrote four
// unused placeholder keys to localStorage on every load (a fake £10,000
// "Main Portfolio" and both market regimes as risk_on). Nothing reads them.
// It is deleted; for one release this removes the values it left in existing
// browsers. Remove this module and its call in src/index.js in the next
// release (BLG-FE-354, v9.20).
//
// The site shares its origin (sachiv1984.github.io) with any other GitHub
// Pages project of the same account, and these key names are generic, so a
// key is removed only while it still holds the exact value the seed wrote.
export const LEGACY_STORAGE_VALUES = Object.freeze({
  portfolio_data: JSON.stringify([
    {
      id: "1",
      name: "Main Portfolio",
      total_value: 10000,
      cash_balance: 5000,
      open_positions_value: 5000,
      total_pnl: 0,
      currency: "GBP",
    },
  ]),
  position_data: JSON.stringify([]),
  settings_data: JSON.stringify([]),
  marketregime_data: JSON.stringify([
    { id: "1", market: "US", status: "risk_on" },
    { id: "2", market: "UK", status: "risk_on" },
  ]),
});

export const LEGACY_STORAGE_KEYS = Object.freeze(Object.keys(LEGACY_STORAGE_VALUES));

// Storage can be missing or throw (blocked cookies, some private modes, a
// SecurityError from the localStorage getter itself); the app must still
// start, so errors are ignored.
export function clearLegacyStorage(storage) {
  try {
    const store = storage === undefined ? window.localStorage : storage;
    if (!store) return;
    LEGACY_STORAGE_KEYS.forEach((key) => {
      if (store.getItem(key) === LEGACY_STORAGE_VALUES[key]) store.removeItem(key);
    });
  } catch {
    // storage unavailable: nothing to clear
  }
}
