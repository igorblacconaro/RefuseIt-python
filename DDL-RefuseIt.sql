-- Arquivo com os comandos DDL da aplicação Refuse It.

/*
    Igor Blacconaro Santos 
    Andrew Rodrigues Lima da Silva
    Bryan Costa Silva 
    Luis Henrique Rondão Mendonça
    Luis Felipe Fernandes Esteves
*/



-- Gerado por Oracle SQL Developer Data Modeler 24.3.1.351.0831
--   em:        2026-11-05 15:45:52 BRT
--   site:      Oracle Database 11g
--   tipo:      Oracle Database 11g



-- predefined type, no DDL - MDSYS.SDO_GEOMETRY

-- predefined type, no DDL - XMLTYPE



DROP TABLE REFUSE_ALIMENTO CASCADE CONSTRAINTS;
DROP TABLE REFUSE_DOACAO CASCADE CONSTRAINTS;
DROP TABLE REFUSE_ENTREGA CASCADE CONSTRAINTS;
DROP TABLE REFUSE_ESTABELECIMENTO CASCADE CONSTRAINTS;
DROP TABLE REFUSE_INSTITUICAO CASCADE CONSTRAINTS;
DROP TABLE REFUSE_RESERVA CASCADE CONSTRAINTS;
DROP TABLE REFUSE_USUARIO CASCADE CONSTRAINTS;



CREATE TABLE REFUSE_ALIMENTO 
    ( 
     id_alimento    INTEGER  GENERATED ALWAYS AS IDENTITY NOT NULL , 
     nome           VARCHAR2 (100)  NOT NULL , 
     categoria      VARCHAR2 (40)  NOT NULL , 
     descricao      VARCHAR2 (300) , 
     unidade_medida VARCHAR2 (15)  NOT NULL 
    ) 
;

ALTER TABLE REFUSE_ALIMENTO
    ADD CONSTRAINT CK_ALIMENTO_UNIDADE
    CHECK (
        unidade_medida IN (
            'KG',
            'GRAMA',
            'LITRO',
            'ML',
            'UNIDADE'
        )
    )
;

ALTER TABLE REFUSE_ALIMENTO 
    ADD CONSTRAINT REFUSE_ALIMENTO_PK PRIMARY KEY ( id_alimento ) ;

CREATE TABLE REFUSE_DOACAO 
    ( 
     id_doacao              INTEGER GENERATED ALWAYS AS IDENTITY NOT NULL , 
     id_estabelecimento     INTEGER  NOT NULL , 
     id_alimento            INTEGER  NOT NULL , 
     quantidade_total       NUMBER (10,2)  NOT NULL , 
     quantidade_disponivel  NUMBER (10,2)  NOT NULL , 
     data_publicacao        TIMESTAMP  NOT NULL , 
     data_validade          DATE  NOT NULL , 
     data_limite_retirada   DATE  NOT NULL , 
     condicao_armazenamento VARCHAR2 (200) , 
     status                 VARCHAR2 (25) DEFAULT 'DISPONIVEL'  NOT NULL 
    ) 
;

ALTER TABLE REFUSE_DOACAO 
    ADD CONSTRAINT CK_DOACAO_STATUS 
    CHECK (status IN ('CANCELADA', 'DISPONIVEL', 'ESGOTADA', 'EXPIRADA', 'PARCIALMENTE_RESERVADA')) 
;

ALTER TABLE REFUSE_DOACAO
    ADD CONSTRAINT CK_DOACAO_QTD_TOTAL
    CHECK (quantidade_total > 0)
;

ALTER TABLE REFUSE_DOACAO
    ADD CONSTRAINT CK_DOACAO_QTD_DISP
    CHECK (
        quantidade_disponivel >= 0
        AND quantidade_disponivel <= quantidade_total
    )
;

ALTER TABLE REFUSE_DOACAO
    ADD CONSTRAINT CK_DOACAO_VALIDADE
    CHECK (data_validade > CAST(data_publicacao AS DATE))
;

ALTER TABLE REFUSE_DOACAO
    ADD CONSTRAINT CK_DOACAO_RETIRADA
    CHECK (
        data_limite_retirada >= CAST(data_publicacao AS DATE)
        AND data_limite_retirada <= data_validade
    )
