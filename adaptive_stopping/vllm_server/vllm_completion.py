from vllm import LLM, SamplingParams
import os
import json
import transformers
# transformers >= 5 (only in the Qwen3.8 extension env) changed apply_chat_template's return type;
# older envs keep the original code path byte-for-byte.
_TF5 = int(transformers.__version__.split(".")[0]) >= 5
# Optional chat-template options for the extension, e.g. THINKQE_CHAT_KWARGS='{"reasoning_effort": "medium"}'
_CHAT_KWARGS = json.loads(os.environ.get("THINKQE_CHAT_KWARGS", "{}"))
from transformers import AutoTokenizer
import torch

class VLLMCompletion(object):
    def __init__(
            self,
            model_name="deepseek-ai/DeepSeek-R1-Distill-Qwen-14B",
            eos_token="<|endoftext|>",
            api_key=None,  # kept for interface compatibility
            control_thinking=False,
            seed=0  # added for the reproduction: explicit engine seed (vLLM 0.7.x default is 0)
    ):

        self.model_name = model_name
        self.qwen36 = model_name == "Qwen/Qwen3.6-27B-FP8"
        self.max_model_len = 32768
        self.eos_token = eos_token
        self.control_thinking = control_thinking
        
        # Initialize vLLM engine
        MY_GPU_COUNT = torch.cuda.device_count()
        if MY_GPU_COUNT < 1:
            raise RuntimeError("Local vLLM generation requires a visible CUDA GPU")
        print(f"MY_GPU_COUNT: {MY_GPU_COUNT}")
        
        # Initialize vLLM using the new LLM class
        extra = {}
        if self.qwen36:
            extra["language_model_only"] = True
        elif os.environ.get("THINKQE_TEXT_ONLY") == "1":
            # vision-language models (Qwen3.8): text-only, skip reserving memory for images/videos
            extra["limit_mm_per_prompt"] = {"image": 0, "video": 0}
        if os.environ.get("THINKQE_MAX_NUM_SEQS"):
            # hybrid models (Qwen3.8) need one recurrent-state block per parallel sequence;
            # vLLM's default of 1024 exceeds what fits on one H100
            extra["max_num_seqs"] = int(os.environ["THINKQE_MAX_NUM_SEQS"])
        self.engine = LLM(
            model=model_name,
            gpu_memory_utilization=0.95,
            max_model_len=self.max_model_len,
            tensor_parallel_size=MY_GPU_COUNT,
            disable_custom_all_reduce=True,
            seed=seed,
            **extra
        )
        self.tokenizer = AutoTokenizer.from_pretrained(model_name)
        # Added for evaluation logging (--log_trajectory): the exact prompt strings and generation
        # metadata of the most recent call, one entry per prompt. Return values are unchanged.
        self.last_prompts = []
        self.last_meta = []
        self.verbose = True  # thinkqe.py --quiet_log true sets False: no per-call prompt prints

    @staticmethod
    def _meta(output):
        return {
            "prompt_tokens": len(output.prompt_token_ids or []),
            "finish_reasons": [o.finish_reason for o in output.outputs],   # "stop" or "length" (hit max_tokens / context)
            "completion_tokens": [len(o.token_ids) for o in output.outputs],
        }

    def _generate(self, prompts, max_tokens, temperature, top_p, n, use_tqdm):
        sampling_kwargs = {"temperature": temperature, "top_p": top_p, "n": n}
        if self.qwen36:
            # Submit exactly the rendered tokens used to compute each response budget.
            token_ids = self.tokenizer(prompts, add_special_tokens=False).input_ids
            budgets = [min(max_tokens, self.max_model_len - len(ids)) for ids in token_ids]
            if any(budget < 1 for budget in budgets):
                raise ValueError(f"A prompt leaves no generation budget in the {self.max_model_len}-token context")
            requests = [{"prompt_token_ids": ids} for ids in token_ids]
            sampling_params = [SamplingParams(max_tokens=budget, **sampling_kwargs) for budget in budgets]
        else:
            requests = prompts
            sampling_params = SamplingParams(max_tokens=max_tokens, **sampling_kwargs)
        outputs = self.engine.generate(requests, sampling_params, use_tqdm=use_tqdm)
        self.last_prompts = prompts
        self.last_meta = [self._meta(out) for out in outputs]
        return [[sample.text for sample in out.outputs] for out in outputs]

    def completion_chat_batch(self, messages_list, max_tokens=32768, temperature=1, top_p=1, n=2):
        """Generate one list of n responses per prompt, in input order."""
        print(f"batch args: prompts={len(messages_list)}, max_tokens={max_tokens}, temperature={temperature}, "
              f"top_p={top_p}, n={n}")
        prompts = [self._format_prompt(m) for m in messages_list]
        return self._generate(prompts, max_tokens, temperature, top_p, n, use_tqdm=True)

    def _apply_template(self, messages):
        if _TF5 or self.qwen36:
            kwargs = _CHAT_KWARGS
            if self.qwen36 and self.control_thinking:
                kwargs = {**kwargs, "enable_thinking": False}
            return self.tokenizer.apply_chat_template(
                messages, add_generation_prompt=True, tokenize=False, **kwargs)
        return self.tokenizer.decode(self.tokenizer.apply_chat_template(messages, add_generation_prompt=True))

    def _format_prompt(self, messages):
        base_message = self._apply_template(messages)
        if self.control_thinking and not self.qwen36:
            return base_message + 'Okay, I think I have finished thinking.' + "\n</think>\n"
        return base_message

    def completion_chat(self, messages, top_passages=None, max_tokens=32768, temperature=1, top_p=1, n=2):
        if self.verbose:
            print(f"args: max_tokens={max_tokens}, temperature={temperature}, top_p={top_p}, n={n}")
        prompt = self._format_prompt(messages)
        if self.verbose:
            print(f"INPUT TO the model: {prompt}")
        return self._generate([prompt], max_tokens, temperature, top_p, n, use_tqdm=self.verbose)[0]
