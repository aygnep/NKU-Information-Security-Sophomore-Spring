#!/usr/bin/env python3
"""Solve challenge 1: k-error linear approximation for binary sequences."""

from __future__ import annotations

import argparse
import ast
import json
import math
import multiprocessing as mp
import os
import random
import re
import sys
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable


ROOT = Path(__file__).resolve().parent
ATTACH_DIR = ROOT / "赛题一附件"
RESULTS_PATH = ROOT / "results.json"
SUBMISSION_PATH = ROOT / "submission.md"
SUMMARY_PNG = ROOT / "summary.png"
DIAGNOSTICS_PATH = ROOT / "diagnostics.md"
SAT_DIAGNOSTICS_PATH = ROOT / "sat_diagnostics.md"
SAT_SOLVER_NAME = "kissat404"
N = 1000


try:
    from tqdm import tqdm
except Exception:  # pragma: no cover - optional dependency fallback
    tqdm = None


@dataclass
class BMResult:
    lc: int
    coeffs: list[int]


@dataclass
class Candidate:
    sequence_id: int
    original_lc: int
    approx_bits: list[int]
    source: str

    @property
    def approx_lc(self) -> int:
        return berlekamp_massey(self.approx_bits).lc


@dataclass
class DiagnosticRecord:
    sequence_id: int
    source: str
    k: int
    lc: int
    k_plus_lc: int
    score: float


def bits_to_mask(bits: Iterable[int]) -> int:
    mask = 0
    for i, bit in enumerate(bits):
        if bit:
            mask |= 1 << i
    return mask


def mask_to_bits(mask: int, n: int = N) -> list[int]:
    return [(mask >> i) & 1 for i in range(n)]


def add_local_venv_site_packages() -> None:
    for site_path in sorted((ROOT / ".venv" / "lib").glob("python*/site-packages")):
        site_text = str(site_path)
        if site_text not in sys.path:
            sys.path.insert(0, site_text)


def load_sequences() -> dict[int, list[int]]:
    sequences: dict[int, list[int]] = {}
    for path in sorted(ATTACH_DIR.glob("序列*.txt"), key=lambda p: int(re.search(r"序列(\d+)", p.name).group(1))):
        match = re.search(r"序列(\d+)", path.name)
        if not match:
            continue
        sequence_id = int(match.group(1))
        text = path.read_text(encoding="utf-8")
        payload = text.split("：", 1)[1].strip()
        bits = ast.literal_eval(payload)
        if len(bits) != N or any(bit not in (0, 1) for bit in bits):
            raise ValueError(f"{path} is not a {N}-bit binary sequence")
        sequences[sequence_id] = bits
    if sorted(sequences) != list(range(1, 8)):
        raise ValueError("Expected sequence files 1 through 7")
    return sequences


def berlekamp_massey(bits: list[int]) -> BMResult:
    n = len(bits)
    c = [0] * (n + 1)
    b = [0] * (n + 1)
    c[0] = 1
    b[0] = 1
    lc = 0
    m = 1
    for pos in range(n):
        discrepancy = bits[pos]
        for j in range(1, lc + 1):
            discrepancy ^= c[j] & bits[pos - j]
        if discrepancy:
            old_c = c[:]
            for j in range(0, n + 1 - m):
                c[j + m] ^= b[j]
            if 2 * lc <= pos:
                lc = pos + 1 - lc
                b = old_c
                m = 1
            else:
                m += 1
        else:
            m += 1
    return BMResult(lc=lc, coeffs=c[: lc + 1])


def polynomial_string(coeffs: list[int]) -> str:
    degree = len(coeffs) - 1
    if degree == 0:
        return "0"
    terms: list[str] = []
    for j, coeff in enumerate(coeffs):
        if not coeff:
            continue
        power = degree - j
        if power == 0:
            terms.append("1")
        elif power == 1:
            terms.append("x")
        else:
            terms.append(f"x^{power}")
    return " + ".join(terms) if terms else "0"


def verify_polynomial(bits: list[int], coeffs: list[int]) -> bool:
    lc = len(coeffs) - 1
    if lc == 0:
        return all(bit == 0 for bit in bits)
    for pos in range(lc, len(bits)):
        value = bits[pos]
        for j in range(1, lc + 1):
            value ^= coeffs[j] & bits[pos - j]
        if value:
            return False
    return True


def score_value(sequence_id: int, k: int, lc: int) -> float:
    return (1000.0 / (k + lc) - 1.5) * sequence_id


def error_positions(original: list[int], approx: list[int]) -> list[int]:
    return [i for i, (a, b) in enumerate(zip(original, approx)) if a != b]


def bits_from_result_record(original: list[int], record: dict) -> list[int]:
    bits = original[:]
    for pos in record.get("error_positions", []):
        bits[pos] ^= 1
    return bits


def result_record(sequence_id: int, original: list[int], candidate_bits: list[int], source: str) -> dict:
    original_lc = berlekamp_massey(original).lc
    bm = berlekamp_massey(candidate_bits)
    errors = error_positions(original, candidate_bits)
    return {
        "sequence_id": sequence_id,
        "source": source,
        "original_lc": original_lc,
        "k": len(errors),
        "approx_lc": bm.lc,
        "k_plus_lc": len(errors) + bm.lc,
        "score": score_value(sequence_id, len(errors), bm.lc),
        "error_positions": errors,
        "minimal_polynomial": polynomial_string(bm.coeffs),
        "minimal_polynomial_coeffs": bm.coeffs,
    }


def better_record(new: dict, old: dict | None) -> bool:
    if old is None:
        return True
    if new["k_plus_lc"] != old["k_plus_lc"]:
        return new["k_plus_lc"] < old["k_plus_lc"]
    if new["approx_lc"] != old["approx_lc"]:
        return new["approx_lc"] < old["approx_lc"]
    return new["k"] < old["k"]


def objective(original: list[int], bits: list[int]) -> tuple[int, int, int]:
    k = sum(a != b for a, b in zip(original, bits))
    lc = berlekamp_massey(bits).lc
    return k + lc, k, lc


def diagnostic_record(sequence_id: int, original: list[int], bits: list[int], source: str) -> DiagnosticRecord:
    k_plus_lc, k, lc = objective(original, bits)
    return DiagnosticRecord(
        sequence_id=sequence_id,
        source=source,
        k=k,
        lc=lc,
        k_plus_lc=k_plus_lc,
        score=score_value(sequence_id, k, lc),
    )


def top_records(records: Iterable[DiagnosticRecord], limit: int) -> list[DiagnosticRecord]:
    return sorted(records, key=lambda row: (row.k_plus_lc, row.lc, row.k, row.source))[:limit]


def parse_sequence_ids(text: str | None) -> list[int]:
    if not text:
        return list(range(1, 8))
    ids = sorted({int(part.strip()) for part in text.split(",") if part.strip()})
    if not ids or any(sequence_id < 1 or sequence_id > 7 for sequence_id in ids):
        raise ValueError("--target-seqs must be a comma-separated subset of 1,2,3,4,5,6,7")
    return ids


def bits_from_record(original: list[int], record: dict) -> list[int]:
    bits = original[:]
    for pos in record["error_positions"]:
        bits[pos] ^= 1
    return bits


def log_candidate(sequence_id: int, original: list[int], bits: list[int], source: str) -> None:
    score, k, lc = objective(original, bits)
    print(
        f"[seq {sequence_id}] diag source={source} original_lc={berlekamp_massey(original).lc} "
        f"k={k} lc={lc} k+lc={score}",
        flush=True,
    )


def load_existing_results() -> dict[int, dict]:
    if not RESULTS_PATH.exists():
        return {}
    payload = json.loads(RESULTS_PATH.read_text(encoding="utf-8"))
    return {int(row["sequence_id"]): row for row in payload.get("results", [])}


def save_results(results: dict[int, dict]) -> None:
    ordered = [results[i] for i in sorted(results)]
    payload = {
        "generated_at": time.strftime("%Y-%m-%d %H:%M:%S"),
        "objective": "minimize k + LC(s') for each sequence",
        "total_score": sum(row["score"] for row in ordered),
        "results": ordered,
    }
    RESULTS_PATH.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")


def consider(results: dict[int, dict], sequence_id: int, original: list[int], bits: list[int], source: str) -> bool:
    record = result_record(sequence_id, original, bits, source)
    if record["approx_lc"] >= record["original_lc"]:
        return False
    if better_record(record, results.get(sequence_id)):
        results[sequence_id] = record
        save_results(results)
        print(
            f"[seq {sequence_id}] improved: k={record['k']} lc={record['approx_lc']} "
            f"k+lc={record['k_plus_lc']} source={source}",
            flush=True,
        )
        return True
    return False


def baseline_candidates(original: list[int]) -> Iterable[tuple[list[int], str]]:
    yield [0] * len(original), "all_zero"
    yield [1] * len(original), "all_one"
    for period in range(2, 513):
        pattern = []
        for residue in range(period):
            ones = sum(original[i] for i in range(residue, len(original), period))
            count = len(range(residue, len(original), period))
            pattern.append(1 if ones * 2 >= count else 0)
        bits = [pattern[i % period] for i in range(len(original))]
        yield bits, f"best_period_{period}"


def majority_period_pattern(original: list[int], period: int) -> tuple[list[int], list[int], list[int]]:
    """Return majority pattern plus per-residue mismatch costs for 0 and 1."""
    pattern: list[int] = []
    cost0: list[int] = []
    cost1: list[int] = []
    for residue in range(period):
        positions = range(residue, len(original), period)
        count = len(range(residue, len(original), period))
        ones = sum(original[i] for i in positions)
        cost0.append(ones)
        cost1.append(count - ones)
        pattern.append(1 if ones * 2 >= count else 0)
    return pattern, cost0, cost1


def periodic_bits(pattern: list[int], n: int = N) -> list[int]:
    period = len(pattern)
    return [pattern[i % period] for i in range(n)]


def power2_periods() -> list[int]:
    periods: set[int] = set()
    for base in [64, 128, 256, 512, 1024]:
        periods.add(base)
        if base <= 512:
            for delta in [-16, -8, -4, 4, 8, 16]:
                if 2 <= base + delta <= 1024:
                    periods.add(base + delta)
    return sorted(periods)


