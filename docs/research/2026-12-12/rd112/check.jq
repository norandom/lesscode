# jq -es --slurpfile prior ../rd111/results.json --slurpfile linked ../rd111/linked.jsonl -f check.jq sites.jsonl
def path: sub("^src/"; "");
def key: [.[1]|path] + [.[2], ([.[4],.[5]]|map(select(. != null))|join(".")), .[6]];
def oracle: [.[0]|path] + [.[3],.[1],.[2]];
($prior[0] | map(.callers[]) + $linked[0][1] | map(oracle) | sort) as $wanted |
{"click":"click/utils.py:12589","itsdangerous":"itsdangerous/encoding.py:548",
 "werkzeug":"werkzeug/sansio/utils.py:1224"} as $targets |
map(select(.[0] != "controls" and .[3] != "self.ui_filename")) as $calls |
($calls | map(select(key as $k | any($wanted[]; . == $k)))) as $positive |
($calls - $positive) as $other |
if ($positive|map(key)|sort) != $wanted or ($wanted|length)!=22 or
   ($other|map(key)|sort) != ($prior[0][2].other_spellings|map(oracle)|sort) or
   any($other[]; .[7] != "unresolved") or
   any($positive[]; .[7] != "unresolved" and (.[7]|path) != $targets[.[0]]) or
   (map(select(.[0]=="controls") | [.[1],.[7]]) | sort) !=
     [["direct.py","helper.py:0"],["duplicate.py","unresolved"],["shadow.py","unresolved"]] or
   (map(select(.[3]=="self.ui_filename") | [.[2],.[5],.[7]]) | sort) !=
     [[273,"__init__","write"],[278,"format_message","possible read"]]
then error("site, target or control mismatch")
else $positive | group_by(.[0]) | map({repo:.[0][0], sites:length,
     resolved:map(select(.[7]!="unresolved"))|length,
     unresolved:map(select(.[7]=="unresolved") | .[2])})
end
