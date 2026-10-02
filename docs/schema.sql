
CREATE TABLE usuario (
    id_usuario INT AUTO_INCREMENT PRIMARY KEY,
    nome VARCHAR(100) NOT NULL,
    email VARCHAR(100) NOT NULL UNIQUE,
    data_nascimento DATE
);

CREATE TABLE perfil_biometrico (
    id_perfil INT AUTO_INCREMENT PRIMARY KEY,
    id_usuario INT NOT NULL,
    peso_kg DECIMAL(5,2) NOT NULL,
    altura_cm DECIMAL(5,2) NOT NULL,
    objetivo ENUM('HIPERTROFIA', 'EMAGRECIMENTO', 'RESISTENCIA', 'SAUDE_GERAL') NOT NULL,
    nivel_atividade ENUM('SEDENTARIO', 'LEVE', 'MODERADO', 'INTENSO') NOT NULL,
    orcamento_maximo DECIMAL(10,2) NOT NULL,
    data_atualizacao TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (id_usuario) REFERENCES usuario(id_usuario) ON DELETE CASCADE
);

CREATE TABLE categoria (
    id_categoria INT AUTO_INCREMENT PRIMARY KEY,
    nome VARCHAR(50) NOT NULL,
    descricao TEXT
);

CREATE TABLE produto (
    id_produto INT AUTO_INCREMENT PRIMARY KEY,
    id_categoria INT NOT NULL,
    nome VARCHAR(100) NOT NULL,
    marca VARCHAR(50) NOT NULL,
    preco DECIMAL(10,2) NOT NULL,
    dose_diaria_recomendada VARCHAR(100),
    objetivo_principal ENUM('HIPERTROFIA', 'EMAGRECIMENTO', 'RESISTENCIA', 'SAUDE_GERAL') NOT NULL,
    em_estoque BOOLEAN DEFAULT TRUE,
    FOREIGN KEY (id_categoria) REFERENCES categoria(id_categoria)
);

CREATE TABLE recomendacao_ia (
    id_recomendacao INT AUTO_INCREMENT PRIMARY KEY,
    id_usuario INT NOT NULL,
    id_perfil INT NOT NULL,
    justificativa_ia TEXT NOT NULL,
    valor_total_kit DECIMAL(10,2) NOT NULL,
    data_geracao TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (id_usuario) REFERENCES usuario(id_usuario),
    FOREIGN KEY (id_perfil) REFERENCES perfil_biometrico(id_perfil)
);

CREATE TABLE item_recomendacao (
    id_item INT AUTO_INCREMENT PRIMARY KEY,
    id_recomendacao INT NOT NULL,
    id_produto INT NOT NULL,
    quantidade INT DEFAULT 1,
    FOREIGN KEY (id_recomendacao) REFERENCES recomendacao_ia(id_recomendacao) ON DELETE CASCADE,
    FOREIGN KEY (id_produto) REFERENCES produto(id_produto)
);