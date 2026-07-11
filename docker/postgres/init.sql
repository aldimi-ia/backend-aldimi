-- Esquema inicial ALDIMI-Assist (PostgreSQL)
-- Se ejecuta automáticamente al crear el contenedor por primera vez.

CREATE TABLE IF NOT EXISTS dni_master (
    num_dni VARCHAR(20) PRIMARY KEY,
    nombres VARCHAR(100) NOT NULL,
    apellidos VARCHAR(100) NOT NULL,
    fecha_nacimiento DATE NOT NULL,
    direccion TEXT,
    texto_ocr TEXT,
    validado_por VARCHAR(120),
    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS control_donaciones (
    id SERIAL PRIMARY KEY,
    fecha_donacion DATE NOT NULL,
    monto DECIMAL(10, 2),
    bien_donado VARCHAR(200),
    cantidad INT,
    donante_nombre VARCHAR(200),
    texto_ocr TEXT,
    validado_por VARCHAR(120),
    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS recetas_medicas (
    id SERIAL PRIMARY KEY,
    paciente_nombre VARCHAR(200) NOT NULL,
    medicamento VARCHAR(200),
    dosis VARCHAR(100),
    frecuencia VARCHAR(100),
    fecha_emision DATE,
    indicaciones TEXT,
    texto_ocr TEXT,
    validado_por VARCHAR(120),
    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS reportes_evolucion (
    id SERIAL PRIMARY KEY,
    paciente_nombre VARCHAR(200) NOT NULL,
    texto_reporte TEXT NOT NULL,
    fecha_reporte DATE NOT NULL,
    sentimiento_predicho VARCHAR(20),
    nivel_criticidad INT CHECK (nivel_criticidad BETWEEN 1 AND 5),
    validado_por VARCHAR(120),
    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_donaciones_fecha ON control_donaciones (fecha_donacion);
CREATE INDEX IF NOT EXISTS idx_recetas_paciente ON recetas_medicas (paciente_nombre);
CREATE INDEX IF NOT EXISTS idx_reportes_paciente ON reportes_evolucion (paciente_nombre);
CREATE INDEX IF NOT EXISTS idx_reportes_fecha ON reportes_evolucion (fecha_reporte);