;

ALTER TABLE REFUSE_DOACAO 
    ADD CONSTRAINT REFUSE_DOACAO_PK PRIMARY KEY ( id_doacao ) ;

CREATE TABLE REFUSE_ENTREGA 
    ( 
     id_entrega     INTEGER GENERATED ALWAYS AS IDENTITY NOT NULL , 
     id_reserva     INTEGER  NOT NULL , 
     data_agendada  TIMESTAMP  NOT NULL , 
     data_conclusao TIMESTAMP , 
     tipo_entrega   VARCHAR2 (20)  NOT NULL , 
     responsavel    VARCHAR2 (120) , 
     status         VARCHAR2 (20) DEFAULT 'AGENDADA'  NOT NULL 
    ) 
;

ALTER TABLE REFUSE_ENTREGA 
    ADD CONSTRAINT CK_ENTREGA_STATUS 
    CHECK (status IN ('AGENDADA', 'CONCLUIDA', 'EM_ANDAMENTO', 'NAO_REALIZADA')) 
;

ALTER TABLE REFUSE_ENTREGA
    ADD CONSTRAINT CK_ENTREGA_TIPO
    CHECK (tipo_entrega IN ('RETIRADA', 'ENTREGA'))
;

ALTER TABLE REFUSE_ENTREGA
    ADD CONSTRAINT CK_ENTREGA_CONCLUSAO
    CHECK (
        status <> 'CONCLUIDA'
        OR data_conclusao IS NOT NULL
    )
;

ALTER TABLE REFUSE_ENTREGA
    ADD CONSTRAINT CK_ENTREGA_DATAS
    CHECK (
        data_conclusao IS NULL
        OR data_conclusao >= data_agendada
    )
;

ALTER TABLE REFUSE_ENTREGA 
    ADD CONSTRAINT REFUSE_ENTREGA_PK PRIMARY KEY ( id_entrega ) ;

ALTER TABLE REFUSE_ENTREGA 
    ADD CONSTRAINT ENTREGA_RESERVA_UN UNIQUE ( id_reserva ) ;

CREATE TABLE REFUSE_ESTABELECIMENTO 
    ( 
     id_estabelecimento INTEGER GENERATED ALWAYS AS IDENTITY NOT NULL , 
     id_usuario         INTEGER  NOT NULL , 
     nome_fantasia      VARCHAR2 (120)  NOT NULL , 
     razao_social       VARCHAR2 (150)  NOT NULL , 
     cnpj               VARCHAR2 (14)  NOT NULL , 
     categoria          VARCHAR2 (40)  NOT NULL , 
     endereco           VARCHAR2 (250)  NOT NULL , 
     cidade             VARCHAR2 (100)  NOT NULL , 
     estado             VARCHAR2 (2)  NOT NULL , 
     cep                VARCHAR2 (8)  NOT NULL 
    ) 
;

ALTER TABLE REFUSE_ESTABELECIMENTO
    ADD CONSTRAINT CK_ESTAB_CATEGORIA
    CHECK (
        categoria IN (
            'RESTAURANTE',
            'MERCADO',
            'PADARIA',
            'PRODUTOR',
            'OUTRO'
        )
    )
;

ALTER TABLE REFUSE_ESTABELECIMENTO 
    ADD CONSTRAINT REFUSE_ESTABELECIMENTO_PK PRIMARY KEY ( id_estabelecimento ) ;

ALTER TABLE REFUSE_ESTABELECIMENTO 
    ADD CONSTRAINT ESTABELECIMENTO_CNPJ_UN UNIQUE ( cnpj ) ;

ALTER TABLE REFUSE_ESTABELECIMENTO 
    ADD CONSTRAINT ESTABELECIMENTO_USUARIO_UN UNIQUE ( id_usuario ) ;

CREATE TABLE REFUSE_INSTITUICAO 
    ( 
     id_instituicao   INTEGER GENERATED ALWAYS AS IDENTITY NOT NULL , 
     id_usuario       INTEGER  NOT NULL , 
     nome             VARCHAR2 (120)  NOT NULL , 
     cnpj             VARCHAR2 (14) , 
     tipo_instituicao VARCHAR2 (40)  NOT NULL , 
     descricao        VARCHAR2 (500) , 
     endereco         VARCHAR2 (250)  NOT NULL , 
     cidade           VARCHAR2 (100)  NOT NULL , 
     estado           VARCHAR2 (2)  NOT NULL , 
     cep              VARCHAR2 (8)  NOT NULL 
    ) 
