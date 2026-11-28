# Bike Retail ERP – Odoo Community

An integrated ERP solution for a multi-store bicycle retail company, developed with Odoo Community.

## Project Overview

This project aims to centralize and manage the business operations of a bicycle retail company operating 10 physical stores, one central warehouse, and multiple sales channels.

The solution is based on Odoo Community and focuses on business process integration, inventory management, sales, bicycle rentals, workshop operations, accounting, and customer relationship management.

The project is developed as part of an academic ERP integration assignment at HELB.

## Business Context

- **Company:** 1
- **Physical stores:** 10
- **Central warehouse:** 1
- **Employees:** Approximately 300
- **ERP platform:** Odoo Community

## Documentation

The documentation is organized into the following sections:

| Document | Description |
|---|---|
| [Project Understanding](docs/01-project-understanding/README.md) | Business context and our understanding of the client's requirements |
| [Project Scope](docs/02-project-scope/README.md) | Functional scope, priorities, and project boundaries |
| [Business Architecture](docs/03-business-architecture/README.md) | Top-down architecture and Odoo module mapping |
| [MCD](docs/04-data-model/MCD.md) | Conceptual data model |
| [MLD](docs/04-data-model/MLD.md) | Logical relational data model |
| [Business Processes](docs/05-business-processes/) | Sales, inventory, rental, and accounting workflows |
| [GAP Analysis](docs/06-gap-analysis/README.md) | Native Odoo features versus required custom development |
| [Odoo Implementation](docs/07-odoo-implementation/README.md) | Technical implementation and custom modules |

## Main Business Domains

- Sales and omnichannel commerce
- Inventory, purchasing, and logistics
- Bicycle rental management
- Workshop and maintenance
- CRM and marketing
- Accounting and financial management
- Human resources
- Management dashboards and reporting

## Main Development Priority

The main custom development priority is the **Bicycle Rental Management Module**.

It will manage individual bicycle reservations, rental periods, bicycle availability, deposits, return inspections, and maintenance validation.

## Technology Stack

- Odoo Community
- Python
- PostgreSQL
- XML
- Git and GitHub

## Project Status

**Status:** Analysis and implementation in progress.

The repository will progressively contain the project documentation, ERP configuration, custom Odoo modules, and implementation evidence.

## Academic Context

Developed as a group project (4 students) at HELB – Haute École Libre de Bruxelles.

The project follows an ERP integration approach: business analysis, GAP analysis, system configuration, custom development, testing, and documentation.
