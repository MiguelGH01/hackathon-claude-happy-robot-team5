# Architecture · opener

_1533 · claude-sonnet-5-5 · $0.030 · branch `arch-153342-opener` · applied_

**Hypothesis:** A greeting that says who and why in one breath and asks one discovery question keeps impatient buyers on the line.

**Summary:** Replaced the unreadable initial message with a one-sentence intro and reason for calling, followed by one short needs question.

**Rationale:** Naming who is calling and why right away explains the call, and one open needs question gets the buyer talking so the agent can recommend the right plan. Leaving out prices and plan names keeps the opener short and avoids committing to an offer before the needs are known.

```diff
### initial message
--- before
+++ after
@@ -1 +1 @@
-(unknown)
+Hi, this is Pablo from Nimbus Telecom. You left your number on our website to hear about our fiber and mobile offers. What do you need most: fiber speed, mobile lines, or both?
```
