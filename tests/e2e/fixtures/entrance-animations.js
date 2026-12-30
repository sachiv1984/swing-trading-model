'use strict';

// Waits for framer-motion fades to end, so an axe contrast scan does not read
// half-faded text. Shared by accessibility-axe-scan and epic01-v62-stops-alerts.
async function waitForEntranceAnimations(page) {
  // ST-07 (BLG-QA-157, EPIC-03, v9.2): condition-based replacement for the
  // fixed 1000ms sleep this helper used previously. framer-motion drives its
  // animated values (opacity included) via a direct inline `style` attribute
  // rather than a CSS class, both while animating and once settled — so
  // polling for "no element still has an inline opacity below its settled
  // value" detects the actual end of the fade instead of guessing a duration
  // long enough to outlast it. This resolves as soon as the page has
  // actually settled (typically well under the design_system.md v1.12
  // 500ms time-to-full-opacity ceiling), rather than always paying a fixed
  // 1000ms regardless of how long the animation actually took.
  try {
    await page.waitForFunction(
      () => {
        const stillAnimating = Array.from(document.querySelectorAll('[style*="opacity"]')).some((el) => {
          const opacity = parseFloat(getComputedStyle(el).opacity);
          return !Number.isNaN(opacity) && opacity < 0.98;
        });
        return !stillAnimating;
      },
      // ST-08: waitForFunction's second argument is the page-function argument;
      // options go third. Passed second, the 3s cap was ignored, so a page with a
      // persistent low-opacity element (an open Radix dialog) waited out the test.
      undefined,
      { timeout: 3000 },
    );
  } catch (e) {
    // Timeout guard, not an assertion: if some element never reaches 0.98
    // (e.g. an unrelated element with its own persistent low-opacity inline
    // style, not a framer-motion entrance fade), proceed rather than fail
    // the scan outright — this wait is a race-avoidance step, not itself
    // a correctness check.
  }
}

module.exports = { waitForEntranceAnimations };
