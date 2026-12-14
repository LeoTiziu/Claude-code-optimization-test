"""Testes independentes CONGELADOS do DataAnalyzer. Nome: test_R<k>_[C_]... (C = crítico)."""
import math

import pytest

from dataanalyzer import (DataError, Table, clean, describe, drop_missing, fill_missing, group_by, load_csv,
                          missing_report, outliers_iqr, summary_csv, to_csv)

SCHEMA = {"id": "int", "region": "str", "sales": "float"}
CSV = "id,region,sales,extra\n1,North,10.5,x\n2,South,,y\n3, North ,7,z\n4,South,2.5,w\n"


def code(c):
    return _Code(c)


class _Code:
    def __init__(self, c):
        self.c = c

    def __enter__(self):
        return self

    def __exit__(self, et, ev, tb):
        assert et is DataError, f"esperava DataError({self.c}), obteve {et}"
        assert ev.code == self.c, f"código {ev.code} != {self.c}"
        return True


def t0():
    return load_csv(CSV, SCHEMA)


# R1 importação
def test_R1_loads_rows_with_types():
    t = t0()
    assert t.columns == ["id", "region", "sales"]
    assert t.rows[0] == {"id": 1, "region": "North", "sales": 10.5}
    assert isinstance(t.rows[2]["sales"], float)


def test_R1_extra_columns_are_ignored():
    assert "extra" not in t0().rows[0]


def test_R1_strings_are_trimmed_and_empty_is_missing():
    t = t0()
    assert t.rows[2]["region"] == "North"
    assert t.rows[1]["sales"] is None


def test_R1_quoted_fields_with_commas():
    t = load_csv('id,region,sales\n1,"North, East",3\n', SCHEMA)
    assert t.rows[0]["region"] == "North, East"


def test_R1_blank_lines_are_skipped():
    assert len(load_csv("id,region,sales\n1,N,1\n\n2,S,2\n", SCHEMA).rows) == 2


def test_R1_empty_input():
    with code("EMPTY_INPUT"):
        load_csv("", SCHEMA)


def test_R1_header_only_gives_empty_table():
    assert load_csv("id,region,sales\n", SCHEMA).rows == []


# R2 validação de colunas
def test_R2_C_missing_required_column():
    with code("MISSING_COLUMN"):
        load_csv("id,region\n1,N\n", SCHEMA)


def test_R2_C_invalid_number_reports_error():
    with code("INVALID_VALUE"):
        load_csv("id,region,sales\n1,N,abc\n", SCHEMA)


def test_R2_C_invalid_int():
    with code("INVALID_VALUE"):
        load_csv("id,region,sales\n1.5,N,1\n", SCHEMA)


def test_R2_non_finite_rejected():
    with code("INVALID_VALUE"):
        load_csv("id,region,sales\n1,N,inf\n", SCHEMA)


def test_R2_duplicate_header():
    with code("DUPLICATE_COLUMN"):
        load_csv("id,id,region,sales\n1,1,N,2\n", SCHEMA)


def test_R2_malformed_row_length():
    with code("MALFORMED_ROW"):
        load_csv("id,region,sales\n1,N\n", SCHEMA)


def test_R2_invalid_schema_type():
    with code("INVALID_SCHEMA"):
        load_csv("id\n1\n", {"id": "decimal"})


# R3 dados ausentes
def test_R3_C_missing_report():
    assert missing_report(t0()) == {"id": 0, "region": 0, "sales": 1}


def test_R3_C_fill_mean():
    t = fill_missing(t0(), {"sales": ("mean",)})
    assert t.rows[1]["sales"] == pytest.approx((10.5 + 7 + 2.5) / 3)


def test_R3_fill_median_and_constant():
    t = fill_missing(t0(), {"sales": ("median",)})
    assert t.rows[1]["sales"] == pytest.approx(7.0)
    t2 = fill_missing(load_csv("id,region,sales\n1,,1\n", SCHEMA), {"region": ("constant", "UNKNOWN")})
    assert t2.rows[0]["region"] == "UNKNOWN"


def test_R3_C_fill_does_not_mutate_input():
    t = t0()
    fill_missing(t, {"sales": ("mean",)})
    assert t.rows[1]["sales"] is None


def test_R3_drop_missing_all_and_subset():
    t = load_csv("id,region,sales\n1,,1\n2,S,\n3,N,3\n", SCHEMA)
    assert [r["id"] for r in drop_missing(t).rows] == [3]
    assert [r["id"] for r in drop_missing(t, ["sales"]).rows] == [1, 3]


def test_R3_invalid_strategy_and_no_data():
    with code("INVALID_STRATEGY"):
        fill_missing(t0(), {"sales": ("mode",)})
    with code("NO_DATA"):
        fill_missing(load_csv("id,region,sales\n1,N,\n", SCHEMA), {"sales": ("mean",)})


# R4 limpeza
def test_R4_clean_normalizes_internal_spaces():
    t = load_csv('id,region,sales\n1,"New    York",1\n', SCHEMA)
    assert clean(t).rows[0]["region"] == "New York"


