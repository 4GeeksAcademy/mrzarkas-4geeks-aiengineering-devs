# Seguridad de dependencias — actualización aplicada

Estado vigente: **APLICADA Y VERIFICADA**, 2026-12-17, Europe/Madrid.
El usuario respondió «aprobado» al parche concreto presentado. Se aplicó exactamente
security-update-proposal.patch a package.json y pnpm-lock.yaml del backoffice;
la comprobación de hashes confirma que coincide con la instalación limpia validada.

Next16.4.5, Vite8.3.7 como peer de desarrollo explícito, ws8.23.3 y semver7.8.6.
No se actualizaron React, Vitest, TypeScript ni pnpm. Las resoluciones de bindings y
transitivas del lockfile forman parte del parche aprobado. README bilingües actualizados.

| Validación del cambio aplicado | Resultado | Evidencia |
|---|---|---|
| Instalación limpia `pnpm install --frozen-lockfile --ignore-scripts --offline` | PASS, salida0; packages cacheados y carpeta temporal limpia | security-applied-install.txt |
| `pnpm audit --json` sobre lockfile del repositorio | PASS, salida0, cero advisories conocidos | security-audit-applied.json |
| `pnpm test` sobre copia exacta del código actual con instalación validada | PASS, salida0,78 pruebas | security-applied-tests.txt |
| `pnpm typecheck` y `pnpm types:check` | PASS, salida0 | security-applied-types.txt / security-applied-contracts.txt |
| `APP_ENVIRONMENT=test BACKEND_URL=http://127.0.0.1:8000 pnpm build` | PASS, salida0, Next16.4.5 | security-applied-build.txt |
| `qa/live_validation.py <private-state> --browser --coverage` | PASS, salida0, Chrome1test;20 eventos técnicos y cinco canónicos verificados porSQL | security-applied-browser.txt, business-browser-results.json |

La validación usa Node24 e instalaciones temporales limpias. Los node_modules
preexistentes del workspace permanecen intactos y pueden corresponder a versiones
anteriores: el parche actualiza las fuentes y lockfile, no los procesos compartidos
ni una instalación local en ejecución. No se desplegó ni reinició el stack compartido.
El runner admite HC_VALIDATION_NODE_MODULES y verifica Next contra package.json,
por lo que la prueba de navegador no puede usar silenciosamente la versión antigua.

El primer build de esta continuación usó un enlace externo de node_modules y falló
porque Turbopack excluye dependencias fuera de su raíz. Se corrigió sólo el arnés:
copia temporal con módulos dentro de su raíz, sin cambiar next.config ni el producto.
Los resultados finales pasan; no se eliminaron ni desactivaron pruebas.

La auditoría anterior de16.4.3 tuvo10advisories (8moderate,1high,1critical), conservados
en security-audit-current.json. security-audit-candidate.json y logs candidate registran
la propuesta previa. El resultado actual es security-audit-applied.json. Cero advisories
conocidos no certifica ausencia de vulnerabilidades, explotación ni cumplimiento legal.

La inspección de aplicabilidad previa encontró que Cache Components/use cache,
root-params, Edgecookies y next/image no se usaban en el backoffice revisado; el
proxy mantenía upstream fijo/no-store y cabeceras propias sin framing upstream.
No se demostró explotación. No se cambiaron autenticación, permisos, retención,
auditoría ni infraestructura. Sin datos reales, commits, push, PR ni despliegue.

Outbox/completitud durable, calendario laboral/reapertura y revisión de gobernanza
siguen decisiones independientes pendientes antes de la Parte2. El pipeline no está
implementado por esta actualización de dependencias.
