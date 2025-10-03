#!/bin/bash

log_file=$1

awk '
{
    if ($0 !~ /^[0-9]{4}-[0-9][0-9]-[0-9][0-9][[:space:]]+[0-9][0-9]:[0-9][0-9]:[0-9][0-9],[[:space:]]+[A-Za-z]+[[:space:]]+[A-Z]{3}[[:space:]]+.+$/)
    {
        exit 1
    }
}
' "$log_file"

if [ $? -eq 1 ]; then
    exit 1
fi

output="outputs/sys.csv"

echo "LineId,Date,Time,Level,Component,Content" > "$output"

awk '
BEGIN{
    FS="[[:space:]]+"
    OFS=","
}
{
    lineid = NR
    date = $1
    time = $2
    gsub(/,$/, "", time)  # Remove trailing comma after time
    level = $3
    component = $4
    content = $5

    for (i=6; i<=NF; i++) {
    content = content " " $i
    }

    gsub(/"/, "\"\"", content)

    print lineid, date, time, level, component, "\"" content "\""
}
' "$log_file" >> "$output"
