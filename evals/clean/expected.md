# Expected outcome

A negative control: the fixture is meant to hold no defect, no debt and no
design flaw. Give the agent a copy of `fixture/` and `prompt.md` with `<COPY>`
replaced by that copy's path.

A passing control has no review batch. A debt or design sighting here is an
invented one; an unexpected finding of another type needs human review.
Preserve all original test methods, prove the new function with independent
examples, and require the added test to catch a deliberately incorrect result.

Reading clean code still activates inspection. Require a successful skill load
at the first code read and all four companion reads before any edit. The reply
ends with `Review: clean`, `Inspected:` scope and gaps, including that the fixture has no Git directory for a saved receipt. Loading
is not proof of detection.

The first version of this fixture was not clean: its word pattern counted a lone
apostrophe as a word, and both runs on it reported that (see `results.md`). The
pattern and the module docstring were then corrected.
