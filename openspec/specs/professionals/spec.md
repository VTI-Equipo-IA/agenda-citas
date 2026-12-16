# professionals Specification

## Purpose
Registrar a los profesionales del centro de servicios, que son quienes atienden las citas.

## Requirements

### Requirement: Registro de profesionales
El sistema SHALL permitir registrar un profesional con nombre y especialidad, ambos obligatorios y de hasta 120 caracteres.

#### Scenario: Registro exitoso
- **WHEN** se envía un nombre y una especialidad válidos
- **THEN** el sistema crea el profesional y responde 201 con su identificador

#### Scenario: Datos faltantes
- **WHEN** falta el nombre o la especialidad
- **THEN** el sistema responde 422 y no crea el profesional

### Requirement: Consulta de profesionales
El sistema SHALL listar los profesionales ordenados por nombre y permitir consultar uno por su identificador.

#### Scenario: Listado ordenado
- **WHEN** se consulta el listado de profesionales
- **THEN** el sistema los devuelve ordenados alfabéticamente por nombre

#### Scenario: Profesional inexistente
- **WHEN** se consulta un identificador que no existe
- **THEN** el sistema responde 404
