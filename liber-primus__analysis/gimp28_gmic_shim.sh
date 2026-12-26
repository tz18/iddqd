#!/bin/bash
a=(); for x in "$@"; do case "$x" in smooth|round|unsharp|c|o|blur) a+=("-$x");; *) a+=("$x");; esac; done
exec $SCRATCH/g28.sh gmic "${a[@]}"
