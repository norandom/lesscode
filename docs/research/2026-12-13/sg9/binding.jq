def line($src; $offset): $src[:$offset] | split("\n") | length;
def nodes: recurse(.inner[]?);
[.[] | select(.name=="DirectoryExists" and .loc.line==265) | nodes] as $nodes
| [$nodes[] | select(.kind=="VarDecl" and .name=="path")] as $decl
| [$nodes[] | select(.kind=="MemberExpr" and .name=="c_str")] as $use
| $decl[0] as $d | $use[0] as $u
| {declarations: ($decl|length), uses: ($use|length),
   declaration: line($src; $d.loc.offset), type: $d.type.qualType,
   dereference: ($d.inner[0].opcode=="*" and $d.inner[0].inner[0].kind=="CXXThisExpr"),
   receiver: line($src; $u.range.begin.offset),
   bound: ($d.id!=null and $u.inner[0].referencedDecl.id==$d.id)}
