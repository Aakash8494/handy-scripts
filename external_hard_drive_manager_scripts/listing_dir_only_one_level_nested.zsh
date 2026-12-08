find . -mindepth 1 -maxdepth 2 -type d \( -depth 1 -o -path './_*/*' \) | sort
