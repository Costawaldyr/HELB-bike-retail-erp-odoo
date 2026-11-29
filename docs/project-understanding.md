# Project Understanding – Bike Retail ERP

## 1. Project Overview

The project consists of designing and implementing an ERP solution for a bicycle retail company operating ten stores under a single legal entity.

The company wants to centralize its business operations using **Odoo Community Edition**.

The ERP system should support the company's main activities, including:

- In-store sales
- B2B sales
- E-commerce
- Bicycle rentals
- Inventory and warehouse management
- Workshop and bicycle maintenance
- Customer relationship management
- Accounting and human resources

The project aims to improve operational efficiency, data centralization and communication between the company's different departments.

## 2. Company Organization

According to the requirements collected during the client discussions, the company has the following structure:

| Element | Description |
|---|---|
| Legal structure | One company |
| Physical stores | 10 stores |
| Central warehouse | 1 central warehouse |
| Total employees | Approximately 300 |
| ERP users | Approximately 300 employees |

### Employee Distribution

| Department | Estimated Users |
|---|---:|
| Sales representatives | 200 |
| Accountants | 10 |
| Human Resources | 1 |
| Mechanics and technicians | Approximately 89 |
| **Total** | **Approximately 300** |

The central warehouse receives bicycle deliveries and distributes stock to the different stores.

All stores belong to the same company and must be able to work with centralized inventory information.

## 3. Business Activities

The company operates through four main business channels.

| Business Activity | Share of Revenue |
|---|---:|
| In-store sales | 40% |
| B2B sales | 35% |
| E-commerce | 20% |
| Bicycle rentals | 5% |

These percentages describe the current business distribution provided during the client discussions. They are not project targets.

### 3.1 In-Store Sales

Physical stores sell bicycles, accessories and spare parts.

The sales team needs to:

- Process sales through the Point of Sale (POS).
- Create quotations.
- Identify individual bicycles using their serial numbers.
- Access relevant stock information.
- Identify VIP customers and apply the corresponding discount.

### 3.2 B2B Sales

The company also sells products to professional customers.

The B2B activity requires:

- Management of business customers.
- Support for customers located abroad.
- Appropriate tax treatment for international transactions.
- A separate stock allocation or stock management approach.
- Access to a product catalogue that may differ from the consumer catalogue.

### 3.3 E-commerce

The company wants to sell selected products through its website.

Expected functionalities include:

- A selected online product catalogue.
- Home delivery or store pickup.
- Different pricing depending on the delivery method.
- Website-specific promotions.
- Suggested accessories related to purchased bicycles.

The online catalogue does not necessarily include every product available in physical stores.

### 3.4 Bicycle Rentals

Rental management is an important priority of the project.

The current process relies on an existing rental solution and spreadsheets.

The expected system should allow employees to:

- Select a specific bicycle for a rental.
- Check its availability.
- Manage rental reservations and periods.
- Prevent a rental bicycle from being sold.
- Record the bicycle's condition after its return.
- Validate the inspection before making the bicycle available again.

The company currently uses Odoo Community Edition. The required rental functionality must therefore be evaluated and developed if it is not available in the Community edition.

## 4. Inventory and Bicycle Management

The company needs centralized visibility over its bicycle inventory.

### 4.1 Bicycle Identification

Each physical bicycle must have a unique serial number.

The system must distinguish between:

- A product model in the catalogue.
- An individual physical bicycle.
- Accessories and spare parts.

For second-hand bicycles, the company also wants to record the bicycle's condition and related documentation.

### 4.2 Stock Organization

The stock organization is based on a central warehouse and ten stores.

The expected flow is:

1. Suppliers deliver bicycles to the central warehouse.
2. The central warehouse receives and records the bicycles.
3. Stores request bicycles from the central warehouse.
4. Stock transfers are recorded.
5. The company can consult its global inventory and stock by location.

The client also wants flexibility to transfer bicycles between rental and sales categories. However, the business rules must prevent a bicycle from being rented while it is classified as available for sale, and vice versa.

## 5. Customer Management

The company wants to improve customer identification and customer relationship management.

### 5.1 VIP Customers

A customer should automatically become a VIP when their confirmed purchases exceed €3,000.

VIP customers receive a 1% discount.

The precise calculation rules, including the treatment of returns and taxes, still need to be confirmed.

### 5.2 Customer Information

The company currently handles some customer information using paper records.

The new system should centralize customer information and control access to sensitive data.

### 5.3 CRM and Events

Stores organize events and want to:

- Register event participants.
- Contact participants after events.
- Use customer information for promotional activities.
- Consult statistics about events and customer interactions.

## 6. Workshop and Maintenance

Mechanics and technicians are responsible for bicycle maintenance.

The system should allow them to:

- Consult bicycles requiring maintenance.
- Record maintenance operations.
- Track maintenance periods.
- Update bicycle condition.
- Validate that a bicycle can return to circulation.

A bicycle undergoing maintenance must not be available for rental or sale.

## 7. User Roles and Access Rights

The company has several categories of users.

| User Role | Main Responsibilities |
|---|---|
| Salesperson | POS, quotations, sales and rentals |
| Mechanic / Technician | Bicycle maintenance and inspections |
| Accountant | Accounting operations and financial information |
| HR Manager | Human resources management |
| Director | Management access, including HR and company-wide information |

Access to sensitive information must be restricted.

Examples include:

- Purchase prices.
- Accounting information.
- Customer personal information.
- Employee information.
- Sales information belonging to other employees.

The exact access rights must be defined during the security design phase.

## 8. Current Situation and Identified Problems

The discussions with the client highlighted several areas for improvement.

| Current Situation | Expected Improvement |
|---|---|
| Rental management uses an older system and spreadsheets. | Centralized rental management in Odoo. |
| Customer information is partly handled using paper records. | Centralized customer information. |
| Several stores manage physical stock. | Global inventory visibility and stock transfers. |
| Bicycle availability depends on its operational status. | Reliable availability tracking. |
| Maintenance and rental processes must be coordinated. | Better integration between rentals, inspections and maintenance. |
| Customer events need follow-up. | Improved CRM and event tracking. |

## 9. Technical and Business Constraints

The project must respect the following constraints:

- The ERP solution must use Odoo Community Edition.
- Odoo Enterprise features cannot be assumed to be available.
- Custom modules may be required.
- The system must support ten stores under one company.
- The central warehouse must remain the main receiving point for bicycle deliveries.
- The solution must support approximately 300 employees.
- Configuration should remain flexible and avoid unnecessary hardcoded business values.
- The project should start with a Minimum Viable Product (MVP).

## 10. Project Priorities

Based on the client discussions, bicycle rental management is the first major custom development priority.

Other important areas include:

1. Centralized inventory and bicycle traceability.
2. Sales and Point of Sale operations.
3. Customer and VIP management.
4. Workshop and maintenance management.
5. B2B and e-commerce operations.
6. CRM and event management.
7. Accounting and HR integration.

These priorities must be confirmed with the client and the project supervisor.

## 11. Conclusion

The company needs an integrated ERP solution capable of connecting its ten stores, central warehouse and different business departments.

The objective is not simply to install an ERP system, but to adapt Odoo Community Edition to the company's actual business processes.

The first development priority is to establish a reliable bicycle rental process, integrated with inventory, inspections and maintenance.

This understanding will be used as the foundation for defining the project scope, business architecture, data model and implementation strategy.
