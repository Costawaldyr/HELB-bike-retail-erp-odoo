# Data Modeling

## Overview

This section presents the data modelling of the Bike Retail ERP project.

It describes the business entities, their relationships, the relational database structure and the proposed software class architecture.

The data modelling process is divided into three complementary levels.

## Documentation

| Document | Description |
|---|---|
| [MCD – Conceptual Data Model](MCD.md) | Business entities, attributes and relationships |
| [MCD – Entity-Relationship Diagram](MCD-ERD.md) | Visual representation of the conceptual data model |
| [MLD – Logical Data Model](MLD.md) | Relational tables, primary keys and foreign keys |
| [UML Class Diagram](UML-Class-Diagram.md) | Proposed classes, attributes, methods and associations |

## Modelling Approach

1. **MCD:** identify the main business entities and their relationships.
2. **ERD:** visualize the conceptual data model.
3. **MLD:** translate the conceptual model into relational structures.
4. **UML Class Diagram:** describe the software structure planned for implementation.

## Main Business Areas

- Company and store organization
- Customers and suppliers
- Products and individual bicycles
- Inventory and stock movements
- Sales and purchasing
- Bicycle rental and inspections
- Workshop and maintenance

## Implementation Considerations

The logical model and class diagram are design documents. The final implementation must take into account the existing Odoo Community models and extend them where necessary.
