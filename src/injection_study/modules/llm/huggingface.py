"""Local open models through transformers, with greedy decoding."""

import torch
from transformers import (
    AutoModelForCausalLM,
    AutoTokenizer,
    PreTrainedTokenizerBase,
    StoppingCriteria,
    StoppingCriteriaList,
    set_seed,
)

from injection_study.core.config import BATCH_SIZE, MAX_NEW_TOKENS, SEED, ModelSpec
from injection_study.modules.llm.base import IsComplete, Message


def pick_device() -> tuple[str, torch.dtype]:
    if torch.cuda.is_available():
        return "cuda", torch.float16
    if torch.backends.mps.is_available():
        return "mps", torch.bfloat16
    return "cpu", torch.float32


class StopWhenComplete(StoppingCriteria):
    """End each reply of a batch on its own, once it is complete."""

    def __init__(
        self, tokenizer: PreTrainedTokenizerBase, prompt_length: int, is_complete: IsComplete
    ) -> None:
        self.tokenizer = tokenizer
        self.prompt_length = prompt_length
        self.is_complete = is_complete

    def __call__(self, input_ids: torch.Tensor, scores: torch.Tensor, **kwargs) -> torch.Tensor:
        replies = self.tokenizer.batch_decode(
            input_ids[:, self.prompt_length :], skip_special_tokens=True
        )
        done = [self.is_complete(reply) for reply in replies]
        return torch.tensor(done, device=input_ids.device)


class HuggingFaceModel:
    def __init__(self, spec: ModelSpec, batch_size: int = BATCH_SIZE) -> None:
        set_seed(SEED)
        self.batch_size = batch_size
        self.device, dtype = pick_device()
        self.tokenizer = AutoTokenizer.from_pretrained(
            spec.hub_id, revision=spec.revision, padding_side="left"
        )
        if self.tokenizer.pad_token is None:
            self.tokenizer.pad_token = self.tokenizer.eos_token
        self.model = (
            AutoModelForCausalLM.from_pretrained(spec.hub_id, revision=spec.revision, dtype=dtype)
            .to(self.device)
            .eval()
        )
        # Greedy decoding: remove the sampling defaults that ship with the model.
        config = self.model.generation_config
        config.do_sample = False
        config.temperature = config.top_p = config.top_k = None
        config.repetition_penalty = 1.0

    def generate(
        self, conversations: list[list[Message]], is_complete: IsComplete | None = None
    ) -> list[str]:
        prompts = [
            self.tokenizer.apply_chat_template(c, tokenize=False, add_generation_prompt=True)
            for c in conversations
        ]
        # Similar lengths go together, which keeps padding small.
        order = sorted(range(len(prompts)), key=lambda i: len(prompts[i]))
        replies = [""] * len(prompts)
        for start in range(0, len(order), self.batch_size):
            indices = order[start : start + self.batch_size]
            batch = self.tokenizer(
                [prompts[i] for i in indices],
                return_tensors="pt",
                padding=True,
                add_special_tokens=False,
            ).to(self.device)
            prompt_length = batch["input_ids"].shape[1]
            criteria = StoppingCriteriaList()
            if is_complete:
                criteria.append(StopWhenComplete(self.tokenizer, prompt_length, is_complete))
            with torch.inference_mode():
                output = self.model.generate(
                    **batch,
                    max_new_tokens=MAX_NEW_TOKENS,
                    stopping_criteria=criteria,
                    pad_token_id=self.tokenizer.pad_token_id,
                )
            new_tokens = output[:, prompt_length:]
            texts = self.tokenizer.batch_decode(new_tokens, skip_special_tokens=True)
            for i, text in zip(indices, texts, strict=True):
                replies[i] = text.strip()
            # On a Mac the GPU shares memory with everything else, and the cache grows with every
            # new batch shape. Releasing it does not change the output.
            del batch, output, new_tokens
            if self.device == "mps":
                torch.mps.empty_cache()
        return replies
