from app.rag.prompts_builder import LLMMessage, LLMRole


def estimate_tokens(text: str) -> int:
    word_count = len(text.split())
    return max(1, int(word_count * 1.3))


class TokenCounter:
    def trim_to_budget(self, messages: list[LLMMessage], max_tokens: int) -> list[LLMMessage]:
        if not messages:
            return messages

        system_msg = next((m for m in messages if m.role == LLMRole.SYSTEM), None)
        last_user = next((m for m in reversed(messages) if m.role == LLMRole.USER), None)
        if not last_user:
            return messages

        middle = [m for m in messages if m is not system_msg and m is not last_user]

        def total_tokens(msgs: list[LLMMessage]) -> int:
            return sum(estimate_tokens(m.content) for m in msgs)

        result: list[LLMMessage] = []
        if system_msg:
            result.append(system_msg)
        result.extend(middle)
        result.append(last_user)

        while total_tokens(result) > max_tokens and len(middle) > 0:
            middle.pop(0)
            result = []
            if system_msg:
                result.append(system_msg)
            result.extend(middle)
            result.append(last_user)

        if total_tokens(result) > max_tokens:
            context_prefix = "Context:\n"
            question_prefix = "\n\nQuestion: "
            content = last_user.content
            if context_prefix in content and question_prefix in content:
                ctx_start = content.index(context_prefix) + len(context_prefix)
                q_start = content.index(question_prefix)
                context_body = content[ctx_start:q_start]
                question = content[q_start + len(question_prefix) :]
                while estimate_tokens(context_body) > 1 and total_tokens(result) > max_tokens:
                    context_body = context_body[: int(len(context_body) * 0.85)]
                trimmed_content = f"{context_prefix}{context_body}{question_prefix}{question}"
                result[-1] = LLMMessage(role=LLMRole.USER, content=trimmed_content)

        return result
