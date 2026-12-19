# Ranked queue field protocol

**Question.** In the queues sampled, do slower successful matches have a smaller *visible* lobby tier spread? This is descriptive, not causal and not a reverse-engineering of the game's algorithm.

- Log attempted ranked queues in one chosen storefront region/server, patch and mode. Use the highest-minus-lowest **predeclared ordered visible rank tiers** if all lobby ranks can legitimately be observed. Leave missing tiers blank; do not replace missing values with zero. Do not collect player IDs. Do not record opponents' personal information.
- Record UTC queue start; time to match, cancel or timeout in seconds; party size; outcome; optional spread; and set source to `self_observed`. Timeouts and cancellations are not successful matches and never enter matched-only percentiles. Report their counts alongside coverage.
- Start with 30–50 attempts as a pilot, separated by party size and sampled time blocks. If the subgroup is tiny, show the denominator and treat plots as exploratory. Summarize median and 90th-percentile wait among matched queues and the median wait at 0, 1, and 2+ visible tiers of spread. Compare like with like; differences can reflect player availability, mode, patch or time.
- Suggested scope: solo queues only first, with consistent mode and rank band; add parties only with separately reported counts and no synthetic rows. Extend the template locally with mode/patch annotations in a separate log if changing the sampling design.
- Review comments report perceived issues. Neither comments nor visible rank spread prove a hidden MMR policy, true team fairness, or win-rate manipulation. The site simulation is deliberately separate from this protocol.
