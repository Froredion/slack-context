# Before acting on a Slack message: check what the speaker meant

People use the same word for different things. The meaning that matters is
**the speaker's**, not the codebase's.

1. **Spot loaded words** in the message: jargon, overloaded nouns, times and
   dates, anything the request depends on ("seeding", "drop", "live",
   "midnight").
2. **List the possible meanings** from both sides:
   - what the code means by it (`code_search`)
   - what *this speaker* means by it: their role (`slack_user_info`), the
     thread (`slack_get_thread`), the channel (`slack_channel_info`), and how
     they've used the word before (`slack_user_history` with the term)
3. **Decide**:
   - If the speaker's context clearly points to one meaning, act on it and
     state the assumption. Don't ask what the context already answers.
   - If the code's meaning and the speaker's meaning disagree, the speaker's
     wins.
   - If two or more meanings are still plausible and guessing wrong would
     waste real work or be hard to undo, ask.
4. **Ask like a colleague**: one or two sentences, name the concrete options,
   no preamble or apology. For example: "By seeding, do you mean adding the
   city to the seeds file, or onboarding the providers?"
