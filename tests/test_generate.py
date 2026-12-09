"""Offline tests: option validation, price maths and the model catalog. No API calls, no google-genai needed.

Run:  python -m unittest discover -s tests
"""
import base64
import importlib.util
import io
import json
import os
import tempfile
import time
import unittest
from contextlib import redirect_stderr, redirect_stdout
from datetime import timedelta
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

SCRIPT = Path(__file__).resolve().parent.parent / "skills" / "nano-banana" / "scripts" / "generate.py"
spec = importlib.util.spec_from_file_location("generate", SCRIPT)
generate = importlib.util.module_from_spec(spec)
spec.loader.exec_module(generate)
nb_shared = generate.nb_shared

# The spending ledger and the exchange-rate cache go to a throwaway folder, never to the real user folders.
STATE = tempfile.TemporaryDirectory()
ISOLATED = {"NANO_BANANA_STATE_DIR": str(Path(STATE.name) / "state"),
            "NANO_BANANA_CACHE_DIR": str(Path(STATE.name) / "cache")}
os.environ.update(ISOLATED)

NO_CONFIG = Path(__file__).resolve().parent / "no-such-config.json"
CLEAN_ENV = {**{k: v for k, v in os.environ.items() if not k.startswith("NANO_BANANA_")}, **ISOLATED}


def tearDownModule():
    STATE.cleanup()


def reset_ledger():
    nb_shared.ledger_path().unlink(missing_ok=True)


def parse(*argv):
    args = generate.build_parser().parse_args(list(argv))
    generate.apply_settings(args, env={}, config_file=NO_CONFIG)
    return args


class CheckTests(unittest.TestCase):
    def problems(self, *argv):
        args = parse(*argv)
        return generate.check(args, generate.MODELS[args.model])

    def test_defaults_are_valid(self):
        self.assertEqual(self.problems("a red apple"), [])

    def test_prompt_required(self):
        self.assertTrue(self.problems())

    def test_512_only_on_model_2(self):
        self.assertTrue(self.problems("x", "-s", "512"))
        self.assertEqual(self.problems("x", "-m", "2", "-s", "512"), [])

    def test_extreme_ratio_not_on_pro(self):
        self.assertTrue(self.problems("x", "-m", "pro", "-a", "1:8"))
        self.assertEqual(self.problems("x", "-m", "2.1", "-a", "1:8"), [])

    def test_thinking_levels_per_model(self):
        self.assertEqual(self.problems("x", "-t", "medium"), [])
        self.assertTrue(self.problems("x", "-m", "lite", "-t", "medium"))
        self.assertTrue(self.problems("x", "-m", "pro", "-t", "high"))

    def test_search_not_on_lite(self):
        self.assertTrue(self.problems("x", "-m", "lite", "--search"))

    def test_batch_rules(self):
        self.assertEqual(self.problems("x", "--batch"), [])
        self.assertTrue(self.problems("x", "--batch", "--follow-up"))
        self.assertTrue(self.problems("x", "--batch", "--format", "jpeg"))
        self.assertTrue(self.problems("x", "-m", "pro", "--batch"))  # no verified batch price

    def test_png_refused_where_the_api_only_returns_jpeg(self):
        # A live check on 28 Nov 2026: 2.1, 2 and lite answer --format png with HTTP 400.
        for model in ("2.1", "2", "lite"):
            problems = self.problems("x", "-m", model, "--format", "png")
            self.assertTrue(any("finish.py" in p for p in problems), model)
            self.assertEqual(self.problems("x", "-m", model, "--format", "jpeg"), [], model)
        self.assertEqual(self.problems("x", "-m", "pro", "--format", "png"), [])  # not checked live, still allowed

    def test_no_store_and_follow_up_conflict(self):
        self.assertTrue(self.problems("x", "--no-store", "--follow-up"))

    def test_too_many_and_missing_inputs(self):
        self.assertTrue(self.problems("x", "-i", "does-not-exist.png"))
        many = [item for _ in range(15) for item in ("-i", "does-not-exist.png")]
        self.assertTrue(any("At most 14" in p for p in self.problems("x", *many)))


class PriceTests(unittest.TestCase):
    def test_estimate_standard_and_batch(self):
        args = parse("x", "-n", "4")
        model = generate.MODELS["2.1"]
        self.assertAlmostEqual(generate.estimate_usd(args, model), 0.0336 * 4)
        args = parse("x", "-n", "4", "--batch")
        self.assertAlmostEqual(generate.estimate_usd(args, model), 0.0168 * 4)

    def test_usd_needs_no_network(self):
        self.assertEqual(generate.fx_rate("usd"), (1.0, "USD"))

    def test_money_formatting(self):
        self.assertEqual(generate.money(0.0336, (22.0, "CNB rate of 26.11.2026"), "CZK"),
                         "0.0336 USD (~ 0.74 CZK, CNB rate of 26.11.2026)")
        self.assertEqual(generate.money(0.0336, None, "EUR"), "0.0336 USD")


class CatalogTests(unittest.TestCase):
    def test_every_model_is_complete(self):
        required = {"id", "name", "sizes", "per_million_image_tokens", "per_million_text_tokens",
                    "per_million_input_tokens", "thinking", "search", "extreme_aspect_ratios", "max_input_images"}
        for key, model in generate.MODELS.items():
            self.assertTrue(required <= set(model), key)
            for size, price in model["sizes"].items():
                self.assertGreater(price["price"], 0, f"{key} {size}")
                if price["batch"] is not None:
                    self.assertLess(price["batch"], price["price"], f"{key} {size}")

    def test_per_image_price_matches_token_rate(self):
        # Google's per-image prices are image tokens times the image rate; 1K images are 1120 tokens.
        for key, model in generate.MODELS.items():
            if "1K" in model["sizes"]:
                self.assertAlmostEqual(1120 * model["per_million_image_tokens"] / 1e6,
                                       model["sizes"]["1K"]["price"], places=3, msg=key)


class HelperTests(unittest.TestCase):
    def test_find_key_walks_nested_data(self):
        data = {"a": [{"search_suggestions": "<div>x</div>"}], "b": {"c": {"search_suggestions": "y"}}}
        self.assertEqual(sorted(generate.find_key(data, "search_suggestions")), ["<div>x</div>", "y"])


# ---------- fake API responses (shaped like google-genai 3.6 objects) ----------

def block(type_, **fields):
    return SimpleNamespace(type=type_, **fields)


def interaction(steps=(), output_image=None, **fields):
    defaults = {"id": "v1_abc", "usage": None, "output_text": None, "errors": None, "status": "completed"}
    defaults.update(fields)
    return SimpleNamespace(steps=list(steps), output_image=output_image, **defaults)


def gc_response(parts, usage=None):
    candidate = SimpleNamespace(content=SimpleNamespace(parts=parts))
    return SimpleNamespace(candidates=[candidate], usage_metadata=usage)


class ResponseParsingTests(unittest.TestCase):
    def test_interaction_images_skip_thoughts(self):
        response = interaction([
            block("thought", content=[block("image", data="THOUGHT", mime_type="image/png")]),
            block("model_output", content=[block("text", text="hi"),
                                           block("image", data="FINAL", mime_type="image/jpeg")]),
        ])
        self.assertEqual(generate.images_from_interaction(response), [("FINAL", "image/jpeg")])

    def test_interaction_falls_back_to_output_image(self):
        response = interaction([], output_image=SimpleNamespace(data="IMG", mime_type="image/png"))
        self.assertEqual(generate.images_from_interaction(response), [("IMG", "image/png")])

    def test_interaction_without_image(self):
        self.assertEqual(generate.images_from_interaction(interaction([block("model_output", content=None)])), [])

    def test_generate_content_images_skip_thoughts(self):
        parts = [SimpleNamespace(thought=True, inline_data=SimpleNamespace(data=b"T", mime_type="image/png")),
                 SimpleNamespace(thought=False, inline_data=None, text="caption"),
                 SimpleNamespace(thought=None, inline_data=SimpleNamespace(data=b"I", mime_type="image/png"))]
        self.assertEqual(generate.images_from_generate_content(gc_response(parts)), [(b"I", "image/png")])

    def test_generate_content_without_candidates(self):
        self.assertEqual(generate.images_from_generate_content(SimpleNamespace(candidates=None)), [])

    def test_search_suggestions_are_deduplicated(self):
        dump = {"result": [{"search_suggestions": "<div>s</div>"}, {"search_suggestions": "<div>s</div>"}]}
        step = SimpleNamespace(type="google_search_result", model_dump=lambda: dump)
        self.assertEqual(generate.suggestions_from_interaction(interaction([step])), ["<div>s</div>"])


