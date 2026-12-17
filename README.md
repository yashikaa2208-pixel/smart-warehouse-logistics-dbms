# Smart Warehouse & Logistics Management System

**Course:** Database Management Systems (Project Phases 1–4)  
**Student Name:** Yashika  
**Roll Number:** 2510993665  
**Section:** G8  

## Overview

**Problem:**  
Manual warehouse and logistics tracking often causes stockouts, negative inventory, stale order totals, overloaded delivery vehicles, and double-booked drivers across disconnected supplier, storage, order, and delivery records.

**Solution:**  
This project models the end-to-end flow from supplier replenishment to last-mile delivery (`Supplier → Warehouse → Inventory → Order → Shipment → Vehicle & Driver → Customer`) in a normalized **MySQL 8.0** relational database. Built across four phases—Case Study, ER Modelling, BCNF Normalization, and Applied Stored Programs—it enforces 24 business rules directly inside the database layer.

**Key Features:**  
- **Normalized Schema:** 13 ER entities and 13 relationships mapped into 15 BCNF tables with primary, foreign, `UNIQUE`, and `CHECK` constraints.
- **Automated Stored Programs:** 8 MySQL programs (2 cursors, 2 procedures, 2 functions, 2 triggers) automating order placement, stock updates, reorder alerts, and capacity-checked dispatch.
- **Audit & Integrity:** Atomic transactions, `FOR UPDATE` row locking, and 3 supporting tables (`REORDER_ALERT`, `ORDER_TOTAL_AUDIT`, `DELIVERY_AUDIT`).

## Repository Contents

| File | Description |
| --- | --- |
| [`smart_warehouse_logistics.sql`](smart_warehouse_logistics.sql) | Combined MySQL 8.0 script (Phase 3 DDL + sample data + JOIN queries, and Phase 4 tables, functions, triggers, cursors, and procedures) |
| [`Smart_Warehouse_Logistics_DBMS_Project.pptx`](Smart_Warehouse_Logistics_DBMS_Project.pptx) | 20-slide PowerPoint presentation covering Phases 1–4 |
| [`generate_diagrams.py`](generate_diagrams.py) | Script generating custom ER, 15-table schema, and Phase 4 architecture diagrams |
| [`build_ppt.py`](build_ppt.py) | Python script (`python-pptx`) used to generate the presentation deck |
| `diagrams/` | High-resolution ER, relational schema, and stored-program architecture diagrams |

## Running the SQL Script (MySQL 8.0+)

```sql
SOURCE smart_warehouse_logistics.sql;
```

The script executes in strict dependency order:
1. Creates the `warehouse_logistics` database and 15 BCNF tables (`SUPPLIER` through `DELIVERY`)
2. Inserts Phase 3 sample records
3. Creates Phase 4 audit/alert tables (`REORDER_ALERT`, `ORDER_TOTAL_AUDIT`, `DELIVERY_AUDIT`) and seed rows
4. Creates user-defined functions (`fn_suggested_reorder_qty`, `fn_order_total`)
5. Creates triggers (`trg_inventory_txn_after_insert`, `trg_delivery_before_update`)
6. Creates cursor procedures (`sp_cursor_reorder_alerts`, `sp_cursor_reconcile_order_totals`)
7. Creates stored procedures (`sp_place_order`, `sp_dispatch_shipment`)
8. Runs the Phase 3 analytical `JOIN` queries (interactive Phase 4 test calls are included at the bottom)
