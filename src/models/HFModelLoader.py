from huggingface_hub import InferenceClient
from dotenv import load_dotenv
import os


class HFModelLoader:
    """
    Loads a HuggingFace Inference API client for LLaMA.
    Provides a simple generate() method for prompting.
    """

    def __init__(self, model_name="meta-llama/Llama-3.1-8B-Instruct"):
        load_dotenv()
        self.token = os.getenv("HUGGINGFACE_API_TOKEN")

        if not self.token:
            raise ValueError("HF_TOKEN not found in environment variables")

        # Initialize inference client
        self.client = InferenceClient(
            model=model_name,
            token=self.token
        )

    def generate(self, system_prompt: str, user_prompt: str, max_tokens=1024) -> str:
        """
        Sends a prompt to the HF Inference API and returns the model response.
        """
        response = self.client.chat_completion(
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            max_tokens=max_tokens,
            temperature=0.0
        )
        return response.choices[0].message.content
