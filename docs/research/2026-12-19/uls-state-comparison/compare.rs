//! Standalone equal-error replay. Labels, expected values and source language stay in the harness.
use std::io::{self,BufRead};

#[derive(Debug,PartialEq,Eq)]
enum Event<'a> {
    Before(&'a str),
    Error(&'a str),
    Read(&'a str),
}
use Event::*;

fn decode(row:&str)->Option<Event<'_>>{
    let (label,value)=row.split_once(' ')?;
    if value.is_empty(){return None}
    match label {
        "before"|"start"=>Some(Before(value)),
        "after"|"cursor"=>Some(Read(value)),
        error if error.ends_with("Error") || error.ends_with("Exception:") || error=="BadSignature"=>Some(Error(row)),
        _=>None,
    }
}

fn events(row:&str)->Option<Vec<Event<'_>>> {
    row.split('|').map(|s|{
        if s.starts_with("Err(")&&s.ends_with(')'){Some(Error(s))}else{decode(s)}
    }).collect()
}

fn compare(reference:&str,plain:&str,observed:&str,resolved:bool)->(&'static str,&'static str){
    let gap=if resolved{"clear"}else{"unresolved"};
    if plain!=observed{return ("incomplete","mismatch")}
    let (Some(a),Some(b))=(events(reference),events(observed)) else {
        return ("incomplete","invalid")
    };
    let ([Before(x),Error(e),Read(s)],[Before(y),Error(f),Read(t)])=(a.as_slice(),b.as_slice()) else{
        return ("incomplete","order")
    };
    if x!=y{return ("incomplete","prior")}
    if e!=f{return ("error_difference",gap)}
    if s!=t{return ("state_difference",gap)}
    if resolved{("equal",gap)}else{("incomplete",gap)}
}

fn main(){
    for line in io::stdin().lock().lines(){
        let line=line.unwrap();
        let fields:Vec<_>=line.split('\t').collect();
        let [a,b,c,provider]=fields.as_slice() else{panic!("case")};
        let (decision,gap)=compare(a,b,c,*provider=="known");
        println!("{decision}\t{gap}");
    }
}
