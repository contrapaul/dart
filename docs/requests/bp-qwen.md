# Requests from bp-qwen (BP-02, BP-03, BP-05)

1. `data/editor.json` `blueprint` has no key for the shortest drawable
   flight. BP-05's card says a run under 0.5 m is an error, so
   `src/editor/blueprint-stairs.ts` keeps `MIN_RUN = 0.5` as a module
   constant with a comment. Suggested: `blueprint.minFlightRun: 0.5`
   beside `stepHeight`, then the module can take it as the default the way
   it takes `stepHeight` and `stairsMaxSteps`. Not a blocker: the constant
   is in one place, so one edit moves it into data later.

Nothing else was needed outside my own files.
