#!/bin/bash

input_file="temporary/copy.csv"
cd outputs
touch filter_c.csv
cd ..
output_file="outputs/filter_c.csv"
temp_file="temporary/temp.txt"

# taking input of starting and ending timestamps
source "$temp_file"

# PURPOSE OF THIS SCRIPT: find all lines where $2 i.e. date lies between start and end and print those in the output file

echo "LineId, Time, Level, Content, EventId, EventTemplate" > "$output_file"

awk -v start="$start" -v end="$end" '
BEGIN {
    FS = ",";
    OFS = ",";
    valid = 0;
}
{

        if ($2 >= start && $2 <= end)
        {
            valid += 1;
            $1 = valid;
            print $0;
            
        }


}
' "$input_file"  >> "$output_file"