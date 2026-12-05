# Pasos pendientes — exactor-quantum

## ✅ Ya completado

- Repo público: https://github.com/ExactorResearch/exactor-quantum (tag `v0.1.0`)
- Pipeline completo: parsers (.esop/.pla/.blif), backends, síntesis
  ESOP→MCX, verificador formal, estimator, exporters QASM2/3/Qiskit, CLI
- 30 tests en verde, CI en GitHub Actions, licencia MIT
- Benchmarks reales con ambos backends (open + Exactor Core) en
  `benchmarks/results*.json`
- Paper JOSS listo: `paper/paper.md` + `paper/paper.bib` (autor y ORCID
  incluidos, DOI verificados)
- `CODE_OF_CONDUCT.md` y `CONTRIBUTING.md`
- Paquete Unitary Foundation en `grants/unitary_foundation/`

## 📋 Pasos pendientes

### 1. Unitary Foundation Microgrant ($4,000)

- [ ] Grabar video de 2 min: `python demo/run_demo.py` + guion en
      `grants/unitary_foundation/video_script_2min.md`
- [ ] Enviar postulación con textos de `application_answers.md`
- [ ] Si ganas: 50% por PayPal/wire → check-in a mitad de proyecto →
      50% final + resumen publicado

### 2. JOSS

- [ ] Fork de `joss-reviews/joss-papers`
- [ ] Copiar `paper/paper.md` → `exactor-quantum.md` y
      `paper/paper.bib` → `exactor-quantum.bib` a la raíz del fork
- [ ] Abrir PR (el CI valida el YAML automáticamente)

### 3. Comunidad

- [ ] Publicar `community/discord_intro.md` en el Discord de
      Unitary Foundation
- [ ] Subir `community/metriq_table.md` a Metriq

### 4. Opcional / posterior

- [ ] Publicar en PyPI:
      `pip install build && python -m build && twine upload dist/*`
- [ ] Portar minimización ESOP nativa a Exactor Core (cierra la brecha
      documentada en `benchmarks/README.md`)
- [ ] Verificar que el ORCID sea público si JOSS lo requiere
