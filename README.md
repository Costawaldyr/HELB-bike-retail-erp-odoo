# Bike Retail ERP – Odoo Community

**ERP Integration Project – Bicycle Retail Business**

## Project Overview

This project aims to design and implement an integrated ERP solution for a bicycle retail company operating 10 physical stores and one central warehouse.

The solution is based on **Odoo Community** and aims to centralize the company's main business processes, including sales, e-commerce, B2B operations, inventory, bicycle rentals, workshop management, accounting, and customer relationship management.

The project is developed as part of an academic ERP assignment at **HELB – Haute École Libre de Bruxelles**.

## Business Context

| Item | Description |
|---|---|
| Company | 1 company |
| Physical stores | 10 |
| Central warehouse | 1 |
| Employees | Approximately 300 |
| ERP platform | Odoo Community |
| Main industry | Bicycle retail and services |

The company operates through four main revenue channels:

- In-store sales: 40%
- B2B sales: 35%
- E-commerce: 20%
- Bicycle rentals: 5%

## Main Business Domains

- **In-store Sales:** Point of Sale, quotations and bicycle sales.
- **E-commerce:** Online catalogue, delivery and store pickup.
- **B2B Sales:** Business customers, quotations and international transactions.
- **Inventory & Logistics:** Central warehouse, store stock and internal transfers.
- **Bicycle Rental:** Individual bicycle reservations, rental periods and returns.
- **Workshop:** Bicycle inspections, maintenance and repairs.
- **Customers & Accounting:** Customer management, VIP status, invoicing and accounting.
- **Management:** Business indicators and rental occupancy statistics.

## Main Development Priority

The main custom development priority is the **Bicycle Rental Management Module**.

The module is expected to manage reservations for specific bicycles, availability, rental periods, return inspections and maintenance status.

The project will use Odoo Community. Features that are only available in Odoo Enterprise will not be assumed to be available.

## Local Setup and Demo

The project runs on **Odoo 18 Community** and **PostgreSQL 16**. Follow the [Docker setup guide](README-Docker.md) to create the local `.env` and the `bikeshopping_db` test database. With Docker Desktop running, start or check the services from the repository root.

~~~powershell
docker compose up -d
docker compose ps
~~~

Open [Odoo on localhost](http://127.0.0.1:8069/odoo). The [demo walkthrough](docs/demo-scenario.md) includes the commands to install the apps, load fictional data and run the automated tests.

After loading the original scenario, the optional [fictional catalogue](docs/demo-scenario.md#catalogue-fictif-pour-les-démonstrations) adds 40 products, including 16 bicycle models with individual sale and rental serial numbers. It uses initial inventory adjustments and can be run again without resetting existing stock.

Rental bicycles support daily, weekly and 30-day prices. The proposed calculation chooses the least expensive combination covering the requested days and freezes the rates when the booking is confirmed; the example rates and 30-day definition require client validation. See the [demonstration guide](docs/demo-scenario.md#catalogue-fictif-pour-les-démonstrations) for existing demo catalogues.

The optional VIP module identifies customers exceeding a configurable threshold based on posted invoices and credit notes. Its accounting assumptions require client validation; the 1% discount is not yet implemented. Installation and tests are in the [VIP walkthrough](docs/demo-scenario.md#statut-vip).

| What to check | Where to start | Verified result |
|---|---|---|
| Purchase, assembly, delivery and invoicing | Sales order `S00001` or customer reference `BIKESHOPPING-DEMO` | The serial `BS-DEMO-VENTE-001` is on the completed delivery and the customer invoice is posted. |
| Counter rental | **Location de vélos → Demandes de réservation**, serial `BS-DEMO-LOC-001` | The seeded demo has one completed rental with both inspections and one draft to replay. |
| Workshop after a failed return check | **États des lieux → Ouvrir l'intervention** on the failed return check | A linked corrective maintenance request must be completed before the mechanic can record a new conforming return check. |
| Rental rules | [Automated tests](docs/demo-scenario.md#tests-automatisés) | Eight tests cover roles, stock, overlaps, inspections and release after maintenance. A separate check verifies concurrent confirmations over two PostgreSQL transactions. |
| Store network, CRM and recruitment | [Extended demo](docs/demo-scenario.md#réseau-de-magasins-crm-et-recrutement) | The central warehouse replenishes ten demo stores. The demo also includes a CRM quotation, a local event registration, a targeted draft campaign and a recruitment decision. |

## Documentation

| Document | Description |
|---|---|
| [Docker Setup](README-Docker.md) | Local installation, database and Compose commands |
| [Project Understanding](docs/project-understanding.md) | Business context and understanding of the client's requirements |
| [Project Scope](docs/project-scope.md) | Functional scope, priorities and project boundaries |
| [Business Architecture](docs/business-architecture.md) | Top-Down architecture and business domains |
| [Business Processes](docs/02-business-processes/README.md) | Purchasing, sales, rental and support workflows |
| [GAP Analysis](docs/03-gap-analysis/README.md) | Community coverage, configurations and custom work |
| [Avancement du projet](docs/avancement-2026-12-09.md) | État des exigences et estimation indicative au 9 décembre |
| [Demo Scenario](docs/demo-scenario.md) | Local purchase, assembly, sale, invoice and rental walkthrough |
| [Data Model](docs/01-data-model/README.md) | Overview of the conceptual and logical data models |
| [MCD](docs/01-data-model/MCD.md) | Conceptual Data Model |
| [MLD](docs/01-data-model/MLD.md) | Logical Data Model |

## Technology Stack

- Odoo Community
- Python
- PostgreSQL
- XML
- Git and GitHub

## Project Status

The local demo covers purchase, assembly, serialized stock transfer, sale and invoicing. Counter rental covers handover, inspections and corrective maintenance before a bicycle returns to service. The extended demo covers distribution to ten stores, CRM, events, marketing and recruitment. The [GAP analysis](docs/03-gap-analysis/README.md#avancement-fonctionnel-de-la-base-de-test) records 8.5 out of 17 functional workstreams using partial credit.

## Academic Context

Developed as a group project at HELB – Haute École Libre de Bruxelles.

The project follows an ERP integration approach: business analysis, scope definition, data modelling, GAP analysis, configuration, custom development and testing.
