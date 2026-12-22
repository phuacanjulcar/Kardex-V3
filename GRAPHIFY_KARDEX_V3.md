# 🧠 GRAPHIFY — Kardex Almacén V3 (Almacén Inmaculada)

> Mapa integral de arquitectura, grafo de dependencias, esquema de base de datos, índice completo de los **35 módulos Python** (**8,435 líneas / 411.4 KB**) y reporte de revisión técnica/higiene del proyecto.
>
> **Nota de seguridad:** No se incluyeron ni expusieron valores de `.env` ni de `credenciales_maestras.txt`. No se detectaron credenciales ni URLs de base de datos *hardcodeadas* en el código `.py`.

---

## 1. Resumen Ejecutivo

| Propiedad | Valor |
|---|---|
| **Nombre** | Almacén Inmaculada — Kardex Almacén V3 (`main.py` aún muestra título `Fase 2.1`; `setup.iss` indica `AppVersion=3.0`) |
| **Stack principal** | Python + `customtkinter` / `tkinter` (`ttk.Treeview`), PostgreSQL en la nube (**Neon** via `psycopg2`), SQLite residual (`data/kardex.db`) |
| **Punto de entrada** | `main.py` (`class App`) |
| **Empaquetado** | PyInstaller (`main.spec` → `dist/main/main.exe`) + Inno Setup (`setup.iss` → `Instalador/Instalador_Almacen_Inmaculada_V3.exe`) |
| **Control de versiones** | Sin repositorio Git (`.git/` no existe) |
| **Módulos Python** | 35 archivos (`main.py`: 1, `core/`: 6, `ui/`: 13, `ui/admin_views/`: 10, `ui/modals/`: 5) |
| **Total de código** | **8,435 líneas** (`421,254 bytes`) |
| **Dependencias reales** | Listadas en `requirements.txt`: `psycopg2-binary`, `python-dotenv`, `bcrypt`, `customtkinter`, `Pillow`, `reportlab`, `num2words`, `fpdf`, `pandas`, `openpyxl`, `matplotlib`, `numpy`, `mplcursors` |

---

## 2. Grafo Global de Arquitectura

```mermaid
flowchart LR
    MAIN["main.py (App)"]

    subgraph CORE["Capa Core (core/)"]
        DB["database.py (PostgresWrapper + Debouncer)"]
        PATHS["paths.py (BASE_DIR, ASSETS_DIR, DATA_DIR)"]
        UM["user_manager.py (TxtUserManager)"]
        KM["kardex_manager.py (KardexManager)"]
        PDF["pdf_generator.py (PDFGenerator)"]
        SYNC["cloud_sync.py (NeonSyncEngine)"]
    end

    subgraph UI_ROOT["Pantallas Principales (ui/)"]
        THEME["theme.py (Theme + CTkToplevel MonkeyPatch)"]
        TOAST["toast.py (show_toast)"]
        TIP["tooltip.py (ToolTip)"]
        LOGIN["login_screen.py (LoginScreen)"]
        SEL["kardex_selector.py (KardexSelector)"]
        MS["main_screen.py (MainScreen)"]
        ENT["entry_window.py (EntryWindow)"]
        EXT["exit_window.py (ExitWindow)"]
        REC_M["recepcion_masiva.py (RecepcionMasivaWindow)"]
        VALE["vale_despacho.py (ValeDespachoWindow)"]
        UREC["user_recipe_view.py (UserRecipeView)"]
        MINBOX["message_inbox_window.py (MessageInboxWindow)"]
        ADMIN["admin_panel.py (AdminPanel)"]
    end

    subgraph ADMIN_V["Vistas Admin (ui/admin_views/)"]
        DASH["dashboard_view.py"]
        INBOX["inbox_view.py"]
        HIST["history_view.py"]
        AUDIT["audit_view.py"]
        CAT["catalog_view.py"]
        GEST["gestor_view.py"]
        USERS["users_view.py"]
        RECP["recipe_view.py"]
        FILES["files_view.py"]
        AINBOX["message_inbox_view.py"]
    end

    subgraph MODALS["Modales (ui/modals/)"]
        ALERT["alertas_window.py"]
        ZONES["zonas_window.py"]
        CATS["categorias_window.py"]
        CSYNC["cloud_sync_modal.py"]
        NCENT["notification_center_modal.py"]
    end

    subgraph EXT_RES["Recursos Externos"]
        NEON[("Neon PostgreSQL (.env: NEON_URL)")]
        SQLITE[("SQLite residual (data/kardex.db)")]
        APPDATA["%APPDATA% (override_horario.json)"]
        FS["Escritorio (PDF / XLSX / CSV)"]
    end

    MAIN --> KM
    MAIN --> UM
    MAIN --> DB
    MAIN --> PATHS
    MAIN --> LOGIN
    MAIN --> SEL
    MAIN --> MS
    MAIN --> ADMIN

    DB --> PATHS
    DB --> NEON
    SYNC --> NEON
    SYNC --> SQLITE
    UM --> DB
    KM --> DB
    KM --> FS
    PDF --> DB
    PDF --> FS

    SEL --> REC_M
    SEL --> VALE
    SEL --> UREC
    SEL --> ALERT
    SEL --> ZONES
    SEL --> CATS
    SEL --> DB
    SEL --> TOAST

    MS --> ENT
    MS --> EXT
    MS --> MINBOX
    MS --> FILES
    MS --> THEME

    ADMIN --> DASH
    ADMIN --> INBOX
    ADMIN --> HIST
    ADMIN --> AUDIT
    ADMIN --> CAT
    ADMIN --> GEST
    ADMIN --> USERS
    ADMIN --> RECP
    ADMIN --> FILES
    ADMIN --> AINBOX
    ADMIN --> CSYNC
    ADMIN --> NCENT
    ADMIN --> APPDATA
    ADMIN --> THEME

    LOGIN --> APPDATA
    CSYNC --> SYNC
    FILES --> SYNC
    FILES --> PDF
    RECP --> PDF
    UREC --> PDF
    UREC --> KM
    REC_M --> KM
    VALE --> KM
    INBOX --> KM
```

