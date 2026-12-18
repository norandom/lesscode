test('undefined occupancy', t => {
	const empty = new Queue();
	const occupied = new Queue();
	t.is(empty.peek(), undefined);
	t.is(occupied.peek(), undefined);
	t.is(empty.size, 0);
	t.deepEqual([...empty], []);
	occupied.enqueue(undefined);
	t.is(occupied.peek(), undefined);
	t.is(occupied.size, 1);
	t.deepEqual([...occupied], [undefined]);
});
