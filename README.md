<img width="1024" height="559" alt="WhatsApp Image 2026-11-30 at 00 12 05" src="https://github.com/user-attachments/assets/d5da1531-f527-41ac-b167-f4859d19fc4a" />

Vídeo de Apresentação — Hacker Brasil 2026
Confira na prática como o Peikes promove autonomia para pessoas com deficiência visual por meio de leitura de PDF offline, navegação por trajeto e comandos de voz com arquitetura híbrida:
👉 Assistir à demonstração no YouTube:https://youtube.com/shorts/223CAZ7IjPc?feature=shared


# Peikes — Assistente Inteligente de Acessibilidade Controlado por Voz

> *"Sua voz, sua liberdade"*

O **Peikes** é um assistente inteligente projetado para promover autonomia digital e independência operacional a pessoas com deficiência visual ou baixa visão. Por meio da captura e interpretação de comandos de voz aliada a uma interface de alto contraste, transforma documentos complexos, leitura de textos impressos e tarefas cotidianas em uma experiência auditiva fluida, natural e responsiva[span_0](start_span)[span_0](end_span).

---

## Princípio Central de Design

Garantir que o usuário mantenha controle absoluto e contínuo do sistema por meio de respostas auditivas imediatas, sem depender de elementos visuais complexos ou conectividade constante para funções críticas[span_1](start_span)[span_1](end_span).

---

## Arquitetura Híbrida de Processamento

O Peikes divide seu processamento em duas camadas complementares para equilibrar tempo de resposta, privacidade e profundidade cognitiva[span_2](start_span)[span_2](end_span):

* **Núcleo Local Offline:** Projetado para velocidade e privacidade. Gerencia comandos essenciais de navegação, reconhecimento óptico de caracteres (OCR) para leitura instantânea de documentos e respostas imediatas, assegurando pleno funcionamento mesmo na ausência de conexão com a internet.
* **Camada Remota na Nuvem:** Projetada para profundidade analítica. Quando há conexão ativa, roteia consultas complexas para modelos avançados de inteligência artificial na nuvem, permitindo sínteses detalhadas, interpretação contextual e análises minuciosas[span_3](start_span)[span_3](end_span).

---

## Operação Completa em Modo Offline e Transição de Rede

O núcleo em **Python 3.12** executa funcionalidades essenciais diretamente no dispositivo e monitora continuamente a disponibilidade de rede para adaptar o roteamento de forma transparente ao usuário[span_4](start_span)[span_4](end_span):

### Capacidades Executadas Localmente

* **Reconhecimento de Comandos de Voz Essenciais:** Interpretação local de instruções de controle, navegação de menus, ajuste de volume, velocidade de leitura e acionamento de ferramentas sem necessidade de envio de áudio para servidores externos.
* **Leitura de Documentos via OCR Local:** Extração óptica de caracteres a partir de imagens ou documentos digitalizados diretamente no ambiente Python 3.12, permitindo que rótulos, cartas, bulas e textos impressos sejam convertidos em texto e lidos imediatamente.
* **Síntese e Reprodução de Voz de Baixa Latência:** Integração direta com o motor `pygame-ce` para reprodução sonora instantânea das respostas e feedbacks do sistema, eliminando atrasos de rede.
* **Registro e Histórico Local:** Armazenamento de eventos, diagnósticos e logs operacionais no próprio dispositivo (`peikes_log.json`), preservando a continuidade das sessões mesmo sem conectividade[span_5](start_span)[span_5](end_span).

### Fluxo de Transição Offline e Online

| Cenário de Rede | Comportamento do Sistema | Benefício para o Usuário |
| :--- | :--- | :--- |
| **Sem Conexão (100% Offline)** | Ativa automaticamente o processamento local para comandos de voz, leitura OCR e feedbacks sonoros via `pygame-ce` | Continuidade total de uso em ambientes sem sinal, resposta instantânea e privacidade absoluta dos documentos lidos |
| **Conexão Instável ou Lenta** | Prioriza a resposta imediata pelo núcleo local e evita travamentos por tempo limite de rede | Experiência fluida sem interrupções ou silêncios prolongados durante a interação por voz |
| **Conexão Ativa (Modo Híbrido)** | Mantém os comandos rápidos locais e habilita o SDK `google-genai` para análises complexas e resumos profundos | Combina a agilidade do processamento local com a capacidade analítica avançada da inteligência artificial em nuvem[span_6](start_span)[span_6](end_span) |

---

## Pilha Tecnológica (Python 3.12)

Toda a base do projeto foi construída sobre Python 3.12, garantindo desempenho moderno, tipagem aprimorada e compatibilidade nativa com bibliotecas de inteligência artificial e multimídia[span_7](start_span)[span_7](end_span).

| Camada / Módulo | Tecnologia / Biblioteca | Responsabilidade Técnica no Sistema |
| :--- | :--- | :--- |
| **Linguagem Base** | Python 3.12 | Execução do núcleo lógico, gerenciamento de estados e orquestração entre os módulos locais e remotos |
| **Inteligência Artificial** | SDK `google-genai` | Integração oficial com os modelos Gemini (como `gemini-2.5-flash`) para compreensão de linguagem natural e geração de respostas |
| **Motor de Áudio** | `pygame-ce` | Reprodução e gerenciamento de fluxos de áudio de voz com baixa latência (configurado em taxa de amostragem de `24000 Hz`) |
| **Automação e CI** | GitHub Actions | Execução automatizada de rotinas de verificação, testes de integridade e geração contínua de relatórios do repositório[span_8](start_span)[span_8](end_span) |

---

## Estrutura de Arquivos e Governança

A organização do diretório raiz do projeto separa o código executável, a documentação e o gerenciamento seguro de credenciais[span_9](start_span)[span_9](end_span):

| Arquivo / Artefato | Classificação | Função e Boas Práticas |
| :--- | :--- | :--- |
| `app.py` | Essencial | Ponto de entrada principal da aplicação; inicializa o motor de áudio, carrega as variáveis de ambiente e inicia o ciclo de escuta e resposta |
| `README.md` | Essencial | Documentação central do repositório com visão geral, arquitetura híbrida, requisitos em Python 3.12 e guia de instalação |
| `.env.example` | Essencial | Modelo público de configuração que indica quais variáveis (como `GEMINI_API_KEY`) devem ser preenchidas no arquivo `local.env` / `.env` |
| `.gitignore` | Essencial | Bloqueia o envio do arquivo `.env` real, caches locais e arquivos temporários ao controle de versão, protegendo chaves sensíveis |
| `peikes_log.json` | Opcional | Registro estruturado de eventos, operações realizadas e falhas capturadas, facilitando o diagnóstico e a manutenção contínua[span_10](start_span)[span_10](end_span) |

---

## Guia de Configuração e Execução Local

Para implantar e executar o Peikes em ambiente local com Python 3.12, siga o procedimento padrão[span_11](start_span)[span_11](end_span):

1. **Preparação do Ambiente:** Clone o repositório do projeto e certifique-se de que o interpretador **Python 3.12** esteja ativo com as dependências `google-genai` e `pygame-ce` instaladas[span_12](start_span)[span_12](end_span).
2. **Configuração de Variáveis:** Duplique o arquivo modelo `.env.example` para criar o arquivo `.env` na raiz do projeto e preencha os parâmetros de execução[span_13](start_span)[span_13](end_span):

```env
# Configuração da API e Parâmetros do Peikes
GEMINI_API_KEY=sua_chave_aqui
MODEL_NAME=gemini-2.5-flash
AUDIO_SAMPLE_RATE=24000
