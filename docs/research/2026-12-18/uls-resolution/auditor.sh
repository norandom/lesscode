set -eu
cp "$K"/{resume,controls,evidence}.py "$W/kit/"
cp "$K/WindowTest.java" "$W/kit/"
# Apply the original archive, mutation, history and crossing checks to all five.
sed -e '1i from evidence import verify_binding' \
    -e "s/,rs='observer collision'//" \
    -e '/^    if l==.java.:$/,/^    else:$/d' \
    -e '/^        f=read(d.*frozen/,/^        keys+=/s/^    //' \
    -e '/^    if l!=.java.:$/c\    verify_binding(l,x,a,d,state,src,original,op,test,rc,output,value,fault)' \
    -e '/^        print(.*variants/,/^        native(l,d/s/^    //' \
    "$J/audit.py" > "$W/kit/audit.py"
