# Automação de Holerites em Python 
v 0.1.0

Este projeto oferece uma solução em Python para automatizar a separação de um arquivo PDF contendo múltiplos holerites, a partir de uma lista de colaboradores em Excel, e o envio individual desses holerites por e-mail.

## Funcionalidades

*   **Leitura de Lista de Colaboradores:** Lê um arquivo Excel (`.xlsx`) contendo os nomes e e-mails dos colaboradores.
*   **Separação de PDF:** Divide um arquivo PDF combinado (onde cada página é um holerite) em PDFs individuais, nomeando-os com base no nome do colaborador.
*   **Compactação (ZIP):** Cria um arquivo ZIP contendo todos os holerites separados.
*   **Envio de E-mails:** Envia cada holerite individual para o e-mail correspondente do colaborador, utilizando um servidor SMTP configurável.

## Pré-requisitos

Para rodar este projeto, você precisará ter instalado:

*   **Python 3.9+**: Baixe e instale a versão mais recente do Python em [python.org](https://www.python.org/downloads/).
*   **Poetry**: Um gerenciador de dependências e empacotamento para Python. Instale-o seguindo as instruções em [python-poetry.org](https://python-poetry.org/docs/#installation).

## Configuração do Projeto

1.  **Clone o repositório (ou crie os arquivos manualmente):**
    Se você recebeu os arquivos diretamente, crie uma pasta para o projeto e coloque todos os arquivos nela.

2.  **Navegue até o diretório do projeto:**
    ```bash
    cd /caminho/para/seu/projeto
    ```

3.  **Instale as dependências com Poetry:**
    ```bash
    poetry install
    ```

4.  **Configure as variáveis de ambiente:**
    Crie um arquivo chamado `.env` na raiz do projeto (no mesmo nível de `pyproject.toml`) e adicione as suas configurações de SMTP. Você pode usar o `.env.example` como base:

    ```ini
    # .env
    SMTP_HOST=seu.umbler.smtp.com
    SMTP_PORT=587 
    SMTP_USERNAME=seu_email@dominio.com
    SMTP_PASSWORD=sua_senha_do_email
    SMTP_USE_TLS=True 
    ```
    **Importante:** Substitua os valores pelos dados do seu servidor de e-mail. Para Gmail, por exemplo, você pode precisar gerar uma "senha de app" se tiver autenticação de dois fatores ativada.

## Estrutura de Pastas para Holerites

O script espera que os arquivos de entrada estejam organizados da seguinte forma:

*   **PDF Combinado:** Um único arquivo PDF onde cada página corresponde a um holerite de um colaborador. A ordem das páginas deve corresponder à ordem dos colaboradores na sua lista Excel.
*   **Lista de Colaboradores:** Um arquivo Excel (`.xlsx`) com pelo menos duas colunas: `Nome` e `Email`. A primeira linha deve ser o cabeçalho.

Exemplo de estrutura de arquivo Excel (`colaboradores.xlsx`):

| Nome            | Email                  |
| :-------------- | :--------------------- |
| João da Silva   | joao.silva@empresa.com |
| Maria Oliveira  | maria.o@empresa.com    |
| ...             | ...                    |

## Como Usar

O script principal `main.py` aceita os seguintes argumentos de linha de comando:

*   `--pdf_path`: Caminho para o arquivo PDF combinado dos holerites.
*   `--collaborator_list_path`: Caminho para o arquivo Excel com a lista de colaboradores.
*   `--year`: O ano de referência dos holerites (ex: `2023`).
*   `--month`: O mês de referência dos holerites (ex: `1` para Janeiro, `12` para Dezembro).
*   `--send_emails`: (Opcional) Use esta flag para enviar os e-mails após a separação dos PDFs. Se omitida, apenas os PDFs serão separados e compactados.

### Exemplo de Execução

1.  **Apenas separar e compactar os PDFs:**
    ```bash
    poetry run python main.py \
      --pdf_path "caminho/para/seu/holerites_combinados.pdf" \
      --collaborator_list_path "caminho/para/seu/lista_colaboradores.xlsx" \
      --year 2025 \
      --month 10
    ```
    Isso criará uma pasta `Holerites/2025/10` com os PDFs individuais e um arquivo ZIP.

2.  **Separar, compactar e enviar os e-mails:**
    ```bash
    poetry run python main.py \
      --pdf_path "caminho/para/seu/holerites_combinados.pdf" \
      --collaborator_list_path "caminho/para/seu/lista_colaboradores.xlsx" \
      --year 2023 \
      --month 10 \
      --send_emails
    ```
    Isso fará o mesmo que o anterior, mas também tentará enviar os e-mails.

### Saída

O script imprimirá logs no terminal informando o progresso das operações, incluindo avisos e erros.

## Estrutura do Projeto

```
.
├── holerite_processor/
│   ├── __init__.py
│   ├── email_sender.py
│   └── pdf_splitter.py
├── .env.example
├── main.py
├── pyproject.toml
└── README.md
```

---