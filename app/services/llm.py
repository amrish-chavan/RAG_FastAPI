from app.core.config import Settings

_SYSTEM_PROMPT = """You are a helpful assistant that answers questions based on the provided context.
If the context doesn't contain enough information, say so.
Always base your answer on the context provided."""


def _build_prompt(question: str, context: str) -> str:
    return f"Context:\n{context}\n\nQuestion: {question}\n\nAnswer:"


class LLMService:
    def __init__(self, provider: str = None, model: str = None, temperature: float = 0.7):
        self.provider = provider or Settings.LLM_PROVIDER

        if self.provider == "mistral":
            from langchain_mistralai import ChatMistralAI
            self._llm = ChatMistralAI(
                model=model or "mistral-small-latest",
                api_key=Settings.MISTRAL_API_KEY,
                temperature=temperature,
                streaming=True
            )
        elif self.provider == "openai":
            from langchain_openai import ChatOpenAI
            self._llm = ChatOpenAI(
                model=model or "gpt-4o-mini",
                openai_api_key=Settings.OPENAI_API_KEY,
                temperature=temperature,
                streaming=True
            )
        else:
            raise ValueError(f"Unsupported LLM provider: {self.provider}")

    def generate(self, prompt: str, context: str = "") -> str:
        from langchain_core.messages import HumanMessage, SystemMessage
        response = self._llm.invoke([
            SystemMessage(content=_SYSTEM_PROMPT),
            HumanMessage(content=_build_prompt(prompt, context))
        ])
        return response.content

    def stream_generate(self, prompt: str, context: str = ""):
        from langchain_core.messages import HumanMessage, SystemMessage
        for chunk in self._llm.stream([
            SystemMessage(content=_SYSTEM_PROMPT),
            HumanMessage(content=_build_prompt(prompt, context))
        ]):
            yield chunk.content
