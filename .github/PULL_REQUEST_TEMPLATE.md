# Pull Request

## 📝 Descripción

[Describe qué hace este PR. Sé específico sobre los cambios.]

## 🔄 Tipo de cambio

- [ ] 🐛 Bug fix (cambio que no rompe nada)
- [ ] ✨ Nueva funcionalidad
- [ ] 💥 Breaking change (cambio que rompe compatibilidad backward)
- [ ] 📚 Documentación
- [ ] ♻️ Refactor
- [ ] 🎨 Estilo (formato, no afecta código)
- [ ] ⚡ Performance
- [ ] 🧪 Tests
- [ ] 🔧 Chore (mantenimiento)

## 🎯 Issue relacionado

Closes #[issue_number]

[Si el PR no resuelve un issue existente, describe el problema que aborda]

## ✅ Checklist

### Código
- [ ] Mi código sigue el estilo del proyecto (PEP 8, `black`, `flake8`)
- [ ] Líneas máximas de 100 caracteres
- [ ] Comentarios en español
- [ ] Type hints en funciones nuevas (recomendado)
- [ ] Docstrings en funciones públicas (formato Google, español)

### Tests
- [ ] He añadido tests para mis cambios (si aplica)
- [ ] Todos los tests pasan localmente
- [ ] Coverage no disminuyó

### Documentación
- [ ] He actualizado la documentación (si aplica)
- [ ] He actualizado CHANGELOG.md
- [ ] He actualizado README.md (si aplica)

### Compatibilidad
- [ ] He verificado que no rompe funcionalidad existente
- [ ] He probado con CSV de ejemplo (examples/)
- [ ] He probado en Google Colab con GPU T4

### Commits
- [ ] Mis commits siguen Conventional Commits (feat:, fix:, docs:, etc.)
- [ ] He firmado mis commits (opcional pero recomendado)
- [ ] He squash-mergeado commits relacionados

## 🧪 Cómo se probó

[Describe cómo probaste tus cambios]

```bash
# Comandos ejecutados para verificar
python src/hybrid_search_colab_v2.py --smoke-test
python src/hybrid_search_colab_v2.py --csv examples/scopus_sample.csv
```

## 📊 Resultados

[Si tu PR incluye cambios de performance o resultados, pégalos aquí]

## 📸 Screenshots (si aplica)

[Adjuntar screenshots si hay cambios visuales]

## 📋 Notas para reviewers

[Cualquier nota especial para quien revise este PR]

## ✅ Lista de archivos modificados

- `src/hybrid_search_colab_v2.py` — [descripción del cambio]
- `docs/...` — [descripción del cambio]
- `tests/...` — [descripción del cambio]

---

**Antes de solicitar review**:
- [ ] He auto-revisado mi código
- [ ] He ejecutado `black src/` y `flake8 src/`
- [ ] He verificado que el CI pasa (cuando exista)
- [ ] He actualizado el CHANGELOG si aplica

**Para reviewers**:
- [ ] El código sigue el estilo del proyecto
- [ ] Los tests son adecuados
- [ ] La documentación está actualizada
- [ ] No hay breaking changes no documentados

