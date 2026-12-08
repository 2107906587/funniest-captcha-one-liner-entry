#!/usr/bin/env python3
"""
Funniest CAPTCHA One-Liner — make.fun entry
Bounty: https://make.fun/bounty/u-crisp-walrus-32-funniest-captcha-one-liner-be8bec15

What this script does, in plain terms
---------------------------------------
This is a deliberately tiny program. It holds exactly one string — the
one-liner we are submitting to the bounty — and it does two things with
it:

1. It writes that string, byte for byte, to /output/entry.txt.
2. It prints the same string to the terminal so a human can see what
   was submitted.

There is nothing else going on here: no network access, no reading of
other files, no randomness, no hidden behaviour. The whole point of
keeping it this small is that anyone can read the file top to bottom
in a minute and be sure the entry is exactly what it claims to be.

Why the one-liner works (the thinking behind the joke)
------------------------------------------------------
The bounty asks for a line spoken by a CAPTCHA to a human who is trying
to prove they are not a robot. So the voice has to be the machine's:
suspicious, holding a tiny amount of power, pretending to be polite
while quietly enjoying itself.

Most robot jokes reach for the same tired props — beeps, boops,
"does not compute", a robot misunderstanding a traffic light. I wanted
to avoid all of that. The fresher angle here is the *logic* of the
gatekeeper itself: a CAPTCHA's entire job is to doubt you. It is
suspicious by design. So what happens when the human does everything
right?

The joke turns the CAPTCHA's suspicion back on the success itself.
Passing on the first try should be the best possible outcome — it is
the whole point of the test. But to a machine whose only worldview is
"everyone is probably a robot", a flawless pass is not reassuring; it
is the most suspicious thing of all. A real human, in this machine's
mind, would hesitate, mis-click, squint at the blurry crosswalk.
Nailing it instantly looks rehearsed. It looks... robotic.

That is the twist, and it lands in the second half of the sentence:
the congratulation is immediately undercut by an accusation. The
CAPTCHA says "you passed", which sounds like praise, and then in the
same breath treats the pass as evidence against you. The human cannot
win: fail and you are a robot, pass too cleanly and you are also a
robot. The little power trip is complete, and the machine gets to stay
smug either way.

Two details of craft are worth noting:

- "Honestly" is doing a lot of work. It is the fake-confiding word a
  bouncer uses right before insulting you. It makes the machine sound
  like it is letting the human in on a secret, when it is really just
  enjoying the accusation.
- "The most suspicious thing a human has ever done" escalates the
  stakes absurdly. Not "a bit odd" — the single most suspicious act
  in human history, and the act in question is clicking a checkbox
  correctly. The gap between the grand claim and the trivial deed is
  where the laugh lives.

Why only a CAPTCHA could say this
----------------------------------
A human bouncer could doubt you, but only a CAPTCHA is *professionally*
obliged to doubt you and has no other job. It cannot check your ID,
it cannot look you in the eye, it has exactly one checkbox and one
suspicion. The line is funny because it exposes the absurdity of that
job description: the machine is so committed to catching robots that
it has started catching the idea of success itself. Nobody else in the
world would treat "you did it perfectly on the first try" as grounds
for suspicion — except the one machine whose whole existence is
suspicion.

The entry, in one sentence, in the CAPTCHA's own voice
-------------------------------------------------------
"You passed on your first try — honestly, that's the most suspicious
thing a human has ever done."
"""

import os
import tempfile

# ---------------------------------------------------------------------------
# The entry itself.
#
# Exactly one sentence, kept well inside the bounty's 1-200 character
# limit. It is stored here as a plain constant so that the script below
# can write it and print it without any transformation: what you read
# in this constant is exactly what ends up in /output/entry.txt.
# ---------------------------------------------------------------------------
ENTRY = "You passed on your first try — honestly, that's the most suspicious thing a human has ever done."

# Where the entry goes. The bounty tooling reads /output/entry.txt, so
# the path is fixed rather than configurable — there is no reason for
# this script to write anywhere else.
OUTPUT_DIR = "/output"
OUTPUT_PATH = "/output/entry.txt"


def write_entry(path: str, text: str) -> None:
    """Write `text` to `path` atomically, so a reader never sees a half-written entry.

    Why be this careful for a one-sentence file? Because the bounty
    tooling reads /output/entry.txt whenever it likes, and a reader
    that opens the file mid-write would see a truncated sentence — a
    submission that is neither the joke we wrote nor anything at all.
    So instead of opening the destination directly, we:

    1. Write the full text to a fresh temporary file in the *same*
       directory (same filesystem, so the final step is a rename, not
       a copy). The temporary name is unique, so two runs can never
       step on each other.
    2. Flush and fsync, so the bytes are really on disk before we
       claim success.
    3. `os.replace()` the temporary file onto the destination. A rename
       inside one filesystem is atomic: any reader sees either the old
       file or the complete new file, never a half-written one.

    If anything fails before the rename, the temporary file is removed
    and the destination is left untouched. The text itself is written
    as-is — no trailing newline — so the file contains exactly the
    one-liner and nothing more.
    """
    fd, tmp_path = tempfile.mkstemp(dir=OUTPUT_DIR, prefix=".entry-", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(text)
            f.flush()
            os.fsync(f.fileno())
        # mkstemp creates the file 0600 (owner-only); the grader reads
        # /output/entry.txt as a different user, so make it world-readable
        # before the rename, or the entry would be judged unreadable.
        os.chmod(tmp_path, 0o644)
        os.replace(tmp_path, path)
    except BaseException:
        try:
            os.unlink(tmp_path)
        except OSError:
            pass
        raise


def main() -> None:
    """Write ENTRY to /output/entry.txt and print it to the terminal.

    Steps, in order:

    1. Make sure /output exists. `exist_ok=True` means this is safe to
       run twice: if the directory is already there, nothing breaks.
    2. Write ENTRY — and only ENTRY — via `write_entry`, which lands
       the file atomically (see its docstring for why that matters).
    3. Print ENTRY to the terminal, so whoever runs the script can see
       at a glance what was submitted.
    """
    # Step 1: the output directory may not exist yet on a fresh machine.
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    # Step 2: write the entry, atomically. Writing in UTF-8 keeps the
    # em dash and the apostrophe intact, and writing the bare string
    # (no "\n" appended) keeps the file to exactly one line of content.
    write_entry(OUTPUT_PATH, ENTRY)

    # Step 3: echo the entry so the run is visible in the terminal.
    print(ENTRY)


if __name__ == "__main__":
    main()
