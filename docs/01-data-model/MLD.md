# MLD – Logical Data Model

## 1. Purpose

The Logical Data Model (MLD) translates the conceptual entities into relational tables.

It identifies:

- Primary Keys (PK)
- Foreign Keys (FK)
- Attributes
- Unique constraints
- Relationships between tables

The model is designed around the company's core business processes and can later be mapped to Odoo's standard data models and custom modules.

## 2. Relational Schema

### 2.1 Company and Organization

```sql
COMPANY(
    company_id PK,
    name
)

STORE(
    store_id PK,
    company_id FK -> COMPANY.company_id,
    name,
    address
)

STOCK_LOCATION(
    location_id PK,
    company_id FK -> COMPANY.company_id,
    store_id FK -> STORE.store_id NULL,
    name,
    location_type
)

EMPLOYEE(
    employee_id PK,
    company_id FK -> COMPANY.company_id,
    store_id FK -> STORE.store_id NULL,
    name,
    email,
    role
)
```

`location_type` distinguishes the central warehouse from store locations.

The central warehouse does not need to be represented as a physical store. A stock location can be associated with a store or represent the central warehouse.

### 2.2 Customers and Suppliers

```sql
PARTNER(
    partner_id PK,
    name,
    partner_type,
    vat_number,
    email,
    phone,
    total_confirmed_purchases,
    vip_status
)
```

`partner_type` identifies whether the partner is an individual customer, a business customer, a supplier, or a combination of these roles.

`vip_status` is determined by the business rule: confirmed purchases above €3,000 give the customer VIP status and a 1% discount.

The total purchase amount should be derived from the relevant completed sales.

### 2.3 Products and Individual Bicycles

```sql
PRODUCT(
    product_id PK,
    name,
    category,
    product_type,
    description
)

BICYCLE(
    bicycle_id PK,
    product_id FK -> PRODUCT.product_id,
    location_id FK -> STOCK_LOCATION.location_id,
    serial_number UNIQUE,
    condition,
    lifecycle_status
)
```

**Important distinction:**

- `PRODUCT` represents the catalogue item or bicycle model.
- `BICYCLE` represents an individual physical bicycle.

For example, one product model can have several physical bicycles, each with a different serial number.

The `condition` attribute can describe the bicycle's condition, particularly for second-hand bicycles.

The `lifecycle_status` attribute represents its operational state, such as available, reserved, rented, under maintenance or sold.

### 2.4 Inventory and Stock Movements

```sql
STOCK_MOVEMENT(
    movement_id PK,
    bicycle_id FK -> BICYCLE.bicycle_id,
    source_location_id FK -> STOCK_LOCATION.location_id,
    destination_location_id FK -> STOCK_LOCATION.location_id,
    movement_date,
    status
)
```

This table records the movement of an individual bicycle between the central warehouse and the stores.

The source and destination locations must be different.

For products that are not individually tracked as bicycles, Odoo's standard inventory management must also manage quantities and stock movements.

### 2.5 Purchasing

```sql
PURCHASE_ORDER(
    purchase_id PK,
    supplier_id FK -> PARTNER.partner_id,
    order_date,
    status
)

PURCHASE_LINE(
    purchase_line_id PK,
    purchase_id FK -> PURCHASE_ORDER.purchase_id,
    product_id FK -> PRODUCT.product_id,
    quantity,
    unit_price
)
```

A supplier can receive several purchase orders. Each purchase order contains one or more purchase lines.

### 2.6 Sales

```sql
SALE(
    sale_id PK,
    customer_id FK -> PARTNER.partner_id,
    store_id FK -> STORE.store_id NULL,
    sale_date,
    sale_channel,
    status
)

SALE_LINE(
    sale_line_id PK,
    sale_id FK -> SALE.sale_id,
    product_id FK -> PRODUCT.product_id,
    bicycle_id FK -> BICYCLE.bicycle_id NULL,
    quantity,
    unit_price
)
```

`sale_channel` distinguishes the sales channel, such as in-store, e-commerce or B2B.

`bicycle_id` is optional because not every product requires individual bicycle identification. When a physical bicycle is sold, this field can identify the exact unit.

### 2.7 Bicycle Rental

```sql
RENTAL(
    rental_id PK,
    customer_id FK -> PARTNER.partner_id,
    store_id FK -> STORE.store_id,
    bicycle_id FK -> BICYCLE.bicycle_id,
    start_date,
    end_date,
    deposit_amount,
    rental_status
)

RENTAL_INSPECTION(
    inspection_id PK,
    rental_id FK -> RENTAL.rental_id,
    employee_id FK -> EMPLOYEE.employee_id,
    inspection_type,
    inspection_date,
    condition,
    comments
)
```

