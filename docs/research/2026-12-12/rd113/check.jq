# Input links.jsonl, with RD5 supplied as $prior.
def outputs($repo): map(select(.[0] == $repo));
def hit($name): map(select(.[3] == $name));
def exact($target; $export; $lines):
    all(.[]; .[4] == {definition:$target,export:$export,imports:$lines});
($prior | map(select(.[0]!="controls" and .[7]=="unresolved")|.[0:4])) as $inputs |
(.[0:17] | map(select(.[0]!="extra")|.[0:4]) == $inputs) and
(outputs("click") | length==5 and exact(["click/utils.py",404,"format_filename"];
  ["click/__init__.py",[69]]; [9,10])) and
(outputs("extra") | length==1 and exact(["click/utils.py",219,"echo"];
  ["click/__init__.py",[68]]; [9,10])) and
(outputs("werkzeug") | (hit("wsgi.get_host") | length==6 and
  exact(["werkzeug/wsgi.py",86,"get_host"];null;[10])) and
  (hit("_sansio_utils.get_host") | length==1 and
  exact(["werkzeug/sansio/utils.py",49,"get_host"];null;[10])) and
  (map(select(.[4]==null))|length==4)) and
(.[17][1].definition==["pkg/utils.py",1,"f"]) and
(.[18:26]|length==8 and all(.[]; .[1]==null)) and
(.[26]==["duplicate_root",false])
