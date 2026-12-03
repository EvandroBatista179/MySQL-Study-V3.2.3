# MySQL Study V3.2

Ambiente acadêmico de estudo e administração de bancos relacionais, com MySQL 8.4 LTS como referência. Python + Tkinter. Evolução da V3.1, cujo cenário de renumeração de PK com CASCADE temporário foi validado pelo usuário no MySQL 8.4.13.

## Instalação no Windows

Extraia para uma pasta independente. No PowerShell do PyCharm:

```powershell
py -3.14 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python mysql_study.py
```

O conector é opcional: o modo offline funciona sem pip. Para testar Tkinter: `python -m tkinter`.

## Funcionalidades

- Catálogo ampliado, com pesquisa, categorias, explicações, cópia e exportação. Exemplos de DDL, DML, consultas, índices, segurança, transações, views e automação. Alguns comandos possuem nomes e valores ilustrativos que devem ser adaptados.
- Importação SQL/GraphML/ERD, projetos locais, explorador, DER esquemático e JOIN, construtores de SELECT, CREATE, ALTER, INSERT, UPDATE, glossário, exercícios e quiz preservados.
- Aba **MySQL conectado**: conexão local (127.0.0.1), seleção dinâmica de schemas e tabelas, visualização de até 100 registros, DDL e dependências, editor INSERT/UPDATE/DELETE, diagnóstico e manutenção de PK, consulta AUTO_INCREMENT sem cache, visualização de auditoria.

## Como editar um registro

1. Abra MySQL conectado. Selecione modo Administração, usuário com privilégios apropriados e porta. Conecte e informe a senha na caixa de diálogo.
2. Selecione banco e tabela. Clique Atualizar se necessário.
3. Selecione uma linha e clique UPDATE. Marque somente os campos que deseja editar, digite os valores e clique Preparar SQL. NULL é uma escolha explícita. Confira os parâmetros e confirme a execução.
4. INSERT usa campos marcados, omitindo os demais (defaults do servidor). DELETE exige linha selecionada e confirmação; pode propagar conforme FK.
5. A edição exige PK (inclusive composta), tabela InnoDB e usa parâmetros, transação e verificação de concorrência por comparação da linha bloqueada. PK e campos gerados/auto_increment são protegidos contra edição convencional. Tipos binários, espaciais e outros não suportados ficam fora do editor.

O painel de consulta não executa alterações pela interface, mas não substitui privilégios de leitura no MySQL. Não é um editor SQL arbitrário. O texto com `%s` é um modelo parametrizado Python, não um comando pronto para colar. Use os geradores offline para SQL copiável.

## Manutenção de IDs

Selecione banco/tabela no modo Administração, conta root local de laboratório e clique Manutenção de ID. Informe IDs e senha. O painel executa o diagnóstico da V3.1 em uma conexão separada e oferece UPDATE direto somente quando o diagnóstico permitir; exige confirmação MANUTENCAO, backup restaurável e manutenção exclusiva. Não altera a estrutura automaticamente. Para RESTRICT com dependência, leia o plano no painel, guarde a restauração e execute o ALTER temporário manualmente no Workbench, valide, rode o diagnóstico novamente, execute UPDATE e restaure a FK original mesmo em caso de falha. Confira SHOW CREATE TABLE e referências órfãs. Não desligue FOREIGN_KEY_CHECKS. DDL tem commit implícito e não é reversível por um único rollback. A rotina bloqueia PK composta e cenários complexos. Lacunas no AUTO_INCREMENT não são defeitos. O contador pode ser consultado no painel; ajuste é exemplo manual no catálogo, não automático.

CLI preservado: `python administracao_ids.py loja_informatica clientes 4 7` (simulação). Use `--executar` apenas após diagnóstico favorável e confirmação. Não execute exemplos com IDs que não correspondam ao banco atual.

## Laboratórios

Pasta `exemplos/`: DDL, GraphML e ERD do SIGLI. Pasta `laboratorios/`: seis schemas fictícios e simplificados (escola, biblioteca, hotel, clínica, financeiro, empresa), cada um com duas tabelas relacionadas. Execute o SQL em um servidor de laboratório; CREATE DATABASE sem IF NOT EXISTS evita reutilização silenciosa, interrompa ao primeiro erro. Não são aplicações de domínio completas. Pratique SELECT, JOIN, UPDATE, restrições, transações e índices.

## Arquivos

| Arquivo | Função |
|---|---|
| mysql_study.py | Interface offline e integração |
| catalogo.py | Comandos educacionais |
| importador.py / geradores.py | Importação e SQL visual |
| administracao_gui.py | Painel conectado |
| editor_registros.py | Metadados, conversão de tipos, DML parametrizado |
| administracao_ids.py / manutencao.py | Diagnóstico e manutenção de PK |
| test_*.py | Testes automatizados |

## Testes

```powershell
python -m unittest -v
```

Validação local: 13 testes unitários e inicialização gráfica em Linux virtual. Não foram executados testes de integração contra MySQL real nem validação Windows da V3.2. Teste primeiro em schemas descartáveis, incluindo erros, concorrência, permissões e recuperação. O backup/recuperação no painel é orientação manual; não há execução automática de DDL, backup, restauração, ajuste de contador ou recuperação após interrupção. Operações normais podem acionar triggers e cascatas do servidor. A ferramenta não é homologada para produção. A interface usa operações síncronas e pode ficar ocupada durante consultas.

## Privacidade e GitHub

Não armazena senhas; auditoria local em `~/.mysql_study_auditoria/` e projetos em `~/.mysql_study_v3.json`. Auditoria de edição registra operação e campos, não valores; auditoria de IDs contém metadados e identificadores. Não publique dados reais, dumps privados, credenciais ou capturas com CPF/telefone/email. `.gitignore` preserva exemplos acadêmicos. Licença não definida pelo autor.