;

ALTER TABLE REFUSE_INSTITUICAO 
    ADD CONSTRAINT REFUSE_INSTITUICAO_PK PRIMARY KEY ( id_instituicao ) ;

ALTER TABLE REFUSE_INSTITUICAO 
    ADD CONSTRAINT INSTITUICAO_CNPJ_UN UNIQUE ( cnpj ) ;

ALTER TABLE REFUSE_INSTITUICAO 
    ADD CONSTRAINT INSTITUICAO_USUARIO_UN UNIQUE ( id_usuario ) ;

CREATE TABLE REFUSE_RESERVA 
    ( 
     id_reserva            INTEGER GENERATED ALWAYS AS IDENTITY NOT NULL , 
     id_doacao             INTEGER  NOT NULL , 
     id_instituicao        INTEGER  NOT NULL , 
     quantidade_solicitada NUMBER (10,2)  NOT NULL , 
     data_reserva          TIMESTAMP  NOT NULL , 
     status                VARCHAR2 (20) DEFAULT 'PENDENTE'  NOT NULL , 
     observacao            VARCHAR2 (500) 
    ) 
;

ALTER TABLE REFUSE_RESERVA 
    ADD CONSTRAINT CK_RESERVA_STATUS 
    CHECK (status IN ('APROVADA', 'CANCELADA', 'CONCLUIDA', 'PENDENTE', 'RECUSADA')) 
;

ALTER TABLE REFUSE_RESERVA
    ADD CONSTRAINT CK_RESERVA_QTD
    CHECK (quantidade_solicitada > 0)
;

ALTER TABLE REFUSE_RESERVA 
    ADD CONSTRAINT REFUSE_RESERVA_PK PRIMARY KEY ( id_reserva ) ;

CREATE TABLE REFUSE_USUARIO 
    ( 
     id_usuario    INTEGER GENERATED ALWAYS AS IDENTITY NOT NULL , 
     nome          VARCHAR2 (120)  NOT NULL , 
     email         VARCHAR2 (150)  NOT NULL , 
     senha         VARCHAR2 (200)  NOT NULL , 
     telefone      VARCHAR2 (20) , 
     tipo_usuario  VARCHAR2 (20)  NOT NULL , 
     data_cadastro TIMESTAMP  NOT NULL , 
     status        VARCHAR2 (20)  NOT NULL 
    ) 
;

ALTER TABLE REFUSE_USUARIO 
    ADD CONSTRAINT CK_USUARIO_TIPO 
    CHECK (tipo_usuario IN ('ADMIN', 'DOADOR', 'INSTITUICAO')) 
;

ALTER TABLE REFUSE_USUARIO 
    ADD CONSTRAINT CK_USUARIO_STATUS 
    CHECK (status IN ('ATIVO', 'INATIVO')) 
;

ALTER TABLE REFUSE_USUARIO 
    ADD CONSTRAINT REFUSE_USUARIO_PK PRIMARY KEY ( id_usuario ) ;

ALTER TABLE REFUSE_USUARIO 
    ADD CONSTRAINT USUARIO_EMAIL_UN UNIQUE ( email ) ;

ALTER TABLE REFUSE_DOACAO 
    ADD CONSTRAINT DOACAO_ALIMENTO_FK FOREIGN KEY 
    ( 
     id_alimento
    ) 
    REFERENCES REFUSE_ALIMENTO 
    ( 
     id_alimento
    ) 
;

ALTER TABLE REFUSE_DOACAO 
    ADD CONSTRAINT DOACAO_ESTABELECIMENTO_FK FOREIGN KEY 
    ( 
     id_estabelecimento
    ) 
    REFERENCES REFUSE_ESTABELECIMENTO 
    ( 
     id_estabelecimento
    ) 
;

