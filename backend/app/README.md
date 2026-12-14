# AI Travel Agent

Para iniciar o servidor com as variáveis do arquivo `.env`:

```bash
uv run uvicorn src.main:app --env-file .env --reload
```

A documentação da API fica disponível em http://127.0.0.1:8000/docs.

Para executar os testes sem consumir créditos da OpenAI:

```bash
uv run pytest tests
```

O teste de integração com a OpenAI é opcional e faz uma chamada real à API.
Configure `OPENAI_API_KEY` e `OPENAI_MODEL` no ambiente ou no arquivo `.env` e execute:

```bash
RUN_OPENAI_INTEGRATION=1 uv run pytest -s tests/integration/llm/test_openai.py
```

O comando exibe os metadados de consumo de tokens retornados pela API.
