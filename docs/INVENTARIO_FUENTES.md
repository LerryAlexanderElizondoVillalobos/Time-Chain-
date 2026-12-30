# Inventario e investigación de fuentes temporales

Estado: candidatos por investigar; no implica conectores activos.

## Objetivo
Identificar fuentes diversas, documentadas y consultables desde el entorno de ejecución. Priorizar procedencia y método por encima de cantidad.

## Categorías
| Categoría | Candidatos | Verificaciones |
|---|---|---|
| Institutos nacionales de metrología | NIST, USNO, PTB, NPL y otros | Servicio oficial, protocolo, escala y disponibilidad |
| NTP público | NTP Pool y servidores institucionales | Operador, estrato, política y acceso UDP/123 |
| APIs de tiempo | Servicios HTTPS documentados | Procedencia, TLS, límites y precisión |
| GNSS | GPS, Galileo, GLONASS, BeiDou | Acceso real a receptor/proveedor y conversión de escala |
| Laboratorios académicos | Universidades y laboratorios de tiempo | Trazabilidad, método y condiciones |
| Sellado de tiempo | Servicios de timestamp firmado | Qué certifican exactamente y autoridad |

## Candidatos iniciales
Investigar documentación oficial del NIST Internet Time Service, servidores NTP del NIST, USNO, PTB, NPL, NTP Pool Project, otros institutos nacionales, APIs transparentes y proveedores GNSS con acceso real. No usar scraping como sustituto de protocolo oficial documentado.

## Ficha obligatoria por fuente
- source_id, nombre, operador y país cuando corresponda.
- Categoría, documentación, endpoint y protocolo.
- Autenticación, secretos y condiciones de uso.
- Escala temporal, formato y unidades.
- Resolución, precisión/incertidumbre declarada y método.
- Límites, disponibilidad, dependencias y política de uso.
- Latencia y tasa de éxito medidas.
- Restricciones de red del runner.
- Estado candidate, approved, disabled o rejected.
- Fecha de revisión y versión del conector.

## Independencia
No contar cada hostname como fuente independiente. Registrar si comparten operador, reloj, nube, red o referencia GNSS. Clasificar independencia como unknown, partial o documented.

## Política de consulta
Consultas concurrentes limitadas, timeout individual, reintentos acotados con backoff, respeto de rate limits y términos, registro de errores y continuidad de las demás fuentes. No almacenar credenciales ni datos personales.

## Orden de incorporación
1. NTP institucional documentado.
2. Segundo operador institucional independiente.
3. NTP Pool como complemento.
4. APIs HTTPS con procedencia transparente.
5. GNSS solo con receptor o proveedor real.
6. Ampliación geográfica a institutos y laboratorios.

## Criterio de aprobación
Documentación accesible, método probado, interpretación temporal correcta, límites conocidos, manejo de fallos y precisión no exagerada. El estado real se mantiene en time_sources/source_registry.json.