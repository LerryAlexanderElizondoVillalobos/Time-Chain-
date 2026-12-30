# Inventario e investigación de fuentes temporales

**Revisión documental:** 29 de diciembre de 2026.  
**Estado:** evaluación inicial basada en documentación pública. Ninguna fuente se considera conectada o probada desde GitHub Actions hasta ejecutar pruebas de red y parsing.

## 1. Objetivo

Identificar fuentes diversas, documentadas y consultables desde el entorno de ejecución. Priorizar procedencia, escala temporal, protocolo y método por encima de la cantidad de endpoints.

## 2. Evaluación inicial de candidatos

| Fuente | Método documentado | Qué aporta | Limitaciones / decisión |
|---|---|---|---|
| NIST Internet Time Service (ITS) | NTP por UDP/123; NIST documenta NTPv3/v4 | Acceso a servidores operados por NIST y sincronizados con su infraestructura de tiempo | **Prioridad alta para prueba.** Confirmar salida UDP/123 desde GitHub-hosted runners. No confundir resolución del campo NTP con exactitud real de extremo a extremo. |
| NPL NTP | NTP UDP/123 | `ntp1.npl.co.uk` a `ntp5.npl.co.uk`; guía oficial actualizada con cinco servidores en tres ubicaciones, referenciados a UTC(NPL) | **Prioridad alta para prueba.** La diversidad física mejora resiliencia, pero los cinco servidores comparten operador y referencia UTC(NPL); no son cinco autoridades metrológicas independientes. |
| NTP Pool | NTP mediante pool distribuido | Conjunto global de servidores administrados por participantes | **Complementaria.** La selección de servidor puede variar; no es una autoridad metrológica única. No contar cada servidor del pool como fuente institucional independiente. Respetar políticas del proyecto. |
| NIST Authenticated NTP | Servicio NTP autenticado | Autenticación criptográfica de la identidad del servicio NIST | **Fase posterior.** Revisar requisitos de acceso, términos y compatibilidad del cliente antes de implementarlo. |
| timeanddate Time API | HTTPS API | Hora actual por ubicación y datos de zona horaria | **Opcional.** Requiere access key y secret key; evaluar plan, cuotas y condiciones. Es una API comercial/gestionada, no asumir que constituye una referencia metrológica independiente. |
| USNO | API pública de datos astronómicos/temporales y documentación de UTC(USNO) | Fuente institucional relevante para escalas y datos de tiempo | **No aprobar todavía como consulta de hora actual.** La API pública documentada no debe confundirse con un endpoint NTP/clock query. Investigar servicio concreto de distribución antes de añadir un conector. |
| PTB | NTP UDP/123; NTS opcional | `ptbtime1.ptb.de` a `ptbtime4.ptb.de`; PTB opera cuatro servidores NTP públicos y ofrece NTS para clientes compatibles | **Candidata para prueba.** Confirmar DNS, UDP/123 y, si se desea NTS, compatibilidad del cliente. No confundir los antiguos servicios autenticados con clave precompartida con el servicio NTS actual. |
| GNSS (GPS/Galileo/GLONASS/BeiDou) | Receptor GNSS o proveedor con telemetría verificable | Señales y escalas temporales de sistemas satelitales | **No disponible directamente en un runner cloud estándar.** Requiere receptor físico o servicio intermediario documentado; convertir escalas correctamente y registrar la procedencia. |

## 3. Fuentes oficiales consultadas

- NIST Internet Time Service: https://www.nist.gov/pml/time-and-frequency-division/time-distribution/internet-time-service-its
- Lista de servidores NIST ITS: https://tf.nist.gov/tf-cgi/servers.cgi/en-en/
- NIST Authenticated NTP: https://www.nist.gov/pml/time-and-frequency-division/time-services/nist-authenticated-ntp-service
- NPL Network Time Protocol: https://www.npl.co.uk/products-services/time-frequency/network-time-protocol
- NPL NTP user guide (endpoints actuales): https://www.npl.co.uk/products-services/time-frequency/network-time-protocol/user-guide
- PTB public NTP endpoints and NTS: https://webtai.bipm.org/ftp/pub/tai/annual-reports/bipm-annual-report/TIMESERVICES/timeservices_2025.pdf
- NPL Time Scales / UTC(NPL): https://www.npl.co.uk/research/time-frequency/time-scales
- NTP Pool: https://www.ntppool.org/en/
- NTP Pool — cómo participar y política operacional: https://www.ntppool.org/en/join.html
- timeanddate Time API: https://dev.timeanddate.com/docs/time/
- timeanddate API overview y credenciales: https://dev.timeanddate.com/docs/overview
- USNO API documentation: https://aa.usno.navy.mil/data/api
- USNO Precise Time Department: https://www.cnmoc.usff.navy.mil/Our-Commands/United-States-Naval-Observatory/Precise-Time-Department/

## 4. Distinciones metrológicas esenciales

1. **UTC** es la escala coordinada internacional; los institutos mantienen realizaciones locales como UTC(NIST) o UTC(NPL).
2. **UTC(k)** identifica la realización mantenida por un instituto; no debe reemplazarse por la etiqueta UTC sin conservar procedencia.
3. Un timestamp devuelto por HTTPS puede reflejar el reloj de la aplicación o del servidor web; no demuestra por sí solo trazabilidad metrológica.
4. La resolución del formato (por ejemplo, fracciones de segundo) no equivale a exactitud.
5. La latencia de red y su asimetría afectan la estimación NTP.
6. Varias máquinas del mismo operador pueden compartir una referencia común. La diversidad de servidores no equivale automáticamente a independencia de fuentes.

## 5. Ficha obligatoria por fuente

