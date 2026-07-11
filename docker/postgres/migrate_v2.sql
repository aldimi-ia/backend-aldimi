-- Migracion v2: texto OCR y metadatos de validacion humana
ALTER TABLE dni_master ADD COLUMN IF NOT EXISTS texto_ocr TEXT;
ALTER TABLE dni_master ADD COLUMN IF NOT EXISTS validado_por VARCHAR(120);

ALTER TABLE recetas_medicas ADD COLUMN IF NOT EXISTS texto_ocr TEXT;
ALTER TABLE recetas_medicas ADD COLUMN IF NOT EXISTS validado_por VARCHAR(120);

ALTER TABLE control_donaciones ADD COLUMN IF NOT EXISTS texto_ocr TEXT;
ALTER TABLE control_donaciones ADD COLUMN IF NOT EXISTS validado_por VARCHAR(120);

ALTER TABLE reportes_evolucion ADD COLUMN IF NOT EXISTS validado_por VARCHAR(120);
