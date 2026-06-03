# tests/test_standard_loader.py

from app.knowledge.standard_loader import StandardLoader

loader = StandardLoader()

data = loader.load_standard(
    standard="ASME B31.3",
    topic ="PIPE_THICKNESS"
)

print("\nSTANDARD LOADED\n")
print(data)