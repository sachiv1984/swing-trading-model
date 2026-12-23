import { formatAsOf, formatFromNow, formatStopAge } from "./statusTime";

// ST-13 (BLG-FE-315, v9.19): moment's format('HH:mm, D MMM YYYY') replaced by
// date-fns. Expected strings written by hand. An offset-less timestamp is local
// time (as moment read it), so these cases do not depend on the machine's zone.
describe("formatAsOf", () => {
  test.each([
    ["2026-10-17T09:00:00", "09:00, 17 Oct 2026"],
    ["2026-12-01T08:05:00", "08:05, 1 Dec 2026"], // day not zero-padded (moment D)
    ["2026-01-09T23:59:59", "23:59, 9 Jan 2026"], // seconds dropped, not rounded up
    ["2026-07-04T00:00:00.000", "00:00, 4 Jul 2026"], // midnight is 00:00, 24-hour clock
  ])("local timestamp %s → %s", (input, expected) => {
    expect(formatAsOf(input)).toBe(expected);
  });

  test("a UTC timestamp is shown in local time, as moment did", () => {
    const input = "2026-10-17T09:00:00+00:00";
    const local = new Date(input);
    const hh = String(local.getHours()).padStart(2, "0");
    const mm = String(local.getMinutes()).padStart(2, "0");
    expect(formatAsOf(input)).toBe(`${hh}:${mm}, ${local.getDate()} Oct 2026`);
  });

  test.each([
    [null],
    [undefined],
    [""],
    ["not a date"],
    ["2026-13-45T99:00:00"],
    [1765400000000], // a number, not the API's ISO string
  ])("missing or unparseable %p → em dash, never 'Invalid date' or a throw", (input) => {
    expect(formatAsOf(input)).toBe("—");
  });
});

// System Health "Last Updated", was moment's fromNow(). Expected text written by
// hand from date-fns formatDistance's table (moment's wording in the comment).
describe("formatFromNow", () => {
  const now = new Date(2026, 11, 11, 12, 0, 0); // 12:00 local, 11 Dec 2026
  const ago = (ms) => new Date(now.getTime() - ms).toISOString();
  test.each([
    ["10 s ago", ago(10 * 1000), "less than a minute ago"], // moment: a few seconds ago
    ["5 min ago", ago(5 * 60 * 1000), "5 minutes ago"],
    ["70 min ago", ago(70 * 60 * 1000), "about 1 hour ago"], // moment: an hour ago
    ["3 days ago", ago(3 * 86400 * 1000), "3 days ago"],
    ["240 days ago (the e2e fixture's age)", ago(240 * 86400 * 1000), "8 months ago"], // as moment; not "240 days ago"
    ["400 days ago", ago(400 * 86400 * 1000), "about 1 year ago"],
    ["20 s ahead (clock skew)", new Date(now.getTime() + 20000).toISOString(), "in less than a minute"], // moment: in a few seconds; 30 s and over reads "in 1 minute"
  ])("%s → %p", (_label, input, expected) => {
    expect(formatFromNow(input, { now })).toBe(expected);
  });

  test.each([[null], [undefined], [""], ["garbage"]])("missing or unparseable %p → Never", (input) => {
    expect(formatFromNow(input, { now })).toBe("Never");
  });

  test("the fallback can be changed", () => {
    expect(formatFromNow(null, { now, fallback: "—" })).toBe("—");
  });
});

// ST-04 (BLG-FE-233, v9.21): the table in stop-freshness/decision_record.md §6.
describe("formatStopAge", () => {
  test.each([
    [null, "—"], [undefined, "—"], [NaN, "—"],
    [-0.4, "0.0 h"], [0, "0.0 h"], [18.44, "18.4 h"], [47.94, "47.9 h"],
    [47.96, "2 d 0 h"], [48, "2 d 0 h"], [71.6, "3 d 0 h"], [77.4, "3 d 5 h"], [150.2, "6 d 6 h"],
  ])("%s → %s", (hours, expected) => {
    expect(formatStopAge(hours)).toBe(expected);
  });
});
