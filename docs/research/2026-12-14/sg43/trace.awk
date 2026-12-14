# Encode only after checking the whole observer protocol, including input order.
BEGIN {
    FS = "\t"
    result["false"]=0; result["true"]=1; result["closed"]=2
    result["oak"]=3; result["elm"]=4; result["throws:NoSuchElementException"]=5
}
NR == FNR { word[FNR]=$0; next }
NF != 4 { exit 1 }
$2 == "start" {
    if (i && j != size) exit 1
    if (i) print h
    if ($1 != word[++i] || $3 != "start" || $4 != "0") exit 1
    size = ($1 == "root" ? 0 : split($1, events, ","))
    j=0; h=0
    next
}
{
    if ($1 != word[i] || $2 != events[++j] || !($3 in result) || $4 !~ /^[012]$/) exit 1
    h = h*32 + result[$3]*4 + $4
}
END {
    if (i != 121 || j != size) exit 1
    print h
}
