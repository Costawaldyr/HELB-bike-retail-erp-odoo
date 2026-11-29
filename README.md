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

## Documentation

| Document | Description |
|---|---|
| [Project Understanding](docs/project-understanding.md) | Business context and understanding of the client's requirements |
| [Project Scope](docs/project-scope.md) | Functional scope, priorities and project boundaries |
| [Business Architecture](docs/business-architecture.md) | Top-Down architecture and business domains |
| [Top-Down Diagram](docs/images/top-down-architecture.png) | Overview of the company, Odoo modules and functionalities |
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

**Status:** Business analysis and ERP design in progress.

The repository will progressively contain the project documentation, Odoo configuration, custom modules, tests and implementation evidence.

## Academic Context

Developed as a group project at HELB – Haute École Libre de Bruxelles.

The project follows an ERP integration approach: business analysis, scope definition, data modelling, GAP analysis, configuration, custom development and testing.
