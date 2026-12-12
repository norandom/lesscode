def role($kind): [.evidence[] | select(.[0] == $kind)];
def sites($kind): role($kind) | map(.[1:3]) | sort;
all(.[]; .files == 65 and .complete == false) and
(.[0] |
    sites("incoming") == [["flask/app.py",326],["flask/blueprints.py",100],["tests/test_helpers.py",96]]
    and sites("other or unknown") == [["flask/helpers.py",572]]
    and (role("outgoing") | any(.[2]==573 and .[3]=="_prepare_send_file_kwargs" and .[4]!=null))
    and (role("export?") | any(.[1]=="flask/__init__.py" and .[2]==[24]))
    and (sites("test lead") | contains([["tests/test_helpers.py",49],["tests/test_blueprints.py",239]]))) and
(.[1] |
    sites("incoming") == [["flask/app.py",628],["flask/cli.py",369],["flask/cli.py",981],
                         ["flask/sansio/app.py",495],["tests/test_helpers.py",346]]
    and (role("assignment") | any(.[2]==628 and .[3]=="self.debug"))
    and (role("field mention") | map(select(.[1]=="flask/app.py" and .[3]=="self.debug")|.[2])
         | contains([653,654]))
    and (role("receiver unknown") | any(.[1]=="tests/test_cli.py" and .[2]==378 and .[3]=="current_app.debug")))
