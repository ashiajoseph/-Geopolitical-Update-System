import os
from groq import Groq
from dotenv import load_dotenv


class GroqModel:
    def __init__(self, model_name="llama-3.3-70b-versatile", temperature=0.1):
        load_dotenv()
        self.client = Groq(api_key=os.getenv("GROQ_API_KEY"))
        self.model_name = model_name
        self.temperature = temperature

    def generate(self, user_prompt, system_prompt="You are a helpful assistant.", max_tokens=1024):
        try:
            completion = self.client.chat.completions.create(
                model=self.model_name,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
                temperature=self.temperature,
                max_tokens=max_tokens,
                stream=False,
            )
            return completion.choices[0].message.content

        except Exception as e:
            return f"An error occurred: {e}"

# if __name__ == "__main__":
#     # Create an instance of your model class
#     llm = GroqModel()

#     # Reuse the generate method
#     response = llm.generate("Explain the benefits of reverse-mode differentiation.")
#     print(response)
