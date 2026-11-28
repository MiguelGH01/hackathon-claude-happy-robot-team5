# Change · On a first 'not interested' Pablo ends the call at once, without the one discovery question Nimbus allows

_1516 · claude-sonnet-5-5 · $0.041 · branch `coach-151623-on-a-first-not-interested-pabl` · applied_

**Summary:** Added a rule to the prompt: on a first 'not interested' or 'happy with my provider', ask one short question about current price or speed before ending the call.

**Rationale:** A cold refusal hides an unknown need, and Nimbus's own objection guidance is to ask one question about speed or price without pushing. One question then a graceful exit works for any buyer and never pushes past a second no.

```diff
--- before
+++ after
@@ -18,2 +18,4 @@
 
+If the buyer says they are not interested or are happy with their provider, ask one short question about what they pay today or the speed they have. If they still decline, thank them and end the call without insisting.
+
 ## Phase 2 · Objections and closing
```