- source_id estable, nombre, operador y jurisdicción.
- Categoría, documentación oficial, endpoint y protocolo.
- Autenticación, secretos y condiciones de uso.
- Escala temporal, formato y unidades.
- Resolución, precisión/incertidumbre declarada y método.
- Límites, disponibilidad, dependencias y política de uso.
- Latencia y tasa de éxito medidas por nuestras pruebas.
- Restricciones de red del runner.
- Estado candidate, approved, disabled o rejected.
- Fecha de revisión y versión del conector.

## 6. Pruebas de conectividad requeridas

Antes de habilitar un candidato:
- probar resolución DNS desde GitHub Actions;
- probar conectividad UDP/123 para NTP (no inferirla de que HTTPS funcione);
- probar TLS y respuesta HTTPS para APIs;
- validar parsing y escala temporal;
- comparar muestras repetidas y medir RTT/offset cuando el protocolo lo permita;
- probar timeout, respuesta inválida y proveedor inaccesible;
- documentar el resultado por región y tipo de runner.

La conectividad desde una máquina local no demuestra conectividad desde GitHub-hosted runners. Si UDP/123 está bloqueado, evaluar un servicio HTTPS documentado, un runner propio o un intermediario confiable; no sustituir silenciosamente NTP por el reloj local.

## 7. Orden de incorporación recomendado

1. NIST ITS — prueba de NTP y validación de red.
2. NPL NTP — prueba de segundo operador/escala nacional.
3. NTP Pool — fuente distribuida complementaria.
4. NIST Authenticated NTP — después de resolver acceso y autenticación.
5. APIs HTTPS transparentes, incluyendo timeanddate si las condiciones comerciales son aceptables.
6. USNO/PTB — solo al identificar y probar un endpoint de distribución de tiempo adecuado.
7. GNSS — únicamente con hardware o proveedor de telemetría real.

## 8. Independencia

Registrar operador, infraestructura, referencia temporal y dependencias conocidas. Clasificar independencia como unknown, partial o documented. No sumar servidores del mismo operador como autoridades independientes sin evidencia.

## 9. Política de consulta

Consultas concurrentes limitadas, timeout individual, reintentos acotados con backoff, respeto de rate limits y términos, registro de errores y continuidad de las demás fuentes. No almacenar credenciales ni datos personales.

## 10. Criterio de aprobación

Documentación accesible, método probado desde el entorno real, interpretación temporal correcta, límites conocidos, manejo de fallos y precisión no exagerada. La fuente solo cambia a `approved` después de pasar pruebas técnicas y revisión. El estado ejecutable se mantiene en `time_sources/source_registry.json`.


## 11. Prueba desde GitHub Actions

Se añadió una prueba manual en `.github/workflows/source-connectivity.yml`, ejecutable desde la pestaña Actions mediante **Time source connectivity test → Run workflow**. El script `scripts/check_time_sources.py` consulta por NTP los endpoints públicos de NIST, NPL, PTB y NTP Pool desde el runner de GitHub Actions. Registra resolución DNS, respuesta UDP/123, validación básica del paquete NTP, estrato, timestamp transmitido y RTT.

**Importante:** el workflow se creó, pero aún no se ha ejecutado. Por tanto, la conectividad desde GitHub Actions sigue **sin verificar** hasta que exista una ejecución y se revisen sus resultados. La prueba no consulta todavía timeanddate, NIST Authenticated NTP, USNO ni GNSS: requieren credenciales, un endpoint de distribución de tiempo validado o hardware/proveedor específico. 


## 12. Fuentes públicas gratuitas adicionales incorporadas

Se amplía el conjunto de candidatos NTP sin credenciales:

| Operador | Endpoint(s) | Costo | Particularidad |
|---|---|---|---|
| Cloudflare | `time.cloudflare.com` | Gratuito | NTP público; también ofrece NTS y declara no aplicar leap smear. |
| Google | `time.google.com`, `time1.google.com` a `time4.google.com` | Gratuito | Usa leap smear; no mezclar sin etiquetar con fuentes no-smear. |
| Meta | `time.facebook.com`, `time1.facebook.com` a `time5.facebook.com` | Gratuito | Servicio público; documentación describe leap smear de aproximadamente 18 horas. |

Documentación oficial:
- Cloudflare NTP: https://developers.cloudflare.com/time-services/ntp/
- Cloudflare uso: https://developers.cloudflare.com/time-services/ntp/usage/
- Google Public NTP: https://developers.google.com/time/
- Google FAQ y política de leap smear: https://developers.google.com/time/faq
- Meta Public NTP: https://engineering.fb.com/2020/03/18/production-engineering/ntp-service/

## 13. Política de gratuidad y disponibilidad

- Las fuentes NTP públicas anteriores no requieren API key para consultas NTP estándar.
- "Gratuito" no significa SLA, disponibilidad garantizada ni permiso para sondeo excesivo.
- El verificador consulta endpoints a ritmo conservador y registra errores; no debe ejecutarse en bucles rápidos.
- Los servidores del mismo operador se cuentan como infraestructura redundante, no como autoridades temporales independientes.
- Google y Meta aplican leap smear; se conserva esta etiqueta en cada observación.
- Los candidatos permanecen deshabilitados en el registro hasta que el workflow de prueba demuestre conectividad y se aprueben individualmente.
- No se agregan APIs que dependan de claves, planes comerciales o endpoints sin documentación verificable como si fueran fuentes gratuitas abiertas.

## 14. Alcance real de GitHub Actions

El workflow usa un runner GitHub-hosted Ubuntu. GitHub documenta los runners como VMs efímeras y requiere conectividad a redes externas para las operaciones que se configuren; eso no constituye una garantía general de salida UDP/123 hacia todos los proveedores. La única confirmación válida es el resultado de la ejecución del workflow desde este repositorio.
