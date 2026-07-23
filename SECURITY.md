# Política de Seguridad

## Versiones soportadas

El proyecto mantiene soporte de seguridad para las siguientes versiones:

| Versión | Soportada | Fecha de lanzamiento | Último patch |
|---------|-----------|----------------------|--------------|
| v2.4    | ✅ Sí     | 2026-07-23           | v2.4         |
| v2.3.2  | ✅ Sí     | 2026-07-21           | v2.4         |
| v2.3.1  | ✅ Sí     | 2026-07-16           | v2.4         |
| v2.3    | ⚠️ Solo críticos | 2026-07-15      | v2.4         |
| v2.2    | ⚠️ Solo críticos | 2026-07-14      | v2.4         |
| v2.1    | ⚠️ Solo críticos | 2026-07-13      | v2.4         |
| v2.0    | ❌ No     | 2026-07-12           | —            |
| v1.0    | ❌ No     | 2026-07-12           | —            |

> Recomendamos usar siempre la última versión estable (v2.4 o superior).

---

## Reportar una vulnerabilidad

Si descubres una vulnerabilidad de seguridad en este proyecto, por favor
**NO abras un issue público**. Los issues públicos son visibles para
cualquiera y podrían ser explotados maliciosamente.

### Proceso de reporte

1. **Envía un email a**: `jose.soria@usat.edu.pe`
2. **Asunto**: `[SECURITY] Pipeline IR Híbrido - Breve descripción`
3. **Cuerpo del email**: incluye
   - Descripción clara del problema
   - Pasos para reproducir
   - Impacto potencial (severidad: baja/media/alta/crítica)
   - Solución propuesta (si tienes una)
   - Versión afectada (v2.4, v2.3.2, v2.3.1, etc.)

### Tiempos de respuesta

| Etapa | Tiempo máximo |
|-------|---------------|
| Confirmación de recepción | 48 horas |
| Evaluación inicial de severidad | 7 días |
| Comunicación de plan de fix | 14 días |
| Fix o mitigation publicado | 30 días (según severidad) |
| Divulgación pública (post-fix) | 90 días |

### Divulgación coordinada

- Si la vulnerabilidad es confirmada, trabajaremos contigo para fijar
  una fecha de divulgación coordinada.
- Se te dará crédito público en los release notes (a menos que prefieras
  permanecer anónimo).
- No iniciaremos acciones legales contra reportes de seguridad de buena fe.

---

## Consideraciones de seguridad específicas del pipeline

### 1. Datos del usuario

**El pipeline NO envía datos a servidores externos** (con una excepción):

| Componente | Envía datos externos | Detalle |
|------------|----------------------|---------|
| ETL local | ❌ No | Procesa CSVs localmente en Colab |
| BM25 | ❌ No | Cálculo local |
| SBERT | ❌ No | Inferencia local en GPU |
| Cross-Encoder | ❌ No | Inferencia local en GPU |
| **Unpaywall** | ✅ Sí | Envía DOIs a `api.unpaywall.org` |
| HuggingFace Hub | ✅ Sí (solo descarga) | Descarga pesos de modelos |

#### Recomendación para datos sensibles

- **Anonimiza tus CSVs** antes de compartirlos en Issues o PRs
- **No compartas abstracts completos** en issues públicos (pueden contener información propietaria)
- **Para datos extremadamente sensibles**: desactiva `enriquecer_unpaywall = False` para no enviar ni DOIs externamente

### 2. Modelos de HuggingFace

- Los 6 modelos se descargan de HuggingFace Hub (repositorio verificado)
- `trust_remote_code=True` se usa solo para modelos verificados:
  - `nomic-ai/nomic-embed-text-v1.5` (Nomic AI, licencia Apache 2.0)
  - `mixedbread-ai/mxbai-rerank-large-v1` (Mixedbread.ai, Apache 2.0)
  - `BAAI/bge-reranker-base` (BAAI, MIT)
  - `BAAI/bge-reranker-v2-m3` (BAAI, Apache 2.0)
- **No se ejecuta código remoto de fuentes no confiables**
- Antes de actualizar a una nueva versión de un modelo, verificar:
  1. Que el mantenedor sea el oficial
  2. Que la licencia no haya cambiado
  3. Que el commit hash coincida con el reportado

### 3. Pickle cache

El cache de embeddings usa `pickle`, formato con riesgos teóricos de seguridad.

#### Mitigaciones implementadas
- Solo se cargan caches generados por el propio pipeline (con hash verificable)
- Hash MD5 incluye `biencoder_id + len(df_master) + 100 papers equidistantes`
- Caches corruptos se detectan y regeneran automáticamente

#### Recomendaciones
- **No cargues caches de fuentes externas**
- Si descargas un cache de internet, bórralo antes de ejecutar el pipeline
- En entornos multi-usuario, usa caches por-usuario (no compartidos)

### 4. Descarga de PDFs

