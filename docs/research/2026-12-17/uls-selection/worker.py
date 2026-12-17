def same_stop(current, previous, path):
    workers = current["workers"]
    assert [w["worker"] for w in workers] == [1, 2]
    expected, files = previous["void"], set()
    for w in workers:
        stem = f'first-run-w{w["worker"]}-'
        n = 2 if w.get("retried") else 1
        assert w["mutants_run"] == 0 and stem + str(n) + ".log" in w["stopped"]
        expected = expected.replace(stem + "2.log", stem + str(n) + ".log")
        for i in range(1, n + 1):
            p = path / (stem + str(i) + ".log")
            files.add(p)
            assert "test_bad_stream_is_consumed - assert 0 == 3" in p.read_text()
            assert "1 failed, 41 passed" in p.read_text()
    assert len(files) >= 3 and files == set(path.glob("first-run-*.log"))
    assert current["void"] == expected
