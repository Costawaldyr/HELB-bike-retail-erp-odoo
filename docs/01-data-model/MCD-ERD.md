# MCD – Entity-Relationship Diagram (ERD)

## 1. Overview

This document presents the Entity-Relationship Model of the Bike Retail ERP project.

The objective is to represent the company's main business data, the relationships between entities and the information required to support its operations.

The model is divided into five business domains:

1. Company and Organization
2. Products and Inventory
3. Sales and Purchasing
4. Bicycle Rental and Maintenance
5. Accounting and Payments

Each entity is represented as a database-style structure containing its main attributes.

- **PK:** Primary Key
- **FK:** Foreign Key
- **UK:** Unique Key

The diagrams represent the proposed business data structure. They are not a direct copy of Odoo's internal database tables.

---

# 2. Company and Organization

This domain represents the company's organizational structure.

The company operates ten physical stores and one central warehouse. Employees are assigned to the company and may be associated with a store.

## Entity-Relationship Diagram

```mermaid
erDiagram
    COMPANY ||--o{ STORE : operates
    COMPANY ||--o{ WAREHOUSE : owns
    COMPANY ||--o{ EMPLOYEE : employs
    STORE ||--o{ EMPLOYEE : assigns

    COMPANY {
        int company_id PK
        string name
        string vat_number
    }

    STORE {
        int store_id PK
        int company_id FK
        string name
        string address
        string phone
        boolean active
    }

    WAREHOUSE {
        int warehouse_id PK
        int company_id FK
        string name
        string address
        string warehouse_type
    }

    EMPLOYEE {
        int employee_id PK
        int company_id FK
        int store_id FK
        string name
        string email UK
        string role
        boolean active
    }
```

## Entity Descriptions

| Entity | Purpose |
|---|---|
| COMPANY | Represents the legal company operating the business. |
| STORE | Represents one of the ten physical stores. |
| WAREHOUSE | Represents the central warehouse receiving bicycles and distributing them to stores. |
| EMPLOYEE | Represents sellers, mechanics, accountants and managers. |

## Business Rules

- One company can operate several stores.
- One company can manage several warehouses.
- Every employee belongs to the company.
- An employee may be assigned to a physical store.
- The central warehouse is responsible for receiving incoming bicycle deliveries.

---

# 3. Products and Inventory

This domain manages the product catalogue, individual bicycles and stock movements.

An important distinction must be made between a product model and an individual bicycle.

For example, the company can sell several bicycles of the same model. Each physical bicycle must have its own serial number.

## Entity-Relationship Diagram

```mermaid
erDiagram
    PRODUCT_CATEGORY ||--o{ PRODUCT : categorizes
    PRODUCT ||--o{ BICYCLE : identifies
    WAREHOUSE ||--o{ STOCK_LOCATION : contains
    STORE ||--o{ STOCK_LOCATION : contains
    STOCK_LOCATION ||--o{ BICYCLE : stores

    BICYCLE ||--o{ STOCK_MOVEMENT : moved
    STOCK_LOCATION ||--o{ STOCK_MOVEMENT : source
    STOCK_LOCATION ||--o{ STOCK_MOVEMENT : destination

    PRODUCT_CATEGORY {
        int category_id PK
        string name
        string description
    }

    PRODUCT {
        int product_id PK
        int category_id FK
        string name
        string description
        string product_type
        decimal sale_price
        boolean active
    }

    BICYCLE {
        int bicycle_id PK
        int product_id FK
        int location_id FK
        string serial_number UK
        string condition
        string lifecycle_status
        boolean second_hand
    }

    STOCK_LOCATION {
        int location_id PK
        int warehouse_id FK
        int store_id FK
        string name
        string location_type
    }

    STOCK_MOVEMENT {
        int movement_id PK
        int bicycle_id FK
        int source_location_id FK
        int destination_location_id FK
        datetime movement_date
        string status
    }
```

## Entity Descriptions

| Entity | Purpose |
|---|---|
| PRODUCT_CATEGORY | Groups products into categories. |
| PRODUCT | Represents a bicycle model, accessory or spare part. |
| BICYCLE | Represents an individual physical bicycle. |
| STOCK_LOCATION | Represents a stock location within a warehouse or store. |
| STOCK_MOVEMENT | Records the movement of an individual bicycle between locations. |

## Business Rules

