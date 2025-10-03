#!/bin/bash

temp_file="temporary/temp_f.txt"
source "$temp_file"

input_file="temporary/fcopy.csv"
output_file="temporary/sorted.csv"

# Extract header
head -n 1 "$input_file" > "$output_file"

tail -n +2 "$input_file" | awk -F',' -v level="$level" '
    $3 == level
' >> "$output_file"

# Replace original with sorted
mv "$output_file" "$input_file"