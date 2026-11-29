# MCD – Conceptual Data Model

## 1. Purpose

The Conceptual Data Model (MCD) describes the main business entities of the bicycle retail company and the relationships between them.

It focuses on business concepts and rules rather than database implementation details.

The model covers the main processes identified during the requirements analysis: company organization, inventory, purchasing, sales, bicycle rentals and maintenance.

## 2. Main Entities

| Entity | Description |
|---|---|
| COMPANY | The company operating the 10 stores |
| STORE | A physical retail store |
| STOCK LOCATION | A warehouse or store stock location |
| EMPLOYEE | An employee working for the company |
| PARTNER | A customer or supplier |
| PRODUCT | A bicycle model, spare part or accessory |
| BICYCLE | An individual physical bicycle identified by a serial number |
| STOCK MOVEMENT | A movement of stock between locations |
| PURCHASE ORDER | An order placed with a supplier |
| PURCHASE LINE | A product and quantity included in a purchase |
| SALE | A customer transaction |
| SALE LINE | A product included in a sale |
| RENTAL | A reservation and rental of a specific bicycle |
| RENTAL INSPECTION | A condition check before or after a rental |
| MAINTENANCE | A repair or maintenance operation |

## 3. Conceptual Relationships

The following relationships describe the expected business rules:

| Relationship | Cardinality | Explanation |
|---|---|---|
| COMPANY – STORE | 1 to N | One company operates several stores |
| COMPANY – STOCK LOCATION | 1 to N | The company manages several stock locations |
| STORE – EMPLOYEE | 1 to N | A store can have several assigned employees |
| PARTNER – SALE | 1 to N | A customer can make several sales |
| PARTNER – RENTAL | 1 to N | A customer can make several rentals |
| PRODUCT – BICYCLE | 1 to N | One product model can correspond to several physical bicycles |
| STOCK LOCATION – BICYCLE | 1 to N | A location can contain several bicycles |
| BICYCLE – STOCK MOVEMENT | 1 to N | A bicycle can have several recorded movements |
| PARTNER – PURCHASE ORDER | 1 to N | A supplier can receive several purchase orders |
| PURCHASE ORDER – PURCHASE LINE | 1 to N | A purchase order contains one or more lines |
| SALE – SALE LINE | 1 to N | A sale contains one or more lines |
| BICYCLE – RENTAL | 1 to N | A bicycle can be rented several times over its lifecycle |
| RENTAL – RENTAL INSPECTION | 1 to N | A rental can have departure and return inspections |
| BICYCLE – MAINTENANCE | 1 to N | A bicycle can have several maintenance operations |
| EMPLOYEE – MAINTENANCE | 1 to N | An employee can perform several maintenance operations |

## 4. Important Business Rules

### Bicycle identification

Every physical bicycle must have a unique serial number.

A product model and an individual bicycle are different concepts. For example, several bicycles can belong to the same product model, but each bicycle has its own serial number and operational status.

### Bicycle lifecycle

A bicycle can move through different operational states:

- Available for sale
- Available for rental
- Reserved
- Currently rented
- Under inspection
- Under maintenance
- Unavailable
- Sold

The exact status transitions must be defined during the detailed design.

### Rental inspections

A bicycle must be inspected after a rental before it can become available again.

If the bicycle requires maintenance, it must remain unavailable until the maintenance operation is completed and validated.

### Stock management

The company has one central warehouse and 10 physical stores.

Bicycles are received through the central warehouse before being transferred to stores. Stock must be visible globally while remaining traceable by location.

### VIP customers

A customer becomes a VIP when their confirmed purchases exceed €3,000.

VIP customers receive a 1% discount according to the business requirement.

The purchase total should be calculated from relevant completed sales rather than manually entered.

### Sales and rentals

A physical bicycle cannot be sold while it is reserved or rented.

A bicycle assigned to rental operations must not be available for sale at the same time.

## 5. Modelling Considerations

This MCD is a first conceptual proposal based on the information collected during the client discussions.

Some implementation details still need validation, particularly:

- Whether every product category requires individual serial-number tracking.
- Whether a rental reservation can include more than one bicycle.
- Whether inspections require a detailed checklist of bicycle components.
- How stock transfers and bicycle status changes should be validated.
- How VIP purchases and discounts should be calculated.

The conceptual model will be refined before the final logical and physical database design.
