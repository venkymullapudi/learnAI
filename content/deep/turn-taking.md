title: Turn-taking and voice latency
lessons: 18
summary: How an agent decides that someone has finished, handles interruptions and stays fast over a phone line.

## Two kinds of mistake

An agent that waits too little interrupts the caller. One that waits too long feels slow. A single silence threshold trades one for the other:

| Threshold | Cuts people off | Feels slow |
|---|---|---|
| 250 ms | Often, at any pause for thought | Rarely |
| 600 ms | Sometimes | Slightly |
| 1,000 ms | Rarely | Often |

To do better, use more information than silence.

## Signals of a finished turn

- **Words.** "My number is" is not finished. "Yes, that's right" is.
- **Tone.** Falling pitch often marks an ending, though this differs between languages.
- **Context.** After asking for a 16-digit number, expect pauses.
- **Expected format.** If ten digits are needed and six have arrived, keep listening.

A practical design uses a short threshold when a model judges the turn complete, and a long one when it does not:

```python
def silence_needed(p_complete, expecting_digits):
    """Milliseconds of silence to wait before replying."""
    if expecting_digits:
        return 1200
    if p_complete > 0.8:
        return 250
    return 600 if p_complete > 0.4 else 1000
```

The numbers are starting points. Tune them on recordings from your own callers.

## Starting early

**Speculative start**: begin generating as soon as the turn *might* be over, and discard the result if the caller continues. This hides much of the model's delay and costs extra tokens. Never let a speculative run call a tool that changes anything.

## An interruption, step by step

```text
0 ms     caller starts speaking over the agent
60 ms    voice activity detected
200 ms   long enough to be more than a cough → interrupt
         stop playback and clear the audio already buffered
         cancel synthesis and generation
         cut the history to the words that were played
later    the caller's sentence is handled as a new turn
```

Clearing the buffer matters on telephone lines. Audio already sent to the provider keeps playing unless you tell it to stop.

Cutting the history requires knowing what was *heard*. Use word timings from the synthesiser together with the playback position. Without them, the agent may assume that the caller heard a condition they never did.

**Backchannels** such as "mm-hm" and "right" are not interruptions. Require a minimum duration, or classify the words before stopping.

## Where the time goes

Add up the *slow* cases, not the averages. If each of five stages has a p95 of 300 ms, the total p95 is less than 1.5 s, because they are rarely all slow together, but well above the sum of the medians. Measure the whole path from the caller's last sound to the first sound they hear.

The largest savings, usually in this order: better endpointing, a shorter prompt or cached prefix, starting synthesis at the first clause, services in one region, and connections that are kept open.

## Tools and silence

A two-second lookup is acceptable if the caller knows about it. Say something specific and brief first. For longer work, give progress or offer to call back. Do not fill every gap: a phrase that repeats on each turn quickly annoys.

## Numbers and names

Speech recognition is weakest where support needs it most. Read back critical values in groups, accept keypad input, and check formats and checksums in code. Provide the recogniser with expected words, such as product names, where it allows that. Never act on a low-confidence account number.

## Check yourself

Callers with a stammer or a second language are cut off more often. What do you do? Measure false endpoints by group, extend the wait when a caller has already been cut off once, and offer keypad or human help early. An average target would hide this problem.