def interaction_usage(image=1120, text=0, thinking=1000, input_tokens=15):
    by_modality = [SimpleNamespace(modality="image", tokens=image)]
    if text:
        by_modality.append(SimpleNamespace(modality="text", tokens=text))
    return SimpleNamespace(total_input_tokens=input_tokens, output_tokens_by_modality=by_modality,
                           total_output_tokens=image + text, total_thought_tokens=thinking)


class CostTests(unittest.TestCase):
    def test_counts_from_interactions_usage(self):
        counts = generate.token_counts(interaction_usage(text=7))
        self.assertEqual(counts, {"input": 15, "image": 1120, "text": 7, "thinking": 1000})

    def test_counts_from_generate_content_usage(self):
        usage = SimpleNamespace(prompt_token_count=20, thoughts_token_count=300, candidates_token_count=1120,
                                candidates_tokens_details=[SimpleNamespace(modality="MediaModality.IMAGE",
                                                                           token_count=1120)])
        self.assertEqual(generate.token_counts(usage), {"input": 20, "image": 1120, "text": 0, "thinking": 300})

    def test_counts_output_missing_from_the_modality_list(self):
        # Shape of a real 2.1 response (28 Nov 2026): only image tokens are listed per modality.
        usage = SimpleNamespace(total_input_tokens=15, output_tokens_by_modality=[
            SimpleNamespace(modality="image", tokens=1120)], total_output_tokens=1385, total_thought_tokens=642)
        self.assertEqual(generate.token_counts(usage), {"input": 15, "image": 1120, "text": 265, "thinking": 642})

    def test_counts_without_modality_breakdown(self):
        usage = SimpleNamespace(total_input_tokens=10, output_tokens_by_modality=None,
                                total_output_tokens=1200, total_thought_tokens=None)
        self.assertEqual(generate.token_counts(usage), {"input": 10, "image": 0, "text": 1200, "thinking": 0})

    def test_no_usage(self):
        self.assertIsNone(generate.token_counts(None))

    def test_cost_adds_thinking_and_input(self):
        counts = generate.token_counts(interaction_usage())
        costs = generate.cost_usd(counts, generate.MODELS["2.1"])
        self.assertAlmostEqual(costs["image"], 0.0336)
        self.assertAlmostEqual(costs["text"], 1000 * 7.5 / 1e6)
        self.assertAlmostEqual(costs["input"], 15 * 1.5 / 1e6)
        batch = generate.cost_usd(counts, generate.MODELS["2.1"], batch=True)
        self.assertAlmostEqual(sum(batch.values()), sum(costs.values()) / 2)

    def test_print_usage_returns_total(self):
        response = interaction(usage=interaction_usage())
        with redirect_stdout(io.StringIO()) as out:
            total = generate.print_usage(response, generate.MODELS["2.1"], None, "USD")
        self.assertAlmostEqual(total, 0.0336 + 0.0075 + 0.0000225)
        self.assertIn("Real cost: 0.0411 USD", out.getvalue())
        with redirect_stdout(io.StringIO()):
            self.assertIsNone(generate.print_usage(interaction(), generate.MODELS["2.1"], None, "USD"))


PNG_B64 = base64.b64encode(b"\x89PNG fake").decode()


def image_response(n):
    return interaction([block("model_output", content=[block("image", data=PNG_B64, mime_type="image/png")])],
                       id=f"v1_{n}", usage=interaction_usage())


class FakeInteractions:
    """Stands in for client.interactions: returns or raises the queued outcomes in order."""

    def __init__(self, *outcomes):
        self.outcomes = list(outcomes)
        self.calls = []
        self.deleted = []

    def create(self, **params):
        self.calls.append(params)
        outcome = self.outcomes.pop(0)
        if isinstance(outcome, BaseException):
            raise outcome
        return outcome

    def delete(self, id):
        self.deleted.append(id)


def fake_client(*outcomes):
    return SimpleNamespace(interactions=FakeInteractions(*outcomes))


class RunTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def run_count(self, client, *argv):
        args = parse("A red apple", *argv)
        model = generate.MODELS[args.model]
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            code = generate.run_interactions(client, args, model, [], None, self.dir, None,
                                             generate.estimate_usd(args, model))
        return code, out.getvalue(), err.getvalue()

    def test_all_images_saved(self):
        code, out, _ = self.run_count(fake_client(image_response(1), image_response(2)), "-n", "2")
        self.assertEqual(code, 0)
        self.assertEqual(out.count("Saved: "), 2)
        self.assertIn("Total for this run:", out)
        self.assertIn("Done: 2 of 2 images saved.", out)
        self.assertIn("Image 1 of 2: the API answered in", out)
        sidecar = next(self.dir.glob("*-1.txt")).read_text(encoding="utf-8")
        self.assertRegex(sidecar, r"\| took \d+\.\d s \| cost 0\.0411 USD\n")
        self.assertEqual((self.dir / generate.LAST_ID_FILE).read_text(encoding="utf-8"), "v1_2")

    def test_failure_keeps_earlier_images_and_stops(self):
        client = fake_client(image_response(1), image_response(2), RuntimeError("boom"), image_response(4))
        code, out, err = self.run_count(client, "-n", "4")
        self.assertEqual(code, 1)
        self.assertEqual(len(client.interactions.calls), 3)  # stopped after the failure
        self.assertEqual(len(list(self.dir.glob("*.png"))), 2)
        first_saved = out.index("Saved: ")
        self.assertLess(first_saved, out.index("Real cost"))  # printed as soon as the file exists
        self.assertRegex(err, r"Image 3 of 4 failed after \d+\.\d s: RuntimeError: boom")
        self.assertIn("Retry: Unexpected error: the outcome is uncertain", err)
        self.assertIn("1 more image(s) were not attempted", err)
        self.assertIn("2 of 4 images saved", err)

    def test_no_image_is_a_problem_but_the_run_goes_on(self):
        refused = interaction([], id="v1_x", output_text="I can't make that.", usage=interaction_usage(image=0))
        code, out, err = self.run_count(fake_client(refused, image_response(2)), "-n", "2")
        self.assertEqual(code, 1)
        self.assertIn("returned no image", err)
        self.assertEqual(out.count("Saved: "), 2)  # once when saved, once in the summary

    def test_interrupt_ends_cleanly(self):
        code, _, err = self.run_count(fake_client(KeyboardInterrupt()))
        self.assertEqual(code, 130)
        self.assertIn("interrupted", err)


def run_main(*argv):
    """generate.main() with captured output: (exit code or message, stdout, stderr). Never calls the API."""
    out, err = io.StringIO(), io.StringIO()
    result = 0
    with redirect_stdout(out), redirect_stderr(err), patch.object(generate, "CONFIG_FILE", NO_CONFIG), \
            patch.dict(os.environ, CLEAN_ENV, clear=True):
        try:
            generate.main(list(argv))
        except SystemExit as exc:
            result = exc.code
    return result, out.getvalue(), err.getvalue()


