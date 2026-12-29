"""Turn-taking for a voice agent: endpointing on silence, and barge-in."""


class Turn:
    def __init__(self, endpoint_ms=600, barge_in_ms=200):
        self.endpoint_ms, self.barge_in_ms = endpoint_ms, barge_in_ms
        self.state, self.silence, self.speech, self.events = "listening", 0, 0, []
        self.heard = False

    def frame(self, t, voiced, ms=20):
        self.speech = self.speech + ms if voiced else 0
        self.silence = 0 if voiced else self.silence + ms
        if self.state == "listening":
            self.heard = self.heard or voiced
            if self.heard and self.silence >= self.endpoint_ms:
                self.state, self.heard = "speaking", False
                self.events.append((t, "endpoint: user finished, agent replies"))
        elif self.speech >= self.barge_in_ms:       # ignores a brief cough or "mm-hm"
            self.state, self.heard = "listening", True
            self.events.append((t, "barge-in: stop TTS, cancel LLM, keep only spoken text"))


if __name__ == "__main__":
    # (duration ms, is the user voiced?)
    script = [(1000, 1), (300, 0), (700, 1), (800, 0), (100, 1), (600, 0), (500, 1), (700, 0)]
    turn, t = Turn(), 0
    for duration, voiced in script:
        for _ in range(duration // 20):
            t += 20
            turn.frame(t, bool(voiced))
    for at, event in turn.events:
        print(f"{at:5} ms  {event}")
