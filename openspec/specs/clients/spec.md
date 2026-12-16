# clients Specification

## Purpose
Registrar a los clientes que agendan citas en el centro de servicios.

## Requirements

### Requirement: Registro de clientes
El sistema SHALL permitir registrar un cliente con nombre, correo electrónico válido y teléfono opcional.

#### Scenario: Registro exitoso
- **WHEN** se envía un nombre y un correo válidos
- **THEN** el sistema crea el cliente y responde 201

#### Scenario: Correo inválido
- **WHEN** el correo no tiene un formato válido
- **THEN** el sistema responde 422

### Requirement: Correo único
El sistema MUST impedir que dos clientes compartan el mismo correo, sin distinguir mayúsculas de minúsculas.

#### Scenario: Correo repetido
- **WHEN** se registra un cliente con un correo que ya existe, aunque cambien las mayúsculas
- **THEN** el sistema responde 409 y no crea el cliente

### Requirement: Consulta de clientes
El sistema SHALL listar los clientes ordenados por nombre y permitir consultar uno por su identificador.

#### Scenario: Cliente inexistente
- **WHEN** se consulta un identificador que no existe
- **THEN** el sistema responde 404
