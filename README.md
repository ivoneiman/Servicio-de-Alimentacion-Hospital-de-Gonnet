# Sistema de gestión del Servicio de Alimentación

Trabajo integrador de **Proyecto de Software** (Facultad de Informática, UNLP, cursada 2026), desarrollado por el **grupo 19**.

El sistema está pensado para el Servicio de Alimentación y Dietética del Hospital de Niños "Sor María Ludovica". Digitaliza un circuito que hoy se hace con planillas en papel y llamados telefónicos: la **solicitud**, la **autorización** y la **entrega** de las comidas (desayuno, almuerzo, merienda y cena; menú general, vegetariano o celíaco) del personal de cada sector.

## El circuito

1. **Jefe de Servicio:** declara las personas o viandas que necesita su sector.
2. **Servicio de Alimentación:** revisa, ajusta y autoriza (o rechaza) los pedidos.
3. **Sector Comedor:** entrega solo lo autorizado y registra quién retira cada comida.

El sistema mantiene separadas las cantidades **pedidas, autorizadas y entregadas**, guarda el historial de cada operación y permite conocer en todo momento el estado de cada solicitud. Así se reducen los pedidos duplicados, las inconsistencias y el desperdicio, y queda **trazabilidad** de quién pidió, autorizó y retiró.

## Arquitectura

- **Aplicación privada (administración):** Flask + Jinja, con sesión y permisos por rol.
- **API REST:** Flask, con autenticación JWT (access + refresh token, también login con Google) y permisos por rol.
- **Portal (interfaces operativas):** Vue 3 + Vite + Pinia + Tailwind CSS.
- **Base de datos:** PostgreSQL con SQLAlchemy.

## Grupo19
- Neiman, Ivo Joaquín

- Acosta, Juan Pablo

- Berruti, Cristian

- Martín, Franco

- Fava, Marcos

Proyecto académico. Los datos de demostración son ficticios.
