#!/bin/bash

input_file="uploads/file.log"

awk '
{
    if($0 !~ /\[[A-Z][a-z][a-z] [A-Z][a-z][a-z] [0-3][0-9] [0-2][0-9]:[0-5][0-9]:[0-5][0-9] [0-9][0-9][0-9][0-9]\] \[(error|notice)\] .+$/)
    {   
        print NR
        exit 1
    }
} 
' "$input_file"

if [ $? -eq 1 ]; then
    exit 1
fi

mkdir -p outputs
cd outputs
touch file.csv
cd ..
output_file="outputs/file.csv"


echo "LineId, Time, Level, Content, EventId, EventTemplate" > "$output_file"

awk '
BEGIN{
    FS="] "
    OFS=","
}
{
    id=NR
    timestamp=substr($1,2)
    level=substr($2,2)
    content=$3
    eventid=""
    template=""

    if (content ~ /^jk2_init\(\) Found child .+ in scoreboard slot .+$/)
    {
        eventid="E1"
        template="jk2_init() Found child <*> in scoreboard slot <*>"
    }
    else if (content ~ /^workerEnv.init\(\) ok .+$/)
    {
        eventid="E2"
        template="workerEnv.init() ok <*>"
    }
    else if (content ~ /^mod_jk child workerEnv in error state .+$/)
    {
        eventid="E3"
        template="mod_jk child workerEnv in error state <*>"
    }
    else if (content ~ /^\[client .+$/ && $4 ~ /^Directory index forbidden by rule: .+$/)
    {
        eventid="E4"
        template="[client <*>] Directory index forbidden by rule: <*>"
        $3 = $3 "] " $4;
        $4 = "";
        content = $3;
    }
    else if (content ~ /^jk2_init\(\) Can'\''t find child .+ in scoreboard/)
    {
        eventid="E5"
        template="jk2_init() Can'\''t find child <*> in scoreboard"
    }
    else if (content ~ /^mod_jk child init .+ .+$/)
    {
        eventid="E6"
        template="mod_jk child init <*> <*>"
    }
    
    content = substr($3,1,length($3)-1)
    print id, timestamp, level, content, eventid, template

}
' "$input_file" >> "$output_file"
