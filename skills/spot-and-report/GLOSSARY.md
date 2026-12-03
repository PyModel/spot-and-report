# Code inspection

## Language

**Inspection path**: The behaviour being worked on and its direct neighbours: the caller, dependency, test or UI component that determines its outcome.

**Finding**: A defect or actionable improvement supported by source evidence and a concrete consequence.

**Candidate**: A source-grounded suspicion with a specific check that could confirm or disprove it.

**Coverage gap**: A relevant part of the inspection that could not be verified. A gap is not evidence of a product defect.

**Sighting**: A finding or candidate noticed while inspecting the task or its neighbours.

**Review batch**: The complete set of distinct findings and candidates submitted together for a decision. Its proposed remedies are not approved work.

**Batch directive**: A direct instruction from the decision maker to repair a confirmed finding by a specified remedy, investigate, or skip. Resolve the entire directive before acting. Only its repair selections can be approvals. An inbox notification, status key or report is not a directive.

**Approval**: The decision maker's direct, unambiguous selection (user in standalone chat; first mate through the launched worker's inbox) of a batch, its items and their remedies. A request to investigate or extract an item does not approve a repair.

**Repair handoff**: A separate record of the selected batch, items and remedies. It omits unapproved items and does not grant authority on its own.

**Deferred sighting**: New evidence noticed during a repair. Preserve it for a new batch; the current directive does not cover it.

**Task binding**: The trusted session or launcher continuation for this task instance. In Firstmate the crewmate (worker) reports to its first mate, who handles any decision needing the captain (human owner). First-mate and second-mate supervisors do not run the skill. A launch record can restore brief text but cannot establish by itself who is reading it.
