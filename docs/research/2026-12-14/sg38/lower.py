"""Interpret a small Rust expression subset. Reject unsupported nodes before executing."""
from tree_sitter import Language, Parser
import tree_sitter_rust
import json
import re


class Unsupported(Exception):
    pass


def fail(node):
    raise Unsupported(f"line {node.start_point.row+1}: {node.type}: {node.text.decode()[:110]}")


def name(node):
    return node.text.decode()


def field(node, key):
    value = node.child_by_field_name(key)
    if value is None:
        fail(node)
    return value


def lower(node):
    kind = node.type
    children = node.named_children
    def sub(key):
        return lower(field(node, key))
    if kind == "block":
        return ["block", *[lower(c) for c in children if c.type != "line_comment"]]
    if kind == "expression_statement" and len(children) == 1:
        return lower(children[0])
    if kind == "let_declaration":
        pattern = field(node, "pattern")
        if pattern.type == "identifier":
            return ["set", name(pattern), sub("value")]
        if name(pattern) == "Verdict { passed, reasons }":
            return ["bind", ["passed", "reasons"], sub("value")]
    if kind == "loop_expression":
        return ["loop", sub("body")]
    if kind == "return_expression" and len(children) == 1:
        return ["return", lower(children[0])]
    if kind == "if_expression" and len(children) == 2:
        return ["if", sub("condition"), sub("consequence")]
    if kind == "assignment_expression" and field(node,"left").type == "identifier":
        return ["set", name(field(node,"left")), sub("right")]
    if kind == "reference_expression" and len(children) == 1:
        return lower(children[0])
    if kind == "match_expression":
        arms = []
        for arm in field(node,"body").named_children:
            pattern = field(arm, "pattern")
            label = name(pattern)
            if label not in ("Ok(reply)", "Err(error)", "Stop::CutOff", "Stop::Refused", "_"):
                fail(pattern)
            arms.append([label,lower(field(arm,"value"))])
        return ["match",sub("value"),arms]
    if kind == "struct_expression":
        members = {}
        for f in field(node,"body").named_children:
            if f.type == "shorthand_field_initializer":
                members[name(f)] = ["load",name(f)]
            elif f.type == "field_initializer":
                members[name(field(f,"field"))] = lower(field(f,"value"))
            else:
                fail(f)
        return ["struct", name(field(node,"name")),members]
    if kind == "closure_expression" and name(field(node,"parameters")) == "|reason: &str|":
        return ["closure",sub("body")]
    if kind == "macro_invocation" and name(node) == "vec![reason.to_owned()]":
        return ["one",["load","reason"]]
    if kind == "boolean_literal":
        return ["literal",name(node)=="true"]
    if kind == "integer_literal" and name(node).isdigit():
        return ["literal",int(name(node))]
    if kind == "identifier":
        return ["load",name(node)]
    if kind == "scoped_identifier" and name(node) in ("Stop::Complete","Stop::Refused","Stop::CutOff"):
        return ["literal",{"Stop::Complete":"complete","Stop::Refused":"refused","Stop::CutOff":"cut_off"}[name(node)]]
    if kind == "field_expression":
        return ["get",sub("value"),name(field(node,"field"))]
    if kind == "index_expression" and len(children)==2:
        return ["index",lower(children[0]),lower(children[1])]
    if kind == "unary_expression" and node.children[0].type=="!":
        return ["not",lower(children[0])]
    if kind == "binary_expression":
        operator = name(field(node,"operator"))
        if operator not in ("-",">","==","!=","&&","||"):
            fail(node)
        return ["binary",operator,sub("left"),sub("right")]
    if kind == "call_expression":
        fun = field(node,"function")
        args = [lower(arg) for arg in field(node,"arguments").named_children]
        if fun.type=="field_expression":
            method = name(field(fun,"field"))
            if method not in ("clone","push","len","last","unwrap","trim","is_empty"):
                fail(node)
            return ["call",method,lower(field(fun,"value")),*args]
        if name(fun) in ("Vec::new","repair_request","call","check","unjudged"):
            return ["call",name(fun),*args]
    fail(node)


def parse(source):
    tree = Parser(Language(tree_sitter_rust.language())).parse(source)
    item = tree.root_node.named_children[-1]
    if tree.root_node.has_error or item.type!="function_item" or name(field(item,"name"))!="with_repairs":
        fail(item)
    body = field(item,"body")
    return source[:body.start_byte], lower(body)


def effects(ir):
    """Preserve the order and nesting of calls, writes, branches and exits."""
    if isinstance(ir,dict):
        return [v for node in ir.values() for v in effects(node)]
    if not isinstance(ir,list) or not ir:
        return []
    op = ir[0]
    nested = [v for node in ir for v in effects(node)]
    if op in ("if","match","loop","return"):
        return [[op,nested]]
    if op=="call" and ir[1] in ("push","check","call","repair_request","unjudged"):
        return [[ir[1],nested]]
    return nested


