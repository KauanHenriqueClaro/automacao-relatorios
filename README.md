# Automação de relatórios | Python

Reconstrução demonstrativa de uma automação de exportação e organização de relatórios desenvolvida anteriormente para uma demanda profissional. O sistema original foi desativado e não é necessário para executar esta versão.

O projeto original utilizava Python e Selenium. Nesta reconstrução, a automação utiliza Playwright e Chromium para reproduzir o fluxo em uma página HTML independente, com dados totalmente fictícios. Não há acesso a sistemas escolares, credenciais ou informações de alunos.

## Funcionalidades

- Percorrer turmas e identificar cada relatório por seus próprios metadados.
- Exportar os documentos em PDF e organizá-los por ano e turma.
- Validar a identidade e a disciplina do relatório antes da exportação.
- Ignorar arquivos existentes com assinatura PDF e registrar relatórios indisponíveis.
- Registrar o progresso e apresentar um resumo de execução.

## Arquitetura

```mermaid
flowchart LR
    A[HTML demonstrativo] --> B[Python + Playwright]
    B --> C[Identificação por linha e ID]
    C --> D[Exportação PDF]
    D --> E[Pastas por ano e turma]
    B --> F[Logs e resumo]
```

## Executar no Windows

Pré-requisitos: Python 3.10 ou superior e acesso à internet para a instalação inicial das dependências e do navegador. Depois disso, a demonstração é local.

Abra o PowerShell na pasta extraída e execute:

```powershell
python -m pip install -r requirements.txt
python -m playwright install chromium
python main.py
```

O arquivo `demo.html` também pode ser aberto no navegador para explorar a interface manualmente. A automação abre uma instância headless do navegador e não exige login.

## Testes

```powershell
python -m unittest -v
```

A demonstração contém duas turmas, quatro disciplinas e dois bimestres: 16 registros, sendo um intencionalmente indisponível. Em uma pasta de saída vazia, o resultado esperado é 15 PDFs gerados e um relatório indisponível; na segunda execução, os 15 PDFs devem ser identificados como existentes.

Exemplo de arquivo gerado:

```text
pdfs/2026/Turma A/Turma A - 1º Bimestre - Matemática - 2026 - ID 111.pdf
```

## Aprendizado técnico

Na automação original, a identificação de disciplinas foi um desafio: buscar informações em um bloco compartilhado podia associar diversos documentos ao mesmo nome. Nesta demonstração, cada linha possui metadados próprios, e o título e o ID do relatório são conferidos antes da gravação. Um teste unitário verifica que disciplinas diferentes geram nomes diferentes.

A validação de arquivos existentes verifica a assinatura inicial do PDF, não a integridade completa do documento. O ambiente simulado não comprova compatibilidade com o sistema original desativado.

## Estrutura

- `main.py`: automação e exportação.
- `demo.html`: interface com dados fictícios.
- `test_main.py`: testes unitários.
- `requirements.txt`: dependência Python.
- `.gitignore`: exclusões de arquivos gerados e configurações locais.

Projeto de portfólio para aprendizado em automação, tratamento de dados e documentação técnica.