class CostGuardTests(unittest.TestCase):
    def test_within_the_limit(self):
        self.assertIsNone(generate.cost_guard(0.50, 0.50))
        self.assertIsNone(generate.cost_guard(0.0336 * 4, 0.50))

    def test_above_the_limit_names_price_and_new_limit(self):
        message = generate.cost_guard(0.113 * 20, 0.50)
        self.assertIn("2.2600 USD", message)
        self.assertIn("--max-cost 2.26", message)
        self.assertIn("go-ahead", message)

    def test_needed_limit_rounds_up_to_cents(self):
        self.assertEqual(generate.needed_limit(0.6048), 0.61)
        self.assertEqual(generate.needed_limit(0.60), 0.60)

    def test_large_run_stops_before_any_api_call(self):
        with patch.object(generate, "api_key", side_effect=AssertionError("must not get this far")):
            result, out, _ = run_main("x", "-n", "20", "-s", "4K")
        self.assertIn("Stopped before calling the API", result)
        self.assertIn("Estimated cost: 2.2600 USD", out)

    def test_estimate_is_not_blocked(self):
        result, out, _ = run_main("x", "-n", "20", "-s", "4K", "--estimate")
        self.assertEqual(result, 0)
        self.assertIn("a real run needs --max-cost 2.26", out)

    def test_negative_limit_is_rejected(self):
        args = parse("x", "--max-cost", "-1")
        self.assertTrue(generate.check(args, generate.MODELS["2.1"]))


class SettingsTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.config = Path(self.tmp.name) / "config.json"
        self.config.write_text(json.dumps({"currency": "eur", "max_cost": 2}), encoding="utf-8")

    def tearDown(self):
        self.tmp.cleanup()

    def settle(self, argv, env):
        args = generate.build_parser().parse_args(argv)
        return generate.apply_settings(args, env=env, config_file=self.config)

    def test_built_in_defaults(self):
        args = generate.apply_settings(generate.build_parser().parse_args(["x"]), env={}, config_file=NO_CONFIG)
        self.assertEqual((args.currency, args.max_cost), ("USD", 0.5))

    def test_config_file_beats_defaults(self):
        args = self.settle(["x"], {})
        self.assertEqual((args.currency, args.max_cost), ("EUR", 2.0))

    def test_environment_beats_config_file(self):
        args = self.settle(["x"], {"NANO_BANANA_CURRENCY": "CZK", "NANO_BANANA_MAX_COST": "1.5"})
        self.assertEqual((args.currency, args.max_cost), ("CZK", 1.5))

    def test_command_line_beats_everything(self):
        args = self.settle(["x", "--currency", "GBP", "--max-cost", "0.1"],
                           {"NANO_BANANA_CURRENCY": "CZK", "NANO_BANANA_MAX_COST": "1.5"})
        self.assertEqual((args.currency, args.max_cost), ("GBP", 0.1))

    def test_empty_environment_value_is_ignored(self):
        args = self.settle(["x"], {"NANO_BANANA_MAX_COST": ""})
        self.assertEqual(args.max_cost, 2.0)

    def test_bad_values_stop_with_a_message(self):
        with self.assertRaises(SystemExit):
            self.settle(["x"], {"NANO_BANANA_MAX_COST": "lots"})
        self.config.write_text("[1, 2]", encoding="utf-8")
        with self.assertRaises(SystemExit):
            self.settle(["x"], {})


class StatusError(Exception):
    """Like the SDK's errors: an HTTP status on the exception itself."""

    def __init__(self, status_code):
        super().__init__(f"HTTP {status_code}")
        self.status_code = status_code


class ReadTimeout(Exception):
    pass


class DeletedFollowUpTests(unittest.TestCase):
    def test_follow_up_on_a_deleted_interaction_explains_itself(self):
        args = parse("Make the cap blue.", "--follow-up", "v1_gone")
        err = io.StringIO()
        with redirect_stdout(io.StringIO()), redirect_stderr(err):
            code = generate.run_interactions(fake_client(StatusError(404)), args, generate.MODELS["2.1"], [],
                                             "v1_gone", Path(tempfile.gettempdir()), None, 0.0336)
        self.assertEqual(code, 1)
        self.assertIn("v1_gone no longer exists", err.getvalue())
        self.assertIn("-i", err.getvalue())


class ErrorClassificationTests(unittest.TestCase):
    def test_client_errors_are_safe_to_retry(self):
        for status in (400, 401, 403, 404):
            safe, verdict = generate.classify_error(StatusError(status))
            self.assertTrue(safe, status)
            self.assertIn("not", verdict)

    def test_rate_limit_is_safe_after_a_pause(self):
        safe, verdict = generate.classify_error(StatusError(429))
        self.assertTrue(safe)
        self.assertIn("not billed", verdict)

    def test_server_errors_and_timeouts_are_uncertain(self):
        for exc in (StatusError(500), StatusError(503), StatusError(408), ReadTimeout("slow"), ValueError("?")):
            safe, verdict = generate.classify_error(exc)
            self.assertFalse(safe, exc)
            self.assertIn("may have been generated and billed", verdict)
        self.assertIn("Timeout", generate.classify_error(ReadTimeout("slow"))[1])

    def test_status_from_code_or_response(self):
        exc = Exception("x")
        exc.code = 400
        self.assertEqual(generate.error_status(exc), 400)
        exc = Exception("y")
        exc.response = SimpleNamespace(status_code=502)
        self.assertEqual(generate.error_status(exc), 502)

    def test_failed_run_prints_the_verdict(self):
        args = parse("x")
        err = io.StringIO()
        with redirect_stdout(io.StringIO()), redirect_stderr(err):
            code = generate.run_interactions(fake_client(StatusError(400)), args, generate.MODELS["2.1"], [],
                                             None, Path(tempfile.gettempdir()), None, 0.0336)
        self.assertEqual(code, 1)
        self.assertIn("Retry: The API rejected the request (400)", err.getvalue())


def batch_job(state, responses=(), name="batches/job1"):
    return SimpleNamespace(name=name, state=SimpleNamespace(name=state), model="models/gemini-nano-banana-2.1",
                           error=None, dest=SimpleNamespace(inlined_responses=list(responses)),
                           create_time=generate.datetime(2026, 11, 28, 10, 0), end_time=generate.datetime(2026, 11, 28, 10, 3))


def batch_item(data=b"\x89PNG batch"):
    usage = SimpleNamespace(prompt_token_count=12, thoughts_token_count=400, candidates_token_count=1120,
                            candidates_tokens_details=[SimpleNamespace(modality="IMAGE", token_count=1120)])
    part = SimpleNamespace(thought=None, inline_data=SimpleNamespace(data=data, mime_type="image/png"))
    return SimpleNamespace(error=None, response=gc_response([part], usage))


class FakeBatches:
    def __init__(self, *states):
        self.states = list(states)
        self.created = []

    def create(self, model, src, config):
        self.created.append((model, src, config))
        return SimpleNamespace(name="batches/job1")

    def get(self, name):
        state = self.states.pop(0) if len(self.states) > 1 else self.states[0]
        return state if isinstance(state, SimpleNamespace) else batch_job(state)


class BatchTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def submit(self, client, *argv):
        args = parse("A banner", "--batch", "--name", "banner", *argv)
        model = generate.MODELS[args.model]
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err), patch.object(generate.time, "sleep"):
            code = generate.run_batch(client, args, model, [], self.dir, generate.estimate_usd(args, model), None)
        return code, out.getvalue(), err.getvalue()

    def collect(self, client, ref="last"):
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            code = generate.collect_batch(client, self.dir, ref, None, "USD")
        return code, out.getvalue(), err.getvalue()

    def test_submit_without_waiting_records_the_job(self):
        client = SimpleNamespace(batches=FakeBatches("JOB_STATE_PENDING"))
        code, out, _ = self.submit(client, "--wait", "0", "-n", "2")
        self.assertEqual(code, 0)
        self.assertIn("--batch-result batches/job1", out)
        record = generate.load_batch_records(self.dir)[-1]
        self.assertEqual((record["job"], record["prompt"], record["count"], record["name"]),
                         ("batches/job1", "A banner", 2, "banner"))
        self.assertEqual(len(client.batches.created[0][1]), 2)  # one request per image

    def test_wait_gives_up_after_the_limit(self):
        ticks = iter(range(0, 10000, 30))
        client = SimpleNamespace(batches=FakeBatches("JOB_STATE_RUNNING"))
        state = generate.wait_for_batch(client, "batches/job1", 2, sleep=lambda s: None, clock=lambda: next(ticks))
        self.assertEqual(state, "JOB_STATE_RUNNING")

    def test_interrupted_wait_ends_cleanly(self):
        client = SimpleNamespace(batches=FakeBatches("JOB_STATE_RUNNING"))
        with patch.object(generate, "wait_for_batch", side_effect=KeyboardInterrupt):
            code, _, err = self.submit(client)
        self.assertEqual(code, 130)
        self.assertIn("Stopped waiting", err)
        self.assertIn("--batch-result batches/job1", err)

    def test_finished_within_the_wait_is_collected_right_away(self):
        done = batch_job("JOB_STATE_SUCCEEDED", [batch_item()])
        client = SimpleNamespace(batches=FakeBatches("JOB_STATE_RUNNING", done))
        code, out, _ = self.submit(client)
        self.assertEqual(code, 0)
        self.assertIn("Saved: ", out)
        self.assertIn("Google took 3.0 min", out)

    def test_collect_reports_a_running_job(self):
        generate.record_batch(self.dir, "batches/job1", parse("x", "--batch"), 0.0168)
        code, out, _ = self.collect(SimpleNamespace(batches=FakeBatches("JOB_STATE_RUNNING")))
        self.assertEqual(code, 0)
        self.assertIn("not finished yet (JOB_STATE_RUNNING", out)
        self.assertEqual(list(self.dir.glob("*.png")), [])

    def test_collect_saves_images_with_batch_cost_and_only_once(self):
        generate.record_batch(self.dir, "batches/job1", parse("A banner", "--batch"), 0.0168)
        done = batch_job("JOB_STATE_SUCCEEDED", [batch_item(), batch_item()])
        client = SimpleNamespace(batches=FakeBatches(done))
        code, out, _ = self.collect(client, "job1")
        self.assertEqual(code, 0)
        self.assertEqual(len(list(self.dir.glob("*.png"))), 2)
        cost = (1120 * 30 + 400 * 7.5 + 12 * 1.5) / 1e6 / 2
        self.assertIn(f"Real cost: {cost:.4f} USD", out)
        self.assertIn("Total for this batch", out)
        sidecar = next(self.dir.glob("*.txt")).read_text(encoding="utf-8")
        self.assertIn("batch job batches/job1", sidecar)
        self.assertIn("A banner", sidecar)
        code, out, _ = self.collect(client)
        self.assertEqual(code, 0)
        self.assertIn("already collected", out)
        self.assertEqual(len(list(self.dir.glob("*.png"))), 2)

    def test_collect_a_failed_job(self):
        generate.record_batch(self.dir, "batches/job1", parse("x", "--batch"), 0.0168)
        code, _, err = self.collect(SimpleNamespace(batches=FakeBatches("JOB_STATE_FAILED")))
        self.assertEqual(code, 1)
        self.assertIn("JOB_STATE_FAILED", err)

    def test_collect_needs_a_record_or_a_name(self):
        with self.assertRaises(SystemExit):
            self.collect(SimpleNamespace(batches=FakeBatches("JOB_STATE_RUNNING")))
        done = batch_job("JOB_STATE_SUCCEEDED", [batch_item()], name="batches/other")
        code, out, _ = self.collect(SimpleNamespace(batches=FakeBatches(done)), "other")
        self.assertEqual(code, 0)
        self.assertIn("Saved: ", out)  # unknown prompt, but the paid image is still saved


class FileTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def test_save_image_decodes_base64_and_picks_extension(self):
        path = generate.save_image(base64.b64encode(b"jpegdata").decode(), "image/jpeg", "A red apple!", self.dir, 0)
        self.assertEqual(path.suffix, ".jpg")
        self.assertIn("a-red-apple", path.name)
        self.assertEqual(path.read_bytes(), b"jpegdata")

    def test_name_sets_the_file_name(self):
        code, out, _ = RunTests.run_count(self, fake_client(image_response(1)), "--name", "Hero Banner")
        self.assertEqual(code, 0)
        self.assertRegex(next(self.dir.glob("*.png")).name, r"^\d{8}-\d{6}-hero-banner-1\.png$")

    def test_save_image_never_overwrites(self):
        fixed = generate.datetime(2026, 11, 28, 12, 0, 0)
        with patch.object(generate, "datetime") as fake_now:
            fake_now.now.return_value = fixed
            first = generate.save_image(b"a", "image/png", "same", self.dir, 0)
            second = generate.save_image(b"b", "image/png", "same", self.dir, 0)
        self.assertNotEqual(first, second)
        self.assertEqual(first.read_bytes(), b"a")

    def test_default_folder_ignores_itself(self):
        default = self.dir / "proj" / ".cache" / "nano-banana"
        generate.prepare_out_dir(default, True)
        self.assertEqual((default / ".gitignore").read_text(encoding="utf-8"), "*\n")
        chosen = self.dir / "assets"
        generate.prepare_out_dir(chosen, False)
        self.assertFalse((chosen / ".gitignore").exists())
        existing = self.dir / "existing"  # e.g. an agent saved a prompt file there first
        existing.mkdir()
        (existing / "prompt.txt").write_text("x", encoding="utf-8")
        generate.prepare_out_dir(existing, True)
        self.assertEqual((existing / ".gitignore").read_text(encoding="utf-8"), "*\n")
        (existing / ".gitignore").write_text("custom\n", encoding="utf-8")
        generate.prepare_out_dir(existing, True)  # an existing .gitignore is never overwritten
        self.assertEqual((existing / ".gitignore").read_text(encoding="utf-8"), "custom\n")

    def test_input_images_above_the_size_limit_are_refused(self):
        big = self.dir / "big.png"
        with open(big, "wb") as f:
            f.truncate(generate.MAX_INPUT_BYTES // 2 + 1)
        small_enough = generate.check(parse("x", "-i", str(big)), generate.MODELS["2.1"])
        self.assertEqual(small_enough, [])
        problems = generate.check(parse("x", "-i", str(big), "-i", str(big)), generate.MODELS["2.1"])
        self.assertTrue(any("MB" in p for p in problems), problems)

    def test_delete_by_image_path(self):
        image = self.dir / "secret.png"
        image.write_bytes(b"x")
        generate.save_sidecar(image, parse("edit"), "v1_secret", "v1_first")
        (self.dir / generate.LAST_ID_FILE).write_text("v1_secret", encoding="utf-8")
        client = fake_client()
        with patch.object(generate, "make_client", return_value=client), \
                patch.object(generate, "CONFIG_FILE", NO_CONFIG):
            result, out, _ = run_main("--delete", str(image), "-o", str(self.dir))
        self.assertEqual(result, 0)
        self.assertEqual(client.interactions.deleted, ["v1_secret"])
        self.assertIn("Deleted interaction v1_secret", out)
        self.assertIn("--delete v1_first", out)  # the earlier step may hold the photo too
        self.assertFalse((self.dir / generate.LAST_ID_FILE).exists())

    def test_delete_failure_is_reported(self):
        client = fake_client()
        client.interactions.delete = lambda id: (_ for _ in ()).throw(StatusError(404))
        err = io.StringIO()
        with redirect_stdout(io.StringIO()), redirect_stderr(err):
            code = generate.delete_interaction(client, "v1_gone", "v1_gone", self.dir)
        self.assertEqual(code, 1)
        self.assertIn("Could not delete interaction v1_gone", err.getvalue())

    def test_follow_up_by_image_path_reads_the_sidecar(self):
        image = self.dir / "pick.png"
        image.write_bytes(b"x")
        generate.save_sidecar(image, parse("A red apple", "-i", __file__), "v1_picked", "v1_before")
        self.assertEqual(generate.resolve_interaction(str(image), self.dir), "v1_picked")
        self.assertEqual(generate.resolve_interaction(str(image.with_suffix(".txt")), self.dir), "v1_picked")

    def test_follow_up_last_and_explicit_id(self):
        (self.dir / generate.LAST_ID_FILE).write_text("v1_last\n", encoding="utf-8")
        self.assertEqual(generate.resolve_interaction("last", self.dir), "v1_last")
        self.assertEqual(generate.resolve_interaction("v1_given", self.dir), "v1_given")

    def test_follow_up_errors_are_explained(self):
        with self.assertRaises(SystemExit) as missing_last:
            generate.resolve_interaction("last", self.dir)
        self.assertIn("missing", str(missing_last.exception.code))
        with self.assertRaises(SystemExit) as no_sidecar:
            generate.resolve_interaction(str(self.dir / "gone.png"), self.dir)
        self.assertIn("unknown", str(no_sidecar.exception.code))
        image = self.dir / "batch.png"
        image.write_bytes(b"x")
        generate.save_sidecar(image, parse("x"), batch_job="batches/1")
        with self.assertRaises(SystemExit) as no_id:
            generate.resolve_interaction(str(image), self.dir)
        self.assertIn("no interaction ID", str(no_id.exception.code))

    def test_sidecar_holds_prompt_options_and_id(self):
        image = self.dir / "x.png"
        args = parse("A red apple", "-a", "16:9", "--search")
        generate.save_sidecar(image, args, "v1_new", "v1_old", ["<div>s</div>"])
        text = image.with_suffix(".txt").read_text(encoding="utf-8")
        self.assertTrue(text.startswith("# model 3 | 1K | aspect 16:9 | with search | follows v1_old | id v1_new"))
        self.assertIn("\nA red apple\n", text)
        self.assertIn("<div>s</div>", text)

    def test_sidecar_keeps_input_paths_and_the_brand_kit(self):
        image = self.dir / "x.jpg"
        args = parse("Edit", "-i", __file__)
        args.brand_path = "/proj/.nano-banana.json"
        generate.save_sidecar(image, args, "v1_new")
        meta = nb_shared.read_sidecar(image)
        self.assertEqual(meta["inputs"], [__file__])
        self.assertEqual(meta["brand"], "/proj/.nano-banana.json")


class InputTests(unittest.TestCase):
    def test_missing_prompt_file_is_a_clean_error(self):
        result, _, err = run_main("--prompt-file", "no/such/prompt.txt")
        self.assertIn("Cannot read the prompt file no/such/prompt.txt", str(result))
        self.assertNotIn("Traceback", err)

    def test_mime_types_by_extension(self):
        for name, mime in (("a.avif", "image/avif"), ("a.WEBP", "image/webp"), ("a.JPG", "image/jpeg"),
                           ("a.png", "image/png"), ("a.heic", "image/heic")):
            self.assertEqual(generate.input_mime(name), mime, name)

    def test_avif_result_can_be_followed_up(self):
        with tempfile.TemporaryDirectory() as tmp:
            image = Path(tmp) / "hero.avif"
            image.write_bytes(b"x")
            generate.save_sidecar(image, parse("x"), "v1_avif")
            self.assertEqual(generate.resolve_interaction(str(image), tmp), "v1_avif")
            with self.assertRaises(SystemExit) as missing:  # an .avif path is read as a file, not as an ID
                generate.resolve_interaction(str(Path(tmp) / "gone.avif"), tmp)
            self.assertIn("gone.txt is missing", str(missing.exception.code))


CNB_TABLE = """27.11.2026 #229
země|měna|množství|kód|kurz
EMU|euro|1|EUR|24,250
Japonsko|jen|100|JPY|15,000
USA|dolar|1|USD|22,000
"""


class ExchangeRateTests(unittest.TestCase):
    def setUp(self):
        self.cache = nb_shared.cache_dir() / generate.CNB_CACHE_FILE
        self.cache.unlink(missing_ok=True)

    def tearDown(self):
        self.cache.unlink(missing_ok=True)

    def test_rate_and_cache(self):
        calls = []
        fetch = lambda: calls.append(1) or CNB_TABLE  # noqa: E731
        rate, label = generate.fx_rate("eur", fetch)
        self.assertAlmostEqual(rate, 22 / 24.25)
        self.assertEqual(label, "CNB rate of 27.11.2026")
        self.assertAlmostEqual(generate.fx_rate("JPY", fetch)[0], 22 / 0.15)
        self.assertEqual(len(calls), 1)  # the second call used the cache
        self.assertIsNone(generate.fx_rate("XXX", fetch))
        self.assertEqual(generate.fx_rate("usd"), (1.0, "USD"))

    def test_cache_expires_by_file_age_not_by_the_table_date(self):
        generate.fx_rate("EUR", lambda: CNB_TABLE)
        old = time.time() - generate.CNB_TTL_SECONDS - 60
        os.utime(self.cache, (old, old))
        newer = CNB_TABLE.replace("27.11.2026", "28.11.2026").replace("22,000", "20,000")
        self.assertEqual(generate.fx_rate("EUR", lambda: newer)[1], "CNB rate of 28.11.2026")
        self.assertEqual(generate.fx_rate("EUR", lambda: CNB_TABLE)[1], "CNB rate of 28.11.2026")  # fresh again

    def test_offline_uses_an_old_cache_with_a_note_or_nothing(self):
        def offline():
            raise OSError("no network")

        self.assertIsNone(generate.fx_rate("EUR", offline))
        generate.fx_rate("EUR", lambda: CNB_TABLE)
        old = time.time() - 3 * 24 * 3600
        os.utime(self.cache, (old, old))
        rate, label = generate.fx_rate("EUR", offline)
        self.assertAlmostEqual(rate, 22 / 24.25)
        self.assertIn("cached copy, the CNB was unreachable", label)

    def test_garbage_is_not_cached(self):
        self.assertIsNone(generate.fx_rate("EUR", lambda: "<html>maintenance</html>"))
        self.assertFalse(self.cache.exists())


class LedgerTests(unittest.TestCase):
    def setUp(self):
        reset_ledger()
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()
        reset_ledger()

    def run_count(self, client, *argv):
        return RunTests.run_count(self, client, *argv)

    def test_every_call_is_logged_with_its_real_cost(self):
        code, out, _ = self.run_count(fake_client(image_response(1), image_response(2)), "-n", "2", "--search")
        self.assertEqual(code, 0)
        records = nb_shared.read_ledger()
        self.assertEqual(len(records), 2)
        self.assertEqual([round(r["usd"], 4) for r in records], [0.0411, 0.0411])
        self.assertTrue(all(r["search"] and r["images"] == 1 and not r["uncertain"] for r in records))
        self.assertIn("--grid", out)  # several variants: the contact sheet command

    def test_uncertain_failures_count_rejected_requests_do_not(self):
        self.run_count(fake_client(StatusError(400)))
        self.assertEqual(nb_shared.read_ledger(), [])
        self.run_count(fake_client(StatusError(503)))
        self.run_count(fake_client(KeyboardInterrupt()))
        records = nb_shared.read_ledger()
        self.assertEqual([(r["uncertain"], r["usd"]) for r in records], [(True, 0.0336), (True, 0.0336)])

    def test_batch_logs_the_estimate_then_the_real_cost(self):
        client = SimpleNamespace(batches=FakeBatches("JOB_STATE_PENDING"))
        BatchTests.submit(self, client, "--wait", "0", "-n", "2")
        totals = nb_shared.spending(nb_shared.read_ledger())
        self.assertAlmostEqual(totals["today"], 0.0336)
        self.assertEqual(totals["pending"], 1)
        done = batch_job("JOB_STATE_SUCCEEDED", [batch_item(), batch_item()])
        BatchTests.collect(self, SimpleNamespace(batches=FakeBatches(done)))
        totals = nb_shared.spending(nb_shared.read_ledger())
        self.assertAlmostEqual(totals["today"], 2 * (1120 * 30 + 400 * 7.5 + 12 * 1.5) / 1e6 / 2, places=4)
        self.assertEqual(totals["pending"], 0)
        BatchTests.collect(self, SimpleNamespace(batches=FakeBatches(done)))  # already collected: no new record
        self.assertEqual(len(nb_shared.read_ledger()), 2)

    def test_failed_batch_job_costs_nothing(self):
        client = SimpleNamespace(batches=FakeBatches("JOB_STATE_PENDING"))
        BatchTests.submit(self, client, "--wait", "0")
        BatchTests.collect(self, SimpleNamespace(batches=FakeBatches("JOB_STATE_FAILED")))
        self.assertEqual(nb_shared.spending(nb_shared.read_ledger())["today"], 0)

    def test_summary_after_a_run_and_with_estimate(self):
        nb_shared.append_ledger(nb_shared.ledger_record("2.1", "1K", 0.12, search=True))
        result, out, _ = run_main("x", "--estimate")
        self.assertEqual(result, 0)
        self.assertRegex(out, r"Spent with nano-banana: today 0\.1200 USD, this month 0\.1200 USD, "
                              r"1 search-grounded calls this month")

    def test_no_summary_without_spending(self):
        _, out, _ = run_main("x", "--estimate")
        self.assertNotIn("Spent with nano-banana", out)


class DailyLimitTests(unittest.TestCase):
    def setUp(self):
        reset_ledger()

    def tearDown(self):
        reset_ledger()

    def test_guard(self):
        self.assertIsNone(generate.daily_guard(0.04, 1.0, None))
        self.assertIsNone(generate.daily_guard(0.04, 0.96, 1.0))
        message = generate.daily_guard(0.0336, 0.98, 1.0)
        self.assertIn("0.9800 USD spent today", message)
        self.assertIn("--daily-limit 1.02", message)

    def test_run_stops_before_the_api_when_today_is_spent(self):
        nb_shared.append_ledger(nb_shared.ledger_record("2.1", "1K", 0.99))
        with patch.object(generate, "api_key", side_effect=AssertionError("must not get this far")):
            result, _, _ = run_main("x", "--daily-limit", "1")
        self.assertIn("above the daily limit of 1.00 USD", result)
        result, out, _ = run_main("x", "--daily-limit", "1", "--estimate")
        self.assertEqual(result, 0)
        self.assertIn("a real run needs --daily-limit 1.03", out)

    def test_yesterday_does_not_count(self):
        yesterday = generate.datetime.now().astimezone() - timedelta(days=1)
        nb_shared.append_ledger(nb_shared.ledger_record("2.1", "1K", 5.0, now=yesterday))
        self.assertIsNone(generate.daily_guard(0.0336, nb_shared.spending(nb_shared.read_ledger())["today"], 1.0))

    def test_settings_sources(self):
        args = generate.apply_settings(generate.build_parser().parse_args(["x"]),
                                       env={"NANO_BANANA_DAILY_LIMIT": "2.5"}, config_file=NO_CONFIG)
        self.assertEqual(args.daily_limit, 2.5)
        args = generate.apply_settings(generate.build_parser().parse_args(["x"]), env={}, config_file=NO_CONFIG)
        self.assertIsNone(args.daily_limit)
        self.assertTrue(generate.check(parse("x", "--daily-limit", "-1"), generate.MODELS["2.1"]))


class BrandKitTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)
        (self.dir / ".git").mkdir()

    def tearDown(self):
        self.tmp.cleanup()

    def kit(self, **fields):
        path = self.dir / nb_shared.BRAND_FILE
        path.write_text(json.dumps(fields), encoding="utf-8")
        return nb_shared.load_brand_kit(path)

    def settle(self, *argv, brand=None):
        args = generate.build_parser().parse_args(list(argv))
        return generate.apply_settings(args, env={}, config_file=NO_CONFIG, brand=brand)

    def test_brand_defaults_and_command_line_wins(self):
        brand = self.kit(model="pro", size="2k", aspect="16:9", style="flat")
        args = self.settle("x", brand=brand)
        self.assertEqual((args.model, args.size, args.aspect), ("pro", "2K", "16:9"))
        self.assertEqual(args.brand_path, str(brand["path"]))
        args = self.settle("x", "-m", "2.1", "-s", "1K", "-a", "1:1", brand=brand)
        self.assertEqual((args.model, args.size, args.aspect), ("2.1", "1K", "1:1"))

    def test_brand_aspect_is_not_forced_on_edits(self):
        brand = self.kit(aspect="16:9")
        self.assertIsNone(self.settle("x", "-i", __file__, brand=brand).aspect)
        self.assertIsNone(self.settle("x", "--follow-up", "v1_a", brand=brand).aspect)

    def test_find_brand_and_broken_kit(self):
        self.assertIsNone(generate.find_brand(self.dir))
        (self.dir / nb_shared.BRAND_FILE).write_text(json.dumps({"max_cost": 9}), encoding="utf-8")
        with self.assertRaises(SystemExit) as caught:
            generate.find_brand(self.dir)
        self.assertIn("--no-brand", str(caught.exception.code))

    def test_main_reports_the_kit_and_no_brand_ignores_it(self):
        brand = self.kit(model="lite", style="flat", references=["missing.jpg"])
        with patch.object(generate, "find_brand", return_value=brand):
            _, out, err = run_main("x", "--estimate")
            self.assertIn("Brand kit:", out)
            self.assertIn("Model: Nano Banana 2 Lite", out)
            self.assertIn("brand reference not found", err)
            _, out, _ = run_main("x", "--estimate", "--no-brand")
            self.assertNotIn("Brand kit:", out)
            self.assertIn("Model: Nano Banana 3 (gemini-nano-banana-3)", out)

    def test_unknown_model_in_the_kit(self):
        brand = self.kit(model="ultra")
        with patch.object(generate, "find_brand", return_value=brand):
            result, _, _ = run_main("x", "--estimate")
        self.assertIn("Unknown model 'ultra'", result)


