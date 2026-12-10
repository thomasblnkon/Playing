Yes — at its core, ChatGPT works on exactly the same principle: **the underlying model is stateless, and "memory" is replayed history.** But there are a few interesting differences in how it's engineered:

**Same fundamentals:**
- Every time you send a message, the model receives the **whole conversation so far** (your messages + its answers) as input and generates the next reply from scratch.
- Each chat in the ChatGPT sidebar is effectively a **thread** — the equivalent of your `thread_id`. Switching chats = switching threads = different state.
- Instead of your `InMemorySaver`, OpenAI stores the conversation server-side in a database (like the `SqliteSaver`/Postgres variant I mentioned — just at planetary scale).

**Where ChatGPT does more:**

1. **Context-window management.** Long conversations can't be replayed in full forever. ChatGPT trims and/or summarizes older parts of the conversation when it gets too long — that's why in a very long chat, the model sometimes "forgets" details from the beginning. Your agent currently has no such mechanism; it would just grow until it errors out.

2. **Cross-conversation "Memory".** ChatGPT has a feature your agent doesn't: it extracts facts about you ("user is a network engineer, works with EVPN…") and stores them *outside* any single conversation, injecting them into future chats' context. That's a separate layer — in LangGraph terms this is called a **store** (long-term memory) as opposed to the **checkpointer** (per-thread memory). You even have the hook for it already: `create_agent(..., store=...)`.

3. **Tools, same trick.** When ChatGPT browses the web or runs code, it's doing exactly what your agent does with `get_weather`: the model emits a tool call, a system executes it, the result is appended as a message, and the model continues. Your 58-line script is architecturally a miniature ChatGPT.

4. **API-side state (newer development).** OpenAI's Responses API can also keep conversation state server-side, so developers reference a previous response instead of re-sending history themselves — but under the hood it's still the same thing: stored messages being replayed into a stateless model.

So the mental model holds universally: **stateless model + stored message history + replay = "memory"**. The differences are only in where the history is stored, how it's trimmed, and what extra layers (like persistent user facts) sit on top.