---

## 3. Grafo de Navegación y Roles

```mermaid
stateDiagram-v2
    [*] --> Startup: main.py (init_db + check_expirations)
    Startup --> LoginScreen: show_login() -> PERMANENT

    LoginScreen --> AdminPanel: login_admin() [username == "Administrador"]
    LoginScreen --> KardexSelector: login_operador() [horario L-V 08-18 u override]
    LoginScreen --> KardexSelector: guest_login_with_schedule() ["Invitado"]

    state AdminPanel {
        [*] --> DashboardView
        DashboardView --> AdminMessageInboxView: Bandeja de Mensajes
        DashboardView --> InboxView: Documentos Pendientes
        DashboardView --> HistoryView: Documentos Observados
        DashboardView --> AuditView: Auditoria de Movimientos
        DashboardView --> CatalogView: Organizacion de Catalogo
        DashboardView --> GestorView: Gestor de Zonas/Cat.
        DashboardView --> UsersView: Gestion de Personal
        DashboardView --> RecipeView: Gestion de Recetas
        DashboardView --> FilesView: Archivos Generales
        DashboardView --> NotificationCenterModal: Campana Notificaciones
        DashboardView --> CloudSyncModal: Respaldo Nube / Cerrar Sesion
    }

    state KardexSelector {
        [*] --> SelectorHub
        SelectorHub --> MainScreen: Abrir Producto (KardexManager)
        SelectorHub --> AlertasWindow: Radar de Alertas (no Invitado)
        SelectorHub --> ZonasWindow: Zonas (no Invitado)
        SelectorHub --> CategoriasWindow: Categorias (no Invitado)
        SelectorHub --> RecepcionMasivaWindow: Recepcion de lotes (no Invitado)
        SelectorHub --> ValeDespachoWindow: Vale de Despacho (no Invitado)
        SelectorHub --> UserRecipeView: Preparar Receta (no Invitado)
    }

    state MainScreen {
        [*] --> KardexTable
        KardexTable --> EntryWindow: Ctrl+E / Boton Entrada (no Invitado)
        KardexTable --> ExitWindow: Ctrl+S / Boton Salida (no Invitado)
        KardexTable --> MessageInboxWindow: Bandeja Mensajes
        KardexTable --> FilesView: Archivos Generales (solo Admin)
    }

    MainScreen --> KardexSelector: Cambiar Kardex
    AdminPanel --> LoginScreen: CloudSyncModal -> logout()
    KardexSelector --> LoginScreen: logout()
    MainScreen --> LoginScreen: logout()
```

---

## 4. Esquema de Base de Datos (inferido de las consultas SQL)

La app en ejecución se conecta a **Neon PostgreSQL** mediante `core/database.py` (las consultas usan `?` que el wrapper reemplaza por `%s`, y agrega `RETURNING id` a los `INSERT`). **No existen migraciones ni DDL en `init_db()`** (es `pass`).

```mermaid
erDiagram
    users {
        int id PK
        text username UK
        text password
        text role
        int is_active
        text created_at
        text last_login
        int failed_attempts
        text locked_until
    }
    zones {
        int id PK
        text name UK
    }
    categories {
        int id PK
        text name UK
    }
    destinations {
        int id PK
        text name UK
    }
    products {
        int id PK
        text name UK
        text unit
        int zone_id FK
        int category_id FK
        text prefix
        real min_stock
        real max_stock
        text created_at
        int is_active
    }
    active_lots {
        int id PK
        int product_id FK
        text lot_code
        real qty
        real unit_cost
        text expiration_date
        text status
    }
    kardex_movements {
        int id PK
        int product_id FK
        text date
        text lot_code
        text type
        text concept
        text document
        text origin_dest
        text expiration_date
        real qty
        real unit_cost
        real total_cost
        real balance_qty
        real balance_total
        text user
        text lot_status
        text real_timestamp
        int out_of_hours
    }
    document_history {
        int id PK
        text user
        text doc_type
        text doc_number
        text date
        text products
        text status
        text origen_global
        text motivo_global
    }
    messages {
        int id PK
        text sender
        text receiver
        text doc_reference
        text reason
        text body
        text created_at
        text status
        int reply_to_id FK
    }
    notifications {
        int id PK
        text user
        text message
        text date
        text status
    }
    recipes {
        int id PK
        text name UK
        text created_at
        text created_by
    }
    recipe_items {
        int id PK
        int recipe_id FK
        text product_name
        real quantity
    }
    mass_receipts {
        int id PK
        text document
        text origin
        text date
        text status
        text items_json
    }

    zones ||--o{ products : ubicacion
    categories ||--o{ products : clasificacion
    products ||--o{ active_lots : lotes
    products ||--o{ kardex_movements : movimientos
    recipes ||--o{ recipe_items : ingredientes
    messages ||--o{ messages : reply_to_id
```

