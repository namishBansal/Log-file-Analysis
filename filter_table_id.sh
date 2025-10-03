#!/bin/bash

temp_file="temporary/temp_e.txt"
source "$temp_file"

input_file="temporary/fcopy.csv"
output_file="temporary/sorted.csv"

# Extract header
head -n 1 "$input_file" > "$output_file"

for i in {1..6}; do
    var="E$i"
    val="${!var}"
    if [[ "$val" != "None" ]]; then
        tail -n +2 "$input_file" | awk -F',' -v id="$val" '$5 == id' >> "$output_file"
    fi
done

# Replace original with sorted
mv "$output_file" "$input_file"