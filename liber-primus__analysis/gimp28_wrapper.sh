#!/bin/bash
# GIMP 2.8.10 / G'MIC 1.5.7.1 from the unpacked Ubuntu 14.04 packages, own settings folder
export LD_LIBRARY_PATH=$SCRATCH/libs28 GIMP2_PLUGINDIR=$SCRATCH/g28/usr/lib/gimp/2.0 GIMP2_DATADIR=$SCRATCH/g28/usr/share/gimp/2.0 GIMP2_SYSCONFDIR=$SCRATCH/g28/etc/gimp/2.0 GIMP2_LOCALEDIR=$SCRATCH/g28/usr/share/locale GIMP2_DIRECTORY=${GD:-$SCRATCH/gcfg} BABL_PATH=$SCRATCH/g28/usr/lib/x86_64-linux-gnu/babl-0.1 GEGL_PATH=$SCRATCH/g28/usr/lib/x86_64-linux-gnu/gegl-0.2
p=$1; shift; exec $SCRATCH/g28/usr/bin/$p "$@"
