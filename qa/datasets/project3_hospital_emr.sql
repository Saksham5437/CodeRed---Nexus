CREATE TABLE PATIENT_RECORDS (
  patient_id VARCHAR(36) PRIMARY KEY,
  mrn_number VARCHAR(32) NOT NULL,
  insurance_policy_no VARCHAR(64)
);
CREATE TABLE CLINICAL_ENCOUNTERS (
  encounter_id VARCHAR(36) PRIMARY KEY,
  patient_id VARCHAR(36) NOT NULL,
  attending_physician_id VARCHAR(36) NOT NULL,
  FOREIGN KEY (patient_id) REFERENCES PATIENT_RECORDS(patient_id)
);