### Deriva entre esquema en uso y `cloud_sync.py` (`TABLES` → tablas `sync_*`)

| Tabla | En `cloud_sync.py`? | Columnas usadas en código pero **ausentes** en `cloud_sync.py` |
|---|---|---|
| `users` | Sí | `is_active`, `created_at`, `last_login`, `failed_attempts`, `locked_until` |
| `products` | Sí | `is_active` |
| `messages` | **NO** | Tabla completa omitida del respaldo/restauración |
| `mass_receipts` | Sí | Ningún módulo actual lee ni escribe en esta tabla (código legado) |
| `kardex_movements` | Sí (`user` → `user_name`) | — (en `sync_*` se agregan por `ALTER TABLE`: `lot_status`, `real_timestamp`, `out_of_hours`) |
| `active_lots` | Sí | — (en `sync_*` se agrega por `ALTER TABLE`: `status`) |
| `zones`, `categories`, `destinations`, `document_history`, `notifications`, `recipes`, `recipe_items` | Sí | — (`document_history.user` y `notifications.user` se mapean a `user_name`) |

---

## 5. Flujos Críticos (Diagramas de Secuencia)

### A. Autenticación y bloqueo por intentos fallidos

```mermaid
sequenceDiagram
    actor U as Operario / Admin
    participant L as LoginScreen
    participant UM as TxtUserManager
    participant DB as Neon PostgreSQL

    U->>L: ingresa usuario + clave
    alt Operador / Invitado
        L->>L: _check_schedule() (override_horario.json o L-V 08-18)
    end
    L->>UM: authenticate(username, password)
    UM->>DB: SELECT password, is_active, failed_attempts, locked_until FROM users
    alt bloqueado (now < locked_until)
        UM-->>L: raise Exception("Cuenta bloqueada...")
    else clave valida (bcrypt / SHA-256 -> upgrade / texto plano -> upgrade)
        UM->>DB: UPDATE last_login, failed_attempts=0, locked_until=NULL
        UM-->>L: True
        L->>U: Abre AdminPanel o KardexSelector
    else clave invalida
        UM->>DB: failed_attempts + 1 (>=3 -> lock 5 min)
        UM-->>L: False o Exception
    end
```

### B. Recepción masiva / Vale de despacho / Receta → Validación Admin

```mermaid
sequenceDiagram
    actor Op as Operario
    participant RM as RecepcionMasivaWindow
    participant VD as ValeDespachoWindow
    participant UR as UserRecipeView
    participant KM as KardexManager
    participant DB as document_history / active_lots
    actor Adm as Administrador
    participant IV as InboxView

    Op->>RM: Guardar Guia (Recepcion)
    RM->>DB: INSERT document_history ("Pendiente") [FALLA: conn cerrada L349]

    Op->>VD: Procesar Vale (Despacho)
    VD->>KM: register_exit() [DESCUENTA STOCK #1]
    VD->>DB: INSERT document_history (doc_type="Despacho", "Pendiente")

    Op->>UR: Procesar Receta
    UR->>KM: register_exit() [DESCUENTA STOCK #1]
    UR->>DB: INSERT document_history (doc_type="Receta", "Pendiente")

    Adm->>IV: Clic "Validar Conforme"
    alt doc_type == "Despacho"
        IV->>KM: register_exit() [BUG: DESCUENTA STOCK #2]
    else doc_type == "Receta"
        IV->>KM: register_entry() [BUG: SUMA STOCK COMO INGRESO]
    else doc_type == "Recepción"
        IV->>KM: register_entry() [Ingreso correcto si llega desde BD]
    end
```

### C. Carga de Kardex y recálculo de lotes (`KardexManager`)

```mermaid
sequenceDiagram
    participant UI as MainScreen / Caller
    participant KM as KardexManager
    participant DB as Neon PostgreSQL

    UI->>KM: KardexManager(product_name)
    KM->>DB: SELECT products JOIN zones JOIN categories
    KM->>DB: SELECT kardex_movements ORDER BY date, type, id
    KM->>KM: _recalculate_exact_logic()
    Note over KM: BUG: ordena lotes ASC (FEFO) pero itera al reves (LIFO)
    KM->>KM: save()
    KM->>DB: DELETE FROM active_lots WHERE product_id = ?
    KM->>DB: INSERT active_lots (reescribe todos incluso para Invitado)
```

---

## 6. Matriz de Dependencias (Grafo de Imports + Tablas DB)

