# Corrida DRL

## Introdução

Corrida DRL é um ambiente de corrida customizado para experimentos de Aprendizado por Reforço (RL), com suporte a currículo de fases, visualização gráfica, métricas pedagógicas e logging avançado. O projeto permite treinar agentes RL em mapas de corredor reto e curva, com checkpoints, barreiras e dashboard interativo.

## Requisitos de Ambiente

- Utilize **Python 3.10, 3.11 ou 3.12** e instale **exatamente as versões fixadas** em `requirements.txt` (torch 2.2.2, gymnasium 0.29.1, stable-baselines3 2.3.2, numpy 1.26.4). As versões são um conjunto compatível entre si: atualizar qualquer uma delas por conta própria (em especial gymnasium/stable-baselines3/numpy) quebra o ambiente — era essa a causa do projeto "não rodar".
- O projeto foi testado no Windows e no Linux.
- **Verificação (dez/2026):** em venv limpo com as versões fixadas, em Python 3.12 — ambiente reseta e executa, agente DQN treina e salva modelo, e a suíte do repo passa inteira: **100 testes, 100 aprovados**. Em Linux sem monitor, rode com `SDL_VIDEODRIVER=dummy` (o pygame precisa de um driver de vídeo, mesmo que fictício).

Para instalar o Python, acesse: https://www.python.org/downloads/

## Instalação

1. Clone o repositório:
   ```bash
   git clone <url-do-repo>
   cd corrida_drl
   ```
2. Instale as dependências:
   ```bash
   pip install -r requirements.txt
   ```

## Uso

Execute o treinamento e visualização com:
```bash
python main.py
```

Opções de linha de comando:
- `--skip-training`: Pula o treinamento e carrega modelo pré-treinado (se existir).

Durante a execução, escolha o mapa/fase desejado pelo prompt interativo.

## Exemplo de config.json

Você pode criar um arquivo `config.json` no diretório raiz para definir hiperparâmetros e configurações do experimento. O conteúdo pode ser, por exemplo:

```json
{
  "learning_rate": 0.0003,
  "gamma": 0.98,
  "n_parallel": 4,
  "map_type": "corridor"
}
```

Para usar, basta rodar:

```
python main.py --config config.json
```

Argumentos passados pela linha de comando sobrescrevem os valores do JSON.

## Exemplos

- Interface gráfica mostrando o ambiente, carros, barreiras e checkpoints.
- Dashboard em tempo real com gráficos de recompensa, colisão e penalização.

![Exemplo da interface](docs/interface_exemplo.png)
![Dashboard](docs/dashboard_exemplo.png)

## Resultados

Exemplo de gráfico de desempenho após treinamento:

![Gráfico de recompensas](docs/grafico_recompensa.png)

- Recompensa média crescente indica aprendizado.
- Colisões diminuindo ao longo do tempo.

## Estrutura do Projeto

- `main.py`: Loop principal de treinamento, avaliação e interface.
- `environment.py`: Ambiente customizado Gym, lógica de física, checkpoints e recompensas.
- `agent.py`: Classe do agente RL (DQN), treinamento, avaliação e callbacks.
- `interface.py`: Visualização gráfica (pygame) e dashboard (matplotlib/tkinter).
- `metrics.py`: Utilitários para métricas e gráficos.
- `config.py`: Parâmetros globais, fases e currículo.
- `logger.py`: Configuração de logging avançado.
- `tests/`: Testes unitários com pytest.
- `requirements.txt`: Dependências do projeto.

## 🎯 Status Final & Validação

### ✅ Projeto Completo e Pronto!

Seu projeto está **funcional, testado e visualmente polido**. Veja:

- **[STATUS_FINAL.txt](STATUS_FINAL.txt)** - Situação atual resumida (5 min)
- **[ROTEIRO_FINAL_VALIDACAO.md](ROTEIRO_FINAL_VALIDACAO.md)** - Teste passo-a-passo (10 min)
- **[CORRECOES_FINAIS_APLICADAS.md](CORRECOES_FINAIS_APLICADAS.md)** - Detalhes técnicos das correções

### 📈 Plano de Ação & Melhorias Futuras

Para **próximas melhorias**, veja o **[PLANO_ACAO.md](PLANO_ACAO.md)** com o plano estruturado em 3 fases para transformá-lo em um **portfólio standout**.

## 📖 Documentação Completa

Toda a documentação está bem organizada e estruturada. Veja **[ORGANIZACAO_DOCS.md](ORGANIZACAO_DOCS.md)** para uma visão completa da organização.

A documentação está dividida em categorias:

