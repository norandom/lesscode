def fix(l,text):
    if l=='js':
        i=text.index(b'const node = new Node(value);')
        j=text.index(b'this.#size++;',i)
        return text[:i]+text[i:j].replace(b'node',b'item')+text[j:]
    if l=='ts':
        i=text.index(b'const el = this.list.first();')
        j=text.index(b'return el;',i)+10
        return text[:i]+text[i:j].replace(b'const el =',b'const front =').replace(b'return el;',b'return front;')+text[j:]
    if l=='py':return text.replace(b'max(self._index + count, 0)',b'max(0, self._index + count)',1)
    if l=='java':
        i=text.index(b'public boolean add(final E element)')
        return text[:i]+text[i:].replace(b'null == element',b'element == null',1)
    assert l=='rs'
    i=text.index(b"pub fn try_push_str<'a>")
    return text[:i]+text[i:].replace(b's.len() > self.capacity() - self.len()',b'self.capacity() - self.len() < s.len()',1)
