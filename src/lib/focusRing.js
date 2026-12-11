// ST-08 (EPIC-01, v9.19, BLG-FE-314): the shared keyboard focus ring for custom
// controls (design_system.md §Hover & Focus States, focus appearance rule;
// decision record docs/design/2026-12-10__release-v9.19/polish-and-motion §2).
// A 2 px ring in the --ring token with a 2 px offset in the page background,
// shown on keyboard focus only. components/ui primitives keep their own ring.
export const FOCUS_RING =
  "focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring focus-visible:ring-offset-2 focus-visible:ring-offset-background";