class End(Exception):
    pass


def predict(ir, word):
    events = [("blue","complete"),("red","complete"),("short","cut_off"),("no","refused"),
              None,(" ","complete"),("violet",{"other":"filter"})]
    requests, judges = [], []
    env = dict(request=dict(purpose="test", system="pick", user="color", max_output_tokens=80,
                            temperature=None, structure=None), repairs=len(word)-1,
               CUT_OFF="the reply was cut off before it was complete", REFUSED="the request was refused")

    def invoke(method,args):
        if method=="Vec::new":
            return []
        x = args[0]
        if method in ("clone","unwrap"):
            return x
        if method=="push":
            x.append(args[1])
            return
        if method=="len":
            return len(x)
        if method=="last":
            return x[-1]
        if method=="trim":
            return x.strip()
        if method=="is_empty":
            return not x
        if method=="call":
            i = len(requests)
            requests.append(x.copy())
            item = events[word[i]]
            if item is None:
                return ("Err(error)","configuration: offline")
            text,stop = item
            sent = dict(host="local",model="script",max_output_tokens=80,temperature=None,reasoning_level=None)
            return ("Ok(reply)",dict(text=text,stop=stop,input_tokens=10+i,output_tokens=31+i,
                                     reasoning_tokens=None,cached_input_tokens=None,structured=None,
                                     seconds=0.0,waits=[],sent=sent))
        if method=="check":
            judges.append(x)
            passed = x["text"]=="blue"
            return dict(passed=passed,reasons=[] if passed else ["wrong","retry"])
        if method=="unjudged":
            env["reason"]=x
            return evaluate(env["unjudged"])
        if method=="repair_request":
            text = x["user"]+"\n\nA previous answer to this request was rejected.\n\nThe rejected answer:\n"
            text += args[1]+"\n\nWhy it was rejected:\n- "+"\n- ".join(args[2])+"\n\nWrite the corrected answer."
            return dict(x,user=text)
        raise Unsupported(method)

    def evaluate(expr):
        op,*args = expr
        if op=="block":
            for stmt in args:
                evaluate(stmt)
        elif op=="loop":
            for _ in word:
                evaluate(args[0])
            raise Unsupported("loop exceeded declared history")
        elif op=="return":
            raise End(evaluate(args[0]))
        elif op=="set":
            env[args[0]]=evaluate(args[1])
        elif op=="bind":
            obj=evaluate(args[1])
            env.update({k:obj[k] for k in args[0]})
        elif op=="if":
            if evaluate(args[0]):
                evaluate(args[1])
        elif op=="match":
            value=evaluate(args[0])
            for label,arm in args[1]:
                if isinstance(value,tuple) and label==value[0]:
                    env[label.split("(")[1][:-1]]=value[1]
                    return evaluate(arm)
                if label=="_" or (label=="Stop::CutOff" and value=="cut_off") or (label=="Stop::Refused" and value=="refused"):
                    return evaluate(arm)
            raise Unsupported("uncovered match")
        elif op=="struct":
            return dict(tag=args[0],**{k:evaluate(v) for k,v in args[1].items()})
        elif op=="closure":
            return args[0]
        elif op=="one":
            return [evaluate(args[0])]
        elif op=="literal":
            return args[0]
        elif op=="load":
            return env[args[0]]
        elif op=="get":
            return evaluate(args[0])[args[1]]
        elif op=="index":
            return evaluate(args[0])[evaluate(args[1])]
        elif op=="not":
            return not evaluate(args[0])
        elif op=="call":
            return invoke(args[0],[evaluate(x) for x in args[1:]])
        elif op=="binary":
            operator,left,right=args
            a=evaluate(left)
            if operator=="&&":
                return a and evaluate(right)
            if operator=="||":
                return a or evaluate(right)
            b=evaluate(right)
            if operator=="-":
                return a-b
            if operator==">":
                return a>b
            return (a==b) == (operator=="==")
        else:
            raise Unsupported(op)

    try:
        evaluate(ir)
    except End as end:
        obj=end.args[0]
        tag,key={"Outcome::Accepted":("accepted","reply"),"Outcome::Rejected":("rejected","last"),
                 "Outcome::Failed":("failed","error")}[obj["tag"]]
        rows=[[a[k] for k in ("passed","reasons","stop","input_tokens","output_tokens")] for a in obj["attempts"]]
        return [requests,judges,rows,tag,obj[key]]
    raise Unsupported("missing outcome")