| Archivo | Líneas | Imports internos | Libs externas clave | Tablas DB (R/W) |
|---|---:|---|---|---|
| `main.py` | 154 | `core.kardex_manager`, `core.user_manager`, `core.database`, `core.paths`, `ui.login_screen`, `ui.main_screen`, `ui.kardex_selector`, `ui.admin_panel` | `customtkinter`, `tkinter`, `atexit`, `datetime` | `active_lots`(R), `products`(R), `messages`(R/W) |
| `core/cloud_sync.py` | 153 | — | `psycopg2`, `sqlite3`, `dotenv` | Todas `sync_*` (excepto `messages`) + SQLite local |
| `core/database.py` | 130 | `core.paths` | `psycopg2`, `dotenv`, `hashlib`, `time`, `re` | `document_history`(R) + wrapper genérico |
| `core/kardex_manager.py` | 384 | `core.database` | `sqlite3`, `datetime`, `pandas`, `fpdf` | `products`(R), `zones`(R), `categories`(R), `kardex_movements`(R/W), `active_lots`(R/W) |
| `core/paths.py` | 30 | — | `os`, `sys` | — |
| `core/pdf_generator.py` | 248 | `core.database` | `reportlab`, `num2words`, `json`, `datetime` | `products`(R), `zones`(R) |
| `core/user_manager.py` | 183 | `core.database` | `bcrypt`, `hashlib`, `random`, `string`, `datetime` | `users`(R/W) |
| `ui/admin_panel.py` | 236 | `ui.admin_views.*` (10), `ui.modals.cloud_sync_modal`, `ui.modals.notification_center_modal`, `ui.theme`, `core.database`, `core.paths` | `customtkinter`, `tkinter`, `json`, `datetime` | `document_history`(R), `messages`(R), `notifications`(R), `kardex_movements`(R) |
| `ui/entry_window.py` | 225 | `ui.theme` | `customtkinter`, `tkinter`, `datetime` | Vía `KardexManager` |
| `ui/exit_window.py` | 211 | `ui.theme`, `ui.tooltip`, `core.database` | `customtkinter`, `tkinter`, `datetime` | `destinations`(R) + vía `KardexManager` |
| `ui/kardex_selector.py` | 443 | `core.database`, `core.paths`, `ui.toast`, `ui.recepcion_masiva`, `ui.vale_despacho`, `ui.user_recipe_view`, `ui.modals.{alertas,zonas,categorias}_window` | `customtkinter`, `tkinter`, `PIL`, `re`, `random` | `products`(R/W), `zones`(R/W), `categories`(R/W), `notifications`(R/W) |
| `ui/login_screen.py` | 294 | `core.paths` | `customtkinter`, `tkinter`, `PIL`, `json`, `datetime` | Vía `TxtUserManager` |
| `ui/main_screen.py` | 498 | `ui.entry_window`, `ui.exit_window`, `ui.theme`, `ui.message_inbox_window`, `ui.admin_views.files_view` | `customtkinter`, `tkinter.ttk`, `json` | Vía `KardexManager` + lee JSONs vacíos en `_edit_properties` |
| `ui/message_inbox_window.py` | 218 | `core.database`, `ui.theme` | `customtkinter`, `tkinter`, `sqlite3`, `datetime` | `messages`(R/W), `notifications`(W) |
| `ui/recepcion_masiva.py` | 421 | `core.kardex_manager`, `core.database`, `ui.tooltip` | `customtkinter`, `tkinter`, `json`, `datetime` | `products`(R), `document_history`(R/W) |
| `ui/theme.py` | 106 | — | `customtkinter` | — |
| `ui/toast.py` | 25 | — | `customtkinter` | — |
| `ui/tooltip.py` | 75 | — | `customtkinter` | — |
| `ui/user_recipe_view.py` | 332 | `core.database`, `core.kardex_manager`, `core.pdf_generator` | `customtkinter`, `tkinter`, `json`, `datetime` | `recipes`(R), `recipe_items`(R), `destinations`(R), `products`(R), `zones`(R), `active_lots`(R), `document_history`(W) |
| `ui/vale_despacho.py` | 347 | `core.kardex_manager`, `core.database` | `customtkinter`, `tkinter`, `json`, `datetime` | `products`(R), `active_lots`(R), `destinations`(R), `zones`(R), `document_history`(W) |
| `ui/admin_views/audit_view.py` | 454 | `core.database`, `ui.theme` | `customtkinter`, `tkinter`, `pandas`, `datetime` | `kardex_movements`(R/W), `products`(R), `categories`(R), `active_lots`(W), `users`(R), `notifications`(W) |
| `ui/admin_views/catalog_view.py` | 251 | `core.database`, `ui.theme` | `customtkinter`, `tkinter` | `products`(R/W), `categories`(R), `zones`(R) |
| `ui/admin_views/dashboard_view.py` | 678 | `ui.modals.alertas_window`, `core.database`, `ui.theme` | `customtkinter`, `matplotlib`, `mplcursors` (opt), `numpy`, `calendar` | `active_lots`(R), `kardex_movements`(R), `products`(R), `categories`(R) |
| `ui/admin_views/files_view.py` | 219 | `core.paths`, `core.cloud_sync`, `core.database`, `core.pdf_generator`, `ui.modals.cloud_sync_modal` | `customtkinter`, `csv`, `threading`, `pandas` | `document_history`(R), `products`(R), `categories`(R), `zones`(R), `active_lots`(R) |
| `ui/admin_views/gestor_view.py` | 182 | `core.database`, `ui.theme` | `customtkinter`, `sqlite3` | `zones`(R/W), `categories`(R/W), `destinations`(R/W), `products`(W) |
| `ui/admin_views/history_view.py` | 140 | `core.database`, `ui.theme` | `customtkinter`, `json` | `document_history`(R/W), `notifications`(W) |
| `ui/admin_views/inbox_view.py` | 311 | `core.kardex_manager`, `core.database`, `ui.theme` | `customtkinter`, `json`, `uuid`, `datetime` | `document_history`(R/W), `notifications`(W) + vía `KardexManager` |
| `ui/admin_views/message_inbox_view.py` | 196 | `core.database`, `ui.theme` | `customtkinter`, `datetime` | `messages`(R/W), `kardex_movements`(R/W) |
| `ui/admin_views/recipe_view.py` | 309 | `core.database`, `core.pdf_generator`, `ui.theme` | `customtkinter`, `datetime` | `recipes`(R/W), `recipe_items`(R/W), `products`(R) |
| `ui/admin_views/users_view.py` | 171 | — | `customtkinter`, `tkinter` | Vía `TxtUserManager` |
| `ui/modals/alertas_window.py` | 172 | `core.database` | `customtkinter`, `datetime` | `active_lots`(R), `products`(R), `zones`(R) |
| `ui/modals/categorias_window.py` | 214 | `core.database`, `ui.toast` | `customtkinter`, `PIL`, `sqlite3` | `categories`(R/W), `products`(R/W), `active_lots`(R) |
| `ui/modals/cloud_sync_modal.py` | 78 | `core.cloud_sync` | `customtkinter`, `threading` | Vía `NeonSyncEngine` |
| `ui/modals/notification_center_modal.py` | 128 | `core.database` | `customtkinter` | `notifications`(R/W) |
| `ui/modals/zonas_window.py` | 219 | `core.database`, `ui.toast` | `customtkinter`, `PIL`, `sqlite3` | `zones`(R/W), `products`(R/W), `active_lots`(R) |

