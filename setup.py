from setuptools import find_packages, setup

with open("requirements.txt") as f:
    requirements = [
        line.strip()
        for line in f
        if line.strip() and not line.strip().startswith("#")
    ]

setup(
    author="Souvik Swayang Prakash",
    name="medai-rag-chatbot",
    description="MedAI - a medical question-answering chatbot using RAG with LangChain, FAISS, Groq and Flask. Educational demo, not medical advice.",
    packages=find_packages(),
    install_requires=requirements,
)
