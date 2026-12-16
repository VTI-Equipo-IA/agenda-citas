# services Specification

## Purpose
Definir los servicios que ofrece cada profesional, con su duración y su precio.

## Requirements

### Requirement: Registro de servicios
El sistema SHALL permitir registrar un servicio con nombre, duración en minutos, precio y el profesional que lo presta.

#### Scenario: Registro exitoso
- **WHEN** se envían datos válidos y el profesional existe
- **THEN** el sistema crea el servicio y responde 201

#### Scenario: Profesional inexistente
- **WHEN** el profesional indicado no existe
- **THEN** el sistema responde 404

### Requirement: Duración y precio válidos
El sistema MUST exigir una duración mayor que 0 y de hasta 480 minutos, y un precio mayor o igual que 0.

#### Scenario: Duración inválida
- **WHEN** la duración es 0 o negativa
- **THEN** el sistema responde 422

### Requirement: Consulta de servicios
El sistema SHALL listar los servicios ordenados por nombre y permitir consultar uno por su identificador.

#### Scenario: Servicio inexistente
- **WHEN** se consulta un identificador que no existe
- **THEN** el sistema responde 404