---

## 7. Índice Completo Nodo-por-Nodo (los 35 archivos)

### Raíz
- **`main.py`** (154 L) — Arranque de la app: llama `SecurityLayer.decrypt_db()` (stub), registra `atexit.register(SecurityLayer.encrypt_db)` (stub), `init_db()` (stub), `check_expirations()` (inserta alertas en `messages` para lotes que vencen en 0–15 días). Define `App`: gestor global de excepciones Tk, `show_login()`, `show_login_screen_after_license("PERMANENT")`, `on_login()` (bifurca `Administrador` → `AdminPanel`, resto → `KardexSelector`), `on_guest()`, `select_kardex()` → `KardexManager` → `MainScreen`, `logout()`.
  - ⚠️ `on_closing()` usa `os._exit(0)`, lo cual omite `atexit` y cierres ordenados.
  - ⚠️ Título hardcoded: `"Almacén Inmaculada - Fase 2.1"`.

### `core/` (lógica de negocio y persistencia)
- **`core/paths.py`** (30 L) — Define `BASE_DIR`, `ASSETS_DIR` (soporta PyInstaller `_MEIPASS`) y `DATA_DIR` en `%APPDATA%\Almacen Inmaculada\data`.
- **`core/database.py`** (130 L) — Carga `.env` (`NEON_URL`). Define:
  - `PostgresCursorWrapper`: ignora `PRAGMA`, reemplaza `?`→`%s`, aplica debouncer MD5 global de 800 ms en `INSERT`/`UPDATE` (`_query_cache`), añade `RETURNING id` a todo `INSERT` sin `RETURNING`.
  - `PostgresConnectionWrapper`: envuelve conexión `psycopg2` usando `DictCursor`.
  - `get_connection()`: abre una nueva conexión TLS por llamada (sin pool).
  - `init_db()`, `SecurityLayer.decrypt_db()/encrypt_db()`: stubs vacíos (`pass`).
  - `get_next_sequence(doc_type, prefix)`: genera correlativos tipo `VAL-000001` / `REC-000001`.
  - ⚠️ `_query_cache` nunca se limpia (crecimiento indefinido) y el debouncer devuelve `self` con `lastrowid` previo si descarta un duplicado.
- **`core/cloud_sync.py`** (153 L) — `NeonSyncEngine`: prueba conexión, sube (`sync_data`) y baja (`restore_data`) 12 tablas entre `data/kardex.db` (SQLite) y tablas `sync_*` en Neon.
  - ⚠️ Respalda el archivo SQLite local obsoleto, **no** las tablas vivas de PostgreSQL. Falta `messages` y columnas nuevas de `users`/`products`. Usa ruta relativa al proyecto en vez de `DATA_DIR`.
- **`core/kardex_manager.py`** (384 L) — `KardexManager(product_id_or_filepath)`: carga metadatos y movimientos (`load`), recalcula saldos/lotes (`_recalculate_exact_logic`), reescribe `active_lots` (`save`), registra entradas (`register_entry`), salidas atómicas (`register_exit`), anula lógicamente (`delete_event_at_index`), resume (`get_resumen`), simula FEFO (`simulate_issue`), exporta a Excel (`export_to_excel` → `pandas`) y PDF (`export_to_pdf` → `fpdf`).
  - ⚠️ **FEFO invertido (LIFO):** `_recalculate_exact_logic()` ordena `inventory_lots` ASC y luego recorre hacia atrás (`range(len-1, -1, -1)`), consumiendo primero el que vence más tarde.
  - ⚠️ `load()` invoca `save()`, borrando y reinsertando `active_lots` en cada lectura (incluso `Invitado`).
  - ⚠️ `except sqlite3.IntegrityError:` no captura errores de `psycopg2`.
  - ⚠️ `out_of_hours` usa `8 <= hour <= 18` mientras `login_screen.py` usa `8 <= hour < 18`.
  - ⚠️ `simulate_issue()` construye `sim_lots` dos veces seguidas (L312-313).
- **`core/pdf_generator.py`** (248 L) — `PDFGenerator(output_dir)` (ReportLab + `num2words` en español): `generar_guia_remision(doc)` (con soporte donación = S/ 0.00), `generar_vale_despacho(doc)` (con bloque de firma), `generar_receta(receta)`.
- **`core/user_manager.py`** (183 L) — `TxtUserManager` (nombre legado, usa tabla `users`): `_hash_password` (bcrypt), `authenticate` (soporta bcrypt, SHA-256 y texto plano con auto-upgrade a bcrypt; bloqueo 5 min tras 3 fallos), `exists`, `add_user_plain`, `generate_and_save_secure_password`, `get_password`, `reset_password`, `get_all_users`, `toggle_user_status`.
  - ⚠️ `get_password()` solo detecta hash SHA-256 (`len == 64`), por lo que para **bcrypt** (60 chars) devolvería el hash crudo.
  - ⚠️ `add_user_plain()` silencia toda excepción con `pass`.

