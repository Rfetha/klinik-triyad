from rxlab.training.sft_probe import (
    Acc,
    group_totals,
    kernel_group,
    longest_first_order,
    summarize_steps,
)


def test_kernel_group_known_names_map_to_expected_groups():
    assert kernel_group("pytorch_flash::flash_fwd_kernel") == "attention"
    assert kernel_group("chunk_gated_delta_rule_fwd_kernel_h") == "gdn"
    assert (
        kernel_group("void cutlass::Kernel2<cutlass_80_tensorop_bf16_s16816gemm>")
        == "matmul"
    )
    assert (
        kernel_group("void at::native::vectorized_elementwise_kernel<4>")
        == "elementwise"
    )
    assert kernel_group("zzz_unknown") == "other"


def test_group_totals_ratios_sum_to_one():
    g = group_totals({"flash_fwd": 30.0, "gemm_x": 50.0, "zzz": 20.0})
    assert g["attention"]["ratio"] == 0.3
    assert sum(v["ratio"] for v in g.values()) == 1.0


def test_longest_first_order_descending_stable():
    assert longest_first_order([5, 9, 5, 7]) == [1, 3, 0, 2]


def test_summarize_steps_separates_first_step():
    assert summarize_steps([10.0, 2.0, 4.0]) == {
        "first_step_s": 10.0,
        "mean_s_per_step": 3.0,
    }


def test_acc_accumulates_max_and_agreement():
    a = Acc()
    a.add(1.0, 2.0, 4, 1, 2)
    a.add(3.0, 2.0, 4, 2, 2)
    r = a.result()
    assert r["max_abs"] == 3.0 and r["mean_abs"] == 0.5 and r["argmax_agree"] == 0.75
