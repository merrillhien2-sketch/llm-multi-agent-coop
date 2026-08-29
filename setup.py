from setuptools import setup, find_packages

setup(
    name='multiagentcoop',
    version='0.1.0',
    description='A multi-agent collaboration system for complex task solving',
    packages=find_packages(),
    install_requires=[
        'torch>=2.0',
        'transformers>=4.30',
        'langchain>=0.1',
        'langchain-core>=0.1',
        'langchain-community>=0.1',
        'faiss-cpu>=1.7',
        'numpy>=1.24',
        'pydantic>=2.0',
        'fastapi>=0.100',
        'uvicorn>=0.23',
        'aiohttp>=3.9',
    ],
    extras_require={
        'dev': [
            'pytest>=7.0',
            'black>=23.0',
            'flake8>=6.0',
        ]
    },
    entry_points={
        'console_scripts': [
            'multiagent=multiagent.cli:main',
        ]
    },
)
