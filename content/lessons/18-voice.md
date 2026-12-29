title: Conversational and voice agents
group: Applied systems
summary: Support automation, streaming speech, turn-taking, interruptions, telephony and handing over to a person.

## An autonomous support agent

```text
request → identify user and intent → policy and risk check
        → retrieve policy and account facts → plan → act through tools
        → verify the outcome → explain → close, or hand over with a summary
```

Separate **what the policy allows** from **how to talk about it**. Eligibility rules such as refund windows belong in code or a rules engine, with versions and tests. The model gathers facts, calls the rule and explains the result. This keeps decisions consistent across languages and auditable later.

**Knowledge routing** picks the source: a policy article, a live account lookup, a structured workflow or a person. Send high-risk topics such as safety, legal threats and account takeover to people or strict workflows from the start.

### Handing over well

Hand over when the user asks, confidence is low, a limit is reached, the same step fails twice or the topic requires it. Pass a short summary, verified facts, actions taken and the open question, so the customer never repeats themselves. The same component can assist human agents with suggested replies before you automate anything. That is a safe way to gather evidence.

### Measuring success

| Metric | Pair it with |
|---|---|
| Automated resolution | Repeat contact within 7 days |
| Handling time | Satisfaction |
| Cost per contact | Cost per *resolved* issue |
| Escalation rate | Whether escalation was appropriate |

## Voice: two architectures

| | Cascade | Speech-to-speech |
|---|---|---|
| Path | Speech recognition → LLM → synthesis | One audio model |
| Strengths | Text to inspect, swappable parts, easy tool use | Lower latency, keeps tone and emotion |
| Weaknesses | Delays add up, tone is lost | Harder to inspect, constrain and test |

### The latency budget

People leave gaps of only a few hundred milliseconds between turns, so an agent that takes two seconds feels broken. An illustrative target for a cascade:

| Stage | Budget |
|---|---|
| Decide that the user has finished | 300 ms |
| Final transcript | 100 ms |
| LLM first sentence fragment | 350 ms |
| First synthesised audio | 150 ms |
| Network and playback buffer | 100 ms |
| **Total** | **about 1 s** |

Stream every stage. Start synthesis at the first clause and not the full answer. Keep replies short. When a tool is slow, say so: "Let me check that order."

## Turn-taking

**Endpointing** decides when the user has finished. Silence alone is a weak signal, since people pause while reading out a number. Combine voice activity detection with a model that judges whether the sentence is complete, and wait longer after asking for digits.

**Barge-in** means the user interrupts. Stop playback at once, cancel generation, and trim the history to what was *actually heard*. Otherwise the agent believes it said something the user never received.

{{lab:voice_turns}}

The 300 ms pause at the start does not end the turn, and the 100 ms sound at 2.8 s is too short to interrupt. Echo cancellation is essential in practice, or the agent interrupts itself.

## Transport

- **WebRTC** suits browsers and apps. It handles jitter, packet loss and echo cancellation, and usually runs over UDP so late packets do not block new ones.
- **Telephony** arrives over SIP or a provider's media stream, often as 8 kHz audio. Recognition is less accurate than at 16 kHz, so test with real phone audio.
- Support **keypad input** (DTMF) for account numbers.
- Be able to transfer the call to a person with context.

## Testing conversations

Simulate users with goals, personalities and hidden facts, then check the final system state. Add noise, accents, interruptions, silence and language mixing. Measure word error rate separately for names, numbers and addresses, because one wrong digit matters more than ten wrong filler words. Track false interruptions and missed endpoints, and listen to real calls every week, with consent and access controls.

Tell people that they are talking to an AI, and follow the recording-consent rules that apply to them.

Q: Users say the voice agent keeps cutting them off. What do you do?
A: Measure false endpoints by context. They often cluster after questions that need thought or digits. Use a longer or adaptive threshold there, add a semantic end-of-turn model and check noise handling. Then confirm that overall response time still meets its target.

Q: How do you launch an autonomous support agent safely?
A: Begin with suggestions to human agents. Move to automation for one low-risk intent, in one language, for a small share of traffic. Use limits, easy handover and daily review of failures. Expand only when resolution, repeat contact and safety meet targets agreed beforehand.

## Practice

Change the endpoint threshold in the lab to 250 ms and to 1000 ms. Describe what the user would experience in each case.
