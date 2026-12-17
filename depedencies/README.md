# Ignition (Main + Edge) & MS SQL Server Docker Environment

This Docker Compose setup runs five interconnected services on a shared Docker bridge network (`ignition-net`):

1. **`ignition-main`** — Standard Ignition Gateway (`inductiveautomation/ignition:8.3.8`)
2. **`ignition-edge`** — Ignition Edge Gateway (`inductiveautomation/ignition` with `IGNITION_EDITION=edge`)
3. **`mssql`** — Microsoft SQL Server (`mcr.microsoft.com/mssql/server:2022-latest`), initialized automatically with database `IgnitionDB` via `mssql-init`
4. **`opcua-server`** — Python `asyncua` OPC UA simulator + Web UI (`http://localhost:8090`) exposing `Counter`, `Memory`, `Random`, and `Analog` tags with runtime data-type selection and a `Configuration` tab
5. **`data-logger`** — Python shift-based Excel logger polling `opcua-server` and writing `.xlsx` workbooks into `depedencies/logs/` until the end of each shift (`06:00`, `13:00`, `22:00`)

All supporting configuration, source code, logs, and SQL scripts live in `depedencies/`.

---

## Quick Start

1. Review and customize `depedencies/.env` if needed (especially passwords, ports, and image tags).
2. Start (and build custom containers) from the root folder (`d:\AREML_DEV`):
   ```powershell
   docker compose --env-file ./depedencies/.env up -d --build
   ```
   *(If using the default ports and image tags in `docker-compose.yml`, plain `docker compose up -d` also works because `env_file: ./depedencies/.env` supplies container credentials and settings.)*
3. Check service status:
   ```powershell
   docker compose ps
   ```

---

## Access URLs & Hostnames

### From Your Host Machine (Browser / SSMS / Designer)

| Service | Protocol / Purpose | URL / Address |
| :--- | :--- | :--- |
| **Ignition Main** | Web UI (HTTP / HTTPS) | `http://localhost:8088` / `https://localhost:8043` |
| **Ignition Main** | Gateway Network (GAN) | `localhost:8060` |
| **Ignition Edge** | Web UI (HTTP / HTTPS) | `http://localhost:8089` / `https://localhost:8044` |
| **Ignition Edge** | Gateway Network (GAN) | `localhost:8061` |
| **MS SQL Server** | TDS / SQL Client | `localhost,1433` (user: `sa`) |
| **OPC UA Server** | OPC UA (`opc.tcp`) | `opc.tcp://localhost:4840/freeopcua/server/` |
| **OPC UA Web UI** | Tag & Config Console | `http://localhost:8090` |

### Container-to-Container (Inside Docker Network `ignition-net`)

All containers share the `ignition-net` bridge network and resolve each other by service name using **internal container ports**:

| Target Service | Internal Hostname | Internal Ports |
| :--- | :--- | :--- |
| **Ignition Main** | `ignition-main` | `8088` (HTTP), `8043` (HTTPS), `8060` (GAN) |
| **Ignition Edge** | `ignition-edge` | `8088` (HTTP), `8043` (HTTPS), `8060` (GAN) |
| **MS SQL Server** | `mssql` | `1433` (SQL Server) |
| **OPC UA Server** | `opcua-server` | `4840` (`opc.tcp://opcua-server:4840/freeopcua/server/`), `8080` (UI) |

> **Important:** Inside Ignition configurations (Gateway Network, OPC UA connections, or JDBC URLs), always use the service hostname (`mssql`, `ignition-main`, `ignition-edge`, `opcua-server`) and internal port (`1433`, `8060`, `8088`, `4840`) — never `localhost` or `127.0.0.1`.

---

## Connecting Ignition Main to MS SQL Server

1. Open `http://localhost:8088` and log in with the credentials from `depedencies/.env` (default: `admin` / `IgnitionDev@2026!`).
2. Go to **Config -> Databases -> Connections** (or **Connections -> Databases** in 8.3) and create a **Microsoft SQL Server** connection:
   - **Connect URL:**
     ```text
     jdbc:sqlserver://mssql:1433;databaseName=IgnitionDB;encrypt=true;trustServerCertificate=true
     ```
   - **Username:** `sa`
   - **Password:** value of `MSSQL_SA_PASSWORD` in `depedencies/.env`

> **Note on Ignition Edge:** Standard Ignition Edge licensing does not include external SQL database connection modules; Edge typically syncs tag history and data to the Main Gateway over the Gateway Network, and the Main Gateway writes to MS SQL Server.

---

## Connecting Ignition Edge & Main via Gateway Network (GAN)

1. On **Ignition Edge** (`http://localhost:8089`), go to **Networking -> Gateway Network -> Outgoing Connections** and add a connection:
   - **Host:** `ignition-main`
   - **Port:** `8060` (SSL enabled by default)
2. On **Ignition Main** (`http://localhost:8088`), go to **Networking -> Gateway Network -> Incoming Connections**, approve the pending certificate/connection from `ignition-edge`.
3. Verify both gateways appear as **Connected** on both sides.

---

## Connecting Ignition to the OPC UA Simulator (`opcua-server`)

1. On **Ignition Main** (`http://localhost:8088`) or **Ignition Edge** (`http://localhost:8089`), go to **OPC Client -> OPC Connections** and create a new **OPC UA** connection:
   - **Endpoint URL:** `opc.tcp://opcua-server:4840/freeopcua/server/`
   - **Security Policy:** `None`
2. Browse `Objects -> Simulation`:
   - `Counter`: `CycleCounter`, `BatchCounter` (plus any custom Counter tags added in the UI)
   - `Memory`: `MemoryInt`, `MemoryFloat`, `MemoryBool`, `MemoryString` (client-writable)
   - `Random`: `MachineRunning`, `FaultAlarm`, `RandomLoad`
   - `Analog`: `Temperature`, `Pressure`, `MotorSpeedRPM`
3. Open `http://localhost:8090` to switch tag data types (`Int32`, `Int64`, `Float`, `Double`, `Boolean`, `String`), add/edit/write tags across all four category tabs, or view all connection details on the **Configuration** tab.

---

## Shift-Based Excel Data Logger (`data-logger`)

- **Shift Schedule** (uses `TZ` from `depedencies/.env`, default `Asia/Kolkata`):
  - **Shift 1:** `06:00` – `13:00`
  - **Shift 2:** `13:00` – `22:00`
  - **Shift 3:** `22:00` – `06:00` (next day)
- **Output Location:** `depedencies/logs/shift_log_<YYYY-MM-DD>_<ShiftName>.xlsx`
- Each workbook has a `DataLog` sheet (timestamped tag rows) and a `ShiftSummary` sheet, flushes periodically, resumes cleanly if restarted mid-shift, and automatically rolls over to a new `.xlsx` file at the end of each shift.

---

## Useful Commands

```powershell
# View logs
docker compose logs -f

# Stop containers (preserves persistent volumes)
docker compose down

# Stop and remove volumes (wipes Ignition & SQL Server data!)
docker compose down -v
```
