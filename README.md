# MySQL Study — V3.2.3

![Python](https://img.shields.io/badge/Python-3.14-3776AB?logo=python&logoColor=white) ![MySQL](https://img.shields.io/badge/MySQL-8.4%20LTS-4479A1?logo=mysql&logoColor=white) ![Tkinter](https://img.shields.io/badge/GUI-Tkinter-167C68) ![Versão](https://img.shields.io/badge/versão-3.2.3-blue) ![Testes](https://img.shields.io/badge/testes-20%20aprovados-brightgreen)

**Ambiente desktop de aprendizagem, modelagem e administração de bancos de dados relacionais.**

Projeto acadêmico desenvolvido em Python para o curso de Programador de Sistemas do SENAC — UC2: Implementar Banco de Dados. O MySQL Study utiliza o MySQL como SGBD de referência e foi concebido para atender diferentes domínios, não apenas comércio e estoque.

> **Versão 3.2.3:** UPDATE cadastral e manutenção de identificadores validados pelo usuário no Windows com MySQL Community Server 8.4.13. Os demais recursos disponíveis ainda requerem validação de integração específica. Uso educacional; não homologado para produção.

## Sumário

- [Objetivos](#objetivos)
- [Funcionalidades](#funcionalidades)
- [Arquitetura](#arquitetura)
- [Instalação](#instalação)
- [Primeiros passos](#primeiros-passos)
- [Edição de registros](#edição-de-registros)
- [Manutenção de identificadores](#manutenção-de-identificadores)
- [Laboratórios](#laboratórios)
- [Estrutura do projeto](#estrutura-do-projeto)
- [Testes e validação](#testes-e-validação)
- [Segurança e limitações](#segurança-e-limitações)
- [Histórico e roadmap](#histórico-e-roadmap)
- [Referências](#referências)

## Objetivos

- Aprender SQL de forma progressiva, relacionando comandos a problemas reais.
- Compreender tabelas, tipos, chaves, restrições, relacionamentos e transações.
- Construir consultas e alterações sem depender de nomes fixos de tabelas.
- Diferenciar edição cadastral de manutenção estrutural excepcional.
- Praticar em ambientes descartáveis e desenvolver boas práticas de segurança.

## Funcionalidades

O catálogo contém 103 entradas com pesquisa, categorias, explicações, exemplos, cópia e exportação. Alguns exemplos utilizam valores ilustrativos que precisam ser adaptados ao banco selecionado.

| Área | Recursos |
|---|---|
| Fundamentos e metadados | SHOW, DESCRIBE, INFORMATION_SCHEMA |
| DDL | CREATE, ALTER, DROP, RENAME, TRUNCATE |
| DML | INSERT, UPDATE, DELETE |
| Consultas | SELECT, WHERE, JOIN, agregações, subconsultas, CTE, funções de janela |
| Integridade | PRIMARY KEY, FOREIGN KEY, UNIQUE, CHECK, DEFAULT |
| Segurança | Usuários, GRANT, REVOKE |
| Transações | COMMIT, ROLLBACK, SAVEPOINT |
| Desempenho e automação | Índices, EXPLAIN, views, procedures, funções, triggers |

As nove abas incluem Catálogo SQL, Estrutura, Diagrama / JOIN, SELECT visual, Criar / alterar, INSERT / UPDATE, Manutenção de IDs, Estudos e MySQL conectado. Há importação combinada de SQL, GraphML e ERD, salvamento de projetos, glossário, exercícios e questionário.

## Arquitetura

```mermaid
flowchart TD
    A[MySQL Study] --> B[Estudo offline]
    A --> C[Consulta conectada]
    A --> D[Administração autorizada]
    B --> E[Catálogo e geradores SQL]
    E --> F[Workbench ou DBeaver]
    C --> G[Metadados e registros]
    D --> H[DML parametrizado e manutenção de IDs]
    F --> I[(MySQL Server)]
    G --> I
    H --> I
    D --> J[Auditoria local]
```

| Modo | Comportamento |
|---|---|
| Offline | Importa estruturas e gera SQL; não exige conexão |
| Consulta | Exibe bancos, tabelas, metadados e até 100 registros por tabela |
| Administração | Executa DML autorizado e manutenção controlada de PK |

O painel conectado usa `127.0.0.1` e porta configurável. O modo Consulta bloqueia alterações pela interface, mas não substitui uma conta MySQL com privilégios somente de leitura.

## Instalação

### Requisitos

- Python 3.14 com Tkinter (ambiente de referência Windows).
- MySQL 8.4 LTS e `mysql-connector-python` para os modos conectados.
- MySQL Workbench ou DBeaver para execução manual e conferência dos comandos.
- Git e PyCharm são opcionais.

Clone o repositório usando a URL disponível no botão **Code** do GitHub, ou baixe o ZIP e extraia. Abra o terminal na pasta que contém `mysql_study.py`.

```powershell
py -3.14 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python mysql_study.py
```

Para estudo exclusivamente offline, a instalação do conector é dispensável. Para verificar Tkinter: `python -m tkinter`.

## Primeiros passos

1. Abra a aplicação e importe os arquivos da pasta `exemplos/` pelo botão **Importar / combinar arquivos**.
2. Selecione banco, tabela e campo para personalizar os comandos.
3. No Catálogo SQL, selecione uma operação, leia a explicação e copie o SQL.
4. Execute apenas o comando apropriado no Workbench ou DBeaver. Revise previamente operações de alteração ou exclusão.
5. Para consultar o servidor real, abra **MySQL conectado**, escolha Consulta, informe usuário e porta, conecte e selecione banco e tabela.

O SQL DDL é a fonte preferencial dos tipos e restrições. GraphML complementa nomes e ligações; ERD pode não conter campos. O importador não executa o arquivo nem interpreta toda a gramática MySQL.

## Edição de registros

No painel **MySQL conectado**, reconecte em modo Administração com uma conta autorizada. Selecione banco, tabela e uma linha para UPDATE ou DELETE. Para INSERT não é necessário selecionar linha. Marque apenas os campos que deseja informar ou alterar, configure NULL explicitamente quando necessário e clique em **Preparar SQL (marque os campos)**. Revise a operação e confirme.

Exemplo didático de UPDATE (adapte a tabela e o ID):

```sql
UPDATE estudo_mysql.alunos
SET nome = 'Aluno Atualizado'
WHERE id_aluno = 1;
```

O editor conectado usa parâmetros Python, transações e comparação da linha bloqueada para detectar alterações concorrentes. O modelo com `%s` exibido no relatório não deve ser colado no Workbench. Use o gerador offline para obter SQL copiável. Chaves primárias, campos gerados e AUTO_INCREMENT são protegidos na edição convencional; a edição por PK composta é suportada no código, mas ainda requer testes de integração próprios. INSERT pode utilizar defaults do servidor; DELETE pode acionar cascatas.

## Manutenção de identificadores

IDs são identificadores técnicos, não uma numeração obrigatoriamente contínua. Lacunas em AUTO_INCREMENT são normais. A renumeração é uma operação excepcional para estudo ou manutenção justificada.

### Procedimento pela interface

1. Garanta backup restaurável e manutenção exclusiva; interrompa aplicações concorrentes.
2. Conecte como root local de laboratório no modo Administração e selecione a tabela.
3. Clique **Manutenção de ID**, informe ID atual, novo ID e senha. Analise o diagnóstico.
4. Se não houver impedimentos, autorize o UPDATE somente após revisar o resultado e confirmar `MANUTENCAO`.
5. Se houver RESTRICT ou NO ACTION com registros dependentes, o programa bloqueia a execução direta e abre o plano de manutenção individual.

O plano da V3.2.3 contém cinco etapas:

| Etapa | Ação |
|---|---|
| 1 | Conferir estrutura atual com SHOW CREATE TABLE |
| 2 | Guardar primeiro o SQL de restauração (etapa 4), copiar e executar a alteração temporária para CASCADE no Workbench |
| 3 | Fechar a janela, repetir Manutenção de ID com os mesmos IDs e autorizar o UPDATE após novo diagnóstico |
| 4 | Conferir o estado real e restaurar a FK original, inclusive se o UPDATE falhar |
| 5 | Conferir a estrutura final e validar os registros e referências órfãs |

Use **Copiar somente este SQL** ou **Exportar somente este SQL** na janela de manutenção. Não copie o relatório de diagnóstico, não execute o plano em lote e não reutilize nomes temporários de operações anteriores. A etapa 3 é realizada no programa, não no editor SQL.

```mermaid
flowchart TD
    A[Validar IDs e dependências] --> B{Atualização permitida?}
    B -->|Sim| C[Confirmar UPDATE]
    B -->|RESTRICT com dados| D[Guardar plano de restauração]
    D --> E[ALTER temporário manual]
    E --> F[Novo diagnóstico]
    F --> C
    C --> G[Validar dados e COMMIT ou ROLLBACK]
    G --> H[Restaurar FK se alterada]
    H --> I[Conferir metadados e integridade]
    B -->|Cenário complexo| J[Bloquear e analisar manualmente]
```

### Alternativa pelo terminal

```powershell
python administracao_ids.py loja_informatica clientes 4 7
```

Exemplo de simulação; substitua os IDs pelos valores reais. O parâmetro `--executar` permite a operação quando o diagnóstico for favorável e a confirmação administrativa for fornecida. Nunca execute o comando Python dentro do Workbench.

A consulta de AUTO_INCREMENT utiliza estatísticas sem cache e restaura a configuração anterior da sessão. Não há redução automática do contador. Em um teste real, a alteração de 4 para 7 propagou a FK e o InnoDB avançou o contador de 5 para 8 sem ALTER manual. A FK original foi restaurada e a consulta de vendas órfãs retornou zero registros.

## Laboratórios

| Modelo | Arquivo | Tema |
|---|---|---|
| SIGLI | `exemplos/loja_informatica_sql.sql` | Comércio, estoque e vendas; importação de estrutura |
| Escola | `laboratorios/lab_escola.sql` | Alunos e matrículas |
| Biblioteca | `laboratorios/lab_biblioteca.sql` | Livros e empréstimos |
| Hotelaria | `laboratorios/lab_hotel.sql` | Quartos e reservas |
| Clínica | `laboratorios/lab_clinica.sql` | Médicos e consultas fictícias |
| Financeiro | `laboratorios/lab_financeiro.sql` | Contas e movimentos |
| Empresa | `laboratorios/lab_empresa.sql` | Departamentos e funcionários |

Os seis laboratórios são modelos simplificados com duas tabelas relacionadas. Execute em ambiente descartável e interrompa ao primeiro erro. O DDL do SIGLI exportado pelo DBeaver contém instruções redundantes e serve para importação, não para execução integral direta.

### Modelo relacional SIGLI

```mermaid
erDiagram
    CLIENTES ||--o{ VENDAS : realiza
    VENDAS ||--o{ ITENS_VENDA : contem
    PRODUTOS ||--o{ ITENS_VENDA : integra
    CLIENTES {
        int id_cliente PK
        varchar nome
        char cpf UK
        varchar telefone
        varchar email
    }
    PRODUTOS {
        int id_produto PK
        varchar descricao
        decimal preco
        int estoque
    }
    VENDAS {
        int id_venda PK
        int id_cliente FK
        datetime data_venda
        decimal valor_total
    }
    ITENS_VENDA {
        int id_item PK
        int id_venda FK
        int id_produto FK
        int quantidade
        decimal preco_unitario
    }
```

## Estrutura do projeto

```text
MySQL-Study/
├── mysql_study.py
├── catalogo.py
├── importador.py
├── geradores.py
├── manutencao.py
├── administracao_ids.py
├── administracao_gui.py
├── editor_registros.py
├── test_study.py
├── test_manutencao.py
├── test_editor.py
├── test_administracao_gui.py
├── test_copia_sql.py
├── test_plano_visual.py
├── exemplos/
├── laboratorios/
├── requirements.txt
├── .gitignore
└── README.md
```

## Testes e validação

```powershell
python -m unittest -v
```

Na revisão consolidada da V3.2.3, os 20 testes passaram em ambiente Linux com display virtual, incluindo seleção e cópia na interface Tkinter. Sem display, o teste gráfico pode ser ignorado. Testes unitários não equivalem à homologação de todas as operações do servidor.

| Funcionalidade | Estado |
|---|---|
| Conexão, seleção de banco e tabela, visualização | Validado pelo usuário no Windows |
| UPDATE cadastral | Validado pelo usuário |
| Manutenção de ID, RESTRICT/CASCADE e cópia individual | Validado no cenário testado |
| Restauração da FK, integridade e AUTO_INCREMENT | Validado no cenário testado |
| INSERT, DELETE, PK composta na edição | Implementado; integração a validar |
| Demais comandos e laboratórios | Disponíveis para estudo; validação progressiva |

## Segurança e limitações

- Não armazena senhas em arquivos. Utilize privilégios mínimos; root local somente para manutenção de laboratório.
- Não execute relatórios, JSON ou modelos parametrizados como SQL. O painel conectado é somente relatório; a cópia SQL está nos geradores e no plano individual.
- DDL provoca commits implícitos. A troca/restauração de FK é manual assistida, não uma transação atômica. Não desative `FOREIGN_KEY_CHECKS`.
- Backup e recuperação são orientações manuais; não existe recuperação automática após interrupção.
- A rotina de renumeração bloqueia PK composta e cenários complexos. Tipos binários, espaciais e outros tipos especiais não são integralmente suportados.
- Operações síncronas podem ocupar a interface. O aplicativo não é um editor SQL arbitrário nem um substituto de ferramentas DBA de produção.
- Auditoria local em `~/.mysql_study_auditoria/`; projetos em `~/.mysql_study_v3.json`. Não publique auditorias, credenciais, dumps privados ou capturas com dados pessoais. Utilize dados fictícios.

## Histórico e roadmap

| Versão | Evolução |
|---|---|
| 1.0 | Catálogo com 43 comandos |
| 2.0 | Importação SQL, GraphML e ERD |
| 3.0 | Construtores visuais, diagramas e estudos |
| 3.1 | Manutenção administrativa de IDs; 48 comandos |
| 3.2 | Administração conectada, 103 comandos e seis laboratórios |
| 3.2.1 | Correção de StringIO.get para getvalue |
| 3.2.2 | Separação entre relatórios e SQL copiável |
| **3.2.3** | Assistente de cinco etapas, cópia individual e validação de UPDATE e IDs |

Próximas etapas: validar INSERT e DELETE, ampliar gerenciamento de tabelas, campos, restrições, índices, transações e normalização; futuramente avaliar outros SGBDs. A implementação atual é específica para MySQL.

## Contribuições e licença

Sugestões, relatos de erros e contribuições podem ser discutidos por Issues e Pull Requests. Inclua versão, ambiente, passos para reprodução e resultados sem dados pessoais. Não há licença de distribuição definida nesta versão.

## Referências

- [Manual MySQL 8.4](https://dev.mysql.com/doc/refman/8.4/en/)
- [MySQL Connector/Python](https://dev.mysql.com/doc/connector-python/en/)
- [Documentação Python — Tkinter](https://docs.python.org/3/library/tkinter.html)
- [DBeaver — ER diagrams](https://dbeaver.com/docs/dbeaver/ER-Diagrams/)

---

Projeto acadêmico em evolução contínua — SENAC | UC2 — Implementar Banco de Dados.
