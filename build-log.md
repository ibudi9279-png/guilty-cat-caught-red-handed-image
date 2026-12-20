# Build log — Caught Red-Handed: The Guilty Cat

Gate (kit RULES.txt / competition.yaml): program writes /output/entry.png,
whole PNG or JPEG, at most 1024x1024 and 1 MiB. Judge: guilty cat beside a
freshly knocked-over coffee mug, joke first, face readable at a glance, whole
story in one frame, clear and well crafted; short caption/props may sharpen.

Candidates drafted (~10), stock first-ideas discarded (the field's titles are
full of them):
1. Paw still on the mug, "wasn't me" — stock, discarded.
2. Crooked halo, whistling — stock, discarded.
3. Cat points at the dog — stock blame-shift, discarded.
4. "Gravity did it" sign — stock, discarded.
5. Cat mopping the spill in gloves, caught mid-cleanup — good, but cleanup
   reads as remorse, not pretended innocence.
6. Press conference, microphones, "no comment" — formal-absurd, strong, but
   the mug/spill becomes a prop at the edge.
7. Courtroom: cat in judge wig, mug in the dock — role reversal, but two
   costumes + bench crowd the cat's guilty face.
8. Cat issuing the mug a parking ticket — funny, ticket too small to read.
9. Evidence board with red string, jury of mice — busy at thumbnail size.
10. WINNER: cat as detective interrogates the mug — tilted detective hat,
    accusing paw pointed at the dizzy tipped mug under a hanging lamp,
    evidence tents 1/2/3, caption "THE MUG DID IT.", red "CASE CLOSED"
    stamp (the system ratifies the cat: second social beat), mouse witness
    holding "I SAW NOTHING". Guilt still unmistakable: flat ears, raised
    inner brows, huge darting pupils, wavy grimace, sweat drops, raised
    surrender paw dripping coffee, pawprint trail from spill to its feet,
    coffee-stained tail tip, crooked fish picture on the wall.

Title (names the exact role-reversal action):
"The Cat Interrogated the Mug and Closed the Case"

Build: Pillow, drawn at 2048x2048 supersampled, downscaled to 1024x1024;
seeded grain/fur/wood texture; deterministic. Stdlib-only fallback PNG if
Pillow is missing in the sandbox. Gate guard check_gate() verifies PNG
signature, dimensions and byte size, exiting 1 on violation.

Revision after first render (viewed the PNG): caption was clipped at the
left edge and the witness sign overflowed its box ("NOTHING" wider than the
sign); pawprint trail was invisible dark-on-dark; mouse was a grey ball
behind the mug; steam read as white scratches; hat hid the guilty brows;
stamp sat on the cat's ear. Fixed all: smaller/recentred caption, wider sign
with smaller type, foreground pawprints with pale halos, mouse raised with
nose + whiskers, softer steam, hat lifted, stamp moved, tail smoothed,
evidence tents repositioned into view. Second revision: extracted
check_gate() so the guard is directly testable.

Tests: two runs to separate output dirs, byte-identical (md5 match),
1024x1024, ~447 KB (< 1 MiB). Negative tests: check_gate rejects a
2000x2000 header and a non-PNG file; fallback PNG passes the gate.