class BatchSearchTests(unittest.TestCase):
    def test_suggestions_from_grounding_metadata(self):
        candidate = SimpleNamespace(content=None, grounding_metadata=SimpleNamespace(
            search_entry_point=SimpleNamespace(rendered_content="<div>chips</div>")))
        response = SimpleNamespace(candidates=[candidate, candidate])
        self.assertEqual(generate.suggestions_from_generate_content(response), ["<div>chips</div>"])
        self.assertEqual(generate.suggestions_from_generate_content(SimpleNamespace(candidates=None)), [])

    def test_collected_batch_image_keeps_the_suggestions(self):
        with tempfile.TemporaryDirectory() as tmp:
            out_dir = Path(tmp)
            generate.record_batch(out_dir, "batches/job1", parse("Weather map", "--batch", "--search"), 0.0168)
            item = batch_item()
            item.response.candidates[0].grounding_metadata = SimpleNamespace(
                search_entry_point=SimpleNamespace(rendered_content="<div>chips</div>"))
            out = io.StringIO()
            with redirect_stdout(out), redirect_stderr(io.StringIO()):
                generate.collect_batch(SimpleNamespace(batches=FakeBatches(batch_job("JOB_STATE_SUCCEEDED", [item]))),
                                       out_dir, "last", None, "USD")
            meta = nb_shared.read_sidecar(next(out_dir.glob("*.png")))
            self.assertEqual(meta["suggestions"], ["<div>chips</div>"])
            self.assertTrue(meta["search"])
            self.assertIn("Search suggestions were saved", out.getvalue())


