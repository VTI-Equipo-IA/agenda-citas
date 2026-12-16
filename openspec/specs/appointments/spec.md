# appointments Specification

## Purpose
Agendar citas entre clientes y profesionales para un servicio, evitar choques de horario y seguir el estado de cada cita.

## Requirements

### Requirement: Agendamiento de citas
El sistema SHALL permitir agendar una cita indicando cliente, servicio, fecha y hora de inicio con zona horaria y notas opcionales. El profesional y la hora de término se derivan del servicio.

#### Scenario: Cita agendada
- **WHEN** el cliente y el servicio existen y el horario está libre
- **THEN** el sistema crea la cita en estado `scheduled`, con término igual al inicio más la duración del servicio, y responde 201

#### Scenario: Cliente o servicio inexistente
- **WHEN** el cliente o el servicio no existen
- **THEN** el sistema responde 404

### Requirement: Fechas con zona horaria
El sistema MUST rechazar fechas sin zona horaria y SHALL guardar y devolver las fechas en UTC.

#### Scenario: Fecha sin zona horaria
- **WHEN** la fecha de inicio no incluye zona horaria
- **THEN** el sistema responde 422

#### Scenario: Fecha en otra zona horaria
- **WHEN** la fecha de inicio viene con desplazamiento -03:00
- **THEN** el sistema guarda y devuelve el mismo instante expresado en UTC

### Requirement: Solo citas futuras
El sistema MUST rechazar citas cuyo inicio no sea posterior al momento actual.

#### Scenario: Cita en el pasado
- **WHEN** la fecha de inicio ya pasó
- **THEN** el sistema responde 422

### Requirement: Sin choques de horario
El sistema MUST impedir que un profesional tenga dos citas agendadas que se crucen. Las citas canceladas o completadas no ocupan horario y dos citas pueden ser contiguas.

#### Scenario: Horario ocupado
- **WHEN** el profesional ya tiene una cita agendada que se cruza con el nuevo intervalo
- **THEN** el sistema responde 409 y no crea la cita

#### Scenario: Citas contiguas
- **WHEN** la nueva cita empieza justo cuando termina otra del mismo profesional
- **THEN** el sistema crea la cita

#### Scenario: Horario liberado por cancelación
- **WHEN** la cita que ocupaba el horario fue cancelada
- **THEN** el sistema permite agendar otra cita en ese horario

### Requirement: Estados de una cita
El sistema SHALL permitir pasar una cita de `scheduled` a `completed` o `cancelled`. Los estados `completed` y `cancelled` son finales. La cancelación no tiene restricciones de plazo ni cobros.

#### Scenario: Cancelación
- **WHEN** se cambia una cita agendada a `cancelled`
- **THEN** el sistema actualiza el estado y responde 200

#### Scenario: Estado final
- **WHEN** se intenta cambiar el estado de una cita completada o cancelada
- **THEN** el sistema responde 422 y no modifica la cita

### Requirement: Consulta de citas
El sistema SHALL listar todas las citas ordenadas por fecha de inicio y permitir consultar una por su identificador.

#### Scenario: Listado ordenado
- **WHEN** se consulta el listado de citas
- **THEN** el sistema las devuelve ordenadas por fecha de inicio

#### Scenario: Cita inexistente
- **WHEN** se consulta un identificador que no existe
- **THEN** el sistema responde 404