def power2_pattern_search(
    sequences: dict[int, list[int]],
    results: dict[int, dict],
    target_ids: list[int],
    seconds: float,
    seed: int,
) -> None:
    if seconds <= 0:
        return
    rng = random.Random(seed)
    start = time.time()
    periods = power2_periods()
    print(f"power2: target={target_ids} periods={periods}", flush=True)
    while time.time() - start < seconds:
        for sequence_id in target_ids:
            original = sequences[sequence_id]
            original_lc = berlekamp_massey(original).lc
            for period in periods:
                if time.time() - start >= seconds:
                    return
                pattern, cost0, cost1 = majority_period_pattern(original, period)
                bits = periodic_bits(pattern, len(original))
                best_score, best_k, best_lc = objective(original, bits)
                consider(results, sequence_id, original, bits, f"power2_majority_period_{period}")

                current_score = best_score
                current_k = best_k
                max_trials = max(32, min(400, int(32000 / max(period, 1))))
                for trial in range(max_trials):
                    if time.time() - start >= seconds:
                        return
                    residue = rng.randrange(period)
                    old_bit = pattern[residue]
                    delta_k = (cost1[residue] - cost0[residue]) if old_bit == 0 else (cost0[residue] - cost1[residue])
                    pattern[residue] ^= 1
                    candidate_bits = periodic_bits(pattern, len(original))
                    candidate_lc = berlekamp_massey(candidate_bits).lc
                    candidate_k = current_k + delta_k
                    candidate_score = candidate_k + candidate_lc
                    temperature = max(0.05, 2.0 * (1.0 - trial / max_trials))
                    accept = candidate_score <= current_score
                    if not accept and candidate_score < current_score + 8:
                        accept = rng.random() < math.exp((current_score - candidate_score) / temperature)
                    if accept:
                        current_score = candidate_score
                        current_k = candidate_k
                        if candidate_lc < original_lc and candidate_score < best_score:
                            best_score = candidate_score
                            best_k = candidate_k
                            best_lc = candidate_lc
                            print(
                                f"[seq {sequence_id}] power2 best period={period} "
                                f"k={best_k} lc={best_lc} k+lc={best_score}",
                                flush=True,
                            )
                            consider(
                                results,
                                sequence_id,
                                original,
                                candidate_bits,
                                f"power2_local_period_{period}",
                            )
                    else:
                        pattern[residue] ^= 1


def recurrence_basis_masks(lc: int, taps: list[int], n: int = N) -> list[int]:
    basis: list[int] = []
    for seed_pos in range(lc):
        bits = [0] * n
        bits[seed_pos] = 1
        for pos in range(lc, n):
            value = 0
            for tap in taps:
                value ^= bits[pos - tap]
            bits[pos] = value
        basis.append(bits_to_mask(bits))
    return basis


def seed_candidates_for_local(
    sequence_id: int,
    original: list[int],
    results: dict[int, dict],
) -> Iterable[tuple[list[int], str]]:
    if sequence_id in results:
        yield bits_from_record(original, results[sequence_id]), f"current_{results[sequence_id]['source']}"
    for period in [64, 128, 256, 512, 1024]:
        pattern, _, _ = majority_period_pattern(original, period)
        yield periodic_bits(pattern, len(original)), f"seed_period_{period}"


def local_flip_search(
    sequences: dict[int, list[int]],
    results: dict[int, dict],
    target_ids: list[int],
    seconds: float,
    seed: int,
) -> None:
    if seconds <= 0:
        return
    rng = random.Random(seed)
    start = time.time()
    print(f"local: target={target_ids}", flush=True)
    original_lcs = {sid: berlekamp_massey(sequences[sid]).lc for sid in target_ids}
    while time.time() - start < seconds:
        for sequence_id in target_ids:
            original = sequences[sequence_id]
            for seed_bits, source in seed_candidates_for_local(sequence_id, original, results):
                if time.time() - start >= seconds:
                    return
                current = seed_bits[:]
                current_score, current_k, current_lc = objective(original, current)
                best_score, best_k, best_lc = current_score, current_k, current_lc
                if best_lc < original_lcs[sequence_id]:
                    consider(results, sequence_id, original, current, f"local_seed_{source}")
                max_trials = 1200
                for trial in range(max_trials):
                    if time.time() - start >= seconds:
                        return
                    pos = rng.randrange(len(original))
                    current[pos] ^= 1
                    candidate_k = current_k + (1 if current[pos] != original[pos] else -1)
                    candidate_lc = berlekamp_massey(current).lc
                    candidate_score = candidate_k + candidate_lc
                    temperature = max(0.05, 4.0 * (1.0 - trial / max_trials))
                    accept = candidate_score <= current_score
                    if not accept and candidate_score < current_score + 12:
                        accept = rng.random() < math.exp((current_score - candidate_score) / temperature)
                    if accept:
                        current_score = candidate_score
                        current_k = candidate_k
                        current_lc = candidate_lc
                        if candidate_lc < original_lcs[sequence_id] and candidate_score < best_score:
                            best_score = candidate_score
                            best_k = candidate_k
                            best_lc = candidate_lc
                            print(
                                f"[seq {sequence_id}] local best k={best_k} lc={best_lc} "
                                f"k+lc={best_score} from={source}",
                                flush=True,
                            )
                            consider(results, sequence_id, original, current, f"local_flip_{source}")
                    else:
                        current[pos] ^= 1


def original_small_flip_search(
    sequences: dict[int, list[int]],
    results: dict[int, dict],
    target_ids: list[int],
    seconds: float,
    seed: int,
    max_flip_count: int = 8,
) -> None:
    if seconds <= 0:
        return
    rng = random.Random(seed)
    start = time.time()
    print(f"original-flip: target={target_ids} max_flip_count={max_flip_count}", flush=True)
    original_lcs = {sid: berlekamp_massey(sequences[sid]).lc for sid in target_ids}
    best_seen: dict[int, tuple[int, int, int]] = {
        sid: (original_lcs[sid], 0, original_lcs[sid]) for sid in target_ids
    }
    while time.time() - start < seconds:
        for sequence_id in target_ids:
            if time.time() - start >= seconds:
                return
            original = sequences[sequence_id]
            base_errors: set[int] = set()
            if rng.random() < 0.35 and sequence_id in results:
                base_errors = set(results[sequence_id]["error_positions"])
                if len(base_errors) > 64:
                    base_errors = set(rng.sample(list(base_errors), 64))
            flip_count = rng.randint(1, max_flip_count)
            trial_errors = set(base_errors)
            for pos in rng.sample(range(len(original)), flip_count):
                if pos in trial_errors:
                    trial_errors.remove(pos)
                else:
                    trial_errors.add(pos)
            candidate = original[:]
            for pos in trial_errors:
                candidate[pos] ^= 1
            candidate_score, candidate_k, candidate_lc = objective(original, candidate)
            best_score, _, best_lc = best_seen[sequence_id]
            if candidate_lc <= best_lc - 12 or candidate_score < best_score:
                best_seen[sequence_id] = (candidate_score, candidate_k, candidate_lc)
                print(
                    f"[seq {sequence_id}] original-flip seen k={candidate_k} lc={candidate_lc} "
                    f"k+lc={candidate_score}",
                    flush=True,
                )
            if candidate_lc < original_lcs[sequence_id]:
                consider(results, sequence_id, original, candidate, f"original_small_flip_{len(trial_errors)}")


def capped_bm_candidate(original: list[int], cap: int) -> list[int]:
    n = len(original)
    bits: list[int] = []
    c = [0] * (n + 1)
    b = [0] * (n + 1)
    c[0] = 1
    b[0] = 1
    lc = 0
    m = 1
    for pos in range(n):
        bit = original[pos]
        discrepancy = bit
        for j in range(1, lc + 1):
            discrepancy ^= c[j] & bits[pos - j]
        if discrepancy and 2 * lc <= pos and pos + 1 - lc > cap:
            bit ^= 1
            discrepancy = 0
        bits.append(bit)
        if discrepancy:
            old_c = c[:]
            for j in range(0, n + 1 - m):
                c[j + m] ^= b[j]
            if 2 * lc <= pos:
                lc = pos + 1 - lc
                b = old_c
                m = 1
            else:
                m += 1
        else:
            m += 1
    return bits


def capped_bm_search(
    sequences: dict[int, list[int]],
    results: dict[int, dict],
    target_ids: list[int],
    cap_values: list[int] | None = None,
) -> None:
    if cap_values is None:
        cap_values = list(range(8, 257)) + [288, 320, 352, 384, 416, 448]
    print(f"capped-bm: target={target_ids} caps={len(cap_values)}", flush=True)
    for sequence_id in target_ids:
        original = sequences[sequence_id]
        best_seen: tuple[int, int, int, int] | None = None
        for cap in cap_values:
            bits = capped_bm_candidate(original, cap)
            k_plus_lc, k, lc = objective(original, bits)
            if best_seen is None or (k_plus_lc, lc, k) < best_seen[:3]:
                best_seen = (k_plus_lc, lc, k, cap)
                print(
                    f"[seq {sequence_id}] capped-bm cap={cap} k={k} lc={lc} k+lc={k_plus_lc}",
                    flush=True,
                )
            consider(results, sequence_id, original, bits, f"capped_bm_cap_{cap}")


def period_component_mask_from_residual(residual_mask: int, period: int) -> int:
    """Best period-p mask for the residual under Hamming distance."""
    component = 0
    for residue in range(period):
        ones = 0
        count = 0
        for pos in range(residue, N, period):
            ones += (residual_mask >> pos) & 1
            count += 1
        if ones * 2 >= count:
            for pos in range(residue, N, period):
                component |= 1 << pos
    return component


def residual_period_components(residual_mask: int, max_period: int) -> list[tuple[int, str]]:
    components: list[tuple[int, str]] = []
    seen: set[int] = set()
    for period in range(2, max_period + 1):
        component = period_component_mask_from_residual(residual_mask, period)
        if component and component not in seen:
            seen.add(component)
            components.append((component, f"p{period}"))
    return components


