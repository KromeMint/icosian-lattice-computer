.PHONY: verify bench bench-dag bench-recovery bench-stream bench-orbit bench-core bench-nonlinear bench-differential vectors rtl clean
verify:
	python3 -B iam.py verify
bench:
	python3 -B iam.py bench --kernel hybrid --output results/hybrid
	python3 -B iam.py bench --kernel sparse --output results/sparse
bench-dag:
	python3 -B bench_dag.py --join pairwise --tag dag_gc
	python3 -B bench_dag.py --join fused --tag dag_fused
bench-recovery:
	python3 -B bench_recovery.py
bench-stream:
	python3 -B bench_stream.py
bench-orbit:
	python3 -B bench_orbit.py
bench-core:
	python3 -B bench_core.py
bench-nonlinear:
	python3 -B bench_nonlinear.py
bench-differential:
	python3 -B bench_differential.py
vectors:
	python3 -B vectors.py > results/bench_vectors.json
rtl:
	iverilog -g2012 -s tb_iam_ternary_gate -o iam_rtl_tb rtl/iam_ternary_gate.sv rtl/tb_iam_ternary_gate.sv
	vvp iam_rtl_tb
clean:
	rm -f iam_rtl_tb
