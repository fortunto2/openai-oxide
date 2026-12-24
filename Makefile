.PHONY: test clippy fmt doc-versions check live doc clean

test:
	cargo test

clippy:
	cargo clippy -- -D warnings

fmt:
	cargo fmt -- --check

wasm:
	cargo check --target wasm32-unknown-unknown --no-default-features --features "chat,responses" --quiet

doc-versions:
	python3 scripts/check_doc_versions.py

check: doc-versions fmt clippy test wasm

live:
	cargo test --features "live-tests"

doc:
	cargo doc --no-deps --open

sync:
	./scripts/sync-spec.sh

bench:
	cargo run --example benchmark --features responses --release

bench-python:
	cd openai-oxide-python && .venv/bin/python ../examples/bench_python.py

bench-node:
	cd openai-oxide-node && BENCH_ITERATIONS=5 node examples/bench_node.js

bench-all: bench bench-python bench-node

bench-update:
	python3 benchmarks/generate.py
	python3 benchmarks/update-readme.py

sync-types:
	python3 scripts/py2rust.py sync ~/startups/shared/openai-python/src/openai/types/ openai-types/src/
	cargo fmt -p openai-types
	cargo check -p openai-types
	cargo test -p openai-types

clean:
	cargo clean

help:
	@echo "test    — run all tests"
	@echo "clippy  — lint (warnings = errors)"
	@echo "fmt     — check formatting"
	@echo "doc-versions — install lines in the docs match the crate versions"
	@echo "check   — doc-versions + fmt + clippy + test + wasm"
	@echo "live    — tests with real API (needs OPENAI_API_KEY)"
	@echo "doc     — generate and open docs"
	@echo "sync    — check OpenAPI spec drift vs upstream"
	@echo "bench        — Rust benchmark (needs OPENAI_API_KEY)"
	@echo "bench-python — Python benchmark"
	@echo "bench-node   — Node benchmark"
	@echo "bench-all    — all three benchmarks"
	@echo "wasm         — check WASM compilation"
	@echo "bench-update — regenerate tables from results.json"
	@echo "sync-types   — sync types crate from Python SDK"
	@echo "clean        — remove build artifacts"
