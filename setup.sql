
-- Connexion à la base
SELECT sys_context('USERENV', 'CON_NAME') FROM DUAL;
ALTER SESSION SET CONTAINER = XEPDB1;

-- ============================================================
-- PARTIE 0 : SUPPRESSION TOTALE
-- ============================================================
BEGIN EXECUTE IMMEDIATE 'DROP TRIGGER trg_auto_user_encadreur';     EXCEPTION WHEN OTHERS THEN NULL; END;
/
BEGIN EXECUTE IMMEDIATE 'DROP TRIGGER trg_auto_user_etudiant';      EXCEPTION WHEN OTHERS THEN NULL; END;
/
BEGIN EXECUTE IMMEDIATE 'DROP TRIGGER trg_audit_soutenance';        EXCEPTION WHEN OTHERS THEN NULL; END;
/
BEGIN EXECUTE IMMEDIATE 'DROP TRIGGER trg_audit_stage';             EXCEPTION WHEN OTHERS THEN NULL; END;
/
BEGIN EXECUTE IMMEDIATE 'DROP TRIGGER trg_conflit_jury';            EXCEPTION WHEN OTHERS THEN NULL; END;
/
BEGIN EXECUTE IMMEDIATE 'DROP TRIGGER trg_soutenance_stage_valide'; EXCEPTION WHEN OTHERS THEN NULL; END;
/
BEGIN EXECUTE IMMEDIATE 'DROP TRIGGER trg_stage_actif_unique';      EXCEPTION WHEN OTHERS THEN NULL; END;
/
BEGIN EXECUTE IMMEDIATE 'DROP TRIGGER trg_max_encadreurs_stage';    EXCEPTION WHEN OTHERS THEN NULL; END;
/
BEGIN EXECUTE IMMEDIATE 'DROP TRIGGER trg_eval_jury_only';          EXCEPTION WHEN OTHERS THEN NULL; END;
/
BEGIN EXECUTE IMMEDIATE 'DROP TRIGGER trg_eval_no_update_after';    EXCEPTION WHEN OTHERS THEN NULL; END;
/
BEGIN EXECUTE IMMEDIATE 'DROP TRIGGER trg_no_delete_encadreur';     EXCEPTION WHEN OTHERS THEN NULL; END;
/
BEGIN EXECUTE IMMEDIATE 'DROP TRIGGER trg_soutenance_date_future';  EXCEPTION WHEN OTHERS THEN NULL; END;
/
BEGIN EXECUTE IMMEDIATE 'DROP TRIGGER trg_no_delete_user_etudiant_encadreur'; EXCEPTION WHEN OTHERS THEN NULL; END;
/
BEGIN EXECUTE IMMEDIATE 'DROP TRIGGER trg_force_one_active_admin'; EXCEPTION WHEN OTHERS THEN NULL; END;
/

BEGIN EXECUTE IMMEDIATE 'DROP PACKAGE PKG_STAGES';                  EXCEPTION WHEN OTHERS THEN NULL; END;
/

BEGIN DBMS_SCHEDULER.DROP_JOB('JOB_REFRESH_MV_TABLEAU_BORD');       EXCEPTION WHEN OTHERS THEN NULL; END;
/
BEGIN EXECUTE IMMEDIATE 'DROP MATERIALIZED VIEW MV_TABLEAU_BORD';   EXCEPTION WHEN OTHERS THEN NULL; END;
/
BEGIN EXECUTE IMMEDIATE 'DROP VIEW VUE_UTILISATEURS';               EXCEPTION WHEN OTHERS THEN NULL; END;
/
BEGIN EXECUTE IMMEDIATE 'DROP VIEW VUE_STATS_FILIERE';              EXCEPTION WHEN OTHERS THEN NULL; END;
/
BEGIN EXECUTE IMMEDIATE 'DROP VIEW VUE_SOUTENANCES';                EXCEPTION WHEN OTHERS THEN NULL; END;
/
BEGIN EXECUTE IMMEDIATE 'DROP VIEW VUE_STAGES';                     EXCEPTION WHEN OTHERS THEN NULL; END;
/
BEGIN EXECUTE IMMEDIATE 'DROP VIEW VUE_STAGES_ENCADREUR';           EXCEPTION WHEN OTHERS THEN NULL; END;
/
BEGIN EXECUTE IMMEDIATE 'DROP VIEW VUE_ETUDIANTS_ENCADREUR';        EXCEPTION WHEN OTHERS THEN NULL; END;
/
BEGIN EXECUTE IMMEDIATE 'DROP INDEX idx_jury_soutenance';           EXCEPTION WHEN OTHERS THEN NULL; END;
/
BEGIN EXECUTE IMMEDIATE 'DROP INDEX idx_eval_soutenance';           EXCEPTION WHEN OTHERS THEN NULL; END;
/
BEGIN EXECUTE IMMEDIATE 'DROP INDEX idx_sout_date';                 EXCEPTION WHEN OTHERS THEN NULL; END;
/
BEGIN EXECUTE IMMEDIATE 'DROP INDEX idx_stage_statut';              EXCEPTION WHEN OTHERS THEN NULL; END;
/
BEGIN EXECUTE IMMEDIATE 'DROP INDEX idx_stage_entreprise';          EXCEPTION WHEN OTHERS THEN NULL; END;
/
BEGIN EXECUTE IMMEDIATE 'DROP INDEX idx_stage_etudiant';            EXCEPTION WHEN OTHERS THEN NULL; END;
/
BEGIN EXECUTE IMMEDIATE 'DROP TABLE AUDIT_LOG       CASCADE CONSTRAINTS'; EXCEPTION WHEN OTHERS THEN NULL; END;
/
BEGIN EXECUTE IMMEDIATE 'DROP TABLE UTILISATEUR     CASCADE CONSTRAINTS'; EXCEPTION WHEN OTHERS THEN NULL; END;
/
BEGIN EXECUTE IMMEDIATE 'DROP TABLE EVALUATION      CASCADE CONSTRAINTS'; EXCEPTION WHEN OTHERS THEN NULL; END;
/
BEGIN EXECUTE IMMEDIATE 'DROP TABLE JURY            CASCADE CONSTRAINTS'; EXCEPTION WHEN OTHERS THEN NULL; END;
/
BEGIN EXECUTE IMMEDIATE 'DROP TABLE SOUTENANCE      CASCADE CONSTRAINTS'; EXCEPTION WHEN OTHERS THEN NULL; END;
/
BEGIN EXECUTE IMMEDIATE 'DROP TABLE STAGE_ENCADREUR CASCADE CONSTRAINTS'; EXCEPTION WHEN OTHERS THEN NULL; END;
/
BEGIN EXECUTE IMMEDIATE 'DROP TABLE STAGE           CASCADE CONSTRAINTS'; EXCEPTION WHEN OTHERS THEN NULL; END;
/
BEGIN EXECUTE IMMEDIATE 'DROP TABLE ENCADREUR       CASCADE CONSTRAINTS'; EXCEPTION WHEN OTHERS THEN NULL; END;
/
BEGIN EXECUTE IMMEDIATE 'DROP TABLE ENTREPRISE      CASCADE CONSTRAINTS'; EXCEPTION WHEN OTHERS THEN NULL; END;
/
BEGIN EXECUTE IMMEDIATE 'DROP TABLE ETUDIANT        CASCADE CONSTRAINTS'; EXCEPTION WHEN OTHERS THEN NULL; END;
/
BEGIN EXECUTE IMMEDIATE 'DROP SEQUENCE seq_audit';      EXCEPTION WHEN OTHERS THEN NULL; END;
/
BEGIN EXECUTE IMMEDIATE 'DROP SEQUENCE seq_user';       EXCEPTION WHEN OTHERS THEN NULL; END;
/
BEGIN EXECUTE IMMEDIATE 'DROP SEQUENCE seq_evaluation'; EXCEPTION WHEN OTHERS THEN NULL; END;
/
BEGIN EXECUTE IMMEDIATE 'DROP SEQUENCE seq_jury';       EXCEPTION WHEN OTHERS THEN NULL; END;
/
BEGIN EXECUTE IMMEDIATE 'DROP SEQUENCE seq_soutenance'; EXCEPTION WHEN OTHERS THEN NULL; END;
/
BEGIN EXECUTE IMMEDIATE 'DROP SEQUENCE seq_stage';      EXCEPTION WHEN OTHERS THEN NULL; END;
/
BEGIN EXECUTE IMMEDIATE 'DROP SEQUENCE seq_encadreur';  EXCEPTION WHEN OTHERS THEN NULL; END;
/
BEGIN EXECUTE IMMEDIATE 'DROP SEQUENCE seq_entreprise'; EXCEPTION WHEN OTHERS THEN NULL; END;
/
BEGIN EXECUTE IMMEDIATE 'DROP SEQUENCE seq_etudiant';   EXCEPTION WHEN OTHERS THEN NULL; END;
/

-- ============================================================
-- PARTIE 1 : SEQUENCES
-- ============================================================
CREATE SEQUENCE seq_etudiant   START WITH 1 INCREMENT BY 1 NOCACHE;
CREATE SEQUENCE seq_entreprise START WITH 1 INCREMENT BY 1 NOCACHE;
CREATE SEQUENCE seq_encadreur  START WITH 1 INCREMENT BY 1 NOCACHE;
CREATE SEQUENCE seq_stage      START WITH 1 INCREMENT BY 1 NOCACHE;
CREATE SEQUENCE seq_soutenance START WITH 1 INCREMENT BY 1 NOCACHE;
CREATE SEQUENCE seq_jury       START WITH 1 INCREMENT BY 1 NOCACHE;
CREATE SEQUENCE seq_evaluation START WITH 1 INCREMENT BY 1 NOCACHE;
CREATE SEQUENCE seq_user       START WITH 1 INCREMENT BY 1 NOCACHE;
CREATE SEQUENCE seq_audit      START WITH 1 INCREMENT BY 1 NOCACHE;

-- ============================================================
-- PARTIE 2 : TABLES
-- ============================================================
CREATE TABLE ETUDIANT (
    id_etudiant         NUMBER        PRIMARY KEY,
    matricule           VARCHAR2(20)  NOT NULL UNIQUE,
    nom                 VARCHAR2(60)  NOT NULL,
    prenom              VARCHAR2(60)  NOT NULL,
    email               VARCHAR2(100) NOT NULL UNIQUE,
    filiere             VARCHAR2(80)  NOT NULL,
    niveau              VARCHAR2(20)  NOT NULL,
    annee_universitaire VARCHAR2(9)   NOT NULL,
    actif               NUMBER(1)     DEFAULT 1 NOT NULL,
    CONSTRAINT chk_niveau_etud CHECK (niveau IN ('L1','L2','L3','M1','M2','Doctorat')),
    CONSTRAINT chk_actif_etud CHECK (actif IN (0, 1))
);

CREATE TABLE ENTREPRISE (
    id_entreprise NUMBER        PRIMARY KEY,
    nom           VARCHAR2(100) NOT NULL,
    adresse       VARCHAR2(200),
    telephone     VARCHAR2(20),
    email         VARCHAR2(100)
);

CREATE TABLE ENCADREUR (
    id_encadreur   NUMBER        PRIMARY KEY,
    nom            VARCHAR2(60)  NOT NULL,
    prenom         VARCHAR2(60)  NOT NULL,
    email          VARCHAR2(100) NOT NULL UNIQUE,
    type_encadreur VARCHAR2(20)  NOT NULL,
    actif          NUMBER(1)     DEFAULT 1 NOT NULL,
    CONSTRAINT chk_type_encadreur CHECK (type_encadreur IN ('academique','professionnel')),
    CONSTRAINT chk_actif_enc CHECK (actif IN (0, 1))
);

-- ============================================================
-- TABLE UTILISATEUR 
-- ============================================================
CREATE TABLE UTILISATEUR (
    id_user      NUMBER        PRIMARY KEY,
    login        VARCHAR2(50)  NOT NULL UNIQUE,
    mot_de_passe VARCHAR2(255) NOT NULL,
    role         VARCHAR2(20)  NOT NULL,
    actif        NUMBER(1)     DEFAULT 0 NOT NULL,
    nom          VARCHAR2(60),
    prenom       VARCHAR2(60),
    email        VARCHAR2(255),
    id_etudiant  NUMBER,
    id_encadreur NUMBER,
    CONSTRAINT fk_user_etudiant  FOREIGN KEY (id_etudiant)  REFERENCES ETUDIANT(id_etudiant)   ON DELETE CASCADE,
    CONSTRAINT fk_user_encadreur FOREIGN KEY (id_encadreur) REFERENCES ENCADREUR(id_encadreur) ON DELETE CASCADE,
    CONSTRAINT chk_role_user     CHECK (role  IN ('admin','etudiant','encadreur')),
    CONSTRAINT chk_actif_user    CHECK (actif IN (0, 1))
);

CREATE TABLE STAGE (
    id_stage      NUMBER        PRIMARY KEY,
    sujet         VARCHAR2(255) NOT NULL,
    date_debut    DATE          NOT NULL,
    date_fin      DATE          NOT NULL,
    statut        VARCHAR2(20)  DEFAULT 'propose' NOT NULL,
    id_etudiant   NUMBER        NOT NULL,
    id_entreprise NUMBER        NOT NULL,
    CONSTRAINT fk_stage_etudiant   FOREIGN KEY (id_etudiant)   REFERENCES ETUDIANT(id_etudiant),
    CONSTRAINT fk_stage_entreprise FOREIGN KEY (id_entreprise) REFERENCES ENTREPRISE(id_entreprise),
    CONSTRAINT chk_statut_stage    CHECK (statut IN ('propose','en_cours','valide','refuse')),
    CONSTRAINT chk_dates_stage     CHECK (date_fin > date_debut)
);

CREATE TABLE STAGE_ENCADREUR (
    id_stage     NUMBER       NOT NULL,
    id_encadreur NUMBER       NOT NULL,
    role         VARCHAR2(20) DEFAULT 'principal' NOT NULL,
    CONSTRAINT pk_stage_encadreur PRIMARY KEY (id_stage, id_encadreur),
    CONSTRAINT fk_se_stage        FOREIGN KEY (id_stage)     REFERENCES STAGE(id_stage) ON DELETE CASCADE,
    CONSTRAINT fk_se_encadreur    FOREIGN KEY (id_encadreur) REFERENCES ENCADREUR(id_encadreur),
    CONSTRAINT chk_role_encadreur CHECK (role IN ('principal','secondaire'))
);

CREATE TABLE SOUTENANCE (
    id_soutenance   NUMBER        PRIMARY KEY,
    date_soutenance TIMESTAMP     NOT NULL,
    salle           VARCHAR2(30)  NOT NULL,
    statut          VARCHAR2(20)  DEFAULT 'planifiee' NOT NULL,
    note_finale     NUMBER(4,2),
    decision        VARCHAR2(10),
    id_stage        NUMBER        NOT NULL UNIQUE,
    CONSTRAINT fk_sout_stage   FOREIGN KEY (id_stage) REFERENCES STAGE(id_stage) ON DELETE CASCADE,
    CONSTRAINT chk_statut_sout CHECK (statut   IN ('planifiee','en_cours','soutenue','annulee')),
    CONSTRAINT chk_decision    CHECK (decision IN ('admis','ajourne') OR decision IS NULL),
    CONSTRAINT chk_note_finale CHECK (note_finale BETWEEN 0 AND 20 OR note_finale IS NULL)
);

CREATE TABLE JURY (
    id_jury       NUMBER       PRIMARY KEY,
    id_soutenance NUMBER       NOT NULL,
    id_encadreur  NUMBER       NOT NULL,
    role_jury     VARCHAR2(15) NOT NULL,
    CONSTRAINT fk_jury_soutenance FOREIGN KEY (id_soutenance) REFERENCES SOUTENANCE(id_soutenance) ON DELETE CASCADE,
    CONSTRAINT fk_jury_encadreur  FOREIGN KEY (id_encadreur)  REFERENCES ENCADREUR(id_encadreur),
    CONSTRAINT chk_role_jury      CHECK (role_jury IN ('president','rapporteur','membre')),
    CONSTRAINT uq_jury            UNIQUE (id_soutenance, id_encadreur)
);

CREATE TABLE EVALUATION (
    id_evaluation NUMBER      PRIMARY KEY,
    id_soutenance NUMBER      NOT NULL,
    id_encadreur  NUMBER      NOT NULL,
    note          NUMBER(4,2) NOT NULL,
    remarque      CLOB,
    CONSTRAINT fk_eval_soutenance FOREIGN KEY (id_soutenance) REFERENCES SOUTENANCE(id_soutenance) ON DELETE CASCADE,
    CONSTRAINT fk_eval_encadreur  FOREIGN KEY (id_encadreur)  REFERENCES ENCADREUR(id_encadreur),
    CONSTRAINT uq_eval            UNIQUE (id_soutenance, id_encadreur),
    CONSTRAINT chk_note_eval      CHECK (note BETWEEN 0 AND 20)
);

CREATE TABLE AUDIT_LOG (
    id_audit     NUMBER       PRIMARY KEY,
    nom_table    VARCHAR2(50) NOT NULL,
    action       VARCHAR2(10) NOT NULL,
    id_enreg     NUMBER,
    ancienne_val VARCHAR2(500),
    nouvelle_val VARCHAR2(500),
    date_action  DATE         DEFAULT SYSDATE NOT NULL,
    user_oracle  VARCHAR2(60) DEFAULT USER,
    CONSTRAINT chk_action_audit CHECK (action IN ('INSERT','UPDATE','DELETE'))
);

-- ============================================================
-- PARTIE 3 : INDEX
-- ============================================================
CREATE INDEX idx_stage_etudiant   ON STAGE(id_etudiant);
CREATE INDEX idx_stage_entreprise ON STAGE(id_entreprise);
CREATE INDEX idx_stage_statut     ON STAGE(statut);
CREATE INDEX idx_sout_date        ON SOUTENANCE(date_soutenance);
CREATE INDEX idx_eval_soutenance  ON EVALUATION(id_soutenance);
CREATE INDEX idx_jury_soutenance  ON JURY(id_soutenance);
CREATE INDEX idx_etudiant_actif   ON ETUDIANT(actif);
CREATE INDEX idx_encadreur_actif  ON ENCADREUR(actif);

-- ============================================================
-- PARTIE 4 : VUES
-- ============================================================

-- Vue generale des stages
CREATE OR REPLACE VIEW VUE_STAGES AS
    SELECT s.id_stage, s.sujet, s.date_debut, s.date_fin, s.statut,
           e.matricule, e.id_etudiant,
           e.nom || ' ' || e.prenom AS etudiant,
           e.filiere,
           ent.nom AS entreprise,
           s.id_entreprise,
           e.actif AS etudiant_actif
    FROM STAGE s
    JOIN ETUDIANT   e   ON s.id_etudiant   = e.id_etudiant
    JOIN ENTREPRISE ent ON s.id_entreprise = ent.id_entreprise;

-- Vue soutenances
CREATE OR REPLACE VIEW VUE_SOUTENANCES AS
    SELECT so.id_soutenance,
           CAST(so.date_soutenance AS DATE)      AS date_soutenance,
           TO_CHAR(so.date_soutenance,'HH24:MI') AS heure,
           so.salle, so.statut, so.note_finale, so.decision,
           e.matricule, e.id_etudiant,
           e.nom || ' ' || e.prenom AS etudiant,
           e.filiere, s.sujet, s.id_stage,
           e.actif AS etudiant_actif
    FROM SOUTENANCE so
    JOIN STAGE    s ON so.id_stage   = s.id_stage
    JOIN ETUDIANT e ON s.id_etudiant = e.id_etudiant;

-- Vue statistiques par filiere
CREATE OR REPLACE VIEW VUE_STATS_FILIERE AS
    SELECT
        e.filiere,
        COUNT(DISTINCT s.id_stage)                                                  AS nb_stages,
        COUNT(DISTINCT CASE WHEN s.statut = 'valide'  THEN s.id_stage END)          AS nb_valides,
        COUNT(DISTINCT CASE WHEN s.statut = 'refuse'  THEN s.id_stage END)          AS nb_refuses,
        COUNT(DISTINCT so.id_soutenance)                                            AS nb_soutenances,
        ROUND(AVG(so.note_finale), 2)                                               AS moyenne_notes,
        COUNT(DISTINCT CASE WHEN so.decision='admis'   THEN so.id_soutenance END)   AS nb_admis,
        COUNT(DISTINCT CASE WHEN so.decision='ajourne' THEN so.id_soutenance END)   AS nb_ajournes
    FROM ETUDIANT e
    LEFT JOIN STAGE      s  ON e.id_etudiant = s.id_etudiant
    LEFT JOIN SOUTENANCE so ON s.id_stage    = so.id_stage
    GROUP BY e.filiere;

-- Vue utilisateurs simplifiée
CREATE OR REPLACE VIEW VUE_UTILISATEURS AS
    SELECT 
        id_user, 
        login, 
        role, 
        actif,
        nom || ' ' || prenom AS nom_complet,
        email
    FROM UTILISATEUR;

-- Vue stages d un encadreur
CREATE OR REPLACE VIEW VUE_STAGES_ENCADREUR AS
    SELECT
        se.id_encadreur,
        enc.nom || ' ' || enc.prenom  AS encadreur,
        se.role                       AS role_encadrement,
        s.id_stage, s.sujet, s.date_debut, s.date_fin,
        s.statut                      AS statut_stage,
        e.matricule, e.id_etudiant,
        e.nom || ' ' || e.prenom      AS etudiant,
        e.filiere,
        ent.nom                       AS entreprise,
        so.id_soutenance,
        so.statut                     AS statut_soutenance,
        so.note_finale, so.decision,
        e.actif AS etudiant_actif
    FROM STAGE_ENCADREUR se
    JOIN ENCADREUR   enc ON se.id_encadreur = enc.id_encadreur
    JOIN STAGE         s ON se.id_stage     = s.id_stage
    JOIN ETUDIANT      e ON s.id_etudiant   = e.id_etudiant
    JOIN ENTREPRISE  ent ON s.id_entreprise = ent.id_entreprise
    LEFT JOIN SOUTENANCE so ON s.id_stage   = so.id_stage;

-- Vue etudiants que l encadreur peut evaluer
CREATE OR REPLACE VIEW VUE_ETUDIANTS_ENCADREUR AS
    SELECT
        j.id_encadreur,
        j.role_jury,
        so.id_soutenance,
        so.statut                    AS statut_soutenance,
        so.date_soutenance,
        so.salle,
        e.id_etudiant,
        e.matricule,
        e.nom || ' ' || e.prenom     AS etudiant,
        e.filiere,
        s.sujet, s.id_stage,
        ev.note                       AS note_donnee,
        ev.remarque                    AS remarque_donnee,
        e.actif AS etudiant_actif
    FROM JURY          j
    JOIN SOUTENANCE   so ON j.id_soutenance = so.id_soutenance
    JOIN STAGE         s ON so.id_stage     = s.id_stage
    JOIN ETUDIANT      e ON s.id_etudiant   = e.id_etudiant
    LEFT JOIN EVALUATION ev ON ev.id_soutenance = so.id_soutenance
                            AND ev.id_encadreur = j.id_encadreur;

-- ============================================================
-- PARTIE 5 : VUE MATERIALISEE + SCHEDULER
-- ============================================================
CREATE MATERIALIZED VIEW MV_TABLEAU_BORD
    BUILD IMMEDIATE REFRESH COMPLETE ON DEMAND
AS
    SELECT
        e.filiere,
        e.annee_universitaire,
        COUNT(DISTINCT s.id_stage)                                                   AS total_stages,
        COUNT(DISTINCT CASE WHEN s.statut='valide'   THEN s.id_stage END)            AS stages_valides,
        COUNT(DISTINCT CASE WHEN s.statut='en_cours' THEN s.id_stage END)            AS stages_en_cours,
        COUNT(DISTINCT CASE WHEN s.statut='refuse'   THEN s.id_stage END)            AS stages_refuses,
        COUNT(DISTINCT so.id_soutenance)                                             AS total_soutenances,
        ROUND(AVG(so.note_finale), 2)                                                AS note_moyenne,
        COUNT(DISTINCT CASE WHEN so.decision='admis'   THEN so.id_soutenance END)    AS admis,
        COUNT(DISTINCT CASE WHEN so.decision='ajourne' THEN so.id_soutenance END)    AS ajournes
    FROM ETUDIANT e
    LEFT JOIN STAGE      s  ON e.id_etudiant = s.id_etudiant
    LEFT JOIN SOUTENANCE so ON s.id_stage    = so.id_stage
    GROUP BY e.filiere, e.annee_universitaire;

BEGIN
    DBMS_SCHEDULER.CREATE_JOB(
        job_name        => 'JOB_REFRESH_MV_TABLEAU_BORD',
        job_type        => 'PLSQL_BLOCK',
        job_action      => 'BEGIN DBMS_MVIEW.REFRESH(''MV_TABLEAU_BORD'', ''C''); END;',
        start_date      => SYSTIMESTAMP,
        repeat_interval => 'FREQ=DAILY; BYHOUR=0; BYMINUTE=0; BYSECOND=0',
        enabled         => TRUE,
        comments        => 'Rafraichissement nightly de MV_TABLEAU_BORD'
    );
END;
/

-- ============================================================
-- PARTIE 6 : PACKAGE PL/SQL
-- ============================================================

CREATE OR REPLACE PACKAGE PKG_STAGES AS
    FUNCTION  get_nb_stages_actifs   (p_id_etudiant   NUMBER) RETURN NUMBER;
    FUNCTION  stage_est_valide       (p_id_stage      NUMBER) RETURN BOOLEAN;
    FUNCTION  calculer_note_finale   (p_id_soutenance NUMBER) RETURN NUMBER;
    PROCEDURE inserer_etudiant       (p_matricule VARCHAR2, p_nom VARCHAR2, p_prenom VARCHAR2,
                                      p_email VARCHAR2, p_filiere VARCHAR2,
                                      p_niveau VARCHAR2, p_annee  VARCHAR2);
    PROCEDURE inserer_encadreur      (p_nom VARCHAR2, p_prenom VARCHAR2, 
                                      p_email VARCHAR2, p_type_encadreur VARCHAR2);
    PROCEDURE desactiver_etudiant    (p_matricule VARCHAR2);
    PROCEDURE desactiver_encadreur   (p_email VARCHAR2);
    PROCEDURE valider_stage          (p_id_stage NUMBER);
    PROCEDURE planifier_soutenance   (p_id_stage NUMBER, p_datetime TIMESTAMP, p_salle VARCHAR2);
    PROCEDURE enregistrer_evaluation (p_id_soutenance NUMBER, p_id_encadreur NUMBER,
                                      p_note NUMBER, p_remarque VARCHAR2);
    PROCEDURE ouvrir_soutenance      (p_id_soutenance NUMBER, p_id_encadreur NUMBER);
    PROCEDURE fermer_soutenance      (p_id_soutenance NUMBER, p_id_encadreur NUMBER);
    PROCEDURE activer_utilisateur    (p_login VARCHAR2);
    PROCEDURE desactiver_utilisateur (p_login VARCHAR2);
END PKG_STAGES;
/

CREATE OR REPLACE PACKAGE BODY PKG_STAGES AS

    FUNCTION get_nb_stages_actifs(p_id_etudiant NUMBER) RETURN NUMBER IS
        v_count NUMBER;
    BEGIN
        SELECT COUNT(*) INTO v_count FROM STAGE
        WHERE id_etudiant = p_id_etudiant AND statut IN ('propose','en_cours');
        RETURN v_count;
    END;

    FUNCTION stage_est_valide(p_id_stage NUMBER) RETURN BOOLEAN IS
        v_statut VARCHAR2(20);
    BEGIN
        SELECT statut INTO v_statut FROM STAGE WHERE id_stage = p_id_stage;
        RETURN (v_statut = 'valide');
    EXCEPTION
        WHEN NO_DATA_FOUND THEN RETURN FALSE;
    END;

    FUNCTION calculer_note_finale(p_id_soutenance NUMBER) RETURN NUMBER IS
        v_note NUMBER;
    BEGIN
        SELECT ROUND(AVG(note), 2) INTO v_note
        FROM EVALUATION WHERE id_soutenance = p_id_soutenance;
        RETURN v_note;
    END;

    PROCEDURE inserer_etudiant(p_matricule VARCHAR2, p_nom VARCHAR2, p_prenom VARCHAR2,
                               p_email VARCHAR2, p_filiere VARCHAR2,
                               p_niveau VARCHAR2, p_annee VARCHAR2) IS
    BEGIN
        INSERT INTO ETUDIANT
            (id_etudiant, matricule, nom, prenom, email, filiere, niveau, annee_universitaire, actif)
        VALUES
            (seq_etudiant.NEXTVAL, p_matricule, p_nom, p_prenom,
             p_email, p_filiere, p_niveau, p_annee, 1);
        COMMIT;
    EXCEPTION
        WHEN DUP_VAL_ON_INDEX THEN
            RAISE_APPLICATION_ERROR(-20001, 'Matricule ou email deja existant.');
    END;

    PROCEDURE inserer_encadreur(p_nom VARCHAR2, p_prenom VARCHAR2, 
                                p_email VARCHAR2, p_type_encadreur VARCHAR2) IS
    BEGIN
        INSERT INTO ENCADREUR
            (id_encadreur, nom, prenom, email, type_encadreur, actif)
        VALUES
            (seq_encadreur.NEXTVAL, p_nom, p_prenom, p_email, p_type_encadreur, 1);
        COMMIT;
    EXCEPTION
        WHEN DUP_VAL_ON_INDEX THEN
            RAISE_APPLICATION_ERROR(-20001, 'Email deja existant.');
    END;

    PROCEDURE desactiver_etudiant(p_matricule VARCHAR2) IS
        v_id_etudiant NUMBER;
    BEGIN
        SELECT id_etudiant INTO v_id_etudiant FROM ETUDIANT WHERE matricule = p_matricule;
        UPDATE ETUDIANT SET actif = 0 WHERE matricule = p_matricule;
        COMMIT;
    EXCEPTION
        WHEN NO_DATA_FOUND THEN
            RAISE_APPLICATION_ERROR(-20005, 'Etudiant ' || p_matricule || ' introuvable.');
    END;

    PROCEDURE desactiver_encadreur(p_email VARCHAR2) IS
    BEGIN
        UPDATE ENCADREUR SET actif = 0 WHERE email = p_email;
        IF SQL%ROWCOUNT = 0 THEN
            RAISE_APPLICATION_ERROR(-20006, 'Encadreur avec email ' || p_email || ' introuvable.');
        END IF;
        COMMIT;
    END;

    PROCEDURE valider_stage(p_id_stage NUMBER) IS
        v_count NUMBER;
    BEGIN
        SELECT COUNT(*) INTO v_count FROM STAGE WHERE id_stage = p_id_stage;
        IF v_count = 0 THEN
            RAISE_APPLICATION_ERROR(-20002, 'Stage introuvable.');
        END IF;
        UPDATE STAGE SET statut = 'valide' WHERE id_stage = p_id_stage;
        COMMIT;
    END;

    PROCEDURE planifier_soutenance(p_id_stage NUMBER, p_datetime TIMESTAMP, p_salle VARCHAR2) IS
    BEGIN
        IF NOT stage_est_valide(p_id_stage) THEN
            RAISE_APPLICATION_ERROR(-20003,
                'Ce stage n''est pas valide. Impossible de planifier une soutenance.');
        END IF;
        IF p_datetime < SYSTIMESTAMP THEN
            RAISE_APPLICATION_ERROR(-20014,
                'La date de soutenance doit etre superieure ou egale a aujourd''hui.');
        END IF;
        INSERT INTO SOUTENANCE (id_soutenance, date_soutenance, salle, id_stage)
        VALUES (seq_soutenance.NEXTVAL, p_datetime, p_salle, p_id_stage);
        COMMIT;
    END;

    PROCEDURE ouvrir_soutenance(p_id_soutenance NUMBER, p_id_encadreur NUMBER) IS
        v_role   VARCHAR2(15);
        v_statut VARCHAR2(20);
    BEGIN
        BEGIN
            SELECT role_jury INTO v_role
            FROM   JURY
            WHERE  id_soutenance = p_id_soutenance
              AND  id_encadreur  = p_id_encadreur;
        EXCEPTION
            WHEN NO_DATA_FOUND THEN
                RAISE_APPLICATION_ERROR(-20020,
                    'Cet encadreur n''est pas membre du jury de cette soutenance.');
        END;
        IF v_role != 'president' THEN
            RAISE_APPLICATION_ERROR(-20021,
                'Seul le president du jury peut ouvrir la soutenance.');
        END IF;
        SELECT statut INTO v_statut FROM SOUTENANCE WHERE id_soutenance = p_id_soutenance;
        IF v_statut != 'planifiee' THEN
            RAISE_APPLICATION_ERROR(-20022,
                'La soutenance doit etre planifiee pour etre ouverte (statut : ' || v_statut || ').');
        END IF;
        UPDATE SOUTENANCE SET statut = 'en_cours' WHERE id_soutenance = p_id_soutenance;
        COMMIT;
    END;

    PROCEDURE fermer_soutenance(p_id_soutenance NUMBER, p_id_encadreur NUMBER) IS
        v_role        VARCHAR2(15);
        v_statut      VARCHAR2(20);
        v_note_finale NUMBER;
    BEGIN
        BEGIN
            SELECT role_jury INTO v_role
            FROM   JURY
            WHERE  id_soutenance = p_id_soutenance
              AND  id_encadreur  = p_id_encadreur;
        EXCEPTION
            WHEN NO_DATA_FOUND THEN
                RAISE_APPLICATION_ERROR(-20020,
                    'Cet encadreur n''est pas membre du jury de cette soutenance.');
        END;
        IF v_role != 'president' THEN
            RAISE_APPLICATION_ERROR(-20021,
                'Seul le president du jury peut fermer la soutenance.');
        END IF;
        SELECT statut INTO v_statut FROM SOUTENANCE WHERE id_soutenance = p_id_soutenance;
        IF v_statut != 'en_cours' THEN
            RAISE_APPLICATION_ERROR(-20023,
                'La soutenance doit etre en cours pour etre fermee (statut : ' || v_statut || ').');
        END IF;
        v_note_finale := calculer_note_finale(p_id_soutenance);
        UPDATE SOUTENANCE
        SET    statut      = 'soutenue',
               note_finale = v_note_finale,
               decision    = CASE WHEN v_note_finale >= 10 THEN 'admis' ELSE 'ajourne' END
        WHERE  id_soutenance = p_id_soutenance;
        COMMIT;
    END;

    PROCEDURE enregistrer_evaluation(p_id_soutenance NUMBER, p_id_encadreur NUMBER,
                                     p_note NUMBER, p_remarque VARCHAR2) IS
        v_statut VARCHAR2(20);
        v_count  NUMBER;
    BEGIN
        SELECT statut INTO v_statut FROM SOUTENANCE WHERE id_soutenance = p_id_soutenance;
        IF v_statut != 'en_cours' THEN
            RAISE_APPLICATION_ERROR(-20030,
                'Evaluation impossible : la soutenance n''est pas en cours (statut : ' || v_statut || ').');
        END IF;
        SELECT COUNT(*) INTO v_count FROM JURY
        WHERE id_soutenance = p_id_soutenance AND id_encadreur = p_id_encadreur;
        IF v_count = 0 THEN
            RAISE_APPLICATION_ERROR(-20031,
                'Evaluation impossible : cet encadreur n''est pas membre du jury.');
        END IF;
        INSERT INTO EVALUATION (id_evaluation, id_soutenance, id_encadreur, note, remarque)
        VALUES (seq_evaluation.NEXTVAL, p_id_soutenance, p_id_encadreur, p_note, p_remarque);
        COMMIT;
    EXCEPTION
        WHEN DUP_VAL_ON_INDEX THEN
            RAISE_APPLICATION_ERROR(-20004, 'Cet encadreur a deja evalue cette soutenance.');
    END;

    PROCEDURE activer_utilisateur(p_login VARCHAR2) IS
    BEGIN
        UPDATE UTILISATEUR SET actif = 1 WHERE login = p_login;
        IF SQL%ROWCOUNT = 0 THEN
            RAISE_APPLICATION_ERROR(-20005, 'Utilisateur ' || p_login || ' introuvable.');
        END IF;
        COMMIT;
    END;

    PROCEDURE desactiver_utilisateur(p_login VARCHAR2) IS
    BEGIN
        UPDATE UTILISATEUR SET actif = 0 WHERE login = p_login;
        IF SQL%ROWCOUNT = 0 THEN
            RAISE_APPLICATION_ERROR(-20006, 'Utilisateur ' || p_login || ' introuvable.');
        END IF;
        COMMIT;
    END;

END PKG_STAGES;
/

-- ============================================================
-- PARTIE 7 : TRIGGERS
-- ============================================================

-- TRIGGER 1 : Un etudiant possed un seul stage actif (propose ou en_cours)
CREATE OR REPLACE TRIGGER trg_stage_actif_unique
FOR UPDATE OF statut ON STAGE
COMPOUND TRIGGER

    TYPE t_ids IS TABLE OF NUMBER INDEX BY PLS_INTEGER;
    v_ids t_ids;

    BEFORE EACH ROW IS
    BEGIN
        IF :NEW.statut IN ('propose','en_cours') THEN
            v_ids(:NEW.id_etudiant) := 1;
        END IF;
    END BEFORE EACH ROW;

    AFTER STATEMENT IS
        v_count NUMBER;
        l_id    PLS_INTEGER;
    BEGIN
        l_id := v_ids.FIRST;
        WHILE l_id IS NOT NULL LOOP
            SELECT COUNT(*) INTO v_count
            FROM STAGE
            WHERE id_etudiant = l_id
              AND statut IN ('propose','en_cours');

            IF v_count > 1 THEN
                RAISE_APPLICATION_ERROR(-20010,
                    'Cet etudiant a deja un stage actif (propose ou en cours).');
            END IF;

            l_id := v_ids.NEXT(l_id);
        END LOOP;
    END AFTER STATEMENT;

END trg_stage_actif_unique;
/

-- TRIGGER 2 : Soutenance uniquement si stage VALIDE
CREATE OR REPLACE TRIGGER trg_soutenance_stage_valide
BEFORE INSERT ON SOUTENANCE
FOR EACH ROW
DECLARE
    v_statut VARCHAR2(20);
BEGIN
    SELECT statut INTO v_statut FROM STAGE WHERE id_stage = :NEW.id_stage;
    IF v_statut != 'valide' THEN
        RAISE_APPLICATION_ERROR(-20011,
            'Ce stage n''est pas valide. Impossible de planifier une soutenance (statut : ' || v_statut || ').');
    END IF;
EXCEPTION
    WHEN NO_DATA_FOUND THEN
        RAISE_APPLICATION_ERROR(-20013, 'Le stage ' || :NEW.id_stage || ' n''existe pas.');
END;
/

-- TRIGGER 3 : Date soutenance >= aujourd hui
CREATE OR REPLACE TRIGGER trg_soutenance_date_future
BEFORE INSERT ON SOUTENANCE
FOR EACH ROW
BEGIN
    IF :NEW.date_soutenance < SYSTIMESTAMP THEN
        RAISE_APPLICATION_ERROR(-20014,
            'La date de soutenance doit etre superieure ou egale a aujourd''hui.');
    END IF;
END;
/

-- TRIGGER 4 : Conflit jury - meme encadreur, meme creneau
CREATE OR REPLACE TRIGGER trg_conflit_jury
BEFORE INSERT ON JURY
FOR EACH ROW
DECLARE
    v_count    NUMBER;
    v_datetime TIMESTAMP;
BEGIN
    SELECT date_soutenance INTO v_datetime
    FROM   SOUTENANCE WHERE id_soutenance = :NEW.id_soutenance;
    SELECT COUNT(*) INTO v_count
    FROM   JURY j JOIN SOUTENANCE s ON j.id_soutenance = s.id_soutenance
    WHERE  j.id_encadreur    = :NEW.id_encadreur
      AND  s.id_soutenance  != :NEW.id_soutenance
      AND  s.date_soutenance = v_datetime;
    IF v_count > 0 THEN
        RAISE_APPLICATION_ERROR(-20012,
            'Conflit : cet encadreur est deja dans un jury a cette date et heure.');
    END IF;
EXCEPTION
    WHEN NO_DATA_FOUND THEN NULL;
END;
/

-- TRIGGER 5 : Maximum 2 encadreurs par un stage
CREATE OR REPLACE TRIGGER trg_max_encadreurs_stage
BEFORE INSERT ON STAGE_ENCADREUR
FOR EACH ROW
DECLARE
    v_count NUMBER;
BEGIN
    SELECT COUNT(*) INTO v_count FROM STAGE_ENCADREUR WHERE id_stage = :NEW.id_stage;
    IF v_count >= 2 THEN
        RAISE_APPLICATION_ERROR(-20015,
            'Un stage ne peut pas avoir plus de 2 encadreurs.');
    END IF;
END;
/

-- TRIGGER 6 : Impossible de supprimer un encadreur si soutenance commencee
CREATE OR REPLACE TRIGGER trg_no_delete_encadreur
BEFORE DELETE ON STAGE_ENCADREUR
FOR EACH ROW
DECLARE
    v_count        NUMBER;
    mutating_table EXCEPTION;
    PRAGMA EXCEPTION_INIT(mutating_table, -4091);
BEGIN
    SELECT COUNT(*) INTO v_count
    FROM   SOUTENANCE so JOIN STAGE s ON so.id_stage = s.id_stage
    WHERE  s.id_stage = :OLD.id_stage AND so.statut IN ('en_cours','soutenue');
    IF v_count > 0 THEN
        RAISE_APPLICATION_ERROR(-20016,
            'Impossible de retirer cet encadreur : une soutenance est en cours ou terminee.');
    END IF;
EXCEPTION
    WHEN mutating_table THEN
        NULL;
END;
/

-- TRIGGER 7 : Impossible de modifier une evaluation apres soutenance terminee
CREATE OR REPLACE TRIGGER trg_eval_no_update_after
BEFORE UPDATE ON EVALUATION
FOR EACH ROW
DECLARE
    v_statut VARCHAR2(20);
BEGIN
    SELECT statut INTO v_statut FROM SOUTENANCE WHERE id_soutenance = :OLD.id_soutenance;
    IF v_statut = 'soutenue' THEN
        RAISE_APPLICATION_ERROR(-20017,
            'Impossible de modifier une evaluation apres la cloture de la soutenance.');
    END IF;
END;
/

-- TRIGGER 8 : Evaluation : membre du jury + soutenance en_cours
CREATE OR REPLACE TRIGGER trg_eval_jury_only
BEFORE INSERT ON EVALUATION
FOR EACH ROW
DECLARE
    v_statut VARCHAR2(20);
    v_count  NUMBER;
BEGIN
    SELECT statut INTO v_statut FROM SOUTENANCE WHERE id_soutenance = :NEW.id_soutenance;
    IF v_statut != 'en_cours' THEN
        RAISE_APPLICATION_ERROR(-20018,
            'Evaluation impossible : la soutenance n''est pas en cours (statut : ' || v_statut || ').');
    END IF;
    SELECT COUNT(*) INTO v_count FROM JURY
    WHERE id_soutenance = :NEW.id_soutenance AND id_encadreur = :NEW.id_encadreur;
    IF v_count = 0 THEN
        RAISE_APPLICATION_ERROR(-20019,
            'Evaluation impossible : cet encadreur n''est pas membre du jury.');
    END IF;
END;
/

-- TRIGGER 9 : Audit sur STAGE
CREATE OR REPLACE TRIGGER trg_audit_stage
AFTER INSERT OR UPDATE OR DELETE ON STAGE
FOR EACH ROW
DECLARE
    v_action VARCHAR2(10);
    v_old    VARCHAR2(500);
    v_new    VARCHAR2(500);
BEGIN
    IF INSERTING THEN
        v_action := 'INSERT'; v_old := NULL;
        v_new    := 'sujet=' || :NEW.sujet || ' | statut=' || :NEW.statut;
    ELSIF UPDATING THEN
        v_action := 'UPDATE';
        v_old    := 'statut=' || :OLD.statut;
        v_new    := 'statut=' || :NEW.statut;
    ELSE
        v_action := 'DELETE';
        v_old    := 'sujet=' || :OLD.sujet || ' | statut=' || :OLD.statut;
        v_new    := NULL;
    END IF;
    INSERT INTO AUDIT_LOG (id_audit, nom_table, action, id_enreg, ancienne_val, nouvelle_val)
    VALUES (seq_audit.NEXTVAL, 'STAGE', v_action,
            NVL(:NEW.id_stage, :OLD.id_stage), v_old, v_new);
END;
/

-- TRIGGER 10 : Audit sur SOUTENANCE
CREATE OR REPLACE TRIGGER trg_audit_soutenance
AFTER INSERT OR UPDATE OR DELETE ON SOUTENANCE
FOR EACH ROW
DECLARE
    v_action VARCHAR2(10);
    v_old    VARCHAR2(500);
    v_new    VARCHAR2(500);
BEGIN
    IF INSERTING THEN
        v_action := 'INSERT'; v_old := NULL;
        v_new := 'salle=' || :NEW.salle
              || ' | date=' || TO_CHAR(:NEW.date_soutenance,'YYYY-MM-DD HH24:MI')
              || ' | statut=' || :NEW.statut;
    ELSIF UPDATING THEN
        v_action := 'UPDATE';
        v_old := 'statut=' || :OLD.statut || ' | note=' || NVL(TO_CHAR(:OLD.note_finale),'NULL')
              || ' | decision=' || NVL(:OLD.decision,'NULL');
        v_new := 'statut=' || :NEW.statut || ' | note=' || NVL(TO_CHAR(:NEW.note_finale),'NULL')
              || ' | decision=' || NVL(:NEW.decision,'NULL');
    ELSE
        v_action := 'DELETE';
        v_old := 'salle=' || :OLD.salle || ' | statut=' || :OLD.statut;
        v_new := NULL;
    END IF;
    INSERT INTO AUDIT_LOG (id_audit, nom_table, action, id_enreg, ancienne_val, nouvelle_val)
    VALUES (seq_audit.NEXTVAL, 'SOUTENANCE', v_action,
            NVL(:NEW.id_soutenance, :OLD.id_soutenance), v_old, v_new);
END;
/

-- TRIGGER 11 - Creation auto compte ETUDIANT
CREATE OR REPLACE TRIGGER trg_auto_user_etudiant
AFTER INSERT ON ETUDIANT
FOR EACH ROW
BEGIN
    INSERT INTO UTILISATEUR (
        id_user, login, mot_de_passe, role, actif, 
        nom, prenom, email, id_etudiant, id_encadreur
    )
    VALUES (
        seq_user.NEXTVAL, 
        LOWER(:NEW.matricule), 
        :NEW.email, 
        'etudiant', 
        :NEW.actif, 
        :NEW.nom, 
        :NEW.prenom, 
        :NEW.email, 
        :NEW.id_etudiant, 
        NULL
    );
END;
/

-- TRIGGER 12 - Creation auto compte ENCADREUR
CREATE OR REPLACE TRIGGER trg_auto_user_encadreur
AFTER INSERT ON ENCADREUR
FOR EACH ROW
BEGIN
    INSERT INTO UTILISATEUR (
        id_user, login, mot_de_passe, role, actif, 
        nom, prenom, email, id_etudiant, id_encadreur
    )
    VALUES (
        seq_user.NEXTVAL,
        LOWER(SUBSTR(:NEW.email, 1, INSTR(:NEW.email, '@') - 1)),
        :NEW.email, 
        'encadreur', 
        :NEW.actif, 
        :NEW.nom, 
        :NEW.prenom, 
        :NEW.email, 
        NULL, 
        :NEW.id_encadreur
    );
END;
/


-- 13 obligatoire reste un admin active

CREATE OR REPLACE TRIGGER trg_force_one_active_admin
AFTER DELETE OR UPDATE OF actif, role ON UTILISATEUR
DECLARE
    v_count_admin_actifs NUMBER;
BEGIN
    -- Vérifier après l'opération qu'il reste au moins un admin actif
    SELECT COUNT(*) INTO v_count_admin_actifs
    FROM UTILISATEUR
    WHERE role = 'admin' AND actif = 1;
    
    -- Si plus aucun admin actif, annuler l'opération
    IF v_count_admin_actifs = 0 THEN
        RAISE_APPLICATION_ERROR(-20040, 
            'Opération annulée : Le système doit toujours avoir au moins un administrateur actif.');
    END IF;
END trg_force_one_active_admin;
/


COMMIT;
 
-- ============================================================
-- PARTIE 8 : DONNEES DE TEST
-- ============================================================

-- ============================================================
-- ETUDIANTS
-- ============================================================

INSERT INTO ETUDIANT VALUES (seq_etudiant.NEXTVAL, 'OR24001', 'Diallo', 'Aminata', 'aminata.diallo@oracle.mr', 'MPIAG', 'M1', '2025/2026', 1);
INSERT INTO ETUDIANT VALUES (seq_etudiant.NEXTVAL, 'OR24002', 'Sy', 'Mamadou', 'mamadou.sy@oracle.mr', 'MPIAG', 'M1', '2025/2026', 1);
INSERT INTO ETUDIANT VALUES (seq_etudiant.NEXTVAL, 'OR24003', 'Ba', 'Fatou', 'fatou.ba@oracle.mr', 'MPIAG', 'M1', '2025/2026', 1);
INSERT INTO ETUDIANT VALUES (seq_etudiant.NEXTVAL, 'OR24004', 'Ndiaye', 'Oumar', 'oumar.ndiaye@oracle.mr', 'MPIAG', 'M1', '2025/2026', 1);
INSERT INTO ETUDIANT VALUES (seq_etudiant.NEXTVAL, 'OR24005', 'Fall', 'Mariama', 'mariama.fall@oracle.mr', 'MPIAG', 'M1', '2025/2026', 1);
INSERT INTO ETUDIANT VALUES (seq_etudiant.NEXTVAL, 'OR24006', 'Sow', 'Ibrahima', 'ibrahima.sow@oracle.mr', 'MPIAG', 'M1', '2025/2026', 1);
INSERT INTO ETUDIANT VALUES (seq_etudiant.NEXTVAL, 'OR24007', 'Camara', 'Aissata', 'aissata.camara@oracle.mr', 'MPIAG', 'M1', '2025/2026', 1);
INSERT INTO ETUDIANT VALUES (seq_etudiant.NEXTVAL, 'OR24008', 'Traore', 'Moussa', 'moussa.traore@oracle.mr', 'MPIAG', 'M1', '2025/2026', 1);
INSERT INTO ETUDIANT VALUES (seq_etudiant.NEXTVAL, 'OR24009', 'Kone', 'Salimata', 'salimata.kone@oracle.mr', 'MPIAG', 'M1', '2025/2026', 1);
INSERT INTO ETUDIANT VALUES (seq_etudiant.NEXTVAL, 'OR24010', 'Cisse', 'Modibo', 'modibo.cisse@oracle.mr', 'MPIAG', 'M1', '2025/2026', 1);
INSERT INTO ETUDIANT VALUES (seq_etudiant.NEXTVAL, 'OR24011', 'Barry', 'Kadiatou', 'kadiatou.barry@oracle.mr', 'MPIAG', 'M1', '2025/2026', 1);
INSERT INTO ETUDIANT VALUES (seq_etudiant.NEXTVAL, 'OR24012', 'Soumare', 'Boubacar', 'boubacar.soumare@oracle.mr', 'MPIAG', 'M1', '2025/2026', 1);
INSERT INTO ETUDIANT VALUES (seq_etudiant.NEXTVAL, 'OR24013', 'Keita', 'Fanta', 'fanta.keita@oracle.mr', 'MPIAG', 'M1', '2025/2026', 1);
INSERT INTO ETUDIANT VALUES (seq_etudiant.NEXTVAL, 'OR24014', 'Toure', 'Amadou', 'amadou.toure@oracle.mr', 'MPIAG', 'M1', '2025/2026', 1);
INSERT INTO ETUDIANT VALUES (seq_etudiant.NEXTVAL, 'OR24015', 'Sissoko', 'Rokia', 'rokia.sissoko@oracle.mr', 'MPIAG', 'M1', '2025/2026', 1);
INSERT INTO ETUDIANT VALUES (seq_etudiant.NEXTVAL, 'OR24016', 'Mint', 'Mariem', 'mariem.mint@oracle.mr', 'MPIAG', 'M1', '2025/2026', 1);
INSERT INTO ETUDIANT VALUES (seq_etudiant.NEXTVAL, 'OR24017', 'Sidi', 'Mohamed', 'mohamed.sidi@oracle.mr', 'MPIAG', 'M1', '2025/2026', 1);
INSERT INTO ETUDIANT VALUES (seq_etudiant.NEXTVAL, 'OR24018', 'Ould', 'Ahmed', 'ahmed.ould@oracle.mr', 'MPIAG', 'M1', '2025/2026', 1);
INSERT INTO ETUDIANT VALUES (seq_etudiant.NEXTVAL, 'OR24019', 'Ely', 'Zeinebou', 'zeinebou.ely@oracle.mr', 'MPIAG', 'M1', '2025/2026', 1);
INSERT INTO ETUDIANT VALUES (seq_etudiant.NEXTVAL, 'OR24020', 'Cheikh', 'Aicha', 'aicha.cheikh@oracle.mr', 'MPIAG', 'M1', '2025/2026', 1);
INSERT INTO ETUDIANT VALUES (seq_etudiant.NEXTVAL, 'OR24021', 'Mahmoud', 'Taleb', 'taleb.mahmoud@oracle.mr', 'MPIAG', 'M1', '2025/2026', 1);
INSERT INTO ETUDIANT VALUES (seq_etudiant.NEXTVAL, 'OR24022', 'Salem', 'Mohameden', 'mohameden.salem@oracle.mr', 'MPIAG', 'M1', '2025/2026', 1);
INSERT INTO ETUDIANT VALUES (seq_etudiant.NEXTVAL, 'OR24023', 'Brahim', 'Sidiya', 'sidiya.brahim@oracle.mr', 'MPIAG', 'M1', '2025/2026', 1);
INSERT INTO ETUDIANT VALUES (seq_etudiant.NEXTVAL, 'OR24024', 'Lemine', 'Mouna', 'mouna.lemine@oracle.mr', 'MPIAG', 'M1', '2025/2026', 1);
INSERT INTO ETUDIANT VALUES (seq_etudiant.NEXTVAL, 'OR24025', 'Vall', 'Khadijetou', 'khadijetou.vall@oracle.mr', 'MPIAG', 'M1', '2025/2026', 1);
INSERT INTO ETUDIANT VALUES (seq_etudiant.NEXTVAL, 'OR24026', 'Bilal', 'Cheikhany', 'cheikhany.bilal@oracle.mr', 'MPIAG', 'M1', '2025/2026', 1);
INSERT INTO ETUDIANT VALUES (seq_etudiant.NEXTVAL, 'OR24027', 'Hacen', 'Mariem', 'mariem.hacen@oracle.mr', 'MPIAG', 'M1', '2025/2026', 1);
INSERT INTO ETUDIANT VALUES (seq_etudiant.NEXTVAL, 'OR24028', 'Moulaye', 'Ahmedou', 'ahmedou.moulaye@oracle.mr', 'MPIAG', 'M1', '2025/2026', 1);
INSERT INTO ETUDIANT VALUES (seq_etudiant.NEXTVAL, 'OR24029', 'Zein', 'Fatimetou', 'fatimetou.zein@oracle.mr', 'MPIAG', 'M1', '2025/2026', 1);
INSERT INTO ETUDIANT VALUES (seq_etudiant.NEXTVAL, 'OR24030', 'Abdallahi', 'Mohamed', 'mohamed.abdallahi@oracle.mr', 'MPIAG', 'M1', '2025/2026', 1);
INSERT INTO ETUDIANT VALUES (seq_etudiant.NEXTVAL, 'OR24031', 'Bamba', 'Aminetou', 'aminetou.bamba@oracle.mr', 'MPIAG', 'M1', '2025/2026', 1);
INSERT INTO ETUDIANT VALUES (seq_etudiant.NEXTVAL, 'OR24032', 'Djigo', 'Mamadou', 'mamadou.djigo@oracle.mr', 'MPIAG', 'M1', '2025/2026', 1);

-- ============================================================
-- ENTREPRISES
-- ============================================================
INSERT INTO ENTREPRISE VALUES (seq_entreprise.NEXTVAL, 'Oracle Mauritanie', 'Nouakchott', '45250100', 'contact@oracle.mr');
INSERT INTO ENTREPRISE VALUES (seq_entreprise.NEXTVAL, 'TotalEnergies Mauritanie', 'Nouakchott', '45250101', 'contact@totalenergies.mr');
INSERT INTO ENTREPRISE VALUES (seq_entreprise.NEXTVAL, 'Societe des Mines', 'Nouadhibou', '45250102', 'contact@snim.mr');
INSERT INTO ENTREPRISE VALUES (seq_entreprise.NEXTVAL, 'Air Mauritanie', 'Nouakchott', '45250103', 'contact@airmauritanie.mr');
INSERT INTO ENTREPRISE VALUES (seq_entreprise.NEXTVAL, 'BCI Mauritanie', 'Nouakchott', '45250104', 'contact@bci.mr');
INSERT INTO ENTREPRISE VALUES (seq_entreprise.NEXTVAL, 'BSIC Mauritanie', 'Nouakchott', '45250105', 'contact@bsic.mr');
INSERT INTO ENTREPRISE VALUES (seq_entreprise.NEXTVAL, 'Attijari Bank', 'Nouakchott', '45250106', 'contact@attijari.mr');
INSERT INTO ENTREPRISE VALUES (seq_entreprise.NEXTVAL, 'Societe Generale', 'Nouakchott', '45250107', 'contact@sogen.mr');
INSERT INTO ENTREPRISE VALUES (seq_entreprise.NEXTVAL, 'Mauritania Telecom', 'Nouakchott', '45250108', 'contact@mauritel.mr');
INSERT INTO ENTREPRISE VALUES (seq_entreprise.NEXTVAL, 'Chinguitel SA', 'Nouakchott', '45250109', 'contact@chinguitel.mr');
INSERT INTO ENTREPRISE VALUES (seq_entreprise.NEXTVAL, 'Mattel Mauritanie', 'Nouakchott', '45250110', 'contact@mattel.mr');
INSERT INTO ENTREPRISE VALUES (seq_entreprise.NEXTVAL, 'Inwi Mauritanie', 'Nouakchott', '45250111', 'contact@inwi.mr');
INSERT INTO ENTREPRISE VALUES (seq_entreprise.NEXTVAL, 'Port de Nouakchott', 'Nouakchott', '45250112', 'contact@port.mr');
INSERT INTO ENTREPRISE VALUES (seq_entreprise.NEXTVAL, 'CNSS', 'Nouakchott', '45250113', 'contact@cnss.mr');
INSERT INTO ENTREPRISE VALUES (seq_entreprise.NEXTVAL, 'Ministere des Finances', 'Nouakchott', '45250114', 'contact@finances.gov.mr');
INSERT INTO ENTREPRISE VALUES (seq_entreprise.NEXTVAL, 'BCM', 'Nouakchott', '45250115', 'contact@bcm.mr');
INSERT INTO ENTREPRISE VALUES (seq_entreprise.NEXTVAL, 'ENATRAN', 'Nouakchott', '45250116', 'contact@enatran.mr');
INSERT INTO ENTREPRISE VALUES (seq_entreprise.NEXTVAL, 'SOMELEC', 'Nouakchott', '45250117', 'contact@somelec.mr');
INSERT INTO ENTREPRISE VALUES (seq_entreprise.NEXTVAL, 'SNDE', 'Nouakchott', '45250118', 'contact@snde.mr');
INSERT INTO ENTREPRISE VALUES (seq_entreprise.NEXTVAL, 'ASECNA', 'Nouakchott', '45250119', 'contact@asecna.mr');

-- ============================================================
-- ENCADREURS
-- ============================================================
INSERT INTO ENCADREUR VALUES (seq_encadreur.NEXTVAL, 'Diop', 'Moustapha', 'moustapha.diop@iscae.mr', 'academique', 1);
INSERT INTO ENCADREUR VALUES (seq_encadreur.NEXTVAL, 'Gaye', 'Aminata', 'aminata.gaye@iscae.mr', 'academique', 1);
INSERT INTO ENCADREUR VALUES (seq_encadreur.NEXTVAL, 'Sarr', 'Ibrahima', 'ibrahima.sarr@iscae.mr', 'academique', 1);
INSERT INTO ENCADREUR VALUES (seq_encadreur.NEXTVAL, 'Faye', 'Khady', 'khady.faye@iscae.mr', 'academique', 1);
INSERT INTO ENCADREUR VALUES (seq_encadreur.NEXTVAL, 'Niang', 'Mamadou', 'mamadou.niang@iscae.mr', 'academique', 1);
INSERT INTO ENCADREUR VALUES (seq_encadreur.NEXTVAL, 'Dione', 'Marieme', 'marieme.dione@iscae.mr', 'academique', 1);
INSERT INTO ENCADREUR VALUES (seq_encadreur.NEXTVAL, 'Ba', 'Ousmane', 'ousmane.ba@iscae.mr', 'academique', 1);
INSERT INTO ENCADREUR VALUES (seq_encadreur.NEXTVAL, 'Thiam', 'Rokhaya', 'rokhaya.thiam@iscae.mr', 'academique', 1);
INSERT INTO ENCADREUR VALUES (seq_encadreur.NEXTVAL, 'Mbodj', 'El Hadji', 'elhadji.mbodj@iscae.mr', 'academique', 1);
INSERT INTO ENCADREUR VALUES (seq_encadreur.NEXTVAL, 'Dieng', 'Maimouna', 'maimouna.dieng@iscae.mr', 'academique', 1);
INSERT INTO ENCADREUR VALUES (seq_encadreur.NEXTVAL, 'Samb', 'Papa', 'papa.samb@iscae.mr', 'academique', 1);
INSERT INTO ENCADREUR VALUES (seq_encadreur.NEXTVAL, 'Seck', 'Astou', 'astou.seck@iscae.mr', 'academique', 1);
INSERT INTO ENCADREUR VALUES (seq_encadreur.NEXTVAL, 'Cisse', 'Mamadou', 'mamadou.cisse@iscae.mr', 'academique', 1);
INSERT INTO ENCADREUR VALUES (seq_encadreur.NEXTVAL, 'Diallo', 'Aissatou', 'aissatou.diallo@iscae.mr', 'academique', 1);
INSERT INTO ENCADREUR VALUES (seq_encadreur.NEXTVAL, 'Sow', 'Boubacar', 'boubacar.sow@iscae.mr', 'academique', 1);
INSERT INTO ENCADREUR VALUES (seq_encadreur.NEXTVAL, 'Camara', 'Fatimata', 'fatimata.camara@iscae.mr', 'academique', 1);
INSERT INTO ENCADREUR VALUES (seq_encadreur.NEXTVAL, 'Kone', 'Drissa', 'drissa.kone@iscae.mr', 'academique', 1);
INSERT INTO ENCADREUR VALUES (seq_encadreur.NEXTVAL, 'Toure', 'Salimata', 'salimata.toure@iscae.mr', 'academique', 1);
INSERT INTO ENCADREUR VALUES (seq_encadreur.NEXTVAL, 'Keita', 'Seydou', 'seydou.keita@iscae.mr', 'academique', 1);
INSERT INTO ENCADREUR VALUES (seq_encadreur.NEXTVAL, 'Traore', 'Rokia', 'rokia.traore@iscae.mr', 'academique', 1);

-- ============================================================
-- ADMINISTRATEUR
-- ============================================================
INSERT INTO UTILISATEUR (id_user, login, mot_de_passe, role, actif, nom, prenom, email, id_etudiant, id_encadreur)
VALUES (seq_user.NEXTVAL, 'admin', 'admin123', 'admin', 1, 'Administrateur', 'Systeme', 'admin@iscae.mr', NULL, NULL);

-- ============================================================
-- STAGES
-- ============================================================
-- Stages VALIDES (avec nouvelles entreprises)
INSERT INTO STAGE VALUES (seq_stage.NEXTVAL, 'Developpement Application Oracle APEX', DATE '2025-10-01', DATE '2026-03-31', 'valide', 1, 1);
INSERT INTO STAGE VALUES (seq_stage.NEXTVAL, 'Migration Base de Donnees vers Oracle Cloud', DATE '2025-10-15', DATE '2026-04-15', 'valide', 2, 2);
INSERT INTO STAGE VALUES (seq_stage.NEXTVAL, 'Analyse des donnees Exploration Petroliere', DATE '2025-10-01', DATE '2026-03-31', 'valide', 3, 3);
INSERT INTO STAGE VALUES (seq_stage.NEXTVAL, 'Optimisation des Operations Aeroportuaires', DATE '2025-10-15', DATE '2026-04-15', 'valide', 4, 4);
INSERT INTO STAGE VALUES (seq_stage.NEXTVAL, 'Gestion des Risques Bancaires', DATE '2025-11-01', DATE '2026-04-30', 'valide', 5, 5);
INSERT INTO STAGE VALUES (seq_stage.NEXTVAL, 'Tableau de Bord Financier Interactif', DATE '2025-10-01', DATE '2026-03-31', 'valide', 6, 6);
INSERT INTO STAGE VALUES (seq_stage.NEXTVAL, 'Analyse Portefeuille Clients Banque', DATE '2025-11-01', DATE '2026-04-30', 'valide', 7, 7);
INSERT INTO STAGE VALUES (seq_stage.NEXTVAL, 'Gestion de Projet IT Methode Agile', DATE '2025-10-15', DATE '2026-04-15', 'valide', 8, 8);

-- Stages EN COURS
INSERT INTO STAGE VALUES (seq_stage.NEXTVAL, 'Enquete Satisfaction Clients Telecom', DATE '2025-11-01', DATE '2026-05-31', 'en_cours', 9, 9);
INSERT INTO STAGE VALUES (seq_stage.NEXTVAL, 'Modernisation Systeme Paie CNSS', DATE '2025-12-01', DATE '2026-05-31', 'en_cours', 10, 10);
INSERT INTO STAGE VALUES (seq_stage.NEXTVAL, 'Digitalisation Archives Ministere', DATE '2025-11-15', DATE '2026-05-15', 'en_cours', 11, 11);
INSERT INTO STAGE VALUES (seq_stage.NEXTVAL, 'Projet Business Intelligence BCM', DATE '2025-12-01', DATE '2026-05-31', 'en_cours', 12, 12);
INSERT INTO STAGE VALUES (seq_stage.NEXTVAL, 'Gestion des Risques Operationnels', DATE '2025-11-01', DATE '2026-04-30', 'en_cours', 13, 13);
INSERT INTO STAGE VALUES (seq_stage.NEXTVAL, 'Analyse Flux Financiers ENATRAN', DATE '2025-12-15', DATE '2026-06-15', 'en_cours', 14, 14);

-- Stages PROPOSES
INSERT INTO STAGE VALUES (seq_stage.NEXTVAL, 'Mise en Place ERP SOMELEC', DATE '2026-01-15', DATE '2026-07-15', 'propose', 15, 15);
INSERT INTO STAGE VALUES (seq_stage.NEXTVAL, 'Etude Marche Secteur Bancaire', DATE '2026-02-01', DATE '2026-07-31', 'propose', 16, 16);
INSERT INTO STAGE VALUES (seq_stage.NEXTVAL, 'Conception Datawarehouse SNDE', DATE '2026-02-15', DATE '2026-08-15', 'propose', 17, 17);
INSERT INTO STAGE VALUES (seq_stage.NEXTVAL, 'Plan Formation 2026 ASECNA', DATE '2026-01-01', DATE '2026-06-30', 'propose', 18, 18);

-- Stages REFUSES
INSERT INTO STAGE VALUES (seq_stage.NEXTVAL, 'Etude Faisabilite Nouveau Produit', DATE '2025-10-01', DATE '2026-03-31', 'refuse', 19, 19);
INSERT INTO STAGE VALUES (seq_stage.NEXTVAL, 'Refonte Site Web Ministere', DATE '2025-10-15', DATE '2026-04-15', 'refuse', 20, 20);

-- ============================================================
-- STAGE_ENCADREUR
-- ============================================================
INSERT INTO STAGE_ENCADREUR VALUES (1, 1, 'principal');
INSERT INTO STAGE_ENCADREUR VALUES (1, 3, 'secondaire');
INSERT INTO STAGE_ENCADREUR VALUES (2, 2, 'principal');
INSERT INTO STAGE_ENCADREUR VALUES (2, 4, 'secondaire');
INSERT INTO STAGE_ENCADREUR VALUES (3, 5, 'principal');
INSERT INTO STAGE_ENCADREUR VALUES (3, 8, 'secondaire');
INSERT INTO STAGE_ENCADREUR VALUES (4, 6, 'principal');
INSERT INTO STAGE_ENCADREUR VALUES (4, 7, 'secondaire');
INSERT INTO STAGE_ENCADREUR VALUES (5, 9, 'principal');
INSERT INTO STAGE_ENCADREUR VALUES (5, 10, 'secondaire');
INSERT INTO STAGE_ENCADREUR VALUES (6, 11, 'principal');
INSERT INTO STAGE_ENCADREUR VALUES (7, 12, 'principal');
INSERT INTO STAGE_ENCADREUR VALUES (8, 13, 'principal');
INSERT INTO STAGE_ENCADREUR VALUES (9, 14, 'principal');
INSERT INTO STAGE_ENCADREUR VALUES (10, 15, 'principal');
INSERT INTO STAGE_ENCADREUR VALUES (11, 16, 'principal');
INSERT INTO STAGE_ENCADREUR VALUES (12, 17, 'principal');
INSERT INTO STAGE_ENCADREUR VALUES (13, 18, 'principal');
INSERT INTO STAGE_ENCADREUR VALUES (14, 19, 'principal');
INSERT INTO STAGE_ENCADREUR VALUES (15, 20, 'principal');

-- ============================================================
-- SOUTENANCES
-- ============================================================
INSERT INTO SOUTENANCE VALUES (seq_soutenance.NEXTVAL, TIMESTAMP '2026-04-10 09:00:00', 'Salle A101', 'planifiee', NULL, NULL, 1);
INSERT INTO SOUTENANCE VALUES (seq_soutenance.NEXTVAL, TIMESTAMP '2026-04-10 11:00:00', 'Salle A102', 'planifiee', NULL, NULL, 2);
INSERT INTO SOUTENANCE VALUES (seq_soutenance.NEXTVAL, TIMESTAMP '2026-04-11 09:00:00', 'Salle B201', 'planifiee', NULL, NULL, 3);
INSERT INTO SOUTENANCE VALUES (seq_soutenance.NEXTVAL, TIMESTAMP '2026-04-11 14:00:00', 'Salle B202', 'planifiee', NULL, NULL, 4);
INSERT INTO SOUTENANCE VALUES (seq_soutenance.NEXTVAL, TIMESTAMP '2026-04-15 09:00:00', 'Salle A101', 'planifiee', NULL, NULL, 5);
INSERT INTO SOUTENANCE VALUES (seq_soutenance.NEXTVAL, TIMESTAMP '2026-05-06 14:00:00', 'Salle C301', 'planifiee', NULL, NULL, 6);
INSERT INTO SOUTENANCE VALUES (seq_soutenance.NEXTVAL, TIMESTAMP '2026-05-07 10:00:00', 'Salle C302', 'planifiee', NULL, NULL, 7);
INSERT INTO SOUTENANCE VALUES (seq_soutenance.NEXTVAL, TIMESTAMP '2026-05-12 09:00:00', 'Salle A101', 'planifiee', NULL, NULL, 8);
INSERT INTO SOUTENANCE VALUES (seq_soutenance.NEXTVAL, TIMESTAMP '2026-05-15 10:00:00', 'Salle B201', 'planifiee', NULL, NULL, 9);
INSERT INTO SOUTENANCE VALUES (seq_soutenance.NEXTVAL, TIMESTAMP '2026-05-18 14:00:00', 'Salle C301', 'planifiee', NULL, NULL, 10);

-- ============================================================
-- JURY
-- ============================================================
INSERT INTO JURY VALUES (seq_jury.NEXTVAL, 1, 1, 'president');
INSERT INTO JURY VALUES (seq_jury.NEXTVAL, 1, 2, 'rapporteur');
INSERT INTO JURY VALUES (seq_jury.NEXTVAL, 1, 5, 'membre');
INSERT INTO JURY VALUES (seq_jury.NEXTVAL, 2, 3, 'president');
INSERT INTO JURY VALUES (seq_jury.NEXTVAL, 2, 6, 'rapporteur');
INSERT INTO JURY VALUES (seq_jury.NEXTVAL, 2, 7, 'membre');
INSERT INTO JURY VALUES (seq_jury.NEXTVAL, 3, 2, 'president');
INSERT INTO JURY VALUES (seq_jury.NEXTVAL, 3, 4, 'rapporteur');
INSERT INTO JURY VALUES (seq_jury.NEXTVAL, 3, 9, 'membre');
INSERT INTO JURY VALUES (seq_jury.NEXTVAL, 4, 6, 'president');
INSERT INTO JURY VALUES (seq_jury.NEXTVAL, 4, 8, 'rapporteur');
INSERT INTO JURY VALUES (seq_jury.NEXTVAL, 4, 10, 'membre');
INSERT INTO JURY VALUES (seq_jury.NEXTVAL, 5, 11, 'president');
INSERT INTO JURY VALUES (seq_jury.NEXTVAL, 5, 12, 'rapporteur');
INSERT INTO JURY VALUES (seq_jury.NEXTVAL, 5, 13, 'membre');
INSERT INTO JURY VALUES (seq_jury.NEXTVAL, 6, 14, 'president');
INSERT INTO JURY VALUES (seq_jury.NEXTVAL, 6, 15, 'rapporteur');
INSERT INTO JURY VALUES (seq_jury.NEXTVAL, 6, 16, 'membre');
INSERT INTO JURY VALUES (seq_jury.NEXTVAL, 7, 17, 'president');
INSERT INTO JURY VALUES (seq_jury.NEXTVAL, 7, 18, 'rapporteur');
INSERT INTO JURY VALUES (seq_jury.NEXTVAL, 7, 19, 'membre');
INSERT INTO JURY VALUES (seq_jury.NEXTVAL, 8, 20, 'president');
INSERT INTO JURY VALUES (seq_jury.NEXTVAL, 8, 1, 'rapporteur');
INSERT INTO JURY VALUES (seq_jury.NEXTVAL, 8, 3, 'membre');

-- ============================================================
-- OUVERTURE SOUTENANCES
-- ============================================================
EXEC PKG_STAGES.ouvrir_soutenance(1, 1);
EXEC PKG_STAGES.ouvrir_soutenance(2, 3);
EXEC PKG_STAGES.ouvrir_soutenance(3, 2);
EXEC PKG_STAGES.ouvrir_soutenance(4, 6);
EXEC PKG_STAGES.ouvrir_soutenance(5, 11);

-- ============================================================
-- EVALUATIONS
-- ============================================================
EXEC PKG_STAGES.enregistrer_evaluation(1, 1, 16.0, 'Excellente presentation, maitrise technique parfaite');
EXEC PKG_STAGES.enregistrer_evaluation(1, 2, 15.5, 'Tres bon travail de recherche');
EXEC PKG_STAGES.enregistrer_evaluation(1, 5, 17.0, 'Approche innovante, resultats concrets');
EXEC PKG_STAGES.enregistrer_evaluation(2, 3, 14.0, 'Travail solide, bonne analyse');
EXEC PKG_STAGES.enregistrer_evaluation(2, 6, 13.5, 'Methodologie respectee');
EXEC PKG_STAGES.enregistrer_evaluation(2, 7, 15.0, 'Bonnes recommandations');
EXEC PKG_STAGES.enregistrer_evaluation(3, 2, 16.5, 'Analyse approfondie du secteur');
EXEC PKG_STAGES.enregistrer_evaluation(3, 4, 16.0, 'Excellente synthese');
EXEC PKG_STAGES.enregistrer_evaluation(3, 9, 17.5, 'Travail exceptionnel, publication envisagee');
EXEC PKG_STAGES.enregistrer_evaluation(4, 6, 12.0, 'Presentation claire, resultats modestes');
EXEC PKG_STAGES.enregistrer_evaluation(4, 8, 10.5, 'Difficultes methodologiques');
EXEC PKG_STAGES.enregistrer_evaluation(4, 10, 11.5, 'Effort apprecie');
EXEC PKG_STAGES.enregistrer_evaluation(5, 11, 15.0, 'Bonne maitrise du sujet');
EXEC PKG_STAGES.enregistrer_evaluation(5, 12, 14.5, 'Travail rigoureux');
EXEC PKG_STAGES.enregistrer_evaluation(5, 13, 15.5, 'Resultats pertinents');

-- ============================================================
-- FERMETURE SOUTENANCES
-- ============================================================
EXEC PKG_STAGES.fermer_soutenance(1, 1);
EXEC PKG_STAGES.fermer_soutenance(2, 3);
EXEC PKG_STAGES.fermer_soutenance(3, 2);
EXEC PKG_STAGES.fermer_soutenance(4, 6);
EXEC PKG_STAGES.fermer_soutenance(5, 11);

-- ============================================================
-- ACTIVATION DES COMPTES
-- ============================================================
-- Activation etudiants (matricules OR)
EXEC PKG_STAGES.activer_utilisateur('OR24001');
EXEC PKG_STAGES.activer_utilisateur('OR24002');
EXEC PKG_STAGES.activer_utilisateur('OR24003');
EXEC PKG_STAGES.activer_utilisateur('OR24004');
EXEC PKG_STAGES.activer_utilisateur('OR24005');
EXEC PKG_STAGES.activer_utilisateur('OR24006');
EXEC PKG_STAGES.activer_utilisateur('OR24007');
EXEC PKG_STAGES.activer_utilisateur('OR24008');
EXEC PKG_STAGES.activer_utilisateur('OR24009');
EXEC PKG_STAGES.activer_utilisateur('OR24010');
EXEC PKG_STAGES.activer_utilisateur('OR24011');
EXEC PKG_STAGES.activer_utilisateur('OR24012');
EXEC PKG_STAGES.activer_utilisateur('OR24013');
EXEC PKG_STAGES.activer_utilisateur('OR24014');
EXEC PKG_STAGES.activer_utilisateur('OR24015');
EXEC PKG_STAGES.activer_utilisateur('OR24016');
EXEC PKG_STAGES.activer_utilisateur('OR24017');
EXEC PKG_STAGES.activer_utilisateur('OR24018');
EXEC PKG_STAGES.activer_utilisateur('OR24019');
EXEC PKG_STAGES.activer_utilisateur('OR24020');
EXEC PKG_STAGES.activer_utilisateur('OR24021');
EXEC PKG_STAGES.activer_utilisateur('OR24022');
EXEC PKG_STAGES.activer_utilisateur('OR24023');
EXEC PKG_STAGES.activer_utilisateur('OR24024');
EXEC PKG_STAGES.activer_utilisateur('OR24025');
EXEC PKG_STAGES.activer_utilisateur('OR24026');
EXEC PKG_STAGES.activer_utilisateur('OR24027');
EXEC PKG_STAGES.activer_utilisateur('OR24028');
EXEC PKG_STAGES.activer_utilisateur('OR24029');
EXEC PKG_STAGES.activer_utilisateur('OR24030');
EXEC PKG_STAGES.activer_utilisateur('OR24031');
EXEC PKG_STAGES.activer_utilisateur('OR24032');

-- Activation encadreurs
EXEC PKG_STAGES.activer_utilisateur('moustapha.diop');
EXEC PKG_STAGES.activer_utilisateur('aminata.gaye');
EXEC PKG_STAGES.activer_utilisateur('ibrahima.sarr');
EXEC PKG_STAGES.activer_utilisateur('khady.faye');
EXEC PKG_STAGES.activer_utilisateur('mamadou.niang');
EXEC PKG_STAGES.activer_utilisateur('marieme.dione');
EXEC PKG_STAGES.activer_utilisateur('ousmane.ba');
EXEC PKG_STAGES.activer_utilisateur('rokhaya.thiam');
EXEC PKG_STAGES.activer_utilisateur('elhadji.mbodj');
EXEC PKG_STAGES.activer_utilisateur('maimouna.dieng');
EXEC PKG_STAGES.activer_utilisateur('papa.samb');
EXEC PKG_STAGES.activer_utilisateur('astou.seck');
EXEC PKG_STAGES.activer_utilisateur('mamadou.cisse');
EXEC PKG_STAGES.activer_utilisateur('aissatou.diallo');
EXEC PKG_STAGES.activer_utilisateur('boubacar.sow');
EXEC PKG_STAGES.activer_utilisateur('fatimata.camara');
EXEC PKG_STAGES.activer_utilisateur('drissa.kone');
EXEC PKG_STAGES.activer_utilisateur('salimata.toure');
EXEC PKG_STAGES.activer_utilisateur('seydou.keita');
EXEC PKG_STAGES.activer_utilisateur('rokia.traore');

-- ============================================================
-- MISE A JOUR DES MOTS DE PASSE
-- ============================================================
UPDATE UTILISATEUR SET mot_de_passe = 'admin' WHERE login = 'admin';
UPDATE UTILISATEUR SET mot_de_passe = 'oracle2026' WHERE login LIKE 'OR%';
UPDATE UTILISATEUR SET mot_de_passe = 'encad2026' WHERE role = 'encadreur';

COMMIT;

-- ============================================================
-- VERIFICATIONS
-- ============================================================
SELECT 'ETUDIANT' AS tbl, COUNT(*) AS nb FROM ETUDIANT UNION ALL
SELECT 'ENTREPRISE', COUNT(*) FROM ENTREPRISE UNION ALL
SELECT 'ENCADREUR', COUNT(*) FROM ENCADREUR UNION ALL
SELECT 'STAGE', COUNT(*) FROM STAGE UNION ALL
SELECT 'STAGE_ENCADREUR', COUNT(*) FROM STAGE_ENCADREUR UNION ALL
SELECT 'SOUTENANCE', COUNT(*) FROM SOUTENANCE UNION ALL
SELECT 'JURY', COUNT(*) FROM JURY UNION ALL
SELECT 'EVALUATION', COUNT(*) FROM EVALUATION UNION ALL
SELECT 'UTILISATEUR', COUNT(*) FROM UTILISATEUR UNION ALL
SELECT 'AUDIT_LOG', COUNT(*) FROM AUDIT_LOG;


COMMIT;