def test_R4_clean_removes_exact_duplicates_keeps_first_order():
    t = load_csv("id,region,sales\n1,N,1\n2,S,2\n1,N,1\n3,N,3\n", SCHEMA)
    assert [r["id"] for r in clean(t).rows] == [1, 2, 3]


def test_R4_duplicates_after_normalization():
    t = load_csv('id,region,sales\n1,"A  B",1\n1,A B,1\n', SCHEMA)
    assert len(clean(t).rows) == 1


def test_R4_clean_does_not_mutate():
    t = load_csv("id,region,sales\n1,N,1\n1,N,1\n", SCHEMA)
    clean(t)
    assert len(t.rows) == 2


# R5 estatística descritiva
def test_R5_C_describe_basic():
    d = describe(t0(), "sales")
    assert d["count"] == 3 and d["missing"] == 1
    assert d["mean"] == pytest.approx(20 / 3)
    assert d["min"] == 2.5 and d["max"] == 10.5


def test_R5_C_sample_std():
    t = load_csv("id,region,sales\n1,a,2\n2,a,4\n3,a,4\n4,a,4\n5,a,5\n6,a,5\n7,a,7\n8,a,9\n", SCHEMA)
    assert describe(t, "sales")["std"] == pytest.approx(math.sqrt(32 / 7))


def test_R5_C_quantiles_linear_interpolation():
    t = load_csv("id,region,sales\n1,a,1\n2,a,2\n3,a,3\n4,a,4\n", SCHEMA)
    d = describe(t, "sales")
    assert (d["q1"], d["median"], d["q3"]) == pytest.approx((1.75, 2.5, 3.25))


def test_R5_single_value_std_none():
    d = describe(load_csv("id,region,sales\n1,a,5\n", SCHEMA), "sales")
    assert d["std"] is None and d["median"] == 5


def test_R5_all_missing():
    d = describe(load_csv("id,region,sales\n1,a,\n", SCHEMA), "sales")
    assert d["count"] == 0 and d["mean"] is None and d["missing"] == 1


def test_R5_non_numeric_and_unknown_column():
    with code("NOT_NUMERIC"):
        describe(t0(), "region")
    with code("UNKNOWN_COLUMN"):
        describe(t0(), "nope")


# R6 valores extremos
def _series(vals):
    return load_csv("id,region,sales\n" + "".join(f"{i},a,{v}\n" for i, v in enumerate(vals)), SCHEMA)


def test_R6_iqr_flags_extremes_by_row_index():
    assert outliers_iqr(_series([10, 11, 12, 13, 14, 100]), "sales") == [5]


def test_R6_low_extreme_and_k():
    t = _series([-50, 10, 11, 12, 13, 14])
    assert outliers_iqr(t, "sales") == [0]
    assert outliers_iqr(t, "sales", k=100) == []


def test_R6_fewer_than_four_values():
    assert outliers_iqr(_series([1, 2, 1000]), "sales") == []


def test_R6_missing_values_ignored():
    t = load_csv("id,region,sales\n0,a,10\n1,a,\n2,a,11\n3,a,12\n4,a,13\n5,a,99\n", SCHEMA)
    assert outliers_iqr(t, "sales") == [5]


# R7 agrupamentos
def test_R7_group_sum_and_mean_sorted_keys():
    t = t0()
    assert group_by(t, "region", "sales", "sum") == {"North": 17.5, "South": 2.5}
    assert list(group_by(t, "region", "sales", "mean")) == ["North", "South"]


def test_R7_count_ignores_missing_values():
    assert group_by(t0(), "region", "sales", "count") == {"North": 2, "South": 1}


def test_R7_min_max_and_all_missing_group():
    t = load_csv("id,region,sales\n1,A,3\n2,A,1\n3,B,\n", SCHEMA)
    assert group_by(t, "region", "sales", "min") == {"A": 1.0, "B": None}
    assert group_by(t, "region", "sales", "max")["A"] == 3.0


def test_R7_missing_key_excluded():
    t = load_csv("id,region,sales\n1,,3\n2,A,1\n", SCHEMA)
    assert group_by(t, "region", "sales", "sum") == {"A": 1.0}


def test_R7_errors():
    with code("INVALID_AGG"):
        group_by(t0(), "region", "sales", "median")
    with code("UNKNOWN_COLUMN"):
        group_by(t0(), "zone", "sales", "sum")


# R8 exportação
def test_R8_to_csv_roundtrip():
    t = t0()
    assert load_csv(to_csv(t), SCHEMA).rows == t.rows


def test_R8_to_csv_missing_as_empty_and_quoting():
    t = load_csv('id,region,sales\n1,"A, B",\n', SCHEMA)
    assert to_csv(t) == 'id,region,sales\n1,"A, B",\n'


def test_R8_summary_csv_format():
    s = summary_csv(load_csv("id,region,sales\n1,a,1\n2,a,2\n3,a,3\n4,a,4\n", SCHEMA), ["sales"])
    lines = s.strip().split("\n")
    assert lines[0] == "column,count,missing,mean,std,min,q1,median,q3,max"
    assert lines[1] == "sales,4,0,2.5,1.290994,1.0,1.75,2.5,3.25,4.0"