# ---------- model 3 (Nano Banana 3) ----------

def write_png(path, width, height, color_type=2):
    """A file with a PNG signature and header of the given size (enough for the pre-flight checks)."""
    def chunk(kind, data):
        return len(data).to_bytes(4, "big") + kind + data + b"\0\0\0\0"
    ihdr = width.to_bytes(4, "big") + height.to_bytes(4, "big") + bytes([8, color_type, 0, 0, 0])
    Path(path).write_bytes(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"IEND", b""))
    return str(path)


class Model3CheckTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)
        self.photo = write_png(self.dir / "photo.png", 1024, 1024)
        self.big = write_png(self.dir / "big.png", 2048, 2048)

    def tearDown(self):
        self.tmp.cleanup()

    def problems(self, *argv):
        args = parse(*argv)
        generate.prepare_layers(args)
        return generate.check(args, generate.MODELS[args.model])

    def test_model_3_is_the_default_and_has_8k(self):
        self.assertEqual(parse("x").model, "3")
        self.assertEqual(self.problems("x", "-s", "8K"), [])
        self.assertTrue(self.problems("x", "-m", "2.1", "-s", "8K"))
        self.assertTrue(self.problems("x", "-s", "512"))  # 512 px is model 2 only

    def test_png_and_transparency_only_where_supported(self):
        self.assertEqual(self.problems("x", "--format", "png"), [])
        self.assertEqual(self.problems("x", "--background", "transparent"), [])
        self.assertTrue(any("JPEG has no alpha" in p for p in self.problems("x", "--background", "transparent",
                                                                              "--format", "jpeg")))
        self.assertTrue(any("--background needs a model" in p
                            for p in self.problems("x", "-m", "2.1", "--background", "transparent")))

    def test_exact_pixel_sizes(self):
        self.assertEqual(self.problems("x", "-s", "1920x1080"), [])
        self.assertEqual(parse("x", "-s", "1920X1080").size, "1920x1080")
        self.assertTrue(any("drop -a" in p for p in self.problems("x", "-s", "1920x1080", "-a", "16:9")))
        self.assertTrue(any("0.26 to 4.2" in p for p in self.problems("x", "-s", "4000x4000")))
        self.assertTrue(any("0.26 to 4.2" in p for p in self.problems("x", "-s", "2000x200")))  # 10:1
        self.assertTrue(self.problems("x", "-m", "2.1", "-s", "1920x1080"))
        self.assertTrue(self.problems("x", "-s", "1920x1080", "--batch"))

    def test_exact_sizes_are_billed_at_1k_or_2k(self):
        self.assertEqual(generate.price_tier(parse("x", "-s", "1280x720")), "1K")
        self.assertEqual(generate.price_tier(parse("x", "-s", "1024x1024")), "1K")
        self.assertEqual(generate.price_tier(parse("x", "-s", "1920x1080")), "2K")
        self.assertAlmostEqual(generate.estimate_usd(parse("x", "-s", "1920x1080"), generate.MODELS["3"]), 0.0504)

    def test_upscale_rules(self):
        self.assertEqual(parse("--upscale", "-i", self.photo).size, "2K")  # its own default target
        self.assertEqual(self.problems("--upscale", "-i", self.photo), [])
        self.assertEqual(self.problems("--upscale", "--follow-up", "v1_x", "-s", "4K"), [])
        self.assertTrue(any("no prompt" in p for p in self.problems("sharpen", "--upscale", "-i", self.photo)))
        self.assertTrue(any("2K, 4K or 8K" in p for p in self.problems("--upscale", "-i", self.photo, "-s", "1K")))
        self.assertTrue(any("needs the images" in p for p in self.problems("--upscale")))
        self.assertTrue(any("drop -a" in p for p in self.problems("--upscale", "-i", self.photo, "-a", "1:1")))
        self.assertTrue(any("2K input" in p for p in self.problems("--upscale", "-i", self.photo, "-s", "8K")))
        self.assertEqual(self.problems("--upscale", "-i", self.big, "-s", "8K"), [])

    def test_layers_rules_prompt_and_aspect(self):
        wide = write_png(self.dir / "wide.png", 1344, 756)
        args = parse("--layers", "-i", wide)
        generate.prepare_layers(args)
        self.assertIn("full-canvas registered layers", args.prompt)
        self.assertEqual((args.aspect, args.thinking), ("16:9", "high"))
        self.assertEqual(generate.check(args, generate.MODELS["3"]), [])
        self.assertTrue(any("exactly one" in p for p in self.problems("--layers", "-i", wide, "-i", wide)))
        self.assertTrue(any("--layers needs a model" in p for p in self.problems("--layers", "-i", wide, "-m", "2.1")))
        self.assertTrue(any("3 to 6" in p for p in self.problems("--layers", "8", "-i", wide)))
        self.assertTrue(any("drop --format jpeg" in p for p in self.problems("--layers", "-i", wide, "--format", "jpeg")))
        self.assertTrue(any("opaque" in p for p in self.problems("--layers", "-i", wide, "--background", "transparent")))
        self.assertEqual(parse("--layers", "4", "-i", wide, "-t", "minimal").thinking, "minimal")

    def test_svg_rules(self):
        self.assertEqual(self.problems("poster", "--svg"), [])
        self.assertTrue(any("single turn" in p for p in self.problems("poster", "--svg", "--follow-up")))
        self.assertTrue(any("tools" in p for p in self.problems("poster", "--svg", "--search")))

    def test_mask_rules(self):
        mask = write_png(self.dir / "mask.png", 1024, 1024, color_type=0)
        self.assertEqual(self.problems("Replace it", "-i", self.photo, "--mask", mask), [])
        self.assertTrue(any("first -i" in p for p in self.problems("Replace it", "--mask", mask)))
        wrong = write_png(self.dir / "wrong.png", 1000, 1000, color_type=0)
        self.assertTrue(any("must match" in p for p in self.problems("x", "-i", self.photo, "--mask", wrong)))
        jpeg_mask = self.dir / "mask.jpg"
        jpeg_mask.write_bytes(b"\xff\xd8\xff\xd9")
        self.assertTrue(any("must be a PNG" in p for p in self.problems("x", "-i", self.photo, "--mask", str(jpeg_mask))))
        rgba = write_png(self.dir / "rgba.png", 1024, 1024, color_type=6)
        self.assertTrue(any("opaque" in p for p in self.problems("x", "-i", rgba, "--mask", mask)))
        huge, huge_mask = write_png(self.dir / "huge.png", 4096, 4096), write_png(self.dir / "hm.png", 4096, 4096, 0)
        self.assertTrue(any("larger than 2K" in p for p in self.problems("x", "-i", huge, "--mask", huge_mask)))
        self.assertTrue(any("separate tasks" in p
                            for p in self.problems("x", "-i", self.photo, "--mask", mask, "--svg")))

    def test_video_rules(self):
        self.assertEqual(self.problems("thumbnail", "--video", "https://www.youtube.com/watch?v=abc"), [])
        self.assertEqual(self.problems("thumbnail", "-m", "2.1", "--video", "https://youtu.be/abc"), [])
        self.assertTrue(any("needs a model" in p
                            for p in self.problems("t", "-m", "pro", "--video", "https://youtu.be/abc")))
        self.assertTrue(any("Video not found" in p for p in self.problems("t", "--video", "missing.mp4")))
        clip = self.dir / "clip.gif"
        clip.write_bytes(b"GIF")
        self.assertTrue(any("Unknown video type" in p for p in self.problems("t", "--video", str(clip))))

    def test_new_options_stay_out_of_batch_jobs(self):
        self.assertEqual(self.problems("x", "--batch", "-s", "8K"), [])
        for extra in (("--background", "transparent"), ("--svg",), ("--layers", "-i", self.photo)):
            self.assertTrue(any("cannot be combined with --batch" in p
                                for p in self.problems("x", "--batch", *extra)), extra)