`inspection_type` identifies the inspection as a departure inspection or a return inspection.

The rental references a specific bicycle, not only a product model.

A rental must not make a bicycle available for sale or another overlapping rental.

### 2.8 Workshop and Maintenance

```sql
MAINTENANCE(
    maintenance_id PK,
    bicycle_id FK -> BICYCLE.bicycle_id,
    employee_id FK -> EMPLOYEE.employee_id,
    start_date,
    end_date,
    description,
    status
)
```

This table records maintenance operations performed by mechanics or technicians.

A bicycle requiring maintenance must not become available for rental until the operation has been completed and validated.

## 3. Main Referential Constraints

| Foreign Key | References |
|---|---|
| STORE.company_id | COMPANY.company_id |
| STOCK_LOCATION.company_id | COMPANY.company_id |
| STOCK_LOCATION.store_id | STORE.store_id |
| EMPLOYEE.company_id | COMPANY.company_id |
| EMPLOYEE.store_id | STORE.store_id |
| BICYCLE.product_id | PRODUCT.product_id |
| BICYCLE.location_id | STOCK_LOCATION.location_id |
| STOCK_MOVEMENT.bicycle_id | BICYCLE.bicycle_id |
| STOCK_MOVEMENT.source_location_id | STOCK_LOCATION.location_id |
| STOCK_MOVEMENT.destination_location_id | STOCK_LOCATION.location_id |
| PURCHASE_ORDER.supplier_id | PARTNER.partner_id |
| PURCHASE_LINE.purchase_id | PURCHASE_ORDER.purchase_id |
| PURCHASE_LINE.product_id | PRODUCT.product_id |
| SALE.customer_id | PARTNER.partner_id |
| SALE.store_id | STORE.store_id |
| SALE_LINE.sale_id | SALE.sale_id |
| SALE_LINE.product_id | PRODUCT.product_id |
| SALE_LINE.bicycle_id | BICYCLE.bicycle_id |
| RENTAL.customer_id | PARTNER.partner_id |
| RENTAL.store_id | STORE.store_id |
| RENTAL.bicycle_id | BICYCLE.bicycle_id |
| RENTAL_INSPECTION.rental_id | RENTAL.rental_id |
| RENTAL_INSPECTION.employee_id | EMPLOYEE.employee_id |
| MAINTENANCE.bicycle_id | BICYCLE.bicycle_id |
| MAINTENANCE.employee_id | EMPLOYEE.employee_id |

## 4. Integrity Rules

The relational model must support the following constraints:

1. Each bicycle must have a unique serial number.
2. Each bicycle must reference an existing product.
3. Each bicycle must have a valid stock location.
4. A bicycle cannot have overlapping active rental reservations.
5. A bicycle cannot be sold while it is reserved, rented or under maintenance.
6. A bicycle must pass its return inspection before becoming available again.
7. A stock movement must reference valid source and destination locations.
8. VIP status must follow the €3,000 confirmed-purchase threshold.
9. Only authorized employees can access sensitive business information.

Some of these rules require application-level validation and transaction management; they cannot all be guaranteed by simple foreign keys.

## 5. Relationship with Odoo

This relational schema represents the business logic. It is not intended to recreate all Odoo database tables.

The implementation should reuse Odoo's existing models wherever possible.

| Business Entity | Possible Odoo Model |
|---|---|
| Company | `res.company` |
| Store / Stock Location | `stock.warehouse`, `stock.location` |
| Employee | `hr.employee` |
| Customer / Supplier | `res.partner` |
| Product | `product.template`, `product.product` |
| Bicycle | Custom model or serial-tracked stock lot |
| Stock Movement | `stock.move` |
| Purchase Order | `purchase.order` |
| Purchase Line | `purchase.order.line` |
| Sale | `sale.order` |
| Sale Line | `sale.order.line` |
| Invoice | `account.move` |
| Rental | Custom `bike.rental` model |
| Rental Inspection | Custom inspection model |
| Maintenance | `maintenance.request` |

The exact mapping must be validated against the installed Odoo Community version and selected applications.

## 6. Limitations and Further Design

This MLD is a logical starting point. Before implementation, the team must validate:

- The exact Odoo models to reuse or extend.
- The relationship between bicycles, serial numbers and stock lots.
- The rules preventing overlapping rentals and sales.
- The inspection checklist and maintenance validation process.
- The calculation of VIP purchases and discounts.
- The treatment of accessories and products that are not individual bicycles.

The physical database structure will ultimately be determined by Odoo's ORM and the custom modules.