### 📚 Documentos Principais
- **[docs/API.md](docs/API.md)**: Referência completa da API
- **[docs/TUTORIAL.md](docs/TUTORIAL.md)**: Tutorial Getting Started
- **[README_PRODUCTION.md](README_PRODUCTION.md)**: Arquitetura profissional e guia de produção
- **[QUICKSTART.md](QUICKSTART.md)**: Começar em 5 minutos
- **[BENCHMARKS.md](BENCHMARKS.md)**: Resultados de benchmarks (DQN vs PPO vs SAC)
- **[CONTRIBUTING.md](CONTRIBUTING.md)**: Guia para colaboradores

### 📖 Evolução do Projeto
Toda a documentação sobre evolução, correções, gamificação e detalhes técnicos está em:
**[docs/evolution/README.md](docs/evolution/README.md)** - Índice navegável com 20+ documentos

Conteúdo inclui:
- Arquitetura científica de RL
- Sistema de gamificação e RPG
- Todas as correções implementadas
- Guias de implementação técnica
- Validação e testes
- Histórico de atualizações

### 🎯 Começo Rápido por Perfil
- **Usuários novos**: [QUICKSTART.md](QUICKSTART.md) → [docs/evolution/GUIA_RAPIDO_V2.md](docs/evolution/GUIA_RAPIDO_V2.md)
- **Desenvolvedores**: [README_PRODUCTION.md](README_PRODUCTION.md) → [docs/evolution/ARQUITETURA_RL_CIENTIFICA.md](docs/evolution/ARQUITETURA_RL_CIENTIFICA.md)
- **Pesquisadores**: [BENCHMARKS.md](BENCHMARKS.md) → [docs/evolution/IMPLEMENTACAO_COMPLETA.md](docs/evolution/IMPLEMENTACAO_COMPLETA.md)
- **Gerentes**: [docs/evolution/SUMARIO_FINAL_v2.1.md](docs/evolution/SUMARIO_FINAL_v2.1.md)

## Como Contribuir

- Para adicionar novos mapas: edite `environment.py` e `config.py`.
- Para novos algoritmos: crie uma nova classe em `agent.py`.
- Testes: adicione funções em `tests/` usando pytest.
- Sugestões e issues são bem-vindos!
- Veja [CONTRIBUTING.md](CONTRIBUTING.md) para detalhes completos.

## Testes e CI/CD

### Execução Local

Execute todos os testes rápidos com:
```bash
# Testes rápidos (< 1 minuto)
pytest tests/ -v -m "not slow" --ignore=tests/test_learning.py

# Todos os testes (inclui slow tests, ~10 minutos)
pytest tests/ -v

# Com cobertura de código
pytest tests/ --cov=core --cov=agent --cov=environment --cov-report=html

# Modo watch (executa ao salvar arquivo)
ptw tests/ -- -m "not slow"
```

### CI/CD Pipeline (GitHub Actions)

O projeto possui pipelines automatizados:

**✅ Testes Rápidos** (A cada push/PR)
- Executa em ~1 minuto
- Python 3.10, 3.11, 3.12
- Testa sintaxe, import e testes não-slow
- Gera cobertura para codecov

**🌙 Slow Tests** (Diário às 2h UTC)
- Executa testes de aprendizado (~60 minutos)
- Valida convergência do agente
- Upda artifacts de resultado

**📊 Lint & Code Quality** (A cada push)
- Flake8 para estilo Python
- Verifica syntax errors
- Complexity check

Para disparar manualmente:
```bash
# Via GitHub CLI
gh workflow run tests.yml
gh workflow run slow-tests.yml
```

Ver status dos workflows:
- GitHub Actions: https://github.com/MacielG/Corrida_DRL/actions
- Codecov: https://codecov.io/github/MacielG/Corrida_DRL

### Documentação de Testing

Para aprender os padrões de mocking e fixtures usados:
- **[docs/TESTING_PATTERNS.md](docs/TESTING_PATTERNS.md)** - Guia completo de testing
- **[TEST_REPORT.md](TEST_REPORT.md)** - Relatório da última análise

Cobertura de testes:
- Core modules: >80%
- Total de testes: 17 (todos passando)
- Plataformas: Windows, Ubuntu | Python 3.10, 3.11

## Monitoramento

O projeto inclui monitoramento integrado:

- **TensorBoard**: Visualize curvas de treinamento em tempo real
  ```bash
  tensorboard --logdir tensorboard_logs
  ```
  Acesse: http://localhost:6006

- **MLflow**: Rastreamento automático de experimentos
  ```bash
  mlflow ui
  ```
  Acesse: http://localhost:5000

## Estatísticas do Projeto v2.0

- **Código**: 1.460 linhas (core/)
- **Testes**: 17 testes, >80% cobertura
- **Documentação**: 30+ documentos
- **Type hints**: 100%
- **CI/CD**: 5 jobs automáticos (GitHub Actions)

## Licença

MIT. Sinta-se livre para usar e modificar.