class Model3RequestTests(unittest.TestCase):
    def params(self, *argv, images=(), previous=None):
        args = parse(*argv)
        generate.prepare_layers(args)
        return generate.request_params(args, generate.MODELS[args.model], list(images), previous)

    def test_plain_request(self):
        params = self.params("A cat", "-s", "2K", "-a", "16:9")
        self.assertEqual(params["model"], "gemini-nano-banana-3")
        self.assertEqual(params["input"], [{"type": "text", "text": "A cat"}])
        self.assertEqual(params["response_format"], {"type": "image", "image_size": "2K", "aspect_ratio": "16:9"})
        self.assertNotIn("generation_config", params)

    def test_transparent_png(self):
        params = self.params("An icon", "--background", "transparent", "--format", "png")
        self.assertEqual(params["response_format"]["background"], "transparent")
        self.assertEqual(params["response_format"]["mime_type"], "image/png")

    def test_exact_size_goes_into_image_config(self):
        params = self.params("A hero", "-s", "1920x1080")
        self.assertNotIn("image_size", params["response_format"])
        self.assertEqual(params["generation_config"]["image_config"], {"image_size": "1920x1080"})

    def test_mask_annotations(self):
        with tempfile.TemporaryDirectory() as tmp:
            mask = write_png(Path(tmp) / "m.png", 8, 8, 0)
            params = self.params("Replace it", "-i", "base.jpg", "-i", "ref.jpg", "--mask", mask,
                                 images=[("BASE", "image/jpeg"), ("REF", "image/jpeg")])
        blocks = params["input"]
        self.assertEqual(blocks[1]["annotations"], [{"type": "image_metadata", "reference_type": "base_image"}])
        self.assertNotIn("annotations", blocks[2])
        self.assertEqual((blocks[3]["mime_type"], blocks[3]["annotations"][0]["reference_type"]), ("image/png", "mask"))

    def test_upscale_sends_images_only(self):
        params = self.params("--upscale", "-s", "8K", "-i", "a.png", images=[("A", "image/png")])
        self.assertEqual([b["type"] for b in params["input"]], ["image"])
        self.assertEqual(params["generation_config"], {"image_config": {"task": "upscale"}})
        self.assertEqual(params["response_format"], {"type": "image", "image_size": "8K"})
        follow = self.params("--upscale", "--follow-up", "v1_x", previous="v1_x")
        self.assertNotIn("input", follow)
        self.assertEqual(follow["previous_interaction_id"], "v1_x")

    def test_svg_and_layers(self):
        svg = self.params("Poster", "--svg", "-a", "3:4")
        self.assertEqual(svg["generation_config"]["image_config"], {"task": "svg_layering"})
        self.assertEqual(svg["response_modalities"], ["text", "image"])
        layers = self.params("--layers", "-i", "p.png", images=[("P", "image/png")])
        self.assertEqual(layers["response_format"]["mime_type"], "image/png")
        self.assertEqual(layers["generation_config"], {"thinking_level": "high"})
        self.assertIn("Decompose this image into 3 to 6", layers["input"][0]["text"])

    def test_video_blocks(self):
        params = self.params("Thumbnail", "--video", "https://www.youtube.com/watch?v=abc")
        self.assertEqual(params["input"][-1], {"type": "video", "uri": "https://www.youtube.com/watch?v=abc",
                                               "mime_type": "video/mp4"})
        with tempfile.TemporaryDirectory() as tmp:
            clip = Path(tmp) / "c.MOV"
            clip.write_bytes(b"movie")
            block_ = generate.video_block(str(clip))
        self.assertEqual((block_["mime_type"], base64.b64decode(block_["data"])), ("video/mov", b"movie"))

    def test_the_call_gets_the_long_timeout(self):
        client = fake_client(image_response(1))
        generate.interact(client, parse("x"), generate.MODELS["3"], [], None)
        self.assertEqual(client.interactions.calls[0]["timeout"], generate.TIMEOUT_SECONDS)


class Model3EstimateTests(unittest.TestCase):
    def estimate(self, *argv):
        args = parse(*argv)
        return generate.estimate_usd(args, generate.MODELS[args.model])

    def test_calls_with_several_images(self):
        self.assertAlmostEqual(self.estimate("--layers", "-i", "p.png"), 0.0336 * 6)
        self.assertAlmostEqual(self.estimate("--layers", "4", "-i", "p.png"), 0.0336 * 4)
        self.assertAlmostEqual(self.estimate("--upscale", "-i", "a.png", "-i", "b.png", "-s", "4K"), 0.113 * 2)
        self.assertAlmostEqual(self.estimate("Poster", "--svg"), 0.0336 * 2)
        self.assertAlmostEqual(self.estimate("x", "-s", "8K", "--batch"), 0.1701)


def multi_image_response(mimes):
    blocks = [block("image", data=PNG_B64, mime_type=m) for m in mimes]
    usage = interaction_usage(image=1120 * len(mimes), thinking=7207)
    return interaction([block("model_output", content=blocks)], id="v1_multi", usage=usage)


class Model3RunTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def run_args(self, response, *argv):
        args = parse(*argv)
        generate.prepare_layers(args)
        model = generate.MODELS[args.model]
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            code = generate.run_interactions(fake_client(response), args, model, [], None, self.dir, None,
                                             generate.estimate_usd(args, model))
        return code, out.getvalue()

    def test_layers_are_saved_with_their_share_of_the_cost(self):
        code, out = self.run_args(multi_image_response(["image/png"] * 5), "--layers", "-i", "p.png")
        self.assertEqual(code, 0)
        self.assertIn("(background layer)", out)
        self.assertIn("(layer 4 of 4 in front of the background)", out)
        self.assertIn("one call returned 5 images", out)
        self.assertIn("Compare the layers", out)
        metas = [nb_shared.read_sidecar(p) for p in sorted(self.dir.glob("*.png"))]
        self.assertEqual([m["part"] for m in metas], [(i, 5) for i in range(1, 6)])
        self.assertEqual({m["task"] for m in metas}, {"layers"})
        total = 5 * 0.0336 + 7207 * 7.5 / 1e6 + 15 * 1.5 / 1e6
        self.assertAlmostEqual(sum(m["cost"] for m in metas), total, places=3)

    def test_svg_is_saved_as_svg_next_to_its_preview(self):
        code, out = self.run_args(multi_image_response(["image/svg+xml", "image/png"]), "Poster", "--svg")
        self.assertEqual(code, 0)
        self.assertEqual(len(list(self.dir.glob("*.svg"))), 1)
        self.assertIn("(layered SVG)", out)
        self.assertIn("(flattened preview)", out)
        self.assertNotIn("contact sheet", out)  # one raster image only

    def test_upscale_sidecar_has_no_prompt_but_the_task(self):
        code, _ = self.run_args(image_response(1), "--upscale", "-i", "a.png")
        self.assertEqual(code, 0)
        meta = nb_shared.read_sidecar(next(self.dir.glob("*.png")))
        self.assertEqual((meta["task"], meta["size"], meta["inputs"]), ("upscale", "2K", ["a.png"]))
        self.assertIn("upscale", meta["prompt"])


if __name__ == "__main__":
    unittest.main()