def dynamic_residual_period_search(
    sequences: dict[int, list[int]],
    results: dict[int, dict],
    target_ids: list[int],
    seconds: float,
    max_depth: int = 8,
    beam_size: int = 80,
    max_period: int = 96,
    local_keep: int = 40,
) -> None:
    """Iteratively add period-majority components fitted to the current residual."""
    deadline = time.time() + seconds
    print(
        f"residual: target={target_ids} depth={max_depth} beam={beam_size} "
        f"max_period={max_period}",
        flush=True,
    )
    for sequence_id in target_ids:
        if time.time() >= deadline:
            break
        original = sequences[sequence_id]
        original_mask = bits_to_mask(original)
        original_lc = berlekamp_massey(original).lc
        seeds: list[tuple[int, list[str]]] = [(0, [])]
        if sequence_id in results:
            seed_bits = bits_from_result_record(original, results[sequence_id])
            seeds.append((bits_to_mask(seed_bits), ["current"]))

        beam: list[tuple[int, int, int, int, list[str]]] = []
        for mask, sources in seeds:
            score, k, lc = objective(original, mask_to_bits(mask))
            beam.append((score, k, lc, mask, sources))
        beam.sort(key=lambda item: (item[0], item[1], item[2]))
        beam = beam[:beam_size]

        best_seen = min(beam, key=lambda item: (item[0], item[1], item[2]))
        for depth in range(1, max_depth + 1):
            if time.time() >= deadline:
                print("residual: total time budget exhausted", flush=True)
                return
            candidates: list[tuple[int, int, int, int, list[str]]] = list(beam)
            seen_masks: set[int] = set()
            for _, _, _, state_mask, sources in beam:
                if time.time() >= deadline:
                    break
                seen_masks.add(state_mask)
                residual_mask = original_mask ^ state_mask
                local: list[tuple[int, int, int, int, list[str]]] = []
                for component, label in residual_period_components(residual_mask, max_period):
                    candidate_mask = state_mask ^ component
                    if candidate_mask in seen_masks:
                        continue
                    seen_masks.add(candidate_mask)
                    bits = mask_to_bits(candidate_mask)
                    score, k, lc = objective(original, bits)
                    local.append((score, k, lc, candidate_mask, sources + [label]))
                local_score = sorted(local, key=lambda item: (item[0], item[1], item[2]))[:local_keep]
                local_k = sorted(local, key=lambda item: (item[1], item[0], item[2]))[: max(1, local_keep // 3)]
                local_lc = sorted(local, key=lambda item: (item[2], item[0], item[1]))[: max(1, local_keep // 3)]
                local_seen: set[int] = set()
                for item in local_score + local_k + local_lc:
                    if item[3] in local_seen:
                        continue
                    local_seen.add(item[3])
                    candidates.append(item)
            if not candidates:
                break

            score_top = sorted(candidates, key=lambda item: (item[0], item[1], item[2]))[:beam_size]
            k_top = sorted(candidates, key=lambda item: (item[1], item[0], item[2]))[: max(1, beam_size // 4)]
            lc_top = sorted(candidates, key=lambda item: (item[2], item[0], item[1]))[: max(1, beam_size // 4)]
            merged: list[tuple[int, int, int, int, list[str]]] = []
            merged_masks: set[int] = set()
            for item in score_top + k_top + lc_top:
                if item[3] in merged_masks:
                    continue
                merged_masks.add(item[3])
                merged.append(item)
                if len(merged) >= beam_size:
                    break
            beam = merged

            best_depth = min(beam, key=lambda item: (item[0], item[1], item[2]))
            print(
                f"[seq {sequence_id}] residual depth={depth} top k={best_depth[1]} "
                f"lc={best_depth[2]} k+lc={best_depth[0]}",
                flush=True,
            )
            if (best_depth[0], best_depth[1], best_depth[2]) < (best_seen[0], best_seen[1], best_seen[2]):
                best_seen = best_depth
                print(
                    f"[seq {sequence_id}] residual depth={depth} k={best_seen[1]} "
                    f"lc={best_seen[2]} k+lc={best_seen[0]} sources={','.join(best_seen[4])}",
                    flush=True,
                )
            if best_depth[2] < original_lc:
                bits = mask_to_bits(best_depth[3])
                source = "dynamic_residual_" + "_".join(
                    "current" if part == "current" else f"period{part[1:]}" for part in best_depth[4]
                )
                consider(results, sequence_id, original, bits, source)


def single_flip_refinement_search(
    sequences: dict[int, list[int]],
    results: dict[int, dict],
    target_ids: list[int],
    max_rounds: int = 5,
) -> None:
    print(f"single-refine: target={target_ids} rounds={max_rounds}", flush=True)
    for sequence_id in target_ids:
        if sequence_id not in results:
            continue
        original = sequences[sequence_id]
        bits = bits_from_result_record(original, results[sequence_id])
        best = objective(original, bits)
        for round_no in range(1, max_rounds + 1):
            best_move: tuple[tuple[int, int, int], int, list[int]] | None = None
            for pos in range(len(bits)):
                trial = bits[:]
                trial[pos] ^= 1
                obj = objective(original, trial)
                if obj[0] < best[0] or (obj[0] == best[0] and obj[2] < best[2]):
                    if best_move is None or obj < best_move[0]:
                        best_move = (obj, pos, trial)
            if best_move is None:
                break
            best, pos, bits = best_move
            print(
                f"[seq {sequence_id}] single-refine round={round_no} pos={pos} "
                f"k={best[1]} lc={best[2]} k+lc={best[0]}",
                flush=True,
            )
            consider(results, sequence_id, original, bits, f"single_flip_refine_round{round_no}_pos{pos}")


def beam_decode(target_mask: int, basis: list[int], rng: random.Random, restarts: int, beam_width: int = 8) -> tuple[int, int]:
    """Beam search decode: maintain top beam_width candidates at each step."""
    best_mask = 0
    best_dist = target_mask.bit_count()
    order = list(range(len(basis)))

    # Generate initial candidates
    beam: list[tuple[int, int]] = [(0, best_dist)]  # (mask, distance)
    for _ in range(restarts):
        mask = 0
        for idx in order:
            if rng.getrandbits(1):
                mask ^= basis[idx]
        dist = (mask ^ target_mask).bit_count()
        beam.append((mask, dist))
        if dist < best_dist:
            best_dist = dist
            best_mask = mask

    # Beam search iterations
    for _ in range(10):
        candidates: list[tuple[int, int]] = []
        for mask, dist in beam:
            for idx in order:
                trial = mask ^ basis[idx]
                trial_dist = (trial ^ target_mask).bit_count()
                candidates.append((trial, trial_dist))
                if trial_dist < best_dist:
                    best_dist = trial_dist
                    best_mask = trial
        # Keep top beam_width
        candidates.sort(key=lambda x: x[1])
        beam = candidates[:beam_width]

    return best_mask, best_dist


def multi_start_coordinate_descent(target_mask: int, basis: list[int], rng: random.Random, restarts: int) -> tuple[int, int]:
    """Multi-start coordinate descent with random restarts."""
    best_mask = 0
    best_dist = target_mask.bit_count()
    order = list(range(len(basis)))

    for _ in range(restarts):
        # Random start
        mask = 0
        for idx in order:
            if rng.getrandbits(1):
                mask ^= basis[idx]
        dist = (mask ^ target_mask).bit_count()

        # Coordinate descent
        improved = True
        while improved:
            improved = False
            rng.shuffle(order)
            for idx in order:
                trial = mask ^ basis[idx]
                trial_dist = (trial ^ target_mask).bit_count()
                if trial_dist < dist:
                    mask = trial
                    dist = trial_dist
                    improved = True

        if dist < best_dist:
            best_dist = dist
            best_mask = mask

    return best_mask, best_dist


def select_beam(entries: list[tuple[list[int], int, int, int]], beam_size: int) -> list[tuple[list[int], int, int, int]]:
    unique: dict[tuple[int, ...], tuple[list[int], int, int, int]] = {}
    for bits, score, k, lc in entries:
        key = tuple(i for i, bit in enumerate(bits) if bit)
        old = unique.get(key)
        if old is None or (score, lc, k) < (old[1], old[3], old[2]):
            unique[key] = (bits, score, k, lc)
    values = list(unique.values())
    selected: list[tuple[list[int], int, int, int]] = []
    for ordering in [
        lambda row: (row[1], row[3], row[2]),
        lambda row: (row[2], row[1], row[3]),
        lambda row: (row[3], row[1], row[2]),
    ]:
        for row in sorted(values, key=ordering):
            if all(row[0] is not kept[0] for kept in selected):
                selected.append(row)
            if len(selected) >= beam_size:
                return selected
    return selected[:beam_size]


def beam_flip_search(
    sequences: dict[int, list[int]],
    results: dict[int, dict],
    target_ids: list[int],
    seconds: float,
    seed: int,
    beam_size: int,
    steps: int,
    flip_count: int,
) -> None:
    if seconds <= 0 or beam_size <= 0 or steps <= 0 or flip_count <= 0:
        return
    rng = random.Random(seed)
    start = time.time()
    print(
        f"beam: target={target_ids} beam_size={beam_size} steps={steps} flip_count={flip_count}",
        flush=True,
    )
    original_lcs = {sid: berlekamp_massey(sequences[sid]).lc for sid in target_ids}
    for sequence_id in target_ids:
        if time.time() - start >= seconds:
            return
        original = sequences[sequence_id]
        seeds = [original[:]]
        if sequence_id in results:
            seeds.append(bits_from_record(original, results[sequence_id]))
        for period in [64, 128]:
            pattern, _, _ = majority_period_pattern(original, period)
            seeds.append(periodic_bits(pattern, len(original)))
        beam = []
        for bits in seeds:
            score, k, lc = objective(original, bits)
            beam.append((bits, score, k, lc))
        beam = select_beam(beam, beam_size)
        for step in range(steps):
            if time.time() - start >= seconds:
                return
            pool = beam[:]
            for bits, _, _, _ in beam:
                branch_count = max(4, beam_size // 2)
                for _ in range(branch_count):
                    if time.time() - start >= seconds:
                        return
                    candidate = bits[:]
                    actual_flip_count = rng.randint(1, flip_count)
                    for pos in rng.sample(range(len(original)), actual_flip_count):
                        candidate[pos] ^= 1
                    score, k, lc = objective(original, candidate)
                    pool.append((candidate, score, k, lc))
                    if lc < original_lcs[sequence_id]:
                        consider(results, sequence_id, original, candidate, f"beam_flip_step{step}_f{actual_flip_count}")
            next_beam = select_beam(pool, beam_size)
            old_best = min(row[1] for row in beam)
            new_best = min(row[1] for row in next_beam)
            if new_best < old_best:
                best = min(next_beam, key=lambda row: (row[1], row[3], row[2]))
                print(
                    f"[seq {sequence_id}] beam step={step} best k={best[2]} lc={best[3]} "
                    f"k+lc={best[1]}",
                    flush=True,
                )
            beam = next_beam


def greedy_decode(target_mask: int, basis: list[int], rng: random.Random, restarts: int) -> tuple[int, int]:
    best_mask = 0
    best_dist = target_mask.bit_count()
    order = list(range(len(basis)))
    starts = [0]
    for _ in range(restarts - 1):
        mask = 0
        for idx in order:
            if rng.getrandbits(1):
                mask ^= basis[idx]
        starts.append(mask)
    for start in starts:
        current = start
        current_dist = (current ^ target_mask).bit_count()
        improved = True
        passes = 0
        while improved and passes < 12:
            improved = False
            rng.shuffle(order)
            for idx in order:
                trial = current ^ basis[idx]
                trial_dist = (trial ^ target_mask).bit_count()
                if trial_dist < current_dist:
                    current = trial
                    current_dist = trial_dist
                    improved = True
            passes += 1
        if current_dist < best_dist:
            best_dist = current_dist
            best_mask = current
    return best_mask, best_dist


def tap_sets_for_lc(lc: int, rng: random.Random, count: int) -> Iterable[tuple[list[int], str]]:
    seen: set[tuple[int, ...]] = set()
    fixed = [
        [lc],
        [1, lc],
        [1, 2, lc],
        [1, lc // 2 or 1, lc],
        [1, max(2, lc // 3), max(3, 2 * lc // 3), lc],
    ]
    for taps in fixed:
        taps = sorted(set(tap for tap in taps if 1 <= tap <= lc))
        key = tuple(taps)
        if key not in seen:
            seen.add(key)
            yield taps, "fixed"
    while len(seen) < count:
        weight = rng.choice([3, 3, 5, 7, 9])
        taps = {lc, 1}
        while len(taps) < min(weight, lc):
            taps.add(rng.randint(1, lc))
        key = tuple(sorted(taps))
        if key in seen:
            continue
        seen.add(key)
        yield list(key), "random"


def recurrence_search(
    sequences: dict[int, list[int]],
    results: dict[int, dict],
    seconds: float,
    seed: int,
    target_ids: list[int] | None = None,
    lc_values: list[int] | None = None,
) -> None:
    if seconds <= 0:
        return
    rng = random.Random(seed)
    start = time.time()
    if target_ids is None:
        target_ids = list(sequences)
    if lc_values is None:
        lc_values = [24, 32, 40, 48, 56, 64, 80, 96, 112, 128, 144, 160, 192, 224, 256]
    sequence_masks = {sid: bits_to_mask(bits) for sid, bits in sequences.items()}
    iterator = tqdm(total=int(seconds), desc="recurrence search", unit="s") if tqdm else None
    last_tick = 0
    print(f"recurrence: target={target_ids} lc_values={lc_values}", flush=True)
    while time.time() - start < seconds:
        lc = rng.choice(lc_values)
        tap_options = list(tap_sets_for_lc(lc, rng, rng.randint(8, 40)))
        taps, source = rng.choice(tap_options)
        try:
            basis = recurrence_basis_masks(lc, taps)
        except Exception:
            continue
        restarts = 5 if lc <= 80 else 3
        for sid in target_ids:
            original = sequences[sid]
            candidate_mask, _ = greedy_decode(sequence_masks[sid], basis, rng, restarts)
            candidate_bits = mask_to_bits(candidate_mask)
            consider(results, sid, original, candidate_bits, f"lfsr_lc{lc}_{source}_taps_{','.join(map(str, taps))}")
        if iterator:
            elapsed = int(time.time() - start)
            if elapsed > last_tick:
                iterator.update(elapsed - last_tick)
                last_tick = elapsed
    if iterator:
        iterator.close()


def period_diagnostic_records(sequence_id: int, original: list[int]) -> list[DiagnosticRecord]:
    records: list[DiagnosticRecord] = []
    for bits, source in baseline_candidates(original):
        records.append(diagnostic_record(sequence_id, original, bits, source))
    for period in [64, 128, 256, 512, 1024]:
        pattern, _, _ = majority_period_pattern(original, period)
        records.append(diagnostic_record(sequence_id, original, periodic_bits(pattern, len(original)), f"power2_period_{period}"))
    return records


def recurrence_diagnostic_records(
    sequence_id: int,
    original: list[int],
    lc_values: list[int],
    seed: int,
    taps_per_lc: int,
    restarts: int,
) -> list[DiagnosticRecord]:
    rng = random.Random(seed + sequence_id * 1009)
    target_mask = bits_to_mask(original)
    records: list[DiagnosticRecord] = []
    for lc in lc_values:
        for taps, source in tap_sets_for_lc(lc, rng, taps_per_lc):
            try:
                basis = recurrence_basis_masks(lc, taps)
            except Exception:
                continue
            candidate_mask, _ = greedy_decode(target_mask, basis, rng, restarts)
            candidate_bits = mask_to_bits(candidate_mask, len(original))
            taps_text = ",".join(map(str, taps))
            records.append(diagnostic_record(sequence_id, original, candidate_bits, f"recurrence_lc{lc}_{source}_taps_{taps_text}"))
    return records


def markdown_table(records: list[DiagnosticRecord]) -> list[str]:
    lines = [
        "| sequence_id | source | k | LC | k+LC | score |",
        "|---:|---|---:|---:|---:|---:|",
    ]
    for row in records:
        lines.append(
            f"| {row.sequence_id} | `{row.source}` | {row.k} | {row.lc} | "
            f"{row.k_plus_lc} | {row.score:.6f} |"
        )
    return lines


def judge_sequence(current: DiagnosticRecord, period_top: list[DiagnosticRecord], recurrence_top: list[DiagnosticRecord]) -> str:
    best_period = period_top[0]
    best_recurrence = recurrence_top[0] if recurrence_top else None
    if best_period.k_plus_lc <= current.k_plus_lc + 20 and "period" in best_period.source:
        return (
            "周期信号存在，但目前主要仍是低 LC 周期近似，距离没有降下来；"
            "需要在周期模型里引入更强的约束或分段结构。"
        )
    if best_recurrence and best_recurrence.k_plus_lc + 10 < best_period.k_plus_lc:
        return (
            "更像 LFSR/线性递推结构；随机 taps 能比周期模型接近，"
            "下一步应扩大固定 LC 的递推码字搜索。"
        )
    if best_recurrence and best_recurrence.k_plus_lc < current.k_plus_lc + 10:
        return (
            "当前方法只抓到弱线性递推信号，候选与当前最优非常接近；"
            "继续优化需要更定向的 taps 或 syndrome/解码方法。"
        )
    return "当前周期和随机 LFSR 两类模型都没有抓住主要结构，盲目随机搜索收益较低。"


def run_diagnose(target_ids: list[int], top: int, seed: int, taps_per_lc: int, restarts: int) -> None:
    sequences = load_sequences()
    results = load_existing_results()
    lc_values = [32, 40, 48, 64, 80, 96, 112, 128, 160, 192, 224, 256]
    lines = [
        "# k-错线性逼近诊断记录",
        "",
        "本报告只统计候选分布，不覆盖 `results.json`。",
        "",
        "## 说明",
        "",
        "- `best_period_p` 和 `power2_period_p` 都是取周期模式后截取前 1000 位，再用 BM 对这 1000 位计算线性复杂度。",
        "- 因此候选 LC 不一定等于周期长度。比如周期 128 的前 1000 位可能由更低阶递推生成，BM 得到 127、71 或更低都正常；它反映的是有限前缀的线性复杂度，而不是简单的 period 数值。",
        "- recurrence 候选使用当前 `recurrence_search` 的 taps 生成方式，并按指定 LC 目标做贪心解码诊断。",
        "",
    ]
    for sequence_id in target_ids:
        original = sequences[sequence_id]
        if sequence_id in results:
            current_bits = bits_from_record(original, results[sequence_id])
            current = diagnostic_record(sequence_id, original, current_bits, f"current_{results[sequence_id]['source']}")
        else:
            current = diagnostic_record(sequence_id, original, original, "current_missing")
        period_records = period_diagnostic_records(sequence_id, original)
        recurrence_records = recurrence_diagnostic_records(
            sequence_id,
            original,
            lc_values=lc_values,
            seed=seed,
            taps_per_lc=taps_per_lc,
            restarts=restarts,
        )
        period_top = top_records(period_records, top)
        recurrence_top = top_records(recurrence_records, top)
        lines.extend(
            [
                f"## 序列 {sequence_id}",
                "",
                "### 当前最优结果",
                "",
                *markdown_table([current]),
                "",
                f"### 周期候选 Top {top}",
                "",
                *markdown_table(period_top),
                "",
                f"### recurrence 候选 Top {top}",
                "",
                *markdown_table(recurrence_top),
                "",
                "### 判断",
                "",
                judge_sequence(current, period_top, recurrence_top),
                "",
            ]
        )
        print(
            f"[diagnose seq {sequence_id}] current={current.k_plus_lc} "
            f"period_best={period_top[0].k_plus_lc} recurrence_best={recurrence_top[0].k_plus_lc if recurrence_top else 'n/a'}",
            flush=True,
        )
    DIAGNOSTICS_PATH.write_text("\n".join(lines), encoding="utf-8")
    print(f"diagnose: wrote {DIAGNOSTICS_PATH.name}")


def diagnostic_summary(sequences: dict[int, list[int]], results: dict[int, dict], target_ids: list[int]) -> None:
    print("Diagnostics:")
    for sequence_id in target_ids:
        original = sequences[sequence_id]
        if sequence_id in results:
            log_candidate(sequence_id, original, bits_from_record(original, results[sequence_id]), "current_result")
        for period in [64, 128, 256, 512]:
            pattern, _, _ = majority_period_pattern(original, period)
            log_candidate(sequence_id, original, periodic_bits(pattern, len(original)), f"majority_period_{period}")


def analyze_error_residues(sequence_id: int, original: list[int], periods: list[int]) -> dict:
    """Analyze error position residues for given periods."""
    if sequence_id not in load_existing_results():
        return {}
    record = load_existing_results()[sequence_id]
    error_pos = record["error_positions"]
    analysis = {}
    for period in periods:
        residue_counts = [0] * period
        for pos in error_pos:
            residue_counts[pos % period] += 1
        analysis[period] = {
            "counts": residue_counts,
            "max_residue": max(range(period), key=lambda r: residue_counts[r]),
            "max_count": max(residue_counts),
            "concentration": max(residue_counts) / len(error_pos) if error_pos else 0,
        }
    return analysis


def seq6_special_search(
    sequences: dict[int, list[int]],
    results: dict[int, dict],
    seconds: float,
    seed: int,
) -> None:
    """Specialized search for seq6: period neighborhood + error structure analysis."""
    if seconds <= 0:
        return
    sequence_id = 6
    original = sequences[sequence_id]
    original_lc = berlekamp_massey(original).lc
    rng = random.Random(seed)
    start = time.time()

    print(f"[seq6-special] starting specialized search", flush=True)

    # Phase 1: Error residue analysis
    print("[seq6-special] Phase 1: analyzing error residues", flush=True)
    analysis_periods = [54, 108, 128, 256]
    analysis = analyze_error_residues(sequence_id, original, analysis_periods)

    diag_lines = [
        "# seq6 错误位置结构分析",
        "",
        "## 各周期余数分布",
        "",
    ]
    for period, info in analysis.items():
        diag_lines.append(f"### period = {period}")
        diag_lines.append(f"- 最高频余数: {info['max_residue']} (出现 {info['max_count']} 次)")
        diag_lines.append(f"- 集中度: {info['concentration']:.2%}")
        diag_lines.append(f"- 余数分布: {info['counts']}")
        diag_lines.append("")

    diag_path = ROOT / "diagnostics_seq6.md"
    diag_path.write_text("\n".join(diag_lines), encoding="utf-8")
    print(f"[seq6-special] wrote {diag_path.name}", flush=True)

    # Phase 2: Period neighborhood search with simulated annealing
    print("[seq6-special] Phase 2: period neighborhood SA search", flush=True)
    best_k_plus_lc = results.get(sequence_id, {}).get("k_plus_lc", 9999)

    # Focus on periods around 54
    target_periods = list(range(40, 81))

    period_progress = tqdm(total=len(target_periods), desc="seq6 periods", unit="p") if tqdm else None

    for period in target_periods:
        if time.time() - start >= seconds * 0.6:
            break

        pattern, cost0, cost1 = majority_period_pattern(original, period)
        bits = periodic_bits(pattern, len(original))
        current_score, current_k, current_lc = objective(original, bits)

        # SA on pattern
        max_trials = max(64, min(500, int(40000 / max(period, 1))))
        temperature_start = 3.0

        for trial in range(max_trials):
            if time.time() - start >= seconds * 0.6:
                break

            residue = rng.randrange(period)
            old_bit = pattern[residue]
            delta_k = (cost1[residue] - cost0[residue]) if old_bit == 0 else (cost0[residue] - cost1[residue])
            pattern[residue] ^= 1
            candidate_bits = periodic_bits(pattern, len(original))
            candidate_lc = berlekamp_massey(candidate_bits).lc
            candidate_k = current_k + delta_k
            candidate_score = candidate_k + candidate_lc

            temperature = max(0.05, temperature_start * (1.0 - trial / max_trials))
            accept = candidate_score <= current_score
            if not accept and candidate_score < current_score + 6:
                accept = rng.random() < math.exp((current_score - candidate_score) / temperature)

            if accept:
                current_score = candidate_score
                current_k = candidate_k
                current_lc = candidate_lc
                if candidate_lc < original_lc:
                    consider(results, sequence_id, original, candidate_bits, f"seq6_sa_period_{period}")
            else:
                pattern[residue] ^= 1

        if period_progress:
            period_progress.update(1)

    if period_progress:
        period_progress.close()

    # Phase 3: Error-residue targeted pattern correction
    print("[seq6-special] Phase 3: targeted residue correction", flush=True)
    for period in [54, 108, 128]:
        if time.time() - start >= seconds * 0.8:
            break
        if period not in analysis:
            continue

        info = analysis[period]
        pattern, cost0, cost1 = majority_period_pattern(original, period)
        bits = periodic_bits(pattern, len(original))
        current_score, current_k, current_lc = objective(original, bits)

        # Focus on high-error residues
        high_error_residues = [r for r in range(period) if info["counts"][r] > info["max_count"] * 0.6]
        if not high_error_residues:
            high_error_residues = [info["max_residue"]]

        for _ in range(200):
            if time.time() - start >= seconds * 0.8:
                break
            residue = rng.choice(high_error_residues)
            old_bit = pattern[residue]
            delta_k = (cost1[residue] - cost0[residue]) if old_bit == 0 else (cost0[residue] - cost1[residue])
            pattern[residue] ^= 1
            candidate_bits = periodic_bits(pattern, len(original))
            candidate_lc = berlekamp_massey(candidate_bits).lc
            candidate_k = current_k + delta_k
            candidate_score = candidate_k + candidate_lc

            if candidate_score <= current_score:
                current_score = candidate_score
                current_k = candidate_k
                current_lc = candidate_lc
                if candidate_lc < original_lc:
                    consider(results, sequence_id, original, candidate_bits, f"seq6_targeted_period_{period}")
            else:
                pattern[residue] ^= 1

    # Phase 4: Polynomial neighborhood search
    print("[seq6-special] Phase 4: polynomial neighborhood search", flush=True)
    sequence_mask = bits_to_mask(original)

    # Try LC values around 49 (current best) and broader range
    lc_candidates = list(range(40, 97))
    taps_progress = tqdm(total=len(lc_candidates), desc="seq6 taps", unit="lc") if tqdm else None

    for lc in lc_candidates:
        if time.time() - start >= seconds:
            break

        # Generate taps centered around current structure
        tap_options = []
        # Include common patterns
        tap_options.append([1, lc])
        tap_options.append([1, 2, lc])
        tap_options.append([1, lc - 1, lc])
        tap_options.append([1, lc // 2, lc])
        tap_options.append([1, 2, 3, lc])
        tap_options.append([1, 3, lc - 1, lc])

        # Add random taps
        for _ in range(15):
            weight = rng.choice([3, 4, 5])
            taps = {lc, 1}
            while len(taps) < min(weight, lc):
                taps.add(rng.randint(1, lc))
            tap_options.append(sorted(taps))

        for taps in tap_options:
            if time.time() - start >= seconds:
                break
            taps = sorted(set(tap for tap in taps if 1 <= tap <= lc))
            try:
                basis = recurrence_basis_masks(lc, taps)
            except Exception:
                continue

            # Try both greedy and beam decode
            for decode_name, decode_fn in [("greedy", greedy_decode), ("beam", beam_decode)]:
                candidate_mask, _ = decode_fn(sequence_mask, basis, rng, 5)
                candidate_bits = mask_to_bits(candidate_mask)
                taps_text = ",".join(map(str, taps))
                consider(results, sequence_id, original, candidate_bits, f"seq6_{decode_name}_lc{lc}_taps_{taps_text}")

        if taps_progress:
            taps_progress.update(1)

    if taps_progress:
        taps_progress.close()

    print(f"[seq6-special] search complete", flush=True)


def seq7_special_search(
    sequences: dict[int, list[int]],
    results: dict[int, dict],
    seconds: float,
    seed: int,
) -> None:
    """Specialized search for seq7: focus on LC=35-45 with various tap structures."""
    if seconds <= 0:
        return
    sequence_id = 7
    original = sequences[sequence_id]
    original_lc = berlekamp_massey(original).lc
    rng = random.Random(seed)
    start = time.time()

    print(f"[seq7-special] starting LC=35-45 focused search", flush=True)
    sequence_mask = bits_to_mask(original)

    diag_lines = [
        "# seq7 专门搜索诊断",
        "",
        "## 搜索策略",
        "",
        "- 聚焦 LC=35-45 区间",
        "- 尝试 3/4/5 taps 组合",
        "- 包含不以 1 开头的 taps",
        "- 多种 decode: greedy(20), beam(32), multistart(20)",
        "",
        "## Top 候选",
        "",
        "| rank | source | k | LC | k+LC |",
        "|---:|---|---:|---:|---:|",
    ]

    all_candidates: list[tuple[str, int, int, int]] = []

    # Phase 1: Exhaustive 3-tap search in LC=35-45
    print("[seq7-special] Phase 1: exhaustive 3-tap LC=35-45", flush=True)
    for lc in range(35, 46):
        if time.time() - start >= seconds * 0.2:
            break
        for a in range(2, lc):
            for b in range(a + 1, lc):
                taps = [a, b, lc]
                try:
                    basis = recurrence_basis_masks(lc, taps)
                except Exception:
                    continue

                for decode_name, decode_fn, kwargs in [
                    ("greedy20", greedy_decode, {"restarts": 20}),
                    ("beam32", beam_decode, {"restarts": 10, "beam_width": 32}),
                ]:
                    candidate_mask, _ = decode_fn(sequence_mask, basis, rng, **kwargs)
                    candidate_bits = mask_to_bits(candidate_mask)
                    k_plus_lc, k, actual_lc = objective(original, candidate_bits)
                    taps_text = ",".join(map(str, taps))
                    source = f"{decode_name}_lc{lc}_taps_{taps_text}"
                    all_candidates.append((source, k, actual_lc, k_plus_lc))
                    consider(results, sequence_id, original, candidate_bits, source)

    # Phase 2: Exhaustive 4-tap search in LC=35-45
    print("[seq7-special] Phase 2: exhaustive 4-tap LC=35-45", flush=True)
    for lc in range(35, 46):
        if time.time() - start >= seconds * 0.4:
            break
        for a in range(2, min(lc - 2, 15)):
            for b in range(a + 1, lc - 1):
                for c in range(b + 1, lc):
                    if time.time() - start >= seconds * 0.4:
                        break
                    taps = [a, b, c, lc]
                    try:
                        basis = recurrence_basis_masks(lc, taps)
                    except Exception:
                        continue

                    candidate_mask, _ = greedy_decode(sequence_mask, basis, rng, 15)
                    candidate_bits = mask_to_bits(candidate_mask)
                    k_plus_lc, k, actual_lc = objective(original, candidate_bits)
                    taps_text = ",".join(map(str, taps))
                    source = f"greedy15_lc{lc}_taps_{taps_text}"
                    all_candidates.append((source, k, actual_lc, k_plus_lc))
                    consider(results, sequence_id, original, candidate_bits, source)

    # Phase 3: 5-tap patterns in LC=35-45
    print("[seq7-special] Phase 3: 5-tap LC=35-45", flush=True)
    for lc in range(35, 46):
        if time.time() - start >= seconds * 0.55:
            break
        # Generate diverse 5-tap patterns
        for _ in range(200):
            if time.time() - start >= seconds * 0.55:
                break
            taps = sorted(rng.sample(range(2, lc), min(4, lc - 2)))
            taps.append(lc)
            taps = sorted(set(taps))
            if len(taps) < 4:
                continue
            try:
                basis = recurrence_basis_masks(lc, taps)
            except Exception:
                continue

            for decode_name, decode_fn, kwargs in [
                ("greedy20", greedy_decode, {"restarts": 20}),
                ("beam32", beam_decode, {"restarts": 10, "beam_width": 32}),
            ]:
                candidate_mask, _ = decode_fn(sequence_mask, basis, rng, **kwargs)
                candidate_bits = mask_to_bits(candidate_mask)
                k_plus_lc, k, actual_lc = objective(original, candidate_bits)
                taps_text = ",".join(map(str, taps))
                source = f"{decode_name}_lc{lc}_taps_{taps_text}"
                all_candidates.append((source, k, actual_lc, k_plus_lc))
                consider(results, sequence_id, original, candidate_bits, source)

    # Phase 4: Random exploration with very high restarts
    print("[seq7-special] Phase 4: random with very high restarts", flush=True)
    while time.time() - start < seconds:
        lc = rng.randint(32, 64)
        weight = rng.choice([3, 4, 4, 5, 5])
        taps = sorted(rng.sample(range(1, lc), min(weight - 1, lc - 1)))
        taps.append(lc)
        taps = sorted(set(taps))
        if len(taps) < 3:
            continue
        try:
            basis = recurrence_basis_masks(lc, taps)
        except Exception:
            continue

        for decode_name, decode_fn, kwargs in [
            ("greedy25", greedy_decode, {"restarts": 25}),
            ("beam40", beam_decode, {"restarts": 12, "beam_width": 40}),
            ("multistart25", multi_start_coordinate_descent, {"restarts": 25}),
        ]:
            candidate_mask, _ = decode_fn(sequence_mask, basis, rng, **kwargs)
            candidate_bits = mask_to_bits(candidate_mask)
            k_plus_lc, k, actual_lc = objective(original, candidate_bits)
            taps_text = ",".join(map(str, taps))
            source = f"{decode_name}_lc{lc}_taps_{taps_text}"
            all_candidates.append((source, k, actual_lc, k_plus_lc))
            consider(results, sequence_id, original, candidate_bits, source)

    # Write diagnostics
    all_candidates.sort(key=lambda x: x[3])
    top50 = all_candidates[:50]
    for rank, (source, k, lc, klc) in enumerate(top50, 1):
        diag_lines.append(f"| {rank} | `{source}` | {k} | {lc} | {klc} |")

    diag_lines.extend([
        "",
        "## 分析",
        "",
        f"- 搜索候选总数: {len(all_candidates)}",
        f"- 最佳 k+LC: {top50[0][3] if top50 else 'N/A'}",
        f"- 当前最优: {results.get(sequence_id, {}).get('k_plus_lc', 'N/A')}",
        "",
    ])

    diag_path = ROOT / "diagnostics_seq7.md"
    diag_path.write_text("\n".join(diag_lines), encoding="utf-8")
    print(f"[seq7-special] wrote {diag_path.name}", flush=True)
    print(f"[seq7-special] search complete, top candidate: {top50[0] if top50 else 'none'}", flush=True)


def seq7_refine_search(
    sequences: dict[int, list[int]],
    results: dict[int, dict],
    seconds: float,
    seed: int,
) -> None:
    """Refine seq7 result: start from current best, do local bit flips to reduce k+LC."""
    if seconds <= 0:
        return
    sequence_id = 7
    original = sequences[sequence_id]
    original_lc = berlekamp_massey(original).lc
    rng = random.Random(seed)
    start = time.time()

    print(f"[seq7-refine] starting local refinement from current best", flush=True)

    if sequence_id not in results:
        print("[seq7-refine] no existing result, skipping")
        return

    # Start from current best
    current_record = results[sequence_id]
    current_bits = bits_from_record(original, current_record)
    current_score, current_k, current_lc = objective(original, current_bits)
    print(f"[seq7-refine] starting: k={current_k} lc={current_lc} k+lc={current_score}", flush=True)

    best_bits = current_bits[:]
    best_score, best_k, best_lc = current_score, current_k, current_lc

    diag_lines = [
        "# seq7 精炼搜索诊断",
        "",
        f"起始: k={current_k}, LC={current_lc}, k+LC={current_score}",
        "",
        "## 改进记录",
        "",
    ]

    iteration = 0
    while time.time() - start < seconds:
        iteration += 1
        if iteration % 10000 == 0:
            elapsed = time.time() - start
            print(f"[seq7-refine] iter={iteration} elapsed={elapsed:.0f}s best={best_score} (k={best_k} lc={best_lc})", flush=True)

        # Pick a random position to flip
        pos = rng.randrange(len(original))

        # Flip and evaluate
        current_bits[pos] ^= 1
        new_score, new_k, new_lc = objective(original, current_bits)

        # SA acceptance
        temperature = max(0.1, 5.0 * (1.0 - (time.time() - start) / seconds))
        accept = new_score <= current_score
        if not accept and new_score < current_score + 4:
            accept = rng.random() < math.exp((current_score - new_score) / temperature)

        if accept:
            current_score = new_score
            current_k = new_k
            current_lc = new_lc
            if new_score < best_score and new_lc < original_lc:
                best_score = new_score
                best_k = new_k
                best_lc = new_lc
                best_bits = current_bits[:]
                print(
                    f"[seq7-refine] improved: k={best_k} lc={best_lc} k+lc={best_score} iter={iteration}",
                    flush=True,
                )
                consider(results, sequence_id, original, best_bits, f"seq7_refine_iter{iteration}")
        else:
            current_bits[pos] ^= 1

    # Also try: start from multiple LFSR decodes and do local refinement
    print("[seq7-refine] trying LFSR seeds with local refinement", flush=True)
    sequence_mask = bits_to_mask(original)

    while time.time() - start < seconds:
        # Pick taps
        lc = rng.randint(32, 56)
        weight = rng.choice([3, 4])
        taps = sorted(rng.sample(range(1, lc), min(weight - 1, lc - 1)))
        taps.append(lc)
        taps = sorted(set(taps))
        if len(taps) < 3:
            continue
        try:
            basis = recurrence_basis_masks(lc, taps)
        except Exception:
            continue

        # Decode
        candidate_mask, _ = greedy_decode(sequence_mask, basis, rng, 10)
        candidate_bits = mask_to_bits(candidate_mask)
        score, k, lc_actual = objective(original, candidate_bits)

        if score >= best_score:
            continue

        # Local refine
        for _ in range(5000):
            if time.time() - start >= seconds:
                break
            pos = rng.randrange(len(original))
            candidate_bits[pos] ^= 1
            new_score, new_k, new_lc = objective(original, candidate_bits)
            if new_score <= score:
                score = new_score
                k = new_k
                lc_actual = new_lc
                if new_score < best_score and new_lc < original_lc:
                    best_score = new_score
                    best_k = new_k
                    best_lc = new_lc
                    best_bits = candidate_bits[:]
                    taps_text = ",".join(map(str, taps))
                    print(
                        f"[seq7-refine] LFSR improved: k={best_k} lc={best_lc} k+lc={best_score} taps={taps_text}",
                        flush=True,
                    )
                    consider(results, sequence_id, original, best_bits, f"seq7_refine_lfsr_taps_{taps_text}")
            else:
                candidate_bits[pos] ^= 1

    diag_lines.extend([
        f"最终最佳: k={best_k}, LC={best_lc}, k+LC={best_score}",
        "",
    ])

    diag_path = ROOT / "diagnostics_seq7_refine.md"
    diag_path.write_text("\n".join(diag_lines), encoding="utf-8")
    print(f"[seq7-refine] complete: best k={best_k} lc={best_lc} k+lc={best_score}", flush=True)


def add_xor_equivalence(solver, left: int, right: int, out: int) -> None:
    # out = left xor right
    solver.add_clause([-left, -right, -out])
    solver.add_clause([-left, right, out])
    solver.add_clause([left, -right, out])
    solver.add_clause([left, right, -out])


def sat_lc_worker(
    original_bits: list[int],
    lc_limit: int,
    k_limit: int,
    fixed_coeffs: list[int] | None,
    fixed_bits: list[int] | None,
    queue,
) -> None:
    try:
        add_local_venv_site_packages()
        from pysat.card import CardEnc, EncType
        from pysat.solvers import Solver

        n = len(original_bits)
        next_var = 1

        def alloc() -> int:
            nonlocal next_var
            var = next_var
            next_var += 1
            return var

        x_vars = [alloc() for _ in range(n)]
        c_vars = [0] + [alloc() for _ in range(lc_limit)]
        e_vars = [alloc() for _ in range(n)]

        with Solver(name=SAT_SOLVER_NAME) as solver:
            if fixed_coeffs is not None:
                for tap in range(1, lc_limit + 1):
                    coeff = fixed_coeffs[tap] if tap < len(fixed_coeffs) else 0
                    solver.add_clause([c_vars[tap] if coeff else -c_vars[tap]])
            if fixed_bits is not None:
                for i, bit in enumerate(fixed_bits):
                    solver.add_clause([x_vars[i] if bit else -x_vars[i]])

            for i, bit in enumerate(original_bits):
                x = x_vars[i]
                e = e_vars[i]
                if bit == 0:
                    solver.add_clause([-e, x])
                    solver.add_clause([e, -x])
                else:
                    solver.add_clause([-e, -x])
                    solver.add_clause([e, x])

            if k_limit < 0:
                queue.put({"status": "UNSAT"})
                return
            card = CardEnc.atmost(
                lits=e_vars,
                bound=k_limit,
                top_id=next_var - 1,
                encoding=EncType.seqcounter,
            )
            for clause in card.clauses:
                solver.add_clause(clause)
            next_var = card.nv + 1

            for pos in range(lc_limit, n):
                parity_terms = [x_vars[pos]]
                if fixed_coeffs is not None:
                    for tap in range(1, lc_limit + 1):
                        if tap < len(fixed_coeffs) and fixed_coeffs[tap]:
                            parity_terms.append(x_vars[pos - tap])
                else:
                    for tap in range(1, lc_limit + 1):
                        and_var = alloc()
                        c = c_vars[tap]
                        x_prev = x_vars[pos - tap]
                        solver.add_clause([-and_var, c])
                        solver.add_clause([-and_var, x_prev])
                        solver.add_clause([and_var, -c, -x_prev])
                        parity_terms.append(and_var)

                if len(parity_terms) == 1:
                    solver.add_clause([-parity_terms[0]])
                else:
                    prev = parity_terms[0]
                    for term in parity_terms[1:]:
                        out = alloc()
                        add_xor_equivalence(solver, prev, term, out)
                        prev = out
                    solver.add_clause([-prev])

            sat = solver.solve()
            if not sat:
                queue.put({"status": "UNSAT"})
                return
            model = set(solver.get_model())
            bits = [1 if var in model else 0 for var in x_vars]
            queue.put({"status": "SAT", "bits": bits})
    except Exception as exc:
        queue.put({"status": "ERROR", "error": repr(exc)})


def solve_sat_lc_with_timeout(
    original: list[int],
    lc_limit: int,
    k_limit: int,
    timeout: float,
    fixed_coeffs: list[int] | None = None,
    fixed_bits: list[int] | None = None,
) -> dict:
    ctx = mp.get_context("fork" if "fork" in mp.get_all_start_methods() else "spawn")
    queue = ctx.Queue()
    process = ctx.Process(target=sat_lc_worker, args=(original, lc_limit, k_limit, fixed_coeffs, fixed_bits, queue))
    started = time.time()
    process.start()
    process.join(timeout)
    elapsed = time.time() - started
    if process.is_alive():
        process.terminate()
        process.join()
        return {"status": "TIMEOUT", "elapsed": elapsed}
    if not queue.empty():
        result = queue.get()
    else:
        result = {"status": "ERROR", "error": f"worker exited with code {process.exitcode}"}
    result["elapsed"] = elapsed
    return result


def sat_search_cases(sequence_id: int, current_best: int | None) -> list[tuple[str, int, int]]:
    cases: list[tuple[str, int, int]] = []
    if sequence_id == 7:
        for lc_limit in range(36, 46):
            cases.append(("target_seq7", lc_limit, 428 - lc_limit))
    elif sequence_id == 6:
        for lc_limit in range(49, 71):
            cases.append(("target_seq6", lc_limit, 435 - lc_limit))
    elif current_best is not None:
        start_lc = max(8, min(80, current_best // 4))
        end_lc = min(128, max(start_lc, current_best // 2))
        for lc_limit in range(start_lc, end_lc + 1):
            cases.append((f"target_seq{sequence_id}", lc_limit, current_best - 1 - lc_limit))
    return [(label, lc_limit, k_limit) for label, lc_limit, k_limit in cases if k_limit >= 0]


def sat_fixed_sanity_cases(
    sequence_id: int,
    original: list[int],
    results: dict[int, dict],
) -> list[tuple[str, int, int, list[int], list[int]]]:
    if sequence_id != 7 or sequence_id not in results:
        return []
    current_bits = bits_from_record(original, results[sequence_id])
    bm = berlekamp_massey(current_bits)
    k = results[sequence_id]["k"]
    return [
        ("sanity_current_seq7_fixed_candidate", max(36, bm.lc), k, bm.coeffs, current_bits),
        ("sanity_loose_seq7_fixed_candidate", 80, 450, bm.coeffs, current_bits),
    ]


def write_sat_diagnostic_header(target_ids: list[int], seconds: float, per_case_timeout: float) -> None:
    lines = [
        "# SAT 固定 LC 上界搜索记录",
        "",
        f"- target_ids: `{target_ids}`",
        f"- total_seconds: `{seconds}`",
        f"- per_case_timeout: `{per_case_timeout}`",
        "",
        "| sequence_id | label | L | K | status | elapsed | k | LC | k+LC | source |",
        "|---:|---|---:|---:|---|---:|---:|---:|---:|---|",
    ]
    SAT_DIAGNOSTICS_PATH.write_text("\n".join(lines) + "\n", encoding="utf-8")


def append_sat_diagnostic(row: dict) -> None:
    line = (
        f"| {row.get('sequence_id')} | `{row.get('label')}` | {row.get('lc_limit')} | {row.get('k_limit')} | "
        f"{row.get('status')} | {row.get('elapsed', 0.0):.2f} | {row.get('k', '')} | "
        f"{row.get('lc', '')} | {row.get('k_plus_lc', '')} | `{row.get('source', '')}` |\n"
    )
    with SAT_DIAGNOSTICS_PATH.open("a", encoding="utf-8") as handle:
        handle.write(line)


def sat_search(
    sequences: dict[int, list[int]],
    results: dict[int, dict],
    target_ids: list[int],
    seconds: float,
    per_case_timeout: float,
) -> None:
    if seconds <= 0:
        return
    add_local_venv_site_packages()
    started = time.time()
    write_sat_diagnostic_header(target_ids, seconds, per_case_timeout)
    print(f"sat: target={target_ids} per_case_timeout={per_case_timeout}", flush=True)

    ordered_targets = [sid for sid in [7, 6] if sid in target_ids] + [sid for sid in target_ids if sid not in (7, 6)]
    for sequence_id in ordered_targets:
        original = sequences[sequence_id]
        current_best = results.get(sequence_id, {}).get("k_plus_lc")
        cases = [
            (label, lc_limit, k_limit, fixed_coeffs, fixed_bits)
            for label, lc_limit, k_limit, fixed_coeffs, fixed_bits in sat_fixed_sanity_cases(sequence_id, original, results)
        ]
        cases.extend((label, lc_limit, k_limit, None, None) for label, lc_limit, k_limit in sat_search_cases(sequence_id, current_best))
        for label, lc_limit, k_limit, fixed_coeffs, fixed_bits in cases:
            remaining = seconds - (time.time() - started)
            if remaining <= 0:
                print("sat: total time budget exhausted", flush=True)
                return
            timeout = max(1.0, min(per_case_timeout, remaining))
            print(
                f"[sat seq {sequence_id}] {label} L={lc_limit} K={k_limit} timeout={timeout:.1f}s",
                flush=True,
            )
            result = solve_sat_lc_with_timeout(
                original,
                lc_limit,
                k_limit,
                timeout,
                fixed_coeffs=fixed_coeffs,
                fixed_bits=fixed_bits,
            )
            row = {
                "sequence_id": sequence_id,
                "label": label,
                "lc_limit": lc_limit,
                "k_limit": k_limit,
                "status": result["status"],
                "elapsed": result.get("elapsed", 0.0),
                "k": "",
                "lc": "",
                "k_plus_lc": "",
                "source": "",
            }
            if result["status"] == "SAT":
                bits = result["bits"]
                k_plus_lc, k, actual_lc = objective(original, bits)
                source = f"sat_{label}_L{lc_limit}_K{k_limit}"
                row.update({"k": k, "lc": actual_lc, "k_plus_lc": k_plus_lc, "source": source})
                print(
                    f"[sat seq {sequence_id}] SAT k={k} lc={actual_lc} k+lc={k_plus_lc}",
                    flush=True,
                )
                if actual_lc <= lc_limit and k <= k_limit:
                    consider(results, sequence_id, original, bits, source)
                else:
                    row["status"] = "SAT_INVALID"
            elif result["status"] == "ERROR":
                row["source"] = result.get("error", "")
                print(f"[sat seq {sequence_id}] ERROR {result.get('error', '')}", flush=True)
            else:
                print(f"[sat seq {sequence_id}] {result['status']}", flush=True)
            append_sat_diagnostic(row)


def run_search(
    seconds: float,
    seed: int,
    target_ids: list[int],
    strategy: str,
    beam_size: int,
    steps: int,
    flip_count: int,
    sat_timeout: float,
    residual_depth: int,
    residual_beam_size: int,
    residual_max_period: int,
    residual_local_keep: int,
    refine_rounds: int,
) -> None:
    sequences = load_sequences()
    results = load_existing_results()
    print("Original linear complexities:")
    for sid, bits in sequences.items():
        print(f"  seq {sid}: LC={berlekamp_massey(bits).lc}, weight={sum(bits)}")
    diagnostic_summary(sequences, results, target_ids)
    if strategy not in {"sat", "residual", "capped-bm", "refine"}:
        for sid, original in sequences.items():
            for bits, source in baseline_candidates(original):
                consider(results, sid, original, bits, source)
    if strategy == "power2":
        power2_pattern_search(sequences, results, target_ids, seconds=seconds, seed=seed + 11)
    elif strategy == "local":
        local_flip_search(sequences, results, target_ids, seconds=seconds, seed=seed + 23)
    elif strategy == "recurrence":
        recurrence_search(sequences, results, seconds=seconds, seed=seed + 37, target_ids=target_ids)
    elif strategy == "original":
        original_small_flip_search(sequences, results, target_ids, seconds=seconds, seed=seed + 41, max_flip_count=flip_count)
    elif strategy == "capped-bm":
        capped_bm_search(sequences, results, target_ids)
    elif strategy == "residual":
        dynamic_residual_period_search(
            sequences,
            results,
            target_ids,
            seconds=seconds,
            max_depth=residual_depth,
            beam_size=residual_beam_size,
            max_period=residual_max_period,
            local_keep=residual_local_keep,
        )
    elif strategy == "refine":
        single_flip_refinement_search(sequences, results, target_ids, max_rounds=refine_rounds)
    elif strategy == "beam":
        beam_flip_search(
            sequences,
            results,
            target_ids,
            seconds=seconds,
            seed=seed + 53,
            beam_size=beam_size,
            steps=steps,
            flip_count=flip_count,
        )
    elif strategy == "all":
        capped_bm_search(sequences, results, target_ids)
        single_flip_refinement_search(sequences, results, target_ids, max_rounds=refine_rounds)
        residual_seconds = seconds * 0.35
        power_seconds = seconds * 0.10
        local_seconds = seconds * 0.10
        original_seconds = seconds * 0.15
        beam_seconds = seconds * 0.15
        recurrence_seconds = seconds - residual_seconds - power_seconds - local_seconds - original_seconds - beam_seconds
        dynamic_residual_period_search(
            sequences,
            results,
            target_ids,
            seconds=residual_seconds,
            max_depth=residual_depth,
            beam_size=residual_beam_size,
            max_period=residual_max_period,
            local_keep=residual_local_keep,
        )
        power2_pattern_search(sequences, results, target_ids, seconds=power_seconds, seed=seed + 11)
        local_flip_search(sequences, results, target_ids, seconds=local_seconds, seed=seed + 23)
        original_small_flip_search(sequences, results, target_ids, seconds=original_seconds, seed=seed + 41, max_flip_count=flip_count)
        beam_flip_search(
            sequences,
            results,
            target_ids,
            seconds=beam_seconds,
            seed=seed + 53,
            beam_size=beam_size,
            steps=steps,
            flip_count=flip_count,
        )
        recurrence_search(sequences, results, seconds=recurrence_seconds, seed=seed + 37, target_ids=target_ids)
    elif strategy == "seq6-special":
        if 6 not in target_ids:
            target_ids = [6] + [t for t in target_ids if t != 6]
        seq6_special_search(sequences, results, seconds=seconds, seed=seed + 67)
    elif strategy == "seq7-special":
        if 7 not in target_ids:
            target_ids = [7] + [t for t in target_ids if t != 7]
        seq7_special_search(sequences, results, seconds=seconds, seed=seed + 71)
    elif strategy == "special":
        seq6_seconds = seconds * 0.5
        seq7_seconds = seconds - seq6_seconds
        if 6 in target_ids:
            seq6_special_search(sequences, results, seconds=seq6_seconds, seed=seed + 67)
        if 7 in target_ids:
            seq7_special_search(sequences, results, seconds=seq7_seconds, seed=seed + 71)
    elif strategy == "seq7-refine":
        if 7 not in target_ids:
            target_ids = [7] + [t for t in target_ids if t != 7]
        seq7_refine_search(sequences, results, seconds=seconds, seed=seed + 73)
    elif strategy == "sat":
        sat_search(sequences, results, target_ids, seconds=seconds, per_case_timeout=sat_timeout)
    else:
        raise ValueError(f"Unknown strategy: {strategy}")
    verify_results()
    write_report()
    write_plot()


def verify_results() -> None:
    sequences = load_sequences()
    if not RESULTS_PATH.exists():
        raise FileNotFoundError(RESULTS_PATH)
    payload = json.loads(RESULTS_PATH.read_text(encoding="utf-8"))
    rows = payload.get("results", [])
    if sorted(row["sequence_id"] for row in rows) != list(range(1, 8)):
        raise ValueError("results.json must contain sequence_id 1..7")
    for row in rows:
        sid = int(row["sequence_id"])
        original = sequences[sid]
        errors = row["error_positions"]
        if len(errors) != len(set(errors)):
            raise ValueError(f"seq {sid}: duplicate error positions")
        if any(pos < 0 or pos >= N for pos in errors):
            raise ValueError(f"seq {sid}: out-of-range error position")
        approx = original[:]
        for pos in errors:
            approx[pos] ^= 1
        actual_errors = error_positions(original, approx)
        if len(actual_errors) != row["k"]:
            raise ValueError(f"seq {sid}: k mismatch")
        bm = berlekamp_massey(approx)
        if bm.lc != row["approx_lc"]:
            raise ValueError(f"seq {sid}: LC mismatch {bm.lc} != {row['approx_lc']}")
        if bm.coeffs != row["minimal_polynomial_coeffs"]:
            raise ValueError(f"seq {sid}: polynomial coefficient mismatch")
        if not verify_polynomial(approx, bm.coeffs):
            raise ValueError(f"seq {sid}: polynomial does not generate sequence")
        original_lc = berlekamp_massey(original).lc
        if bm.lc >= original_lc:
            raise ValueError(f"seq {sid}: approximation LC is not lower than original LC")
    print("verify: all results are valid")


def write_report() -> None:
    payload = json.loads(RESULTS_PATH.read_text(encoding="utf-8"))
    rows = payload["results"]
    lines = [
        "# 第五届密码数学挑战赛赛题一结果",
        "",
        "目标：对每条长度为 1000 的二元序列给出一条 k-错线性逼近序列，使 `k + LC` 尽可能小。",
        "",
        "## 汇总",
        "",
        "| 序列 | 原始 LC | k | 逼近 LC | k+LC | 得分 | 来源 |",
        "|---:|---:|---:|---:|---:|---:|---|",
    ]
    for row in rows:
        lines.append(
            f"| {row['sequence_id']} | {row['original_lc']} | {row['k']} | {row['approx_lc']} | "
            f"{row['k_plus_lc']} | {row['score']:.6f} | {row['source']} |"
        )
    lines.extend(["", f"总分：`{payload['total_score']:.6f}`", "", "## 逐条结果", ""])
    for row in rows:
        lines.extend(
            [
                f"### 序列 {row['sequence_id']}",
                "",
                f"- 极小多项式：`{row['minimal_polynomial']}`",
                f"- k：`{row['k']}`",
                f"- 逼近序列线性复杂度：`{row['approx_lc']}`",
                f"- k + LC：`{row['k_plus_lc']}`",
                f"- 错误比特位置：`{row['error_positions']}`",
                "",
            ]
        )
    SUBMISSION_PATH.write_text("\n".join(lines), encoding="utf-8")
    print(f"report: wrote {SUBMISSION_PATH.name}")


def write_plot() -> None:
    try:
        mpl_config = ROOT / ".mplconfig"
        font_config = ROOT / ".fontconfig"
        mpl_config.mkdir(exist_ok=True)
        font_config.mkdir(exist_ok=True)
        os.environ.setdefault("MPLCONFIGDIR", str(mpl_config))
        os.environ.setdefault("XDG_CACHE_HOME", str(font_config))
        import matplotlib

        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except Exception as exc:
        print(f"plot: skipped ({exc})")
        return
    payload = json.loads(RESULTS_PATH.read_text(encoding="utf-8"))
    rows = payload["results"]
    labels = [str(row["sequence_id"]) for row in rows]
    k_values = [row["k"] for row in rows]
    lc_values = [row["approx_lc"] for row in rows]
    fig, ax = plt.subplots(figsize=(9, 5))
    x = range(len(rows))
    ax.bar(x, lc_values, label="LC")
    ax.bar(x, k_values, bottom=lc_values, label="k")
    ax.set_xticks(list(x), labels)
    ax.set_xlabel("Sequence")
    ax.set_ylabel("k + LC")
    ax.set_title("k-error linear approximation results")
    ax.legend()
    fig.tight_layout()
    fig.savefig(SUMMARY_PNG, dpi=160)
    plt.close(fig)
    print(f"plot: wrote {SUMMARY_PNG.name}")


def self_test() -> None:
    sample = [1, 1, 1, 0, 0, 0, 1, 0, 0, 1, 1, 0, 1, 0, 1]
    sample_bm = berlekamp_massey(sample)
    if sample_bm.lc != 4:
        raise AssertionError(f"15-bit sample LC expected 4, got {sample_bm.lc}")
    sample18 = [1, 1, 1, 0, 0, 0, 1, 0, 0, 1, 1, 0, 1, 0, 1, 1, 1, 0]
    if berlekamp_massey(sample18).lc != 14:
        raise AssertionError("18-bit sample original LC expected 14")
    sample18[17] = 1
    if berlekamp_massey(sample18).lc != 4:
        raise AssertionError("18-bit sample approximation LC expected 4")
    print("self-test: ok")


def main() -> None:
    argv = sys.argv[1:]
    commands = {"search", "diagnose", "verify", "report", "self-test"}
    if argv and argv[0] not in commands and argv[0] not in {"-h", "--help"}:
        argv = ["search"] + argv
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    search = sub.add_parser("search", help="search for approximations")
    search.add_argument("--seconds", type=float, default=1800.0, help="recurrence search time budget")
    search.add_argument("--seed", type=int, default=20260516)
    search.add_argument("--target-seqs", default="1,2,3,6,7", help="comma-separated sequence ids to spend timed search on")
    search.add_argument(
        "--strategy",
        choices=[
            "all",
            "power2",
            "local",
            "recurrence",
            "original",
            "capped-bm",
            "residual",
            "refine",
            "beam",
            "seq6-special",
            "seq7-special",
            "special",
            "seq7-refine",
            "sat",
        ],
        default="all",
        help="timed search strategy after the baseline pass",
    )
    search.add_argument("--beam-size", type=int, default=24)
    search.add_argument("--steps", type=int, default=80)
    search.add_argument("--flip-count", type=int, default=8)
    search.add_argument("--sat-timeout", type=float, default=30.0, help="wall-clock seconds per SAT case")
    search.add_argument("--residual-depth", type=int, default=8)
    search.add_argument("--residual-beam-size", type=int, default=80)
    search.add_argument("--residual-max-period", type=int, default=96)
    search.add_argument("--residual-local-keep", type=int, default=40)
    search.add_argument("--refine-rounds", type=int, default=5)
    diagnose = sub.add_parser("diagnose", help="write diagnostics.md without updating results.json")
    diagnose.add_argument("--target-seqs", default="1,2,3,6,7")
    diagnose.add_argument("--top", type=int, default=20)
    diagnose.add_argument("--seed", type=int, default=20260516)
    diagnose.add_argument("--recurrence-taps", type=int, default=12)
    diagnose.add_argument("--restarts", type=int, default=3)
    sub.add_parser("verify", help="verify results.json")
    sub.add_parser("report", help="write submission.md and summary.png")
    sub.add_parser("self-test", help="run built-in BM tests")
    args = parser.parse_args(argv)

    if args.command == "search":
        self_test()
        run_search(
            seconds=args.seconds,
            seed=args.seed,
            target_ids=parse_sequence_ids(args.target_seqs),
            strategy=args.strategy,
            beam_size=args.beam_size,
            steps=args.steps,
            flip_count=args.flip_count,
            sat_timeout=args.sat_timeout,
            residual_depth=args.residual_depth,
            residual_beam_size=args.residual_beam_size,
            residual_max_period=args.residual_max_period,
            residual_local_keep=args.residual_local_keep,
            refine_rounds=args.refine_rounds,
        )
    elif args.command == "diagnose":
        run_diagnose(
            target_ids=parse_sequence_ids(args.target_seqs),
            top=args.top,
            seed=args.seed,
            taps_per_lc=args.recurrence_taps,
            restarts=args.restarts,
        )
    elif args.command == "verify":
        verify_results()
    elif args.command == "report":
        write_report()
        write_plot()
    elif args.command == "self-test":
        self_test()


if __name__ == "__main__":
    main()