### `ui/` (pantallas, utilidades y ventanas operativas)
- **`ui/theme.py`** (106 L) — Clase `Theme` (paleta claro/oscuro en tuplas), helpers `apply_tabview_style`, `apply_segmented_button_style`, `apply_fade_in`, y **monkey-patch global** a `ctk.CTkToplevel.__init__` para animación fade-in.
- **`ui/toast.py`** (25 L) — `show_toast(parent_window, mensaje, color_fondo, duration_ms)`.
- **`ui/tooltip.py`** (75 L) — `ToolTip` y `crear_label_con_ayuda()`.
- **`ui/login_screen.py`** (294 L) — `LoginScreen`: dos vistas (`frame_operador`, `frame_admin`), validación de horario (`_check_schedule` con `override_horario.json` en `DATA_DIR`), acceso Invitado.
  - ⚠️ Contiene código muerto (`open_user_generator` llama método inexistente `generate_and_save_6digit`; `open_forgot_password` tampoco se enlaza en la UI).
- **`ui/kardex_selector.py`** (443 L) — Hub para operarios/invitados: selector de producto, creación rápida (`VAL-`/`REC-` reservados), accesos a Alertas, Zonas, Categorías, Recepción Masiva, Vale de Despacho, Recetas, y buzón de notificaciones (`_check_notifications`, `_open_inbox`, `_open_mensaje_detallado`).
  - ⚠️ `borrar_kardex_fisico()` no tiene botón asociado. El parámetro `ruta_archivo` (`data/notificaciones.json`) se ignora.
- **`ui/main_screen.py`** (498 L) — Kardex individual de producto: sidebar con atajos (`Ctrl+E`, `Ctrl+S`), 4 tarjetas KPI, zoom de tabla, `ttk.Treeview` de 14 columnas (oculta `Horas extra` a no-admin), glosario, exportaciones PDF/Excel, acceso a `MessageInboxWindow` y `FilesView` (Admin).
  - ⚠️ `_open_message_inbox()` lee `row.get('Guia')` en vez de `'Documento'`.
  - ⚠️ `_edit_properties()` (muerto) lee `data/zonas_config.json` y `data/categorias_config.json` vacíos. `_delete_row()` y `_open_recepcion_masiva()` también están sin conectar.
- **`ui/entry_window.py`** (225 L) — Modal de entrada individual: tipos (`Compra a Proveedor`, `Donación` → cuarentena/S/0, `Devolución de Área`, `Ajuste (+)` solo Admin), autogeneración de código de lote según prefijo, validaciones de fecha y enteros para `Unidades (Und)`.
- **`ui/exit_window.py`** (211 L) — Modal de salida individual: ordena lotes FEFO, advierte si el usuario salta el lote sugerido, motivos (`Consumo Regular`, `Despacho Externo`, `Merma`, `Devolución a Proveedor`, `Ajuste (-)` solo Admin), doble firma (`Recibe:`).
  - ⚠️ **Crash al registrar Merma (L194):** llama `self.manager.user_manager.authenticate(...)`, pero `KardexManager` no tiene `user_manager`.
- **`ui/recepcion_masiva.py`** (421 L) — Recepción masiva de guías/donaciones con datos de transporte, tabla temporal, previsualización estilo A4 y guardado en `document_history`.
  - ⚠️ **Crash total al guardar (L349 / L390 / L415):** cierra `conn` antes del `INSERT` y el `except` llama a `self.btn_guardar` (no existe). Dirección de llegada hardcoded (`Av. Pedro Miotta Nº180...`).
- **`ui/vale_despacho.py`** (347 L) — Vale de despacho masivo con correlativo `VAL-`, selector de lotes por producto, previsualización A4 y registro inmediato de salidas (`register_exit`) + `document_history`.
  - ⚠️ **Doble descuento** al validarse luego en `InboxView`.
- **`ui/user_recipe_view.py`** (332 L) — Ejecución de recetas: auto-calcula plan FEFO por ingrediente, previsualización, descuenta stock (`register_exit`), inserta `document_history` (`doc_type="Receta"`), y ofrece imprimir PDF.
  - ⚠️ Al validarse luego en `InboxView`, `is_vale` es `False`, por lo que `InboxView` llama **`register_entry()`** y revierte/duplica erróneamente como ingreso.
  - ⚠️ Inserta `concept="Salida"` (default) en lugar de `"Receta..."`, rompiendo la consulta de `dashboard_view.py` tab Merma.
- **`ui/message_inbox_window.py`** (218 L) — Bandeja de mensajes para operarios: pestañas `Redactar Solicitud`, `Enviados`, `Recibidos (Alertas)` (al leer respuesta del Admin envía notificación automática de confirmación de lectura).
  - ⚠️ **Crash tras enviar (L124):** llama `self.tabview.set("Enviados")`, atributo inexistente.
- **`ui/admin_panel.py`** (236 L) — Shell de administración con sidebar, campanita con conteo de métricas (`docs`, `msgs`, `alerts`, `moves`), enrutamiento a las 10 `admin_views`, `autorizar_horario()` (+2 h en `%APPDATA%\...\override_horario.json`), switch modo oscuro, toast, y cierre de sesión forzado vía `CloudSyncModal`.
  - ⚠️ Líneas 98–100 pasan `Theme.* [0]` en lugar de la tupla de colores claro/oscuro.

