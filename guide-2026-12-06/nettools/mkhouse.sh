#!/bin/bash
# Slice the kit's house engine (rules, book, search) out of program/env/server.mjs into house.mjs and add a net-eval hook.
# usage: KIT=<unpacked kit dir> ./mkhouse.sh
set -e; S=$KIT/program/env/server.mjs; cd "$(dirname "$0")"
a=$(grep -n "^// src/checkers/rules.ts" $S | cut -d: -f1); b=$(grep -n "^// src/shared/trial.ts" $S | cut -d: -f1)
sed -n "${a},$((b-1))p" $S > house.mjs
echo 'export { Position, Game, moveText, alphabetaMove, perturbationOf, BOOK, startPositionOf, ballotFits, masksOf, generate, evaluateMasks, UNPERTURBED, mFrom, mTo, mCrowns, legalOf };' >> house.mjs
python3 - <<'PY'
s = open("house.mjs").read()
a = "function evaluateMasks(black, white, kings, side, style) {\n"
s = s.replace(a, a + "  if (style.net) return style.net(black, white, kings, side, style.quiet);\n")
b = "    if (ply >= MAX_PLY || depth <= 0 && !capture) return evaluateMasks(this.black, this.white, this.kings, this.side, this.style);"
assert b in s
s = s.replace(b, "    if (ply >= MAX_PLY || depth <= 0 && !capture) { if (this.style.net) this.style.quiet = this.quiet; return evaluateMasks(this.black, this.white, this.kings, this.side, this.style); }")
open("house.mjs", "w").write(s)
PY
echo "house.mjs written"
