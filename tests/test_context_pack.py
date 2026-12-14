import pytest

from morsm import bench, context_pack as cp, evaluate


@pytest.mark.parametrize("slug", sorted(bench.BY_SLUG))
def test_pack_size_follows_targets_and_is_unique(slug):
    text, m = cp.build_pack(slug, 6000, 25000, 25, seed=7)
    assert m["all_entries_unique"]
    assert abs(m["x1"]["est_tokens"] - 6000) / 6000 < 0.03
    assert abs(m["z1"]["est_tokens"] - 25000) / 25000 < 0.03
    assert abs(m["z2"]["observed_pct"] - 25) < 3
    assert m["history_kind"] == "reconstructed"


def test_z1_size_is_independent_of_z2():
    sizes = [cp.build_pack("stockmanager", 2000, 25000, z2, seed=3)[1]["z1"]["est_tokens"] for z2 in (0, 25, 50)]
    assert max(sizes) - min(sizes) < 0.03 * 25000
    _, m0 = cp.build_pack("stockmanager", 2000, 25000, 0, seed=3)
    _, m50 = cp.build_pack("stockmanager", 2000, 25000, 50, seed=3)
    assert m0["z2"]["irrelevant_entries"] == 0 and m50["z2"]["irrelevant_entries"] > 0


def test_deterministic_and_seed_sensitive():
    a, ma = cp.build_pack("taskmanager", 2000, 5000, 25, seed=11)
    b, mb = cp.build_pack("taskmanager", 2000, 5000, 25, seed=11)
    c, _ = cp.build_pack("taskmanager", 2000, 5000, 25, seed=12)
    assert a == b and ma["sha256"] == mb["sha256"] and a != c


def test_x1_and_z1_relevant_entries_are_disjoint():
    _, m = cp.build_pack("dataanalyzer", 10000, 45000, 0, seed=5)
    assert len(m["entry_ids"]) == len(set(m["entry_ids"]))


def test_pack_never_leaks_operations_or_test_labels():
    forbidden = ["oráculo", "independente", "caso de teste"]
    for slug in bench.BY_SLUG:
        ops = list(evaluate.load_suite(slug).OPS)
        text, _ = cp.build_pack(slug, 10000, 45000, 50, seed=1)
        assert cp.leaks(text, ops + forbidden) == []
        assert not any(w in text for w in ("G01", "R01-"))


def test_irrelevant_entries_have_no_project_vocabulary():
    text, _ = cp.build_pack("stockmanager", 0, 20000, 100, seed=2)
    for w in ("estoque", "produto", "saldo"):
        assert w not in text.lower()


def test_zero_targets_give_empty_pack():
    text, m = cp.build_pack("stockmanager", 0, 0, 0, seed=1)
    assert text == "" and m["n_entries"] == 0