- Each bicycle has a unique serial number.
- Several bicycles can belong to the same product model.
- A bicycle must have a current stock location.
- The central warehouse distributes bicycles to stores.
- Stock movements must record their source and destination.
- Second-hand bicycles must have their condition recorded.
- Accessories and spare parts can be managed as products without individual bicycle serial numbers.

---

# 4. Sales and Purchasing

This domain manages customer orders, sales transactions and supplier purchases.

The company operates through three main sales channels:

- In-store sales
- E-commerce
- B2B sales

Purchasing is centralized through the company's suppliers and the central warehouse.

## Entity-Relationship Diagram

```mermaid
erDiagram
    PARTNER ||--o{ SALE : places
    STORE ||--o{ SALE : processes
    SALE ||--|{ SALE_LINE : contains
    PRODUCT ||--o{ SALE_LINE : sold_as
    BICYCLE o|--o| SALE_LINE : identifies

    PARTNER ||--o{ PURCHASE_ORDER : supplies
    PURCHASE_ORDER ||--|{ PURCHASE_LINE : contains
    PRODUCT ||--o{ PURCHASE_LINE : ordered_as

    PARTNER {
        int partner_id PK
        string name
        string partner_type
        string vat_number
        string email
        string phone
        decimal total_purchases
        boolean vip_status
    }

    SALE {
        int sale_id PK
        int customer_id FK
        int store_id FK
        datetime sale_date
        string sale_channel
        string status
        decimal total_amount
    }

    SALE_LINE {
        int sale_line_id PK
        int sale_id FK
        int product_id FK
        int bicycle_id FK
        decimal quantity
        decimal unit_price
        decimal discount
        decimal subtotal
    }

    PURCHASE_ORDER {
        int purchase_id PK
        int supplier_id FK
        datetime order_date
        string status
        decimal total_amount
    }

    PURCHASE_LINE {
        int purchase_line_id PK
        int purchase_id FK
        int product_id FK
        decimal quantity
        decimal unit_price
        decimal subtotal
    }
```

## Entity Descriptions

| Entity | Purpose |
|---|---|
| PARTNER | Represents a customer or supplier. |
| SALE | Represents a sales transaction. |
| SALE_LINE | Represents an individual product included in a sale. |
| PURCHASE_ORDER | Represents an order placed with a supplier. |
| PURCHASE_LINE | Represents an individual product included in a purchase order. |

## Business Rules

- A customer can place several sales.
- A sale can contain several products.
- A sale can be associated with a physical store or another sales channel.
- A bicycle sold individually can be identified by its serial number.
- A supplier can receive several purchase orders.
- Purchase orders contain one or more purchase lines.
- VIP customers are customers whose confirmed purchases exceed €3,000.
- VIP customers receive a 1% discount according to the agreed business rules.
- B2B customers may be located abroad and require specific tax treatment.

---

# 5. Bicycle Rental and Maintenance

This domain represents the main custom development priority of the project.

It manages reservations for specific bicycles, rental periods, bicycle inspections and maintenance operations.

## Entity-Relationship Diagram

```mermaid
erDiagram
    PARTNER ||--o{ RENTAL : books
    STORE ||--o{ RENTAL : manages
    BICYCLE ||--o{ RENTAL : assigned_to

    RENTAL ||--|{ RENTAL_INSPECTION : requires
    EMPLOYEE ||--o{ RENTAL_INSPECTION : performs

    BICYCLE ||--o{ MAINTENANCE : receives
    EMPLOYEE ||--o{ MAINTENANCE : performs

    RENTAL {
        int rental_id PK
        int customer_id FK
        int store_id FK
        int bicycle_id FK
        datetime start_date
        datetime end_date
        decimal deposit_amount
        decimal rental_price
        string rental_status
    }

    RENTAL_INSPECTION {
        int inspection_id PK
        int rental_id FK
        int employee_id FK
        string inspection_type
        datetime inspection_date
        string bicycle_condition
        string comments
        boolean validated
    }

    MAINTENANCE {
        int maintenance_id PK
        int bicycle_id FK
        int employee_id FK
        datetime start_date
        datetime end_date
        string description
        string status
    }
```

## Entity Descriptions

| Entity | Purpose |
|---|---|
| RENTAL | Represents a reservation and rental of a specific bicycle. |
| RENTAL_INSPECTION | Records the bicycle condition before and after a rental. |
| MAINTENANCE | Records repairs and maintenance performed by technicians. |

