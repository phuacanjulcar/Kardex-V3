# 📦 Almacén Inmaculada — Kardex Almacén V3

Aplicación de escritorio construida en **Python (`customtkinter` / `tkinter`)** para la gestión integral de inventario y Kardex, conectada a **PostgreSQL (Neon)** en la nube.

---

## ✨ Funcionalidades principales

- **Control por roles:**
  - **Administrador:** panel de control (`DashboardView`) con gráficos en `matplotlib`, alertas de vencimiento, cierre histórico, validación de documentos, auditoría de movimientos, catálogo maestro, zonas/categorías/destinos, recetas, gestión de usuarios, bandeja de mensajes/extornos, respaldo en la nube y autorización de horario extra (+2 h).
  - **Operario:** acceso con validación de horario laboral (L–V, 08:00–18:00 o extensión autorizada), consulta de Kardex por producto, entradas y salidas individuales (atajos `Ctrl+E` y `Ctrl+S`), recepción masiva, vales de despacho, preparación de recetas, radar de alertas y mensajería interna.
  - **Invitado:** modo de solo lectura.
- **Lógica FEFO y trazabilidad:** sugerencia y recálculo por fecha de vencimiento más próxima, control de lotes, anulación lógica (sin perder historial), doble firma en salidas y autorización de administrador para mermas.
- **Documentos y reportes:** generación de PDFs (Guías de Remisión, Vales de Despacho y Recetas) con `reportlab`/`num2words`/`fpdf`, y exportaciones a Excel/CSV con `pandas` y `openpyxl`.
- **Resiliencia:** *debouncer* anti-duplicados en `INSERT`/`UPDATE` (`core/database.py`), bloqueo temporal por intentos fallidos con `bcrypt` (`core/user_manager.py`) y modo claro/oscuro (`ui/theme.py`).

---

## 🗂️ Estructura del proyecto

```text
Kardex-V3/
├── main.py                  # Punto de entrada y navegación principal
├── core/                    # Conexión Neon, KardexManager, usuarios, PDF, rutas, sync
├── ui/                      # Pantallas principales, formularios operativos, tema y utilidades
│   ├── admin_views/         # Vistas del panel de administración (10 módulos)
│   ├── modals/              # Modales de alertas, zonas, categorías, notificaciones y sync
│   └── assets/              # Iconos y logotipos
├── requirements.txt         # Dependencias de Python
├── .env.example             # Plantilla de variables de entorno
├── setup.iss                # Script de instalador Inno Setup (Windows x64)
├── LEEME.txt                # Notas rápidas de evolución (V2 → V3)
└── GRAPHIFY_KARDEX_V3.md    # Mapa de arquitectura, diagramas, esquema DB y auditoría técnica
```

> Para explorar toda la arquitectura, los diagramas Mermaid y el detalle de cada módulo en un solo archivo, revisa [`GRAPHIFY_KARDEX_V3.md`](./GRAPHIFY_KARDEX_V3.md).

---

## 🚀 Instalación y ejecución

1. **Clonar el repositorio:**
   ```bash
   git clone https://github.com/phuacanjulcar/Kardex-V3.git
   cd Kardex-V3
   ```

2. **Crear entorno virtual e instalar dependencias:**
   ```bash
   python -m venv .venv
   # Windows (PowerShell)
   .venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   ```

3. **Configurar variables de entorno:**
   Copia `.env.example` a `.env` y define tu cadena de conexión a PostgreSQL/Neon:
   ```env
   NEON_URL="postgresql://user:password@host/dbname?sslmode=require"
   ```

4. **Ejecutar la aplicación:**
   ```bash
   python main.py
   ```

---

## 🔨 Empaquetado (Windows)

El proyecto incluye `setup.iss` para generar el instalador **Almacén Inmaculada V3** con **Inno Setup** a partir del binario compilado con **PyInstaller** en `dist\main\main.exe`:

1. Compila `main.py` con PyInstaller en modo `--onedir` incluyendo `ui/assets`.
2. Abre `setup.iss` en Inno Setup y compila el instalador (se genera en `Instalador/`).

---

## 🔒 Seguridad y notas

- Los archivos `.env`, `credenciales_maestras.txt`, bases de datos locales (`*.db`), `data/override_horario.json`, `data/sys_config.bin` y artefactos de compilación (`build/`, `dist/`, `Instalador/`) están excluidos en `.gitignore`.
- La app usa PostgreSQL como base principal; `core/cloud_sync.py` conserva lógica legada de respaldo/restauración basada en SQLite local (`data/kardex.db`).
- Revisa la sección de pendientes arquitectónicos en [`GRAPHIFY_KARDEX_V3.md`](./GRAPHIFY_KARDEX_V3.md) antes de desplegar en producción.
