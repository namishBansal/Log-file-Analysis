#!/bin/bash

log_file=$1
# template=$2

awk '
{
    if($0 !~ /^[0-9]{2}-[0-9]{2}[[:space:]]+[0-9]{2}:[0-9]{2}:[0-9]{2}\.[0-9]{3}[[:space:]]+[0-9]+[[:space:]]+[0-9]+[[:space:]]+[A-Z][[:space:]]+.+$/)
    {
        print "Invalid line at:", NR
        print "Line:", $0
        exit 2
    }
}
' "$log_file"

if [ $? -eq 2 ]; then
    exit 2
fi

output="outputs/android.csv"

echo "LineId,Date,Time,Pid,Tid,Level,Component,Content" > "$output"

awk '
BEGIN{
    FS="[[:space:]]+"
    OFS=","
}
{
    lineid = NR
    date = $1
    time = $2
    pid = $3
    tid = $4
    level = $5
    component = $6
    # start = index($0, $7)
    # content = substr($0, start)
    content = $7

    for (i=8; i<=NF; i++) {
    content = content " " $i
    }

    gsub(/"/, "\"\"", content)

    print lineid, date, time, pid, tid, level, component, "\"" content "\""
}
' "$log_file" >> "$output"


