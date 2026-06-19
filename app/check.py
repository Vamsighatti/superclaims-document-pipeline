from llm import call_llm_json
from dotenv import load_dotenv
load_dotenv()

result = call_llm_json("What is the capital of France?")
print(result)