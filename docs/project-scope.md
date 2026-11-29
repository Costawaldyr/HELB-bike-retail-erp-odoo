# Project Scope – Bike Retail ERP

## 1. Purpose

This document defines the scope of the Bike Retail ERP project.

It identifies the business areas, functionalities and technical components that the development team intends to configure, develop and deliver using Odoo Community Edition.

The project follows an MVP-first approach.

The objective is to deliver a functional first version before considering additional improvements.

## 2. Project Objectives

The main objectives are:

- Centralize business operations in one ERP system.
- Connect the ten physical stores and the central warehouse.
- Improve bicycle stock tracking and traceability.
- Develop a dedicated bicycle rental management solution.
- Improve coordination between rentals, inspections and maintenance.
- Manage customers, suppliers and VIP benefits.
- Support in-store, B2B and online sales.
- Control access to sensitive business information.
- Provide useful operational and management reports.

## 3. Functional Scope

The project is divided into the following functional domains.

| Domain | Main Functionalities | Priority |
|---|---|---|
| Rental Management | Reservations, bicycle selection, availability and returns | Critical |
| Inventory | Central warehouse, stores, serial numbers and transfers | High |
| Sales & POS | In-store sales, quotations and customer transactions | High |
| Customer Management | Customer records, VIP status and discounts | High |
| Workshop | Inspections, repairs and maintenance | High |
| B2B Sales | Professional customers and international tax requirements | Medium |
| E-commerce | Online catalogue, delivery and store pickup | Medium |
| CRM & Events | Event participants, follow-ups and statistics | Medium |
| Accounting | Invoices, payments and financial reporting | High |
| Human Resources | Employee information and access management | Medium |

Priorities are proposed for planning purposes and must be validated with the client.

## 4. MVP – Minimum Viable Product

The MVP focuses on the essential functionalities required to operate the bicycle rental process and manage bicycle availability.

### 4.1 Rental Management

The first version should include:

- Create a rental reservation.
- Select an individual bicycle.
- Select a customer.
- Define rental start and end dates.
- Check bicycle availability.
- Prevent overlapping active reservations.
- Update bicycle status when a rental is confirmed.
- Register bicycle return.
- Require a return inspection.
- Make the bicycle available again only after validation or maintenance completion.

### 4.2 Bicycle Management

The MVP should support:

- Individual bicycle identification.
- Unique serial numbers.
- Bicycle condition tracking.
- Bicycle lifecycle status.
- Separation between rental bicycles and bicycles available for sale.
- Basic availability information.

### 4.3 Inspection and Maintenance

The MVP should include:

- Departure inspection.
- Mandatory return inspection.
- Inspection validation.
- Maintenance record creation.
- Bicycle unavailability during maintenance.
- Validation before returning the bicycle to service.

### 4.4 Basic Inventory Integration

The MVP should integrate rental operations with Odoo inventory.

It should be possible to identify where a bicycle is located and whether it is available, reserved, rented or under maintenance.

## 5. Extended Functional Scope

After the MVP, the project may include the following improvements.

### 5.1 Multi-Store Inventory

- Central warehouse management.
- Store stock management.
- Inter-store transfers.
- Global stock visibility.
- Store-level stock visibility.
- Flexible bicycle transfers between rental and sales categories.

### 5.2 Sales and Customer Management

- Point of Sale configuration.
- Quotations and sales orders.
- Customer purchase history.
- Automatic VIP eligibility.
- 1% VIP discount.
- Second-hand bicycle condition information.

### 5.3 B2B Operations

- Professional customer management.
- International customer support.
- Specific tax configurations.
- Dedicated product availability and stock rules.

### 5.4 E-commerce

- Selected online product catalogue.
- Delivery and store pickup options.
- Delivery-related pricing.
- Website promotions.
- Suggested accessories.

### 5.5 CRM and Events

- Event registration.
- Participant management.
- Customer follow-up.
- Promotional communication.
- Event statistics.

### 5.6 Reporting and Dashboards

- Bicycle rental occupancy rate.
- Rental activity statistics.
- Bicycle availability.
- Maintenance statistics.
- Stock distribution by store.
- Sales and business performance indicators.

## 6. Security and Access Control Scope

The system must provide role-based access control.

| Role | Expected Access |
|---|---|
| Salesperson | POS, quotations, sales and rentals |
| Mechanic / Technician | Inspections and maintenance |
| Accountant | Accounting and financial information |
| HR Manager | Human resources information |
| Director | Management information and authorized company-wide access |

The following information requires additional protection:

- Purchase prices.
- Accounting records.
- Customer personal data.
- Employee information.
- Other employees' sales information.

The exact access rights and restrictions must be validated before implementation.

## 7. Technical Scope

### 7.1 ERP Platform

- Odoo Community Edition.
- Python for custom business logic.
- XML for views, menus and access configuration.
- PostgreSQL as the database.
- Git and GitHub for version control and documentation.

### 7.2 Standard Odoo Applications

The team will evaluate and configure relevant Community applications, including:

- Contacts.
- Sales.
- Point of Sale.
- Inventory.
- Purchase.
- Invoicing and Accounting.
- CRM.
- Website and E-commerce.
- Employees and Maintenance, depending on Community edition availability and installed modules.

### 7.3 Custom Development

Custom modules may be required for:

- Bicycle rental and reservation management.
- Bicycle inspections.
- Rental-specific bicycle availability rules.
- Rental occupancy reporting.
- Additional business rules not covered by standard Odoo functionality.

The final list of custom modules will be determined by the GAP analysis.

## 8. Out of Scope for the Initial MVP

The following functionalities are not part of the initial MVP unless the client or project supervisor changes the priorities:

- Complete e-commerce implementation.
- Advanced CRM automation.
- Advanced marketing campaigns.
- Complete B2B customization.
- Advanced management dashboards.
- Complex HR customization.
- Advanced automated business intelligence.

These features may be considered for later versions.

This does not mean they are permanently excluded from the overall project.

## 9. Constraints and Assumptions

### Constraints

- Odoo Community Edition must be used.
- Enterprise-only features cannot be used as the basis of the solution.
- Custom development must remain compatible with the selected Odoo version.
- The solution must support ten stores and one central warehouse.
- Access rights must reflect employee responsibilities.

### Assumptions to Validate

- The final number of active ERP users.
- The exact Odoo Community applications and dependencies available.
- The detailed rental pricing and deposit rules.
- The conditions for converting a bicycle from rental use to sales use.
- The exact B2B stock management rules.
- The e-commerce product catalogue.
- The final security permissions.
- The reporting requirements.

## 10. Deliverables and Milestones

The project notes mention the following milestones:

| Milestone | Date Recorded | Purpose |
|---|---|---|
| Client meeting | 5 November 2026 | Review requirements and project understanding |
| Pre-go-live meeting | 17 December 2026 | Review the solution before final delivery |
| Production deployment examination | To be confirmed | Demonstrate the deployment and final solution |

These dates are taken from the project notes and should be updated to reflect the actual project status.

Expected documentation and technical deliverables include:

- Project understanding document.
- Project scope document.
- Top-down business architecture.
- MCD and Entity-Relationship Diagram.
- MLD.
- UML Class Diagram.
- Business process documentation.
- GAP analysis.
- Configured Odoo Community environment.
- Custom Odoo modules.
- Test documentation.
- Installation and user documentation.

## 11. Success Criteria

The project will be considered successful when:

- The main business requirements are documented.
- The MVP rental process works correctly.
- A specific bicycle can be reserved.
- The system prevents invalid bicycle availability.
- Return inspections are mandatory.
- Maintenance operations affect bicycle availability.
- The solution integrates with Odoo inventory.
- User permissions protect sensitive information.
- The team can install, configure and explain the solution using the documentation.

## 12. Scope Management

The project follows an MVP-first approach.

New requirements identified during development should be documented and evaluated.

The team should distinguish between:

- Requirements necessary for the MVP.
- Important improvements for the next version.
- Optional features that can be considered later.

Any significant change to the project scope must be discussed with the client and project supervisor.

The objective is to remain flexible while maintaining a realistic development plan.