### `ui/admin_views/` (panel de administración)
- **`dashboard_view.py`** (678 L) — 5 pestañas con `matplotlib` (`TkAgg`) y `mplcursors` opcional:
  1. *Resumen y Categorías* (KPIs animados, tabla + Top 5 barras horizontales).
  2. *Línea de Tiempo* (filtros año/mes/semana, gráfico líneas + detalle diario).
  3. *Alertas de Vencimiento* (≤ 60 días).
  4. *Cierre Histórico* (suma último `balance_qty`/`balance_total` por producto a una fecha).
  5. *Merma Oculta* (comparativo teórico vs real).
  - ⚠️ Filtra `m.type = 'Salida'` (L61) e `'Ingreso'`/`'Salida'` (L364, L369) en vez de `'E'`/`'SI'`/`'S'`.
  - ⚠️ Tab *Merma Oculta* busca `concept LIKE 'Receta%'` y simula `consumo_teorico = consumo_real * 0.90` (dato ficticio).
- **`inbox_view.py`** (311 L) — Valida, observa, anula o corrige silenciosamente `document_history` (`Recepción`, `Despacho`, `Receta`).
  - ⚠️ Bug crítico de doble descuento (`Despacho`) e ingreso indebido (`Receta`) en `_validar_guia()`.
- **`history_view.py`** (140 L) — Lista documentos observados/anulados y permite devolver observados a `Pendiente de Validación`.
  - ⚠️ Guarda `date = "hoy"` en la tabla `notifications`.
- **`audit_view.py`** (454 L) — Últimos 100 movimientos con zoom, exportación Excel (`pandas`), corrección directa en `kardex_movements`/`active_lots`, notas rápidas y memorándum general.
  - ⚠️ **Crash al corregir (L322):** lee `mov['cant']` en lugar de `mov['cantidad']`.
  - ⚠️ Consulta N+1 remota para buscar la marca en cada salida.
  - ⚠️ `is_salida` evalúa texto en `concepto` en lugar de `tipo == 'S'`.
- **`catalog_view.py`** (251 L) — CRUD maestro de productos (marca en rojo los huérfanos sin zona/categoría, soft-delete `is_active = 0`, reserva prefijos `VAL`/`REC`).
- **`gestor_view.py`** (182 L) — CRUD unificado de `zones`, `categories` (protege `Sin Asignar`/`Sin Categoría`) y `destinations`.
  - ⚠️ `except sqlite3.IntegrityError:` no captura duplicados de PostgreSQL.
- **`users_view.py`** (171 L) — Alta manual/automática, reseteo de clave, tabla de estado/accesos y activar/desactivar usuarios.
- **`recipe_view.py`** (309 L) — CRUD completo de recetas (`recipes` + `recipe_items`) e impresión PDF.
  - ⚠️ Comprueba `"UNIQUE constraint failed"` (error de SQLite, no PostgreSQL).
- **`files_view.py`** (219 L) — Historial de documentos procesados, exportación Excel/CSV, impresión PDF bajo demanda y botón *Restaurar Backup Nube* (`NeonSyncEngine.restore_data`).
- **`message_inbox_view.py`** (196 L) — Bandeja admin (`Bandeja de Entrada`, `Extornos Pendientes`, `Alertas Sistema`), responder hilos y aprobar extornos (inserta contramovimiento `EXT-` y marca hilo `CERRADO_Y_AUDITADO`).
  - ⚠️ `_aprobar_extorno()` no actualiza `active_lots` inmediatamente (depende de un posterior `KardexManager.load()`).

### `ui/modals/`
- **`alertas_window.py`** (172 L) — Radar de alertas: vencimientos (≤ 30 días, vencidos, hoy, críticos) + bajo stock mínimo / sobre stock máximo.
- **`categorias_window.py`** (214 L) — Directorio visual por categoría con CRUD admin. ⚠️ Usa `sqlite3.IntegrityError`.
- **`zonas_window.py`** (219 L) — Directorio visual por zona con CRUD admin. ⚠️ Usa `sqlite3.IntegrityError`.
- **`cloud_sync_modal.py`** (78 L) — Modal de respaldo obligatorio al cerrar sesión Admin (`NeonSyncEngine.sync_data`). ⚠️ Actualiza widgets Tk y `messagebox` desde un hilo secundario (`threading.Thread`).
- **`notification_center_modal.py`** (128 L) — Centro de alertas unificado del Admin (`docs`, `msgs`, `alerts`, `moves`). Marca alertas como leídas con `IN (...)` parametrizado.

---

## 8. Reporte Consolidado de Revisión e Higiene

> **Estado actual:** Los bugs críticos de ejecución (P0) y los errores de compatibilidad SQLite→PostgreSQL más importantes ya fueron **corregidos de forma quirúrgica** sin alterar la arquitectura ni la estructura de carpetas.

