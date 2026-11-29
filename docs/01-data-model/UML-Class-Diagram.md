# UML Class Diagram – Bike Rental Module

## 1. Overview

The UML Class Diagram describes the proposed software structure for the custom bicycle rental module.

It identifies the main classes, their attributes, methods and relationships.

The diagram focuses on the rental process and its integration with bicycle inventory, customers, employees and maintenance operations.

## 2. Class Diagram

```mermaid
classDiagram
    class Partner {
        +int id
        +string name
        +string partnerType
        +boolean isVip
        +float totalPurchases
        +calculateVipStatus()
    }

    class Store {
        +int id
        +string name
        +string address
    }

    class Employee {
        +int id
        +string name
        +string email
        +string role
    }

    class Product {
        +int id
        +string name
        +string category
        +string productType
    }

    class Bicycle {
        +int id
        +string serialNumber
        +string condition
        +string lifecycleStatus
        +checkAvailability()
        +changeStatus()
    }

    class StockLocation {
        +int id
        +string name
        +string locationType
    }

    class Rental {
        +int id
        +date startDate
        +date endDate
        +float depositAmount
        +string status
        +createReservation()
        +confirmRental()
        +returnBicycle()
        +checkAvailability()
    }

    class RentalInspection {
        +int id
        +string inspectionType
        +date inspectionDate
        +string condition
        +string comments
        +validateInspection()
    }

    class Maintenance {
        +int id
        +date startDate
        +date endDate
        +string description
        +string status
        +startMaintenance()
        +completeMaintenance()
    }

    Product "1" --> "0..*" Bicycle : identifies
    StockLocation "1" --> "0..*" Bicycle : contains

    Partner "1" --> "0..*" Rental : books
    Store "1" --> "0..*" Rental : manages
    Bicycle "1" --> "0..*" Rental : rented through

    Rental "1" *-- "1..*" RentalInspection : contains
    Employee "1" --> "0..*" RentalInspection : performs

    Bicycle "1" --> "0..*" Maintenance : receives
    Employee "1" --> "0..*" Maintenance : performs
```

## 3. Class Responsibilities

### Partner

Represents the customer who makes a bicycle rental reservation.

Responsibilities:

- Store customer information.
- Identify customer type (individual or business).
- Calculate VIP eligibility.
- Apply the appropriate customer discount.

### Store

Represents a physical retail store.

Responsibilities:

- Manage rental operations.
- Identify the store responsible for a reservation.
- Link rental operations to the relevant business location.

### Employee

Represents an employee who participates in rental operations.

Responsibilities:

- Perform bicycle inspections.
- Record maintenance operations.
- Ensure that only authorized employees perform specific actions.

### Product

Represents a bicycle model in the product catalogue.

Responsibilities:

- Store product information.
- Identify the bicycle model.
- Link the product catalogue to individual bicycles.

### Bicycle

Represents one physical bicycle.

Responsibilities:

- Store its unique serial number.
- Track its condition.
- Track its operational status.
- Check whether it can be rented or sold.

### StockLocation

Represents the physical location where a bicycle is stored.

Responsibilities:

- Identify the central warehouse or a store.
- Track the bicycle's current location.
- Support stock transfers.

### Rental

Represents a bicycle rental reservation.

Responsibilities:

- Associate a customer with a specific bicycle.
- Define the rental period.
- Manage the reservation status.
- Check bicycle availability.
- Handle the return process.

### RentalInspection

Represents a bicycle condition inspection.

Responsibilities:

- Record the departure inspection.
- Record the return inspection.
- Store comments about the bicycle condition.
- Validate the inspection before the bicycle becomes available again.

### Maintenance

Represents a repair or maintenance operation.

Responsibilities:

- Record the maintenance period.
- Identify the responsible technician.
- Track the operation status.
- Validate the bicycle's return to service.

## 4. Main Class Relationships

| Relationship | Description |
|---|---|
| Product – Bicycle | One product model can identify several physical bicycles. |
| StockLocation – Bicycle | One stock location can contain several bicycles. |
| Partner – Rental | One customer can make several rental reservations. |
| Store – Rental | One store can manage several rentals. |
| Bicycle – Rental | One bicycle can participate in several rentals over time. |
| Rental – RentalInspection | One rental has one or more inspections. |
| Employee – RentalInspection | An employee can perform several inspections. |
| Bicycle – Maintenance | One bicycle can have several maintenance operations. |
| Employee – Maintenance | An employee can perform several maintenance operations. |

## 5. Main Rental Lifecycle

The following workflow describes the expected interaction between the classes:

```mermaid
flowchart TD
    A["Customer requests a rental"] --> B["Select a specific bicycle"]
    B --> C["Check bicycle availability"]
    C --> D{"Available?"}

    D -->|No| E["Reject or select another bicycle"]
    D -->|Yes| F["Create rental reservation"]

    F --> G["Departure inspection"]
    G --> H["Confirm rental"]
    H --> I["Bicycle is rented"]
    I --> J["Customer returns bicycle"]

    J --> K["Return inspection"]
    K --> L{"Maintenance required?"}

    L -->|Yes| M["Create maintenance operation"]
    M --> N["Technician completes maintenance"]
    N --> O["Validate bicycle"]
    L -->|No| O

    O --> P["Bicycle becomes available again"]
```

## 6. Relationship with Odoo

The diagram represents a proposed software design, not necessarily a set of completely new database models.

The implementation should reuse standard Odoo models whenever possible.

| UML Class | Possible Odoo Implementation |
|---|---|
| Partner | `res.partner` |
| Store | `stock.warehouse` or related configuration |
| Employee | `hr.employee` |
| Product | `product.template` / `product.product` |
| Bicycle | Serial-tracked stock product or custom extension |
| StockLocation | `stock.location` |
| Rental | Custom `bike.rental` model |
| RentalInspection | Custom `bike.rental.inspection` model |
| Maintenance | `maintenance.request` or an extension |

The final model names and relationships must be confirmed during implementation.

## 7. Design Considerations

The class diagram is a starting point for the development of the custom rental module.

Before implementation, the development team must define:

- The exact rental reservation states.
- The availability validation rules.
- How to prevent overlapping reservations.
- The inspection fields and validation process.
- The transition between rental, maintenance and available states.
- The integration with Odoo stock management.
- The access rights for sellers, mechanics and managers.

The objective is to develop a maintainable custom module that integrates with Odoo Community without unnecessarily duplicating standard functionality.
