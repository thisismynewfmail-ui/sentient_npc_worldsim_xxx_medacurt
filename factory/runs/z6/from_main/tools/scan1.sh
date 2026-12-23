#!/bin/bash
O=/tmp/claude-0/s/700943689241/scratchpad/factory/out/z6
export PYTHONDONTWRITEBYTECODE=1
python3 -B $O/scratch/stages.py
exec python3 -B $O/scratch/scan.py small,medium,large \
  "WRSC/CLGN" "SCWR/GNCL" "WCSR/GLCN" "CRWS/LNGC" "WRCS/GNLC" "SRCW/GLNC" "CRSW/NLGC" "WCRS/CNGL" "SCRW/CLGN" "RCSW/GNCL" \
  "SRWC/CNGL;sanguine=over;recovery=arcade;coil=narrow;loom=over;sleep=over" "SRWC/CNGL;sanguine=ends;warm=south;crown=over;galley=over" \
  "SRWC/CNGL;warm=north;wing=over;keepers=paddock;gallery=north" "SRWC/CNGL;meander={2:315,3:315}" "SRWC/CNGL;meander={2:225,3:225}" "SRWC/CNGL;meander={2:135,3:135}" \
  "SRWC/CNGL;quads={'mill_hall':1,'gut_annex':3}" "SRWC/CNGL;quads={'mill_hall':3,'quarters_d3':1}" "SRWC/CNGL;quads={'gut_annex':2,'quarters_d3':2}" "SRWC/CNGL;quads={'mill_hall':3,'quarters_d3':2,'gut_annex':3}"