ALTER TABLE REFUSE_ENTREGA 
    ADD CONSTRAINT ENTREGA_RESERVA_FK FOREIGN KEY 
    ( 
     id_reserva
    ) 
    REFERENCES REFUSE_RESERVA 
    ( 
     id_reserva
    ) 
;

ALTER TABLE REFUSE_ESTABELECIMENTO 
    ADD CONSTRAINT ESTABELECIMENTO_USUARIO_FK FOREIGN KEY 
    ( 
     id_usuario
    ) 
    REFERENCES REFUSE_USUARIO 
    ( 
     id_usuario
    ) 
;

ALTER TABLE REFUSE_INSTITUICAO 
    ADD CONSTRAINT INSTITUICAO_USUARIO_FK FOREIGN KEY 
    ( 
     id_usuario
    ) 
    REFERENCES REFUSE_USUARIO 
    ( 
     id_usuario
    ) 
;

ALTER TABLE REFUSE_RESERVA 
    ADD CONSTRAINT RESERVA_DOACAO_FK FOREIGN KEY 
    ( 
     id_doacao
    ) 
    REFERENCES REFUSE_DOACAO 
    ( 
     id_doacao
    ) 
;

ALTER TABLE REFUSE_RESERVA 
    ADD CONSTRAINT RESERVA_INSTITUICAO_FK FOREIGN KEY 
    ( 
     id_instituicao
    ) 
    REFERENCES REFUSE_INSTITUICAO 
    ( 
     id_instituicao
    ) 
;


COMMENT ON TABLE REFUSE_USUARIO IS
'Armazena os dados cadastrais e de autenticacao dos usuarios da plataforma Refuse It.';

COMMENT ON TABLE REFUSE_ESTABELECIMENTO IS
'Armazena os dados dos estabelecimentos responsaveis pela disponibilizacao de alimentos para doacao.';

COMMENT ON TABLE REFUSE_INSTITUICAO IS
'Armazena os dados das instituicoes sociais que utilizam a plataforma para solicitar alimentos.';

COMMENT ON TABLE REFUSE_ALIMENTO IS
'Armazena o catalogo de alimentos cadastrados na plataforma, incluindo categorias e unidades de medida.';

COMMENT ON TABLE REFUSE_DOACAO IS
'Armazena as doacoes publicadas pelos estabelecimentos, incluindo quantidades, disponibilidade e validade.';

COMMENT ON TABLE REFUSE_RESERVA IS
'Registra as solicitacoes de alimentos realizadas pelas instituicoes sociais.';

COMMENT ON TABLE REFUSE_ENTREGA IS
'Armazena os dados das entregas ou retiradas referentes as reservas realizadas na plataforma.';


-- Relatório do Resumo do Oracle SQL Developer Data Modeler: 
-- 
-- CREATE TABLE                             7
-- CREATE INDEX                             1
-- ALTER TABLE                             25
-- CREATE VIEW                              0
-- ALTER VIEW                               0
-- CREATE PACKAGE                           0
-- CREATE PACKAGE BODY                      0
-- CREATE PROCEDURE                         0
-- CREATE FUNCTION                          0
-- CREATE TRIGGER                           0
-- ALTER TRIGGER                            0
-- CREATE COLLECTION TYPE                   0
-- CREATE STRUCTURED TYPE                   0
-- CREATE STRUCTURED TYPE BODY              0
-- CREATE CLUSTER                           0
-- CREATE CONTEXT                           0
-- CREATE DATABASE                          0
-- CREATE DIMENSION                         0
-- CREATE DIRECTORY                         0
-- CREATE DISK GROUP                        0
-- CREATE ROLE                              0
-- CREATE ROLLBACK SEGMENT                  0
-- CREATE SEQUENCE                          0
-- CREATE MATERIALIZED VIEW                 0
-- CREATE MATERIALIZED VIEW LOG             0
-- CREATE SYNONYM                           0
-- CREATE TABLESPACE                        0
-- CREATE USER                              0
-- 
-- DROP TABLESPACE                          0
-- DROP DATABASE                            0
-- 
-- REDACTION POLICY                         0
-- 
-- ORDS DROP SCHEMA                         0
-- ORDS ENABLE SCHEMA                       0
-- ORDS ENABLE OBJECT                       0
-- 
-- ERRORS                                   0
-- WARNINGS                                 0
