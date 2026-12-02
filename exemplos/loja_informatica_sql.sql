ALTER TABLE loja_informatica.clientes ADD cpf char(11) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NULL;

ALTER TABLE loja_informatica.produtos ADD estoque int DEFAULT 0 NOT NULL;

ALTER TABLE loja_informatica.itens_venda ADD id_item int auto_increment NOT NULL;

ALTER TABLE loja_informatica.produtos ADD descricao varchar(100) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NOT NULL;

ALTER TABLE loja_informatica.vendas ADD id_venda int auto_increment NOT NULL;

ALTER TABLE loja_informatica.clientes ADD nome varchar(100) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NOT NULL;

ALTER TABLE loja_informatica.clientes ADD email varchar(100) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NULL;

ALTER TABLE loja_informatica.vendas ADD data_venda datetime DEFAULT CURRENT_TIMESTAMP  NOT NULL;

ALTER TABLE loja_informatica.itens_venda ADD quantidade int NOT NULL;

ALTER TABLE loja_informatica.vendas ADD id_cliente int NOT NULL;

CREATE TABLE `vendas` (
  `id_venda` int NOT NULL AUTO_INCREMENT,
  `id_cliente` int NOT NULL,
  `data_venda` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `valor_total` decimal(12,2) NOT NULL,
  PRIMARY KEY (`id_venda`),
  KEY `fk_vendas_clientes` (`id_cliente`),
  CONSTRAINT `fk_vendas_clientes` FOREIGN KEY (`id_cliente`) REFERENCES `clientes` (`id_cliente`) ON DELETE RESTRICT ON UPDATE RESTRICT,
  CONSTRAINT `chk_valor_total_positivo` CHECK ((`valor_total` > 0))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE `itens_venda` (
  `id_item` int NOT NULL AUTO_INCREMENT,
  `id_venda` int NOT NULL,
  `id_produto` int NOT NULL,
  `quantidade` int NOT NULL,
  `preco_unitario` decimal(10,2) NOT NULL,
  PRIMARY KEY (`id_item`),
  KEY `fk_itens_venda` (`id_venda`),
  KEY `fk_itens_produto` (`id_produto`),
  CONSTRAINT `fk_itens_produto` FOREIGN KEY (`id_produto`) REFERENCES `produtos` (`id_produto`) ON DELETE RESTRICT ON UPDATE RESTRICT,
  CONSTRAINT `fk_itens_venda` FOREIGN KEY (`id_venda`) REFERENCES `vendas` (`id_venda`) ON DELETE RESTRICT ON UPDATE RESTRICT,
  CONSTRAINT `chk_preco_unitario_positivo` CHECK ((`preco_unitario` > 0)),
  CONSTRAINT `chk_quantidade_positiva` CHECK ((`quantidade` > 0))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

ALTER TABLE loja_informatica.itens_venda ADD id_produto int NOT NULL;

CREATE TABLE `clientes` (
  `id_cliente` int NOT NULL AUTO_INCREMENT,
  `nome` varchar(100) NOT NULL,
  `cpf` char(11) DEFAULT NULL,
  `telefone` varchar(20) DEFAULT NULL,
  `email` varchar(100) DEFAULT NULL,
  PRIMARY KEY (`id_cliente`),
  UNIQUE KEY `cpf` (`cpf`)
) ENGINE=InnoDB AUTO_INCREMENT=4 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

ALTER TABLE loja_informatica.itens_venda ADD preco_unitario decimal(10,2) NOT NULL;

ALTER TABLE loja_informatica.produtos ADD preco decimal(10,2) NOT NULL;

ALTER TABLE loja_informatica.itens_venda ADD id_venda int NOT NULL;

ALTER TABLE loja_informatica.vendas ADD valor_total decimal(12,2) NOT NULL;

CREATE TABLE `produtos` (
  `id_produto` int NOT NULL AUTO_INCREMENT,
  `descricao` varchar(100) NOT NULL,
  `preco` decimal(10,2) NOT NULL,
  `estoque` int NOT NULL DEFAULT '0',
  PRIMARY KEY (`id_produto`),
  CONSTRAINT `chk_estoque_nao_negativo` CHECK ((`estoque` >= 0)),
  CONSTRAINT `chk_preco_positivo` CHECK ((`preco` > 0))
) ENGINE=InnoDB AUTO_INCREMENT=5 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

ALTER TABLE loja_informatica.produtos ADD id_produto int auto_increment NOT NULL;

ALTER TABLE loja_informatica.clientes ADD id_cliente int auto_increment NOT NULL;

ALTER TABLE loja_informatica.clientes ADD telefone varchar(20) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NULL;