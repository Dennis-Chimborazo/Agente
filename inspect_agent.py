import pydantic_ai
import inspect

print(f"Pydantic AI version: {pydantic_ai.__version__}")
print("Agent constructor parameters:")
print(inspect.signature(pydantic_ai.Agent.__init__))