### Bugs Corregidos (P0 / P1 — sin romper estructura)
1. **`core/database.py`:** Se agregó `self.rowcount` a `PostgresCursorWrapper` (faltaba y rompía `KardexManager.register_exit()` con `AttributeError` en cada salida), se pone `rowcount = 0` si el debouncer descarta un duplicado, y se agregó limpieza periódica a `_query_cache`.
2. **`ui/recepcion_masiva.py`:** Se reabre la conexión `conn` antes del `INSERT` (antes estaba cerrada en L349) y se eliminó la referencia rota a `self.btn_guardar`.
3. **`ui/admin_views/inbox_view.py`:** `Despacho` y `Receta` ya descuentan stock al emitirse; validar ahora solo confirma el estado (`"Despacho Efectuado"` / `"Receta Validada"`) evitando doble descuento o reingreso erróneo. `_corregir_silenciosamente` también bloquea costo/vencimiento en `Receta`.
4. **`core/kardex_manager.py`:** `_recalculate_exact_logic()` ahora recorre los lotes ordenados hacia adelante (**FEFO real** en vez de LIFO); `load()` ya no llama `save()` (evita borrar/reinsertar `active_lots` en lecturas); captura `psycopg2.IntegrityError`; unifica `out_of_hours` a `8 <= hour < 18`; se quitó línea duplicada de `sim_lots`.
5. **`ui/exit_window.py`:** La autorización de *Merma* ahora usa `TxtUserManager().authenticate(...)` (antes llamaba al inexistente `self.manager.user_manager`) y protege contra entrada vacía o cuenta bloqueada.
6. **`ui/message_inbox_window.py`:** Tras enviar mensaje cambia a `"Enviados"` usando `self.filtro_var` / `_switch_tab()` en lugar del inexistente `self.tabview`.
7. **`ui/admin_views/audit_view.py`:** Corregida clave `mov['cant']` → `mov['cantidad']`; `is_salida` evalúa `mov.get('tipo') == 'S'`; al guardar corrección recalcula `active_lots` con `KardexManager(...).save()`.
8. **`ui/admin_views/message_inbox_view.py`:** `_aprobar_extorno()` ahora sincroniza `active_lots` con `KardexManager(...).save()` para los productos afectados.
9. **`ui/admin_views/dashboard_view.py`:** Corregidos filtros de tipo `'Salida'`/`'Ingreso'` → `'S'` / `('E', 'SI')`, y *Merma Oculta* contempla `origin_dest LIKE '%Receta:%'`.
10. **`core/user_manager.py`:** `get_password()` ahora oculta hashes **bcrypt** (`$2b$`/`$2a$`) igual que SHA-256; `authenticate()` protege contra `None` en `password`/`stored_pw`/`failed_attempts` y parsea `locked_until` aunque sea objeto timestamp; `add_user_plain()` registra errores.
11. **`gestor_view.py`, `categorias_window.py`, `zonas_window.py`, `recipe_view.py`:** Capturan `psycopg2.IntegrityError` / `"duplicate key"` además de SQLite.
12. **`ui/modals/cloud_sync_modal.py`:** Actualizaciones de UI y `messagebox` ejecutadas en el hilo principal vía `self.after(0, ...)`.
13. **`ui/admin_views/history_view.py`, `ui/main_screen.py`, `ui/admin_panel.py`:** Reemplazado `"hoy"` por timestamp real, `row.get('Guia')` → `row.get('Documento')`, y tuplas `Theme.*` completas para modo oscuro.
14. **`.gitignore`:** Se agregaron `credenciales_maestras.txt` y `data/override_horario.json` para evitar fugas al subir a GitHub.

### Pendientes Arquitectónicos / Mejoras Opcionales (NO tocados para no romper estructura)
- **`core/cloud_sync.py`:** Sigue sincronizando SQLite local (`data/kardex.db`) ↔ `sync_*` en Neon, sin cubrir las tablas vivas de PostgreSQL ni la tabla `messages` / columnas nuevas de `users` y `products`.
- **Sin pool de conexiones:** cada operación abre y cierra conexiones TLS a Neon (y hay N+1 en `audit_view.py`).
- **Transaccionalidad parcial:** `vale_despacho.py` y `user_recipe_view.py` descuentan ítem por ítem sin rollback global si falla uno intermedio.
- **`requirements.txt`:** Actualizado con las 13 dependencias reales del proyecto (sin versiones fijadas).
- **`dashboard_view.py` tab *Merma Oculta*:** Aún calcula `consumo_teorico = consumo_real * 0.90` como estimación provisional.
- **Código muerto menor:** `open_user_generator` / `open_forgot_password` en `login_screen.py`, `_edit_properties` / `_delete_row` en `main_screen.py`, `borrar_kardex_fisico` en `kardex_selector.py`.

### Higiene del Repositorio antes de GitHub
| Hallazgo | Estado | Acción recomendada |
|---|---|---|
| `.env` en raíz | Ignorado en `.gitignore` (130 B) | Mantener fuera de Git |
| `credenciales_maestras.txt` en raíz | **Ahora ignorado en `.gitignore`** | No forzar con `git add -f` |
| `data/override_horario.json` | **Ahora ignorado en `.gitignore`** | Expirado (`2026-07-24`), puede eliminarse |
| `dist/main/.env` | No existe (limpio) | Verificar en cada compilación |
| `kardex.db` (raíz, 0 B) | Ignorado en `.gitignore` | Opcional: eliminar |
| `data/kardex.db` (102 KB) | Ignorado en `.gitignore` | Mantener solo si se usa `cloud_sync.py` legado |
| `data/categorias_config.json`, `zonas_config.json`, `sys_config.bin` | Vacíos / sin uso | Opcional: eliminar al limpiar legado |
| `build/`, `dist/`, `Instalador/` | Ignorados en `.gitignore` | No subir a Git |
| Secretos en `.py` | **0 coincidencias** en escaneo regex de los 35 `.py` | — |