## Business Rules

### Rental Management

- A customer can make several reservations.
- Each rental is associated with one specific bicycle.
- A bicycle cannot have overlapping active rental reservations.
- A bicycle reserved or rented cannot be sold.
- The rental period must have valid start and end dates.

### Bicycle Inspection

- A departure inspection must be performed before the bicycle is handed over.
- A return inspection is mandatory after the rental.
- The return inspection must be validated before the bicycle can become available again.
- If damage is identified, the bicycle may require maintenance.

### Maintenance

- A bicycle under maintenance cannot be rented or sold.
- Every maintenance operation must identify the responsible employee.
- A bicycle becomes available again only after maintenance is completed and its return to service is validated.

---

# 6. Accounting and Payments

This domain represents customer and supplier invoices, payments and financial transactions.

It supports the company's accounting operations and financial reporting.

## Entity-Relationship Diagram

```mermaid
erDiagram
    PARTNER ||--o{ INVOICE : receives
    SALE o|--o{ INVOICE : generates
    PURCHASE_ORDER o|--o{ INVOICE : generates

    INVOICE ||--o{ PAYMENT : settled_by

    INVOICE {
        int invoice_id PK
        int partner_id FK
        int sale_id FK
        int purchase_id FK
        date invoice_date
        date due_date
        decimal total_amount
        decimal tax_amount
        string invoice_type
        string status
    }

    PAYMENT {
        int payment_id PK
        int invoice_id FK
        date payment_date
        decimal amount
        string payment_reference
        string payment_method
        string status
    }
```

## Entity Descriptions

| Entity | Purpose |
|---|---|
| INVOICE | Represents a customer or supplier invoice. |
| PAYMENT | Records payments associated with invoices. |

## Business Rules

- An invoice belongs to a customer or supplier.
- A customer invoice may be generated from a sale.
- A supplier invoice may be associated with a purchase.
- An invoice can be paid through one or several payments.
- An invoice can remain partially paid.
- Payments must be reconciled with the corresponding accounting entries.

---

# 7. Global Business Rules

The following rules apply across multiple business domains:

| ID | Business Rule |
|---|---|
| BR-01 | The company operates ten physical stores under one legal company. |
| BR-02 | The central warehouse receives bicycles before distributing them to stores. |
| BR-03 | Each individual bicycle has a unique serial number. |
| BR-04 | A bicycle cannot be sold and rented at the same time. |
| BR-05 | A bicycle must pass a return inspection after each rental. |
| BR-06 | A bicycle requiring maintenance must remain unavailable. |
| BR-07 | VIP status is granted when confirmed purchases exceed €3,000. |
| BR-08 | VIP customers receive a 1% discount. |
| BR-09 | Access to financial and customer information depends on employee permissions. |
| BR-10 | B2B transactions must support the relevant tax rules for international customers. |

---

# 8. Modelling Assumptions and Limitations

This ERD is a proposed conceptual model based on the client requirements collected during the project analysis.

The following points require further validation:

- Whether a rental reservation can contain multiple bicycles.
- Whether stock tracking must use individual bicycle records or standard Odoo stock lots.
- Whether all products require serial-number tracking.
- Whether a sale can be split between several payments.
- Whether an invoice can cover multiple sales or purchase orders.
- The detailed structure of bicycle inspection checklists.
- The exact integration with Odoo's accounting and inventory applications.

The model will be refined during the logical data modelling and GAP analysis phases.

## 9. Relationship with Odoo Community

The proposed entities must be mapped to Odoo's existing models whenever possible.

Examples:

| Business Entity | Possible Odoo Model |
|---|---|
| Company | `res.company` |
| Store / Warehouse | `stock.warehouse` |
| Stock Location | `stock.location` |
| Employee | `hr.employee` |
| Customer / Supplier | `res.partner` |
| Product | `product.template`, `product.product` |
| Bicycle | Serial-tracked stock product or custom extension |
| Stock Movement | `stock.move` |
| Sale | `sale.order` |
| Sale Line | `sale.order.line` |
| Purchase Order | `purchase.order` |
| Purchase Line | `purchase.order.line` |
| Invoice | `account.move` |
| Payment | `account.payment` |
| Rental | Custom model |
| Rental Inspection | Custom model |
| Maintenance | `maintenance.request` |

The final implementation must reuse Odoo Community functionality and introduce custom models only when required by the business requirements.
