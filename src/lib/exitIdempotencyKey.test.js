import { exitFailureKind, newExitIdempotencyKey } from "./exitIdempotencyKey";

const UUID_V4 = /^[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$/;

describe("newExitIdempotencyKey", () => {
  test("uses crypto.randomUUID when present", () => {
    expect(newExitIdempotencyKey({ randomUUID: () => "from-random-uuid" })).toBe("from-random-uuid");
  });

  test.each([
    ["getRandomValues only", { getRandomValues: (a) => a.fill(0xff) }],
    ["no crypto at all", undefined],
    ["crypto without either function", {}],
  ])("falls back to a version 4 UUID: %s", (_label, impl) => {
    expect(newExitIdempotencyKey(impl)).toMatch(UUID_V4);
  });

  test("sets the version and variant bits on all-zero bytes", () => {
    expect(newExitIdempotencyKey({ getRandomValues: (a) => a.fill(0) })).toBe("00000000-0000-4000-8000-000000000000");
  });
});

test("two calls give two different keys (one per dialog open)", () => {
  expect(newExitIdempotencyKey()).not.toBe(newExitIdempotencyKey());
});

const REUSED = "An exit was already recorded from this dialog with different details. Reload Positions and check it before recording another exit.";

describe("exitFailureKind", () => {
  test.each([
    [{ status: 409, data: { detail: REUSED } }, "reused"],
    [{ status: 409, data: { detail: "This position changed while the exit was being recorded." } }, "certain"],
    [{ status: 409, data: { detail: null } }, "certain"],
    [{ status: 409 }, "certain"],
    [{ status: 400, data: { detail: REUSED } }, "certain"],
    [{ status: 400 }, "certain"],
    [{ status: 404 }, "certain"],
    [{ status: 422 }, "certain"],
    [{ status: 499 }, "certain"],
    [{ status: 399 }, "uncertain"],
    [{ status: 500, data: { detail: REUSED } }, "uncertain"],
    [{ status: 502 }, "uncertain"],
    [{ status: "409", data: { detail: REUSED } }, "uncertain"],
    [{ status: null }, "uncertain"],
    [{}, "uncertain"],
    [new TypeError("Failed to fetch"), "uncertain"],
    [null, "uncertain"],
    [undefined, "uncertain"],
  ])("%p -> %p", (error, expected) => {
    expect(exitFailureKind(error)).toBe(expected);
  });
});
