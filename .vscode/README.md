
![Capa do Projeto Peikes](assets1795829258784.jpg)


# Peikes — Sua voz, sua liberdade

O **Peikes** é um assistente inteligente desenvolvido em **Python 3.12** para promover autonomia e acessibilidade a pessoas com deficiência visual ou baixa visão. Com interface de alto contraste e operação focada em voz, o sistema combina processamento local offline com inteligência artificial na nuvem.

## Arquitetura Híbrida

* **Núcleo Local Offline:** Executa comandos essenciais, leitura de documentos via OCR, síntese de voz e registro de logs localmente sem depender de internet, garantindo privacidade e baixa latência.
* **Camada Remota na Nuvem:** Conecta-se à API do Google Gemini quando há rede disponível para responder perguntas complexas, resumir textos longos e auxiliar em tarefas avançadas.

## Tecnologias Utilizadas

* **Linguagem:** Python 3.12
* **Inteligência Artificial:** `google-genai` (Gemini API)
* **Síntese e Reprodução de Áudio:** `edge-tts` e `pygame-ce`
* **Gerenciamento de Ambiente:** `python-dotenv`

## Estrutura do Repositório

* `app.py` — Código principal com arquitetura híbrida (offline + nuvem)
* `.env.example` — Modelo de configuração das variáveis de ambiente
* `.gitignore` — Proteção contra envio de chaves (`.env`), logs e caches
* `README.md` — Documentação técnica e guia de execução

## Configuração e Instalação

1. **Clone o repositório:**
   ```bash
   git clone <URL_DO_REPOSITORIO>
   cd peikes

2.  Crie e ative um ambiente virtual (Python 3.12):   
```bash
 python -m venv .venv
    
 .Windows:
   
```bash
  .venv\Scripts\activate
  
 .Linux/macOS:

```bash
  source .venv/bin/activate

     
3.  Instale as dependências:
```bash 
  pip install google-genai edge-tts pygame-ce python-dotenv