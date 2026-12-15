cd ~/projects/ZenithPack; set -e
L=${TMPDIR:-/tmp/claude-1000/s/937288290536/scratchpad}/pack.log
(python3 nouvelan3d.py icones && python3 furn_update.py && python3 cles_icones.py && python3 ui_update.py && python3 bedrock_update.py) > $L 2>&1 || { tail -12 $L; exit 1; }
grep -i 'morceaux\|blocs meubles\|libres\|mcpack' $L
