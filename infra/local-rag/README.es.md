# Configuración TLS local del RAG

`ca.pem` es un bundle público de CA local, ignorado por Git. No forma parte de
la imagen ni del corpus. En este entorno educativo se copió de
los almacenes nativos de macOS: 151 raíces integradas, siete del sistema y una
del usuario con entrada explícita de confianza TrustRoot predeterminada.
Python y el contenedor no reconocían la CA del proxy. La comprobación HTTPS
y de hostname con el bundle exportado devolvió HTTP 200 para documentación
pública. No se confía en un certificado sólo porque lo presente un servidor.

`RAG_TLS_CA_FILE` apunta al archivo nativo y `RAG_CONTAINER_TLS_CA_FILE` a su
montaje de sólo lectura `/run/healthcore-rag/ca.pem`. Son ajustes de transporte,
no selectores de modelos o claves. TLS y hostname siguen verificándose.
En una red con certificados públicos ordinarios se pueden dejar sin definir
para usar la confianza del sistema. No añadir certificados de pares sin
verificar, desactivar TLS, comprometer claves privadas ni certificar cumplimiento.

[English](README.md).