El módulo de descarga de PDFs (`descargar_pdfs_automatico`) hace
peticiones HTTP a URLs externas. Riesgos potenciales:

| Riesgo | Mitigación |
|--------|------------|
| URLs maliciosas en DOIs | Validación de formato DOI con regex |
| Descarga de archivos no-PDF | Verificación de magic bytes (cabecera `%PDF`) |
| Tamaño excesivo | Límite de tamaño (configurable) |
| Servidores no confiables | Whititelist de dominios (configurable) |

#### Recomendación
- **No descargues PDFs de fuentes no verificadas**
- Si encuentras un DOI sospechoso, repórtalo como Issue (sin compartir el DOI público)
- Verifica que `verify=False` solo se usa en casos justificados (compatibilidad con servidores con SSL autofirmado)

### 5. API de Unpaywall

- Se envían DOIs a `api.unpaywall.org` (servicio de Third Iron, EE.UU.)
- **No se envían abstracts ni títulos completos**
- Rate limiting: `time.sleep(0.1)` entre peticiones (10 req/seg máximo)
- Se requiere email de contacto (parámetro `email_unpaywall`)

#### Recomendación
- Usa un email genérico (`investigador@gmail.com` default) si no quieres exponer tu email real
- Unpaywall logs DOIs consultados en sus servidores (estándar de la industria)
- Para máxima privacidad, desactiva `enriquecer_unpaywall = False`

### 6. Google Colab

- El pipeline está diseñado para ejecutarse en Google Colab Free Tier
- **Google tiene acceso a los archivos que subes a Colab** (términos de servicio estándar)
- Para datos extremadamente sensibles, ejecuta localmente en tu propia máquina

### 7. Sanitización HTML en tablas

El pipeline usa `itables` con `allow_html=True` para mostrar links clicables.
Riesgo teórico: inyección HTML/JS si un paper tiene título malicioso.

#### Mitigaciones
- Los campos `title` y `authors` se sanitizan con `html.escape()` antes de mostrar
- Solo se permite HTML explícito en columnas controladas (`DOI`, `PDF Gratis`)
- No se ejecuta JavaScript externo

#### Recomendación
- Si notas HTML roto en la tabla Pódium, reporta inmediatamente como Issue de seguridad

---

## Vulnerabilidades conocidas (transparencia)

### VP-001: Pickle cache es formato inseguro por diseño
- **Severidad**: Baja (mitigada con hash)
- **Estado**: Aceptada (trade-off por velocidad)
- **Mitigación**: hash MD5 + validación de tamaño + detección de corrupción
- **Fix permanente planificado**: migrar a `.npy` (evaluación en v2.0.0, julio 2027)

### VP-002: Unpaywall recibe DOIs externamente
- **Severidad**: Baja
- **Estado**: Aceptada (trade-off por funcionalidad PDF)
- **Mitigación**: opción de desactivar (`enriquecer_unpaywall = False`)
- **Fix permanente**: no planificado (es funcionalidad central)

### VP-003: Google Colab tiene acceso a datos
- **Severidad**: Media (depende del entorno)
- **Estado**: Aceptada (trade-off por GPU gratis)
- **Mitigación**: opción de ejecutar localmente
- **Fix permanente**: no aplica (es decisión del usuario)

---

## Historial de seguridad

| Fecha | Versión | Evento |
|-------|---------|--------|
| 2026-07-23 | v2.4 | Política actualizada: v2.4 como versión estable actual; 5 nuevas funciones de exportación y screening |
| 2026-07-21 | v2.3.2 | Guard de división por cero en Match_Score; Export ASReview compatible; aplicación de optimizaciones v2.3 |
| 2026-07-16 | v2.3.1 | Política de seguridad publicada |
| 2026-07-15 | v2.3 | Fix crítico de integridad del cache hash (no era vulnerabilidad de seguridad, sino de reproducibilidad) |
| 2026-07-13 | v2.1 | Implementación inicial de sanitización HTML |

---

## Agradecimientos

Los reportes de seguridad responsables serán agradecidos públicamente
(con permiso del reportante) en los release notes correspondientes.

Agradecemos especialmente a:
- Comunidad de seguridad de HuggingFace por su trabajo en `safetensors`
- Equipo de Unpaywall por su API gratuita y documentación clara

---

## Contacto

- **Email seguridad**: jose.soria@usat.edu.pe
- **Asunto obligatorio**: `[SECURITY] Pipeline IR Híbrido`
- **Respuesta**: máximo 48 horas

Para consultas no confidenciales, usa [GitHub Issues](https://github.com/redentor159/pipeline-hibrido-screening-prisma/issues).

---

## Referencias

- [GitHub Security Advisories](https://github.com/usuario/repo/security/advisories)
- [OWASP Top 10](https://owasp.org/www-project-top-ten/)
- [CVE Numbering Authority](https://www.cve.org/)
- [HuggingFace Security](https://huggingface.co/docs/hub/security)
