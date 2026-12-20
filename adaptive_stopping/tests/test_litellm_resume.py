import os
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import patch

import httpx
from openai import APIStatusError

from vllm_server.generation_checkpoint import GenerationCheckpoint
from vllm_server.litellm_completion import LiteLLMCompletion


MESSAGES = [{"role": "user", "content": "question"}]
TEST_ENV = {
    "LITELLM_API_KEY": "test-key",
    "THINKQE_API_CONCURRENCY": "1",
    "THINKQE_API_MAX_RETRIES": "2",
}


def status_error(code, headers=None):
    request = httpx.Request("POST", "https://example.test/v1/chat/completions")
    response = httpx.Response(code, request=request, headers=headers)
    return APIStatusError(f"status {code}", response=response, body=None)


def response(text, completion_tokens=5):
    choice = SimpleNamespace(message=SimpleNamespace(content=text, model_extra={}), finish_reason="stop")
    return SimpleNamespace(choices=[choice],
                           usage=SimpleNamespace(prompt_tokens=7, completion_tokens=completion_tokens))


class RequestClock:
    def __init__(self):
        self.now = 0.0
        self.waits = []

    def is_set(self):
        return False

    def wait(self, delay):
        self.waits.append(delay)
        self.now += delay
        return False


@patch.dict(os.environ, TEST_ENV, clear=True)
@patch("vllm_server.litellm_completion.OpenAI")
class LiteLLMResumeTests(unittest.TestCase):
    def test_gateway_errors_retry_past_the_cap_with_five_second_cooldowns(self, openai):
        create = openai.return_value.chat.completions.create
        clock = RequestClock()
        replies = iter([status_error(504), status_error(502)] * 5 + [response("ok"), response("next")])
        starts = []

        def send(**kwargs):
            starts.append(clock.now)
            clock.now += 12
            result = next(replies)
            if isinstance(result, Exception):
                raise result
            return result

        create.side_effect = send
        payload = {"messages": MESSAGES}
        backend = LiteLLMCompletion()
        with patch("vllm_server.litellm_completion.monotonic", lambda: clock.now):
            backend._request(payload, (1, "q", 0), clock)
            backend._request(payload, (1, "q", 1), clock)

        self.assertEqual(starts, list(range(0, 12 * 17, 17)))
        self.assertEqual(create.call_args_list, [create.call_args] * 12)
        self.assertEqual(clock.waits, [5] * 11)
        self.assertEqual(openai.call_args.kwargs["max_retries"], 0)

    def test_rate_limit_honors_server_delay_and_forbidden_fails_without_retry(self, openai):
        create = openai.return_value.chat.completions.create
        create.side_effect = [status_error(429, {"Retry-After": "30"}), status_error(403)]
        clock = RequestClock()

        with patch("vllm_server.litellm_completion.monotonic", lambda: clock.now):
            with self.assertRaises(APIStatusError) as error:
                LiteLLMCompletion()._request({"messages": MESSAGES}, None, clock)

        self.assertEqual(error.exception.status_code, 403)
        self.assertEqual(create.call_count, 2)
        self.assertEqual(clock.waits, [30])

    @patch.dict(os.environ, {"THINKQE_API_RETRY_DELAY": "0"})
    def test_resume_reuses_the_successful_sample_from_an_incomplete_query(self, openai):
        create = openai.return_value.chat.completions.create
        create.side_effect = [response("saved"), status_error(503), status_error(503), status_error(503)]
        key = (1, "q1")
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "generation.sqlite3"
            checkpoint = GenerationCheckpoint(path, resume=False, settings={"seed": 0})
            try:
                with self.assertRaises(APIStatusError):
                    LiteLLMCompletion(checkpoint=checkpoint).completion_chat(MESSAGES, n=2, checkpoint_key=key)
            finally:
                checkpoint.close()
            self.assertEqual([c.kwargs["seed"] for c in create.call_args_list], [0, 1, 1, 1])

            create.reset_mock()
            create.side_effect = [response("missing", 9)]
            checkpoint = GenerationCheckpoint(path, resume=True, settings={"seed": 0})
            try:
                backend = LiteLLMCompletion(checkpoint=checkpoint)
                results = backend.completion_chat_batch([MESSAGES], n=2, checkpoint_keys=[key])
                self.assertEqual(results, [["saved", "missing"]])
                self.assertEqual(backend.last_meta[0]["completion_tokens"], [5, 9])
                self.assertEqual(backend.usage["resumed_samples"], 1)
                self.assertEqual(create.call_count, 1)
                self.assertEqual(create.call_args.kwargs["seed"], 1)

                with self.assertRaisesRegex(ValueError, "Generation request changed"):
                    backend.completion_chat([{"role": "user", "content": "different question"}],
                                            n=1, checkpoint_key=key)
                self.assertEqual(create.call_count, 1)
            finally:
                checkpoint.close()


class GenerationCheckpointTests(unittest.TestCase):
    def test_duplicate_jobs_cannot_write_and_resume_checks_settings(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "generation.sqlite3"
            checkpoint = GenerationCheckpoint(path, resume=False, settings={"threshold": 0.1})
            try:
                checkpoint.save((1, "q1", 0), "request", ["saved", "stop", 7, 5])
                with self.assertRaisesRegex(RuntimeError, "Another job"):
                    GenerationCheckpoint(path, resume=False, settings={"threshold": 0.9})
            finally:
                checkpoint.close()
            with self.assertRaisesRegex(ValueError, "Resume settings differ"):
                GenerationCheckpoint(path, resume=True, settings={"threshold": 0.9})
            reopened = GenerationCheckpoint(path, resume=True, settings={"threshold": 0.1})
            try:
                self.assertEqual(reopened.load((1, "q1", 0), "request"), ["saved", "stop", 7, 5])
            finally:
                reopened.close()


if __name__ == "__main__":
    unittest.main()
