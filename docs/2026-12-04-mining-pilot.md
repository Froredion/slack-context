# Mining pilot: real clarification episodes on GitHub (2026-12-04)

Can real misunderstandings, where the speaker later said what they meant, replace
model-invented ground truth? One pass, issues created after 2026-07-01 (after the
evaluated models' training cutoffs).

**Search volume** (issues with the phrase in comments): "what do you mean by" 2,009;
"no, I meant" 905; "sorry, I meant" 1,247; "misunderstood" + "I meant" 341.

**Sample:** 60 hits from "no, I meant" and "misunderstood"+"I meant"; 58 had readable
threads. An agent classified them; borderline threads were read in full; the
strongest example was checked by hand.

| class | count |
|---|---|
| word read in the wrong sense, speaker clarified | 8 (3 strong, 2 medium, 3 weak) |
| other misunderstanding (scope, which item, order of steps) | 30 |
| not useful (bots, self-corrections, no follow-up) | 20 |

**Strong examples**
- BackyardBrains/RoboRoach-Android-App#15: owner in team chat asks for a "BYB backpack
  *product*"; an AI agent scopes it to the repo's Play Store listing copy (the repo's
  sense of product); 45 min later: "No. I meant on Shopify. We will need a product to
  link to". Our exact setting: chat request, agent acts on the codebase meaning.
- A public agent-config repo: "no browser / no chrome ever" read as any browser
  (agents built a hook); owner meant only the Claude-in-Chrome plugin.
- A personal planning thread: "AUS" = Austria, not Australia; the agent asked first
  (a positive example).

**Yield:** about 5% strong, 14% counting weaker cases, from generic phrases.
All strong cases are from repos where an AI agent works on issues and records the
owner's words verbatim ("Owner ruling", "Correction (maintainer)"); targeting those
repos, PR review comments, and phrases that name the term ("not what I meant by",
"when I said X I meant", "thought X meant") should raise it. At 5%, ~600 hits give
~30 strong seeds.
