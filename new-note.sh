#!/usr/bin/env bash
# Create the next Statistics Note from the template.
# Usage: ./new-note.sh "Title of the note" "Collins GS, Riley RD" "Topic one, Topic two"
set -euo pipefail
title="${1:?Usage: ./new-note.sh \"Title\" \"Authors\" \"Topic one, Topic two\"}"
authors="${2:?Provide authors, e.g. \"Collins GS, Riley RD\"}"
topics="${3:-}"

last=$(grep -h '^no:' notes/*.qmd | sed 's/no: *//' | sort -n | tail -1)
next=$((last + 1))
file=$(printf "notes/note-%03d.qmd" "$next")

# turn "A, B" into ["A", "B"]
cats=$(echo "$topics" | awk -F',' '{o="";for(i=1;i<=NF;i++){gsub(/^ +| +$/,"",$i);if($i!="")o=o (o?", ":"") "\"" $i "\""}print o}')

cat > "$file" <<NOTE
---
title: "${title//\"/\\\"}"
no: $next
by: "$authors"
year: $(date +%Y)
series: restarted
categories: [$cats]
description: ""
# Add these once the note has a BMJ reference or DOI:
# volume: ""
# page: ""
# doi: ""
---

Write the note here in Markdown.
NOTE
echo "Created $file"
