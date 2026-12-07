# packed/

The shipped build `v3_sp51.mv3.pv2.py` (4,072 B, the file that is submitted
as `main.py`) is NOT in this folder: it embeds a compressed payload written
in latin-1, so it is not valid UTF-8 and GitHub's file-upload API rejects it.

Nothing is lost — rebuild it exactly from the files here:

    python3 ../../pipeline/minify_v3.py ../v3_sp51.py v3_sp51.mv3.py
    python3 ../../pipeline/pack_v2.py v3_sp51.mv3.py v3_sp51.mv3.pv2.py

Expected result: 4,072 B, `MOVES_HASH=933d19e504a2`, `TOP_MAIN_OK`.
Verify with `../../pipeline/verify.py` (see `../README.md`).
