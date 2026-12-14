# Almumtahin - المُمتحِن

A quiz generation platform that uses RAG to extract data from learning materials.

[huge thanks for Eng. Abu Bakr Soliman for his contribution 'mini-RAG']

---

# Installation

1. first install uv from [here](https://docs.astral.sh/uv/getting-started/installation/)
2. clone the repo and sync the environment

```bash
cd . almumtahin
git clone https://github.com/abdulrahman-wael/Almumtahin.git
uv sync
```

# Setup and Run

1. copy the project's `.env.example` file and rename it `.env`

```bash
cp .env.example .env
```

2. update the values of the .env file including the `MISTRAL_API_KEY` value. get a key from [here]()
3. copy docker `.env` (from the root folder run the following)

```Shell
cd ./docker
cp .env.example .env
```

5. update docker `.env` manually
6. run docker compose services (from the root folder run the following)

```Shell
cd ./docker
sudo docker compose up -d
```

7. run FastAPI server (from the root folder run the following)

```bash
cd ./src
uv run fastapi dev main.py --host 0.0.0.0 --port 5000
```
