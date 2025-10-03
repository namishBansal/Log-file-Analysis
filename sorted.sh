#!/bin/bash

temp_file="temporary/temp_s.txt"
source "$temp_file"

# variables -> col, order (0 means asc and 1 means des)

input_file="temporary/copy.csv"
output_file="temporary/sorted.csv"

# Extract header
head -n 1 "$input_file" > "$output_file"

if [[ "$col" == "1" ]]; then 
    if [[ "$order" == "1" ]]; then
        tail -n +2 "$input_file" | sort -t ',' -k1n >> "$output_file"
    elif [[ "$order" == "0" ]]; then
        tail -n +2 "$input_file" | sort -t ',' -k1nr >> "$output_file"
    fi
else :
    if [[ "$order" == "1" ]]; then
        tail -n +2 "$input_file" | sort -t ',' -k"$col"  -k1,1n>> "$output_file"
    elif [[ "$order" == "0" ]]; then
        tail -n +2 "$input_file" | sort -t ',' -k"$col"r  -k1,1n>> "$output_file"
    fi
fi
# Replace original with sorted
mv "$output_file" "$input_file"