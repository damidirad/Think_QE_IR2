"""LiteLLM proxy backend (added for the API extension, e.g. --generation_model litellm/Qwen3.6).

Same interface as VLLMCompletion (completion_chat, completion_chat_batch, last_prompts, last_meta,
verbose), so thinkqe.py is unchanged apart from choosing the class. Defaults mirror the local vLLM runs:
  - thinking on (the model's chat-template default); --no_thinking sends enable_thinking=False instead
    of the local "Okay, I think I have finished thinking.\n</think>" prefill (not possible over a chat API)
  - prompt + output limited to the same 32768-token window as vLLM's max_model_len
  - one request per sample (exact per-sample token counts and finish reasons for --log_trajectory),
    sent in parallel; sample i uses seed*1000+i so different --seed runs never share a request seed
  - the reasoning returned in `reasoning_content` is put back in front of the answer as
    "<reasoning>\n</think>\n\n<answer>", so --think_split "</think>\n" and the trajectory logs work as
    for local runs; a trace cut off while reasoning has no "</think>", like a truncated local generation

API key: $LITELLM_API_KEY, else `api_token` (or LITELLM_API_KEY) in the repo's .env (gitignored).
The key is never put in argv, run_config.json or the logs.

Environment options (all optional):
  LITELLM_API_KEY           key (overrides .env)
  THINKQE_API_CONTEXT       token window for prompt + output, default 32768 (vLLM max_model_len)
  THINKQE_API_CONCURRENCY   parallel requests, default 16
  THINKQE_API_TIMEOUT       seconds per request, default 3600 (32k-token traces are slow)
  THINKQE_API_MAX_RETRIES   retries for other transient errors, default 8 (502 and 504 have no cap)
  THINKQE_API_RETRY_DELAY   minimum seconds between API requests, including retries, default 5
  THINKQE_CHAT_KWARGS       chat-template options, e.g. '{"enable_thinking": false}', sent as chat_template_kwargs
"""
import json
import math
import os
import re
import threading
from collections import namedtuple
from concurrent.futures import CancelledError, ThreadPoolExecutor, as_completed
from time import monotonic

from openai import APIConnectionError, APIStatusError, OpenAI
from tqdm import tqdm

from vllm_server.generation_checkpoint import fingerprint

DEFAULT_API_BASE = "https://llmproxy.uva.nl/v1"
_REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

Sample = namedtuple("Sample", "text finish_reason prompt_tokens completion_tokens")


def _load_api_key():
    key = os.environ.get("LITELLM_API_KEY")
    if key:
        return key
    path = os.path.join(_REPO, ".env")
    if os.path.exists(path):
        values = {}
        with open(path) as fp:
            for line in fp:
                m = re.match(r'\s*(?:export\s+)?([A-Za-z_]\w*)\s*=\s*(.*)', line)
                if m:
                    values[m.group(1)] = m.group(2).strip().strip('"\'')
        for name in ("LITELLM_API_KEY", "api_token"):
            if values.get(name):
                return values[name]
    raise RuntimeError("No LiteLLM API key: set LITELLM_API_KEY or put api_token=... in " + path)


class LiteLLMCompletion(object):
    def __init__(self, model_name="Qwen3.6", api_base=DEFAULT_API_BASE, control_thinking=False,
                 seed=0, checkpoint=None):
        self.model_name = model_name[len("litellm/"):] if model_name.startswith("litellm/") else model_name
        self.seed = seed
        self.context = int(os.environ.get("THINKQE_API_CONTEXT", "32768"))
        self.concurrency = int(os.environ.get("THINKQE_API_CONCURRENCY", "16"))
        self.max_retries = int(os.environ.get("THINKQE_API_MAX_RETRIES", "8"))
        self.retry_delay = float(os.environ.get("THINKQE_API_RETRY_DELAY", "5"))
        if self.concurrency < 1 or self.max_retries < 0 or not math.isfinite(self.retry_delay) or self.retry_delay < 0:
            raise ValueError("LiteLLM concurrency must be positive, and retries and delay must be nonnegative")
        self.api_base = api_base
        self.checkpoint = checkpoint
        self.client = OpenAI(base_url=api_base, api_key=_load_api_key(),
                             timeout=float(os.environ.get("THINKQE_API_TIMEOUT", "3600")),
                             max_retries=0)
        self.chat_kwargs = json.loads(os.environ.get("THINKQE_CHAT_KWARGS", "{}"))
        if control_thinking:
            self.chat_kwargs["enable_thinking"] = False
        print(f"LiteLLM backend: model={self.model_name} api_base={api_base} context={self.context} "
              f"concurrency={self.concurrency} gateway_retries=unlimited other_retries={self.max_retries} "
              f"request_cooldown={self.retry_delay:g}s "
              f"chat_template_kwargs={self.chat_kwargs}")
        self.last_prompts = []
        self.last_meta = []
        self.verbose = True
        self._lock = threading.Lock()
        self._request_lock = threading.Lock()
        self._next_request_at = 0.0
        self.usage = {"requests": 0, "prompt_tokens": 0, "completion_tokens": 0, "resumed_samples": 0}

    # ---------- helpers ----------
    @staticmethod
    def _render(messages):
        """Readable prompt for the logs (the chat template itself is applied by the server)."""
        return "\n\n".join(f"<|{m['role']}|>\n{m['content']}" for m in messages)

    def _max_tokens(self, messages, max_tokens):
        # Local vLLM stops at prompt + output = max_model_len. The server's tokenizer is not available here, so
        # estimate the prompt generously (3 characters per token + template overhead) and leave the rest to output.
        est_prompt = math.ceil(sum(len(m["content"]) for m in messages) / 3) + 64
        return max(1, min(max_tokens, self.context - est_prompt))

    def _wait_for_request_slot(self, stopped):
        while not stopped.is_set():
            with self._request_lock:
                now = monotonic()
                delay = self._next_request_at - now
                if delay <= 0:
                    self._next_request_at = now + self.retry_delay
                    return
            if stopped.wait(delay):
                break
        raise CancelledError()

    def _request(self, payload, key, stopped):
        gateway_retries = 0
        other_retries = 0
        while True:
            self._wait_for_request_slot(stopped)
            delay = self.retry_delay
            try:
                return self.client.chat.completions.create(**payload)
            except (APIConnectionError, APIStatusError) as exc:
                status = getattr(exc, "status_code", None)
                if status in (502, 504):
                    gateway_retries += 1
                    retry = str(gateway_retries)
                else:
                    retryable = status is None or status in (408, 409, 429) or 500 <= status < 600
                    if not retryable or other_retries >= self.max_retries:
                        raise
                    other_retries += 1
                    retry = f"{other_retries}/{self.max_retries}"

                if isinstance(exc, APIStatusError):
                    retry_after = exc.response.headers.get("retry-after", "")
                    try:
                        seconds = float(retry_after)
                    except ValueError:
                        seconds = 0.0
                    if math.isfinite(seconds):
                        delay = max(delay, seconds)
                print(f"LiteLLM sample {key}: {status or type(exc).__name__}; "
                      f"retry {retry} in at least {delay:g}s", flush=True)
            finally:
                # After a response, let the proxy rest before starting another request.
                with self._request_lock:
                    self._next_request_at = max(self._next_request_at, monotonic() + delay)

    def _sample(self, messages, max_tokens, temperature, top_p, seed, key, stopped):
        payload = dict(
            model=self.model_name, messages=messages, n=1,
            max_tokens=self._max_tokens(messages, max_tokens), temperature=temperature, top_p=top_p, seed=seed,
            extra_body={"chat_template_kwargs": self.chat_kwargs} if self.chat_kwargs else None,
        )
        checkpoint = self.checkpoint if key is not None else None
        if checkpoint is not None:
            request = fingerprint((self.api_base, payload))
            saved = checkpoint.load(key, request)
            if saved is not None:
                with self._lock:
                    self.usage["resumed_samples"] += 1
                return Sample(*saved)
        r = self._request(payload, key, stopped)
        choice = r.choices[0]
        extra = choice.message.model_extra or {}
        reasoning = getattr(choice.message, "reasoning_content", None) or extra.get("reasoning_content") \
            or extra.get("reasoning")
        content = choice.message.content or ""
        if reasoning:
            text = reasoning.rstrip("\n")
            if content or choice.finish_reason != "length":   # reasoning finished -> answer follows
                text += "\n</think>\n\n" + content.lstrip("\n")
        else:                                                 # thinking off (or think tags already inline)
            text = content
        sample = Sample(text, choice.finish_reason, r.usage.prompt_tokens, r.usage.completion_tokens)
        if checkpoint is not None:
            checkpoint.save(key, request, sample)
        with self._lock:
            self.usage["requests"] += 1
            self.usage["prompt_tokens"] += r.usage.prompt_tokens
            self.usage["completion_tokens"] += r.usage.completion_tokens
        return sample

    @staticmethod
    def _meta(samples):
        return {
            "prompt_tokens": samples[0].prompt_tokens,
            "finish_reasons": [s.finish_reason for s in samples],   # "stop" or "length"
            "completion_tokens": [s.completion_tokens for s in samples],
        }

    def _run(self, messages_list, n, max_tokens, temperature, top_p, progress, checkpoint_keys=None):
        jobs = [(pi, i) for pi in range(len(messages_list)) for i in range(n)]
        stopped = threading.Event()

        def one(job):
            pi, i = job
            key = (*checkpoint_keys[pi], i) if checkpoint_keys is not None else None
            return self._sample(messages_list[pi], max_tokens, temperature, top_p,
                                self.seed * 1000 + i, key, stopped)

        grouped = [[None] * n for _ in messages_list]
        with ThreadPoolExecutor(max_workers=min(self.concurrency, len(jobs))) as pool:
            jobs_by_future = {pool.submit(one, job): job for job in jobs}
            completed = as_completed(jobs_by_future)
            if progress:
                completed = tqdm(completed, total=len(jobs), desc="LiteLLM requests", mininterval=30)
            try:
                for future in completed:
                    pi, i = jobs_by_future[future]
                    grouped[pi][i] = future.result()
            except BaseException:
                stopped.set()
                for future in jobs_by_future:
                    future.cancel()
                raise
        self.last_prompts = [self._render(m) for m in messages_list]
        self.last_meta = [self._meta(g) for g in grouped]
        return [[s.text for s in g] for g in grouped]

    def _usage_line(self):
        u = self.usage
        return (f"LiteLLM usage so far: {u['requests']} requests, {u['prompt_tokens']} prompt + "
                f"{u['completion_tokens']} completion tokens, {u['resumed_samples']} samples resumed")

    # ---------- interface used by thinkqe.py ----------
    def completion_chat(self, messages, top_passages=None, max_tokens=32768, temperature=1, top_p=1, n=2,
                        checkpoint_key=None):
        if self.verbose:
            print(f"args: max_tokens={max_tokens}, temperature={temperature}, top_p={top_p}, n={n}")
            print(f"INPUT TO the model: {self._render(messages)}")
        keys = [checkpoint_key] if checkpoint_key is not None else None
        responses = self._run([messages], n, max_tokens, temperature, top_p, progress=False,
                              checkpoint_keys=keys)[0]
        if self.verbose:
            print(self._usage_line())
        return responses

    def completion_chat_batch(self, messages_list, max_tokens=32768, temperature=1, top_p=1, n=2,
                              checkpoint_keys=None):
        print(f"batch args: prompts={len(messages_list)}, max_tokens={max_tokens}, temperature={temperature}, "
              f"top_p={top_p}, n={n}")
        responses = self._run(messages_list, n, max_tokens, temperature, top_p, progress=True,
                              checkpoint_keys=checkpoint_keys)
        print(self._usage_line())
        return responses
