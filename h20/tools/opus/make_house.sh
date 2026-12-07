#!/usr/bin/env bash
# Builds house.mjs (importable house engine) and server_seeded.mjs (env with optional HOUSE_TRIAL_SEED)
# from the kit's sealed env bundle. Run from the directory that holds the extracted kit.
# usage: tools/opus/make_house.sh <kit dir> <out dir>
set -euo pipefail
S="$1/program/env/server.mjs"; O="$2"; mkdir -p "$O"
L=$(grep -n "^start().catch" "$S" | cut -d: -f1)
head -n $((L-1)) "$S" > "$O/house.mjs"
echo 'export { Game, Position, moveText, alphabetaMove, BOOK, startPositionOf, ballotFits, perturbationOf, UNPERTURBED, Stream, houseKeyOf, houseOf, houseMove, LADDER, ODDS, Gauntlet, parseGauntletFile };' >> "$O/house.mjs"
sed 's/const houseTrialSeed = isPractice(file) ? randomBytes(HOUSE_TRIAL_SEED_BYTES).toString("hex") : null;/const houseTrialSeed = isPractice(file) ? (process.env.HOUSE_TRIAL_SEED || randomBytes(HOUSE_TRIAL_SEED_BYTES).toString("hex")) : null;/' "$S" > "$O/server_seeded.mjs"
node -e "import('$O/house.mjs').then(h=>console.log('house.mjs OK, ballots', h.BOOK.length))"
