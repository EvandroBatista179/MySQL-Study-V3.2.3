# MySQL Study — V3.0

![Python](https://img.shields.io/badge/Python-3.14-3776AB?logo=python&logoColor=white)
![Interface](https://img.shields.io/badge/Interface-Tkinter-167C68)
![SQL](https://img.shields.io/badge/SQL-MySQL-4479A1?logo=mysql&logoColor=white)
![Versão](https://img.shields.io/badge/versão-3.0-blue)
![Dependências](https://img.shields.io/badge/dependências_externas-nenhuma-success)

**Assistente desktop de aprendizagem de bancos de dados relacionais, desenvolvido em Python para estudantes de programação de sistemas.**

Projeto acadêmico do **SENAC — UC2: Implementar Banco de Dados**, com exemplos do SIGLI (Sistema Integrado de Gestão de Loja de Informática), desenvolvido no contexto do Grupo 1.

O MySQL Study permite estudar, gerar, explicar e copiar comandos SQL a partir de uma interface gráfica. É possível importar estruturas de bancos existentes, explorar tabelas e relacionamentos e construir consultas sem precisar memorizar toda a sintaxe inicialmente.

> O programa funciona offline, não estabelece conexão com o MySQL, não solicita senhas e não executa comandos SQL. O estudante deve revisar, copiar e executar os comandos manualmente no MySQL Workbench ou DBeaver.

## Índice

- [Objetivos](#objetivos)
- [Funcionalidades](#funcionalidades)
- [Tecnologias](#tecnologias)
- [Instalação e execução](#instalação-e-execução)
- [Importação de estruturas](#importação-de-estruturas)
- [Exemplo prático — SIGLI](#exemplo-prático--sigli)
- [Estrutura do projeto](#estrutura-do-projeto)
- [Testes automatizados](#testes-automatizados)
- [Segurança e limitações](#segurança-e-limitações)
- [Evolução do projeto](#evolução-do-projeto)
- [Contribuições](#contribuições)
- [Referências](#referências)
- [Licença](#licença)

## Objetivos

- Facilitar o aprendizado de SQL do nível iniciante ao intermediário.
- Compreender a organização de bancos, tabelas, campos e tipos de dados.
- Estudar chaves primárias, estrangeiras e restrições de integridade.
- Relacionar teoria e prática por meio de exercícios executados em um SGBD real.
- Incentivar a revisão de comandos antes da execução e o uso de bancos de laboratório.

## Funcionalidades

| Módulo | Recursos disponíveis |
| --- | --- |
| Catálogo SQL | 43 comandos, pesquisa, categorias, explicações e parâmetros personalizáveis |
| Importação | Leitura de SQL/DDL, GraphML e ERD, individual ou combinada |
| Estrutura | Exploração de tabelas, campos, tipos e restrições disponíveis |
| Diagrama / JOIN | Visualização esquemática e INNER JOIN por chaves estrangeiras identificadas |
| SELECT visual | Seleção de colunas, WHERE, operadores, valores, ORDER BY e LIMIT |
| Criar / alterar | CREATE DATABASE, CREATE TABLE, ADD COLUMN e ADD FOREIGN KEY |
| INSERT / UPDATE | Valores com tipos explícitos e UPDATE com condição de igualdade obrigatória |
| Estudos | Glossário, laboratório guiado e questionário de oito perguntas com pontuação |
| Projetos | Salvar e reabrir estruturas importadas em JSON local |
| Cópia e exportação | Copiar SQL para a área de transferência e salvar comandos em arquivos SQL |

A interface oferece destaque de palavras-chave SQL e listas dinâmicas de banco, tabela e campo. Os geradores produzem texto SQL, sem modificar o banco ou atualizar automaticamente o modelo importado.

## Tecnologias

| Tecnologia | Finalidade |
| --- | --- |
| Python | Lógica, processamento e geração de comandos |
| Tkinter / ttk | Interface gráfica desktop |
| XML ElementTree | Leitura dos formatos GraphML e ERD |
| JSON | Persistência de projetos locais |
| re | Reconhecimento de padrões DDL |
| pathlib | Manipulação de caminhos e arquivos |
| unittest | Testes automatizados |

Ferramentas complementares: PyCharm, MySQL Server, MySQL Workbench, DBeaver e Git/GitHub. Não há dependências externas de Python.

## Instalação e execução

### Pré-requisitos

- Python 3.14 com Tcl/Tk disponível (versão adotada no projeto).
- Git, caso deseje clonar o repositório.
- PyCharm ou outro editor, opcional.
- MySQL Server e Workbench ou DBeaver apenas para executar os exercícios SQL; não são necessários para abrir o MySQL Study.

### Obter o código

No GitHub, use **Code → Download ZIP** e extraia o projeto, ou copie a URL HTTPS em **Code** e execute no terminal (substitua `URL_DO_REPOSITORIO` pela URL copiada):

```powershell
git clone URL_DO_REPOSITORIO
```

Entre na pasta que contém `mysql_study.py`. No PyCharm, utilize **File → Open** para abrir essa pasta.

### Executar no Windows

```powershell
py -3.14 --version
py -3.14 -m tkinter
```

O segundo comando abre uma janela de teste do Tkinter. Feche-a antes de continuar.

```powershell
py -3.14 mysql_study.py
```

Opcionalmente, crie um ambiente virtual:

```powershell
py -3.14 -m venv .venv
.\.venv\Scripts\Activate.ps1
python mysql_study.py
```

Não é necessário executar `pip install` nem criar um arquivo `requirements.txt` nesta versão.

### Fluxo de utilização

```mermaid
flowchart TD
    A[Importar estrutura ou informar parâmetros] --> B[Selecionar tabela e campo]
    B --> C[Escolher comando ou gerador visual]
    C --> D[Revisar SQL e explicação]
    D --> E[Copiar comando]
    E --> F[Colar no Workbench ou DBeaver]
    F --> G[Executar no banco de laboratório]
    G --> H[Analisar resultados]
```

## Importação de estruturas

| Formato | Conteúdo reconhecido nos exemplos do SIGLI |
| --- | --- |
| `.sql` | Tabelas, campos, definições DDL, restrições e FKs detalhadas |
| `.graphml` | Tabelas, campos e ligações visuais |
| `.erd` | Banco, tabelas e ligações visuais |

No DBeaver, exporte o DDL por **Gerar SQL → DDL**. Para GraphML e ERD, utilize **Salvar diagrama como...** no diagrama relacional.

Na aplicação:

1. Clique em **Importar / combinar arquivos**.
2. Selecione um ou mais arquivos do mesmo banco (Ctrl+clique).
3. Informe o nome do banco, caso seja solicitado.
4. Escolha a tabela e o campo nos seletores superiores.
5. Explore a estrutura, gere consultas e copie o SQL.

O DDL tem prioridade na combinação. Uma nova importação substitui o contexto ativo. As ligações visuais sem FK detalhada não são suficientes para gerar JOIN automaticamente.

**Atenção:** os arquivos em `exemplos/` são amostras para importação. O SQL exportado contém instruções ALTER redundantes e ordem de criação inadequada para reconstruir o banco. Não execute esse arquivo integralmente no MySQL.

### Projetos locais

Use **Salvar projeto** e **Abrir projeto** para reutilizar estruturas. O arquivo `.mysql_study_v3.json` é armazenado na pasta pessoal do usuário, fora do repositório por padrão. Salvar com um nome existente substitui o projeto correspondente. O arquivo contém metadados de estrutura, não registros do banco nem senhas.

## Exemplo prático — SIGLI

Os três arquivos de demonstração descrevem o banco `loja_informatica`, com quatro tabelas, 18 campos, quatro chaves primárias e três chaves estrangeiras.

```mermaid
erDiagram
    CLIENTES ||--o{ VENDAS : realiza
    VENDAS ||--o{ ITENS_VENDA : contem
    PRODUTOS ||--o{ ITENS_VENDA : integra
    CLIENTES {
        INT id_cliente PK
        VARCHAR nome
        CHAR cpf UK
        VARCHAR telefone
        VARCHAR email
    }
    PRODUTOS {
        INT id_produto PK
        VARCHAR descricao
        DECIMAL preco
        INT estoque
    }
    VENDAS {
        INT id_venda PK
        INT id_cliente FK
        DATETIME data_venda
        DECIMAL valor_total
    }
    ITENS_VENDA {
        INT id_item PK
        INT id_venda FK
        INT id_produto FK
        INT quantidade
        DECIMAL preco_unitario
    }
```

### Consultar a estrutura de uma tabela

```sql
DESCRIBE `loja_informatica`.`clientes`;
```

### Consultar produtos com estoque baixo

```sql
SELECT `descricao`, `preco`, `estoque`
FROM `loja_informatica`.`produtos`
WHERE `estoque` < 5
ORDER BY `estoque` ASC;
```

### Relacionar vendas e clientes

```sql
SELECT a.*, b.*
FROM `loja_informatica`.`vendas` AS a
INNER JOIN `loja_informatica`.`clientes` AS b
    ON a.`id_cliente` = b.`id_cliente`;
```

São exemplos de comandos que podem ser gerados ou adaptados pelo estudante. Para executá-los, é necessário que o banco e as tabelas correspondentes existam no servidor.

## Estrutura do projeto

```text
MySQL_Study_V3/
├── mysql_study.py                 # Interface gráfica e integração
├── catalogo.py                    # Catálogo de 43 comandos
├── importador.py                  # Importação SQL, GraphML e ERD
├── geradores.py                   # Geração SQL e combinação de estruturas
├── test_study.py                  # Testes automatizados
├── exemplos/
│   ├── loja_informatica_sql.sql
│   ├── loja_informatica_diagrama.graphml
│   └── loja_informatica_erd.erd
├── .gitignore
└── README.md
```

## Testes automatizados

Na raiz do projeto:

```powershell
py -3.14 -m unittest -v
```

Os testes verificam a quantidade de comandos, a importação combinada dos três exemplos, os relacionamentos, a geração de JOIN e funções de validação de identificadores, valores e colunas.

A execução dos testes não exige MySQL. Eles não substituem os testes manuais de interface, área de transferência ou execução das consultas em um servidor real.

## Segurança e limitações

- Nenhum comando é executado automaticamente; revise todo SQL gerado.
- Utilize apenas bancos de laboratório e dados fictícios, especialmente para INSERT, UPDATE, DELETE e DDL.
- UPDATE exige filtro de igualdade no gerador visual, mas isso não garante que apenas uma linha seja alterada.
- Comandos DDL podem causar COMMIT implícito no MySQL e não são necessariamente reversíveis com ROLLBACK.
- O importador reconhece DDL convencional e identificadores ASCII simples; não implementa toda a gramática MySQL.
- Os geradores de tabelas e relacionamentos suportam chaves simples e tipos usuais. Não validam integralmente compatibilidade de tipos, existência de colunas ou privilégios no servidor.
- O visualizador é esquemático, exibe até sete campos por caixa e não é um editor de modelagem; todos os campos importados podem ser consultados no explorador.
- GraphML e ERD podem omitir metadados; JOIN automático requer FK detalhada.
- A exportação SQL não é um backup completo do banco.
- A validação completa da interface no Windows e dos comandos no MySQL local permanece uma etapa de testes do projeto.

Não publique credenciais, backups, dados pessoais ou exportações privadas no GitHub. Use as pastas ignoradas `projetos_locais/`, `exportacoes/` e `backups/` para arquivos pessoais. Os três exemplos acadêmicos devem permanecer versionados para os testes.

## Evolução do projeto

| Versão | Evolução |
| --- | --- |
| V1.0 | Catálogo de comandos, pesquisa, explicações e cópia |
| V2.0 | Importação de estruturas e JOIN automático |
| V3.0 | Importação combinada, explorador, diagrama, geradores visuais, projetos e estudos |

Possíveis melhorias futuras: ampliar testes e cobertura do DDL, suportar chaves compostas, aperfeiçoar o diagrama, ampliar os exercícios e disponibilizar um executável Windows.

## Contribuições

Sugestões de melhoria e relatos de erros podem ser registrados em Issues no GitHub. Para contribuir com código, crie uma branch, execute os testes e envie um Pull Request descrevendo a alteração. Não inclua dados sensíveis nos exemplos ou relatos.

## Referências

- [Documentação Python](https://docs.python.org/3/)
- [Tkinter — interface Python para Tcl/Tk](https://docs.python.org/3/library/tkinter.html)
- [Manual MySQL 8.4](https://dev.mysql.com/doc/refman/8.4/en/)
- [Documentação MySQL Workbench](https://dev.mysql.com/doc/workbench/en/)
- [DBeaver — ER Diagrams](https://dbeaver.com/docs/dbeaver/ER-Diagrams/)
- [Documentação Git](https://git-scm.com/doc)

## Licença

Projeto acadêmico. Uma licença de distribuição ainda não foi definida. A publicação do código não implica automaticamente autorização para reutilização, modificação ou redistribuição por terceiros. Defina uma licença antes de apresentar o projeto como software de código aberto.
