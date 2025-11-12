import ollama
from config import OLLAMA_MODEL

class LocalLLM:
    @staticmethod
    def suggest_topic(text: str) -> str:
        prompt = f"""
        Suggest a single-word folder name (e.g., AI, DSA, Projects).
        Use only letters/numbers/underscores. No spaces or slashes.
        Return ONLY the folder name.

        Content:
        {text[:3000]}

        Folder:
        """.strip()

        try:
            resp = ollama.generate(model=OLLAMA_MODEL, prompt=prompt)
            topic = resp['response'].strip()
            topic = "".join(c for c in topic if c.isalnum() or c in "_-")
            return topic.upper() or "MISC"
        except Exception as e:
            print(f"[LLM Error] {e}")
            return "MISC"