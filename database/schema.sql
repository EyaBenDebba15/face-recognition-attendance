CREATE DATABASE IF NOT EXISTS entreprise CHARACTER SET utf8mb4;
USE entreprise;

-- Employees, with one reference photo each
CREATE TABLE personnel (
  id INT NOT NULL PRIMARY KEY,
  nom VARCHAR(100) NOT NULL,
  prenom VARCHAR(100) NOT NULL,
  image LONGBLOB DEFAULT NULL
) ENGINE=InnoDB;

-- Check-ins: one row per employee and per day
CREATE TABLE pointage (
  id_pointage INT NOT NULL AUTO_INCREMENT PRIMARY KEY,
  id INT NOT NULL,
  date DATE NOT NULL,
  heure TIME DEFAULT NULL,
  CONSTRAINT fk_pointage_personnel FOREIGN KEY (id) REFERENCES personnel (id)
) ENGINE=InnoDB;
