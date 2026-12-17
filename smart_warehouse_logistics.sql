-- ============================================================================
-- SMART WAREHOUSE & LOGISTICS MANAGEMENT SYSTEM
-- Complete MySQL 8.0 Database Script (Phases 2, 3 & 4 Combined)
-- ============================================================================
-- Student Name : Yashika
-- Roll Number  : 2510993665
-- Section      : G8
-- Domain       : Smart Warehouse & Logistics Management System
-- ============================================================================
-- Execution Order:
--   1. Database & Phase 3 Base Tables (15 BCNF relations, parent-before-child)
--   2. Phase 3 Sample Data Inserts
--   3. Phase 4 Supporting Audit/Alert Tables & Additional Seed Data
--   4. Phase 4 User-Defined Functions (fn_suggested_reorder_qty, fn_order_total)
--   5. Phase 4 Triggers (trg_inventory_txn_after_insert, trg_delivery_before_update)
--   6. Phase 4 Cursor Procedures (sp_cursor_reorder_alerts, sp_cursor_reconcile_order_totals)
--   7. Phase 4 Stored Procedures (sp_place_order, sp_dispatch_shipment)
--   8. Analytical JOIN Queries & Verification Calls
-- ============================================================================

CREATE DATABASE IF NOT EXISTS warehouse_logistics;
USE warehouse_logistics;

-- ============================================================================
-- SECTION 1: PHASE 3 BASE TABLES (15 BCNF RELATIONS)
-- ============================================================================

CREATE TABLE SUPPLIER (
    Supplier_ID INT NOT NULL,
    Supplier_Name VARCHAR(100) NOT NULL,
    Contact_Person VARCHAR(100),
    Phone VARCHAR(20),
    Email VARCHAR(100) NOT NULL,
    Address VARCHAR(200),
    CONSTRAINT pk_supplier PRIMARY KEY (Supplier_ID),
    CONSTRAINT uq_supplier_email UNIQUE (Email)
);

CREATE TABLE PRODUCT (
    Product_ID INT NOT NULL,
    Product_Name VARCHAR(100) NOT NULL,
    Category VARCHAR(50) NOT NULL,
    Unit_Price DECIMAL(10,2) NOT NULL,
    Unit_Weight DECIMAL(8,3) NOT NULL,
    Reorder_Level INT NOT NULL DEFAULT 0,
    CONSTRAINT pk_product PRIMARY KEY (Product_ID),
    CONSTRAINT uq_product_name_category UNIQUE (Product_Name, Category),
    CONSTRAINT ck_product_unit_price CHECK (Unit_Price > 0),
    CONSTRAINT ck_product_unit_weight CHECK (Unit_Weight > 0),
    CONSTRAINT ck_product_reorder_level CHECK (Reorder_Level >= 0)
);

CREATE TABLE WAREHOUSE (
    Warehouse_ID INT NOT NULL,
    Warehouse_Name VARCHAR(100) NOT NULL,
    City VARCHAR(50) NOT NULL,
    State VARCHAR(50) NOT NULL,
    Max_Storage_Capacity INT NOT NULL,
    CONSTRAINT pk_warehouse PRIMARY KEY (Warehouse_ID),
    CONSTRAINT uq_warehouse_warehouse_name UNIQUE (Warehouse_Name),
    CONSTRAINT ck_warehouse_max_storage_capacity CHECK (Max_Storage_Capacity > 0)
);

CREATE TABLE WAREHOUSE_STAFF (
    Staff_ID INT NOT NULL,
    Warehouse_ID INT NOT NULL,
    First_Name VARCHAR(50) NOT NULL,
    Last_Name VARCHAR(50),
    Designation VARCHAR(25) NOT NULL,
    Phone VARCHAR(20),
    CONSTRAINT pk_warehouse_staff PRIMARY KEY (Staff_ID),
    CONSTRAINT fk_warehouse_staff_warehouse_id FOREIGN KEY (Warehouse_ID)
        REFERENCES WAREHOUSE (Warehouse_ID)
        ON UPDATE CASCADE ON DELETE RESTRICT,
    CONSTRAINT ck_warehouse_staff_designation
        CHECK (Designation IN ('Manager', 'Inventory Clerk', 'Dispatch Coordinator'))
);

CREATE TABLE INVENTORY (
    Inventory_ID INT NOT NULL,
    Product_ID INT NOT NULL,
    Warehouse_ID INT NOT NULL,
    Quantity_On_Hand INT NOT NULL DEFAULT 0,
    Reorder_Status VARCHAR(20) NOT NULL DEFAULT 'Sufficient',
    CONSTRAINT pk_inventory PRIMARY KEY (Inventory_ID),
    CONSTRAINT uq_inventory_product_warehouse UNIQUE (Product_ID, Warehouse_ID),
    CONSTRAINT fk_inventory_product_id FOREIGN KEY (Product_ID)
        REFERENCES PRODUCT (Product_ID)
        ON UPDATE CASCADE ON DELETE RESTRICT,
    CONSTRAINT fk_inventory_warehouse_id FOREIGN KEY (Warehouse_ID)
        REFERENCES WAREHOUSE (Warehouse_ID)
        ON UPDATE CASCADE ON DELETE RESTRICT,
    CONSTRAINT ck_inventory_quantity_on_hand CHECK (Quantity_On_Hand >= 0),
    CONSTRAINT ck_inventory_reorder_status
        CHECK (Reorder_Status IN ('Sufficient', 'Reorder Required'))
);

CREATE TABLE INVENTORY_TRANSACTION (
    Inventory_ID INT NOT NULL,
    Transaction_ID INT NOT NULL,
    Transaction_Type VARCHAR(10) NOT NULL,
    Transaction_Date TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    Quantity_Changed INT NOT NULL,
    CONSTRAINT pk_inventory_transaction PRIMARY KEY (Inventory_ID, Transaction_ID),
    CONSTRAINT fk_inventory_transaction_inventory_id FOREIGN KEY (Inventory_ID)
        REFERENCES INVENTORY (Inventory_ID)
        ON UPDATE CASCADE ON DELETE CASCADE,
    CONSTRAINT ck_inventory_transaction_transaction_type
        CHECK (Transaction_Type IN ('Received', 'Ordered', 'Damaged', 'Returned')),
    CONSTRAINT ck_it_sign CHECK (
        (Transaction_Type IN ('Received', 'Returned') AND Quantity_Changed > 0)
        OR (Transaction_Type IN ('Ordered', 'Damaged') AND Quantity_Changed < 0)
    )
);

CREATE TABLE CUSTOMER (
    Customer_ID INT NOT NULL,
    First_Name VARCHAR(50) NOT NULL,
    Last_Name VARCHAR(50),
    Email VARCHAR(100) NOT NULL,
    Address VARCHAR(200),
    Registration_Date DATE NOT NULL DEFAULT (CURRENT_DATE),
    CONSTRAINT pk_customer PRIMARY KEY (Customer_ID),
    CONSTRAINT uq_customer_email UNIQUE (Email)
);

CREATE TABLE CUSTOMER_PHONE (
    Customer_ID INT NOT NULL,
    Phone_Number VARCHAR(20) NOT NULL,
    CONSTRAINT pk_customer_phone PRIMARY KEY (Customer_ID, Phone_Number),
    CONSTRAINT fk_customer_phone_customer_id FOREIGN KEY (Customer_ID)
        REFERENCES CUSTOMER (Customer_ID)
        ON UPDATE CASCADE ON DELETE CASCADE
);

CREATE TABLE CUSTOMER_ORDER (
    Order_ID INT NOT NULL,
    Customer_ID INT NOT NULL,
    Order_Date DATE NOT NULL DEFAULT (CURRENT_DATE),
    Order_Status VARCHAR(15) NOT NULL DEFAULT 'Placed',
    Total_Amount DECIMAL(12,2) NOT NULL DEFAULT 0,
    CONSTRAINT pk_customer_order PRIMARY KEY (Order_ID),
    CONSTRAINT fk_customer_order_customer_id FOREIGN KEY (Customer_ID)
        REFERENCES CUSTOMER (Customer_ID)
        ON UPDATE CASCADE ON DELETE RESTRICT,
    CONSTRAINT ck_customer_order_order_status
        CHECK (Order_Status IN ('Placed', 'Allocated', 'Shipped', 'Delivered', 'Cancelled')),
    CONSTRAINT ck_customer_order_total_amount CHECK (Total_Amount >= 0)
);

CREATE TABLE ORDER_ITEM (
    Order_ID INT NOT NULL,
    Order_Item_ID INT NOT NULL,
    Product_ID INT NOT NULL,
    Quantity_Ordered INT NOT NULL,
    Unit_Price_At_Order DECIMAL(10,2) NOT NULL,
    CONSTRAINT pk_order_item PRIMARY KEY (Order_ID, Order_Item_ID),
    CONSTRAINT fk_order_item_order_id FOREIGN KEY (Order_ID)
        REFERENCES CUSTOMER_ORDER (Order_ID)
        ON UPDATE CASCADE ON DELETE CASCADE,
    CONSTRAINT fk_order_item_product_id FOREIGN KEY (Product_ID)
        REFERENCES PRODUCT (Product_ID)
        ON UPDATE CASCADE ON DELETE RESTRICT,
    CONSTRAINT ck_order_item_quantity_ordered CHECK (Quantity_Ordered > 0),
    CONSTRAINT ck_order_item_unit_price_at_order CHECK (Unit_Price_At_Order > 0)
);

CREATE TABLE SUPPLIER_PRODUCT (
    Supplier_ID INT NOT NULL,
    Product_ID INT NOT NULL,
    Supply_Date DATE NOT NULL,
    Supply_Price DECIMAL(10,2) NOT NULL,
    Quantity_Supplied INT NOT NULL,
    CONSTRAINT pk_supplier_product PRIMARY KEY (Supplier_ID, Product_ID, Supply_Date),
    CONSTRAINT fk_supplier_product_supplier_id FOREIGN KEY (Supplier_ID)
        REFERENCES SUPPLIER (Supplier_ID)
        ON UPDATE CASCADE ON DELETE RESTRICT,
    CONSTRAINT fk_supplier_product_product_id FOREIGN KEY (Product_ID)
        REFERENCES PRODUCT (Product_ID)
        ON UPDATE CASCADE ON DELETE RESTRICT,
    CONSTRAINT ck_supplier_product_supply_price CHECK (Supply_Price > 0),
    CONSTRAINT ck_supplier_product_quantity_supplied CHECK (Quantity_Supplied > 0)
);

CREATE TABLE SHIPMENT (
    Shipment_ID INT NOT NULL,
    Order_ID INT NOT NULL,
    Warehouse_ID INT NOT NULL,
    Shipment_Date DATE NOT NULL,
    Total_Weight DECIMAL(10,2) NOT NULL DEFAULT 0,
    Status VARCHAR(10) NOT NULL DEFAULT 'Prepared',
    CONSTRAINT pk_shipment PRIMARY KEY (Shipment_ID),
    CONSTRAINT uq_shipment_order_id UNIQUE (Order_ID),
    CONSTRAINT fk_shipment_order_id FOREIGN KEY (Order_ID)
        REFERENCES CUSTOMER_ORDER (Order_ID)
        ON UPDATE CASCADE ON DELETE RESTRICT,
    CONSTRAINT fk_shipment_warehouse_id FOREIGN KEY (Warehouse_ID)
        REFERENCES WAREHOUSE (Warehouse_ID)
        ON UPDATE CASCADE ON DELETE RESTRICT,
    CONSTRAINT ck_shipment_status CHECK (Status IN ('Prepared', 'Packed', 'Dispatched')),
    CONSTRAINT ck_shipment_total_weight CHECK (Total_Weight >= 0)
);

CREATE TABLE VEHICLE (
    Vehicle_ID INT NOT NULL,
    Vehicle_Number VARCHAR(20) NOT NULL,
    Vehicle_Type VARCHAR(30) NOT NULL,
    Max_Load_Capacity DECIMAL(10,2) NOT NULL,
    Status VARCHAR(20) NOT NULL DEFAULT 'Available',
    CONSTRAINT pk_vehicle PRIMARY KEY (Vehicle_ID),
    CONSTRAINT uq_vehicle_vehicle_number UNIQUE (Vehicle_Number),
    CONSTRAINT ck_vehicle_max_load_capacity CHECK (Max_Load_Capacity > 0),
    CONSTRAINT ck_vehicle_status CHECK (Status IN ('Available', 'On Trip', 'Under Maintenance'))
);

CREATE TABLE DRIVER (
    Driver_ID INT NOT NULL,
    First_Name VARCHAR(50) NOT NULL,
    Last_Name VARCHAR(50),
    License_Number VARCHAR(30) NOT NULL,
    Phone VARCHAR(20),
    Status VARCHAR(15) NOT NULL DEFAULT 'Available',
    CONSTRAINT pk_driver PRIMARY KEY (Driver_ID),
    CONSTRAINT uq_driver_license_number UNIQUE (License_Number),
    CONSTRAINT ck_driver_status CHECK (Status IN ('Available', 'On Trip', 'Off Duty'))
);

CREATE TABLE DELIVERY (
    Delivery_ID INT NOT NULL,
    Shipment_ID INT NOT NULL,
    Vehicle_ID INT NOT NULL,
    Driver_ID INT NOT NULL,
    Dispatch_Time TIMESTAMP NOT NULL,
    Delivery_Time TIMESTAMP NULL,
    Delivery_Status VARCHAR(20) NOT NULL DEFAULT 'In Transit',
    CONSTRAINT pk_delivery PRIMARY KEY (Delivery_ID),
    CONSTRAINT uq_delivery_shipment_id UNIQUE (Shipment_ID),
    CONSTRAINT fk_delivery_shipment_id FOREIGN KEY (Shipment_ID)
        REFERENCES SHIPMENT (Shipment_ID)
        ON UPDATE CASCADE ON DELETE RESTRICT,
    CONSTRAINT fk_delivery_vehicle_id FOREIGN KEY (Vehicle_ID)
        REFERENCES VEHICLE (Vehicle_ID)
        ON UPDATE CASCADE ON DELETE RESTRICT,
    CONSTRAINT fk_delivery_driver_id FOREIGN KEY (Driver_ID)
        REFERENCES DRIVER (Driver_ID)
        ON UPDATE CASCADE ON DELETE RESTRICT,
    CONSTRAINT ck_delivery_delivery_status
        CHECK (Delivery_Status IN ('In Transit', 'Out for Delivery', 'Delivered')),
    CONSTRAINT ck_delivery_times
        CHECK (Delivery_Time IS NULL OR Delivery_Time > Dispatch_Time)
);


-- ============================================================================
-- SECTION 2: PHASE 3 SAMPLE RECORDS (INSERTED IN DEPENDENCY ORDER)
-- ============================================================================

INSERT INTO SUPPLIER VALUES
(1, 'ABC Suppliers', 'Rahul Sharma', '9876543210', 'abc@example.com', 'Delhi'),
(2, 'North Star Traders', 'Neha Verma', '9876543211', 'northstar@example.com', 'Chandigarh');

INSERT INTO PRODUCT VALUES
(101, 'Laptop', 'Electronics', 55000.00, 2.500, 10),
(102, 'Office Chair', 'Furniture', 4500.00, 8.000, 5);

INSERT INTO WAREHOUSE VALUES
(1, 'Central Warehouse', 'Delhi', 'Delhi', 5000),
(2, 'North Warehouse', 'Ludhiana', 'Punjab', 3000);

INSERT INTO WAREHOUSE_STAFF VALUES
(201, 1, 'Aman', 'Kumar', 'Manager', '9810000001'),
(202, 2, 'Riya', 'Sharma', 'Inventory Clerk', '9810000002');

INSERT INTO INVENTORY VALUES
(301, 101, 1, 8, 'Reorder Required'),
(302, 102, 2, 20, 'Sufficient');

INSERT INTO INVENTORY_TRANSACTION
(Inventory_ID, Transaction_ID, Transaction_Type, Transaction_Date, Quantity_Changed)
VALUES
(301, 1, 'Received', '2026-11-01 10:00:00', 20),
(301, 2, 'Ordered', '2026-11-05 11:00:00', -12),
(302, 1, 'Received', '2026-11-02 09:00:00', 20);

INSERT INTO CUSTOMER VALUES
(401, 'Anjali', 'Sharma', 'anjali@example.com', 'Delhi', '2026-10-01'),
(402, 'Karan', 'Mehta', 'karan@example.com', 'Ludhiana', '2026-10-03');

INSERT INTO CUSTOMER_PHONE VALUES
(401, '9000000001'),
(401, '9000000002'),
(402, '9000000003');

INSERT INTO CUSTOMER_ORDER VALUES
(501, 401, '2026-11-06', 'Shipped', 55000.00),
(502, 402, '2026-11-07', 'Placed', 4500.00);

INSERT INTO ORDER_ITEM VALUES
(501, 1, 101, 1, 55000.00),
(502, 1, 102, 1, 4500.00);

INSERT INTO SUPPLIER_PRODUCT VALUES
(1, 101, '2026-10-20', 52000.00, 25),
(2, 102, '2026-10-22', 4100.00, 40);

INSERT INTO SHIPMENT VALUES
(601, 501, 1, '2026-11-07', 2.50, 'Dispatched'),
(602, 502, 2, '2026-11-08', 8.00, 'Prepared');

INSERT INTO VEHICLE VALUES
(701, 'PB10AB1234', 'Truck', 2000.00, 'On Trip'),
(702, 'DL01CD5678', 'Van', 1000.00, 'Available');

INSERT INTO DRIVER VALUES
(801, 'Mohit', 'Singh', 'LIC-1001', '9890000001', 'On Trip'),
(802, 'Simran', 'Kaur', 'LIC-1002', '9890000002', 'Available');

INSERT INTO DELIVERY VALUES
(901, 601, 701, 801, '2026-11-07 08:00:00', '2026-11-07 15:00:00', 'Delivered');


-- ============================================================================
-- SECTION 3: PHASE 4 SUPPORTING TABLES & ADDITIONAL SAMPLE ROWS
-- ============================================================================

CREATE TABLE REORDER_ALERT (
    Alert_ID INT NOT NULL AUTO_INCREMENT,
    Inventory_ID INT NOT NULL,
    Product_ID INT NOT NULL,
    Warehouse_ID INT NOT NULL,
    Quantity_On_Hand INT NOT NULL,
    Reorder_Level INT NOT NULL,
    Suggested_Qty INT NOT NULL,
    Alert_Status VARCHAR(10) NOT NULL DEFAULT 'Open',
    Created_At TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT pk_reorder_alert PRIMARY KEY (Alert_ID),
    CONSTRAINT fk_reorder_alert_inventory FOREIGN KEY (Inventory_ID)
        REFERENCES INVENTORY (Inventory_ID) ON UPDATE CASCADE ON DELETE CASCADE,
    CONSTRAINT ck_reorder_alert_status CHECK (Alert_Status IN ('Open', 'Closed'))
);

CREATE TABLE ORDER_TOTAL_AUDIT (
    Audit_ID INT NOT NULL AUTO_INCREMENT,
    Order_ID INT NOT NULL,
    Old_Total DECIMAL(12,2) NOT NULL,
    New_Total DECIMAL(12,2) NOT NULL,
    Corrected_At TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT pk_order_total_audit PRIMARY KEY (Audit_ID),
    CONSTRAINT fk_order_total_audit_order FOREIGN KEY (Order_ID)
        REFERENCES CUSTOMER_ORDER (Order_ID) ON UPDATE CASCADE ON DELETE CASCADE
);

CREATE TABLE DELIVERY_AUDIT (
    Audit_ID INT NOT NULL AUTO_INCREMENT,
    Delivery_ID INT NOT NULL,
    Old_Status VARCHAR(20) NOT NULL,
    New_Status VARCHAR(20) NOT NULL,
    Changed_By VARCHAR(100) NOT NULL,
    Changed_At TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT pk_delivery_audit PRIMARY KEY (Audit_ID),
    CONSTRAINT fk_delivery_audit_delivery FOREIGN KEY (Delivery_ID)
        REFERENCES DELIVERY (Delivery_ID) ON UPDATE CASCADE ON DELETE CASCADE
);

-- Additional sample rows so every Phase 4 stored program has data to process
INSERT INTO PRODUCT VALUES (103, 'Wireless Mouse', 'Electronics', 850.00, 0.150, 15);
INSERT INTO INVENTORY VALUES (303, 103, 1, 4, 'Sufficient');      -- stale status: 4 <= 15
INSERT INTO INVENTORY_TRANSACTION
    (Inventory_ID, Transaction_ID, Transaction_Type, Transaction_Date, Quantity_Changed)
VALUES (303, 1, 'Received', '2026-11-10 10:00:00', 4);

INSERT INTO CUSTOMER_ORDER VALUES (503, 401, '2026-11-09', 'Placed', 1000.00);   -- intentionally wrong total
INSERT INTO ORDER_ITEM VALUES (503, 1, 102, 2, 4500.00);                          -- true total = 9000.00
INSERT INTO SHIPMENT VALUES (603, 503, 1, '2026-11-10', 16.00, 'Packed');


-- ============================================================================
-- SECTION 4: PHASE 4 USER-DEFINED FUNCTIONS (Programs 5 & 6)
-- ============================================================================

DROP FUNCTION IF EXISTS fn_suggested_reorder_qty;
DROP FUNCTION IF EXISTS fn_order_total;

DELIMITER //

-- Program 5: Function - fn_suggested_reorder_qty
CREATE FUNCTION fn_suggested_reorder_qty(p_inventory_id INT)
RETURNS INT
READS SQL DATA
BEGIN
    DECLARE v_qty INT;
    DECLARE v_level INT;
    DECLARE v_suggested INT DEFAULT 0;
    DECLARE v_found BOOLEAN DEFAULT TRUE;
    DECLARE CONTINUE HANDLER FOR NOT FOUND SET v_found = FALSE;

    IF p_inventory_id IS NULL THEN
        SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT = 'Inventory_ID must not be NULL';
    END IF;

    SELECT i.Quantity_On_Hand, p.Reorder_Level
      INTO v_qty, v_level
      FROM INVENTORY i
      JOIN PRODUCT p ON p.Product_ID = i.Product_ID
     WHERE i.Inventory_ID = p_inventory_id;

    IF NOT v_found THEN
        RETURN -1;                       -- -1 = unknown inventory record
    END IF;

    IF v_qty <= v_level THEN
        SET v_suggested = (v_level * 2) - v_qty;
    END IF;
    RETURN v_suggested;
END //

-- Program 6: Function - fn_order_total
CREATE FUNCTION fn_order_total(p_order_id INT)
RETURNS DECIMAL(12,2)
READS SQL DATA
BEGIN
    DECLARE v_total DECIMAL(12,2);
    DECLARE v_exists INT DEFAULT 0;

    IF p_order_id IS NULL THEN
        SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT = 'Order_ID must not be NULL';
    END IF;

    SELECT COUNT(*) INTO v_exists
      FROM CUSTOMER_ORDER
     WHERE Order_ID = p_order_id;

    IF v_exists = 0 THEN
        SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT = 'Order does not exist';
    END IF;

    SELECT COALESCE(SUM(Quantity_Ordered * Unit_Price_At_Order), 0)
      INTO v_total
      FROM ORDER_ITEM
     WHERE Order_ID = p_order_id;

    RETURN v_total;
END //

DELIMITER ;


-- ============================================================================
-- SECTION 5: PHASE 4 TRIGGERS (Programs 7 & 8)
-- ============================================================================

DROP TRIGGER IF EXISTS trg_inventory_txn_after_insert;
DROP TRIGGER IF EXISTS trg_delivery_before_update;

DELIMITER //

-- Program 7: Trigger - trg_inventory_txn_after_insert
CREATE TRIGGER trg_inventory_txn_after_insert
AFTER INSERT ON INVENTORY_TRANSACTION
FOR EACH ROW
BEGIN
    DECLARE v_qty INT;
    DECLARE v_level INT;

    SELECT i.Quantity_On_Hand, p.Reorder_Level
      INTO v_qty, v_level
      FROM INVENTORY i
      JOIN PRODUCT p ON p.Product_ID = i.Product_ID
     WHERE i.Inventory_ID = NEW.Inventory_ID
       FOR UPDATE;

    IF v_qty + NEW.Quantity_Changed < 0 THEN
        SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT = 'Insufficient stock: transaction would make Quantity_On_Hand negative';
    END IF;

    SET v_qty = v_qty + NEW.Quantity_Changed;

    UPDATE INVENTORY
       SET Quantity_On_Hand = v_qty,
           Reorder_Status = IF(v_qty <= v_level, 'Reorder Required', 'Sufficient')
     WHERE Inventory_ID = NEW.Inventory_ID;
END //

-- Program 8: Trigger - trg_delivery_before_update
CREATE TRIGGER trg_delivery_before_update
BEFORE UPDATE ON DELIVERY
FOR EACH ROW
BEGIN
    DECLARE v_rank_old INT;
    DECLARE v_rank_new INT;

    SET v_rank_old = FIELD(OLD.Delivery_Status, 'In Transit', 'Out for Delivery', 'Delivered');
    SET v_rank_new = FIELD(NEW.Delivery_Status, 'In Transit', 'Out for Delivery', 'Delivered');

    IF v_rank_new < v_rank_old THEN
        SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT = 'Invalid status change: a delivery cannot move backwards';
    END IF;

    IF NEW.Vehicle_ID <> OLD.Vehicle_ID AND OLD.Delivery_Status = 'Delivered' THEN
        SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT = 'A completed delivery cannot be reassigned to another vehicle';
    END IF;

    IF NEW.Delivery_Status <> OLD.Delivery_Status THEN
        INSERT INTO DELIVERY_AUDIT (Delivery_ID, Old_Status, New_Status, Changed_By)
        VALUES (OLD.Delivery_ID, OLD.Delivery_Status, NEW.Delivery_Status, USER());

        IF NEW.Delivery_Status = 'Delivered' THEN
            IF NEW.Delivery_Time IS NULL THEN
                SET NEW.Delivery_Time = NOW();
            END IF;

            UPDATE VEHICLE SET Status = 'Available' WHERE Vehicle_ID = NEW.Vehicle_ID;
            UPDATE DRIVER  SET Status = 'Available' WHERE Driver_ID  = NEW.Driver_ID;
            UPDATE CUSTOMER_ORDER co
              JOIN SHIPMENT s ON s.Order_ID = co.Order_ID
               SET co.Order_Status = 'Delivered'
             WHERE s.Shipment_ID = NEW.Shipment_ID;
        END IF;
    END IF;
END //

DELIMITER ;


-- ============================================================================
-- SECTION 6: PHASE 4 CURSOR PROGRAMS (Programs 1 & 2)
-- ============================================================================

DROP PROCEDURE IF EXISTS sp_cursor_reorder_alerts;
DROP PROCEDURE IF EXISTS sp_cursor_reconcile_order_totals;

DELIMITER //

-- Program 1: Cursor - sp_cursor_reorder_alerts
CREATE PROCEDURE sp_cursor_reorder_alerts(OUT p_alerts_created INT)
BEGIN
    DECLARE v_done INT DEFAULT 0;
    DECLARE v_inv_id INT;
    DECLARE v_prod_id INT;
    DECLARE v_wh_id INT;
    DECLARE v_qty INT;
    DECLARE v_level INT;
    DECLARE v_suggested INT;

    DECLARE cur_inventory CURSOR FOR
        SELECT i.Inventory_ID, i.Product_ID, i.Warehouse_ID,
               i.Quantity_On_Hand, p.Reorder_Level
          FROM INVENTORY i
          JOIN PRODUCT p ON p.Product_ID = i.Product_ID
         ORDER BY i.Inventory_ID;

    DECLARE CONTINUE HANDLER FOR NOT FOUND SET v_done = 1;
    DECLARE EXIT HANDLER FOR SQLEXCEPTION
    BEGIN
        ROLLBACK;
        SET p_alerts_created = -1;
        RESIGNAL;
    END;

    SET p_alerts_created = 0;
    START TRANSACTION;
    OPEN cur_inventory;

    read_loop: LOOP
        FETCH cur_inventory INTO v_inv_id, v_prod_id, v_wh_id, v_qty, v_level;
        IF v_done = 1 THEN
            LEAVE read_loop;
        END IF;

        SET v_suggested = fn_suggested_reorder_qty(v_inv_id);

        IF v_suggested > 0 THEN
            UPDATE INVENTORY
               SET Reorder_Status = 'Reorder Required'
             WHERE Inventory_ID = v_inv_id;

            IF NOT EXISTS (SELECT 1 FROM REORDER_ALERT
                            WHERE Inventory_ID = v_inv_id
                              AND Alert_Status = 'Open') THEN
                INSERT INTO REORDER_ALERT
                    (Inventory_ID, Product_ID, Warehouse_ID,
                     Quantity_On_Hand, Reorder_Level, Suggested_Qty)
                VALUES (v_inv_id, v_prod_id, v_wh_id, v_qty, v_level, v_suggested);
                SET p_alerts_created = p_alerts_created + 1;
            END IF;
        ELSE
            UPDATE INVENTORY
               SET Reorder_Status = 'Sufficient'
             WHERE Inventory_ID = v_inv_id;
        END IF;
    END LOOP;

    CLOSE cur_inventory;
    COMMIT;
END //

-- Program 2: Cursor - sp_cursor_reconcile_order_totals
CREATE PROCEDURE sp_cursor_reconcile_order_totals(
    OUT p_orders_checked INT,
    OUT p_orders_corrected INT)
BEGIN
    DECLARE v_done INT DEFAULT 0;
    DECLARE v_order_id INT;
    DECLARE v_stored DECIMAL(12,2);
    DECLARE v_calculated DECIMAL(12,2);

    DECLARE cur_orders CURSOR FOR
        SELECT co.Order_ID, co.Total_Amount
          FROM CUSTOMER_ORDER co
         WHERE co.Order_Status <> 'Cancelled'
           AND EXISTS (SELECT 1 FROM ORDER_ITEM oi WHERE oi.Order_ID = co.Order_ID)
         ORDER BY co.Order_ID;

    DECLARE CONTINUE HANDLER FOR NOT FOUND SET v_done = 1;
    DECLARE EXIT HANDLER FOR SQLEXCEPTION
    BEGIN
        ROLLBACK;
        SET p_orders_checked = -1;
        SET p_orders_corrected = -1;
        RESIGNAL;
    END;

    SET p_orders_checked = 0;
    SET p_orders_corrected = 0;
    START TRANSACTION;
    OPEN cur_orders;

    order_loop: LOOP
        FETCH cur_orders INTO v_order_id, v_stored;
        IF v_done = 1 THEN
            LEAVE order_loop;
        END IF;

        SET p_orders_checked = p_orders_checked + 1;
        SET v_calculated = fn_order_total(v_order_id);

        IF v_calculated <> v_stored THEN
            INSERT INTO ORDER_TOTAL_AUDIT (Order_ID, Old_Total, New_Total)
            VALUES (v_order_id, v_stored, v_calculated);

            UPDATE CUSTOMER_ORDER
               SET Total_Amount = v_calculated
             WHERE Order_ID = v_order_id;

            SET p_orders_corrected = p_orders_corrected + 1;
        END IF;
    END LOOP;

    CLOSE cur_orders;
    COMMIT;
END //

DELIMITER ;


-- ============================================================================
-- SECTION 7: PHASE 4 STORED PROCEDURES (Programs 3 & 4)
-- ============================================================================

DROP PROCEDURE IF EXISTS sp_place_order;
DROP PROCEDURE IF EXISTS sp_dispatch_shipment;

DELIMITER //

-- Program 3: Stored Procedure - sp_place_order
CREATE PROCEDURE sp_place_order(
    IN  p_customer_id  INT,
    IN  p_product_id   INT,
    IN  p_warehouse_id INT,
    IN  p_quantity     INT,
    OUT p_order_id     INT,
    OUT p_message      VARCHAR(255))
BEGIN
    DECLARE v_price     DECIMAL(10,2);
    DECLARE v_inv_id    INT;
    DECLARE v_stock     INT;
    DECLARE v_txn_id    INT;
    DECLARE v_new_order INT;
    DECLARE v_err_msg   TEXT;

    DECLARE EXIT HANDLER FOR SQLEXCEPTION
    BEGIN
        GET DIAGNOSTICS CONDITION 1 v_err_msg = MESSAGE_TEXT;
        ROLLBACK;
        SET p_order_id = NULL;
        SET p_message  = CONCAT('FAILED: ', v_err_msg);
    END;

    IF p_quantity IS NULL OR p_quantity <= 0 THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Quantity must be greater than zero';
    END IF;

    START TRANSACTION;

    IF NOT EXISTS (SELECT 1 FROM CUSTOMER WHERE Customer_ID = p_customer_id) THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Customer does not exist';
    END IF;

    SELECT Unit_Price INTO v_price FROM PRODUCT WHERE Product_ID = p_product_id;
    IF v_price IS NULL THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Product does not exist';
    END IF;

    SELECT Inventory_ID, Quantity_On_Hand INTO v_inv_id, v_stock
      FROM INVENTORY
     WHERE Product_ID = p_product_id AND Warehouse_ID = p_warehouse_id
       FOR UPDATE;
    IF v_inv_id IS NULL THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Product is not stocked in this warehouse';
    END IF;
    IF v_stock < p_quantity THEN
        SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT = 'Insufficient stock in the selected warehouse';
    END IF;

    SELECT COALESCE(MAX(Order_ID), 500) + 1 INTO v_new_order FROM CUSTOMER_ORDER;
    INSERT INTO CUSTOMER_ORDER (Order_ID, Customer_ID, Order_Date, Order_Status, Total_Amount)
    VALUES (v_new_order, p_customer_id, CURRENT_DATE, 'Placed', 0);

    INSERT INTO ORDER_ITEM (Order_ID, Order_Item_ID, Product_ID, Quantity_Ordered, Unit_Price_At_Order)
    VALUES (v_new_order, 1, p_product_id, p_quantity, v_price);

    SELECT COALESCE(MAX(Transaction_ID), 0) + 1 INTO v_txn_id
      FROM INVENTORY_TRANSACTION WHERE Inventory_ID = v_inv_id;
    -- The AFTER INSERT trigger deducts stock and refreshes Reorder_Status
    INSERT INTO INVENTORY_TRANSACTION
        (Inventory_ID, Transaction_ID, Transaction_Type, Quantity_Changed)
    VALUES (v_inv_id, v_txn_id, 'Ordered', -p_quantity);

    UPDATE CUSTOMER_ORDER
       SET Total_Amount = fn_order_total(v_new_order)
     WHERE Order_ID = v_new_order;

    COMMIT;
    SET p_order_id = v_new_order;
    SET p_message  = CONCAT('SUCCESS: Order ', v_new_order, ' placed');
END //

-- Program 4: Stored Procedure - sp_dispatch_shipment
CREATE PROCEDURE sp_dispatch_shipment(
    IN  p_shipment_id INT,
    IN  p_vehicle_id  INT,
    IN  p_driver_id   INT,
    OUT p_delivery_id INT,
    OUT p_message     VARCHAR(255))
BEGIN
    DECLARE v_weight      DECIMAL(10,2);
    DECLARE v_order_id    INT;
    DECLARE v_capacity    DECIMAL(10,2);
    DECLARE v_veh_status  VARCHAR(20);
    DECLARE v_drv_status  VARCHAR(15);
    DECLARE v_new_id      INT;
    DECLARE v_err_msg     TEXT;

    DECLARE EXIT HANDLER FOR SQLEXCEPTION
    BEGIN
        GET DIAGNOSTICS CONDITION 1 v_err_msg = MESSAGE_TEXT;
        ROLLBACK;
        SET p_delivery_id = NULL;
        SET p_message = CONCAT('FAILED: ', v_err_msg);
    END;

    START TRANSACTION;

    SELECT Total_Weight, Order_ID INTO v_weight, v_order_id
      FROM SHIPMENT WHERE Shipment_ID = p_shipment_id FOR UPDATE;
    IF v_order_id IS NULL THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Shipment does not exist';
    END IF;
    IF EXISTS (SELECT 1 FROM DELIVERY WHERE Shipment_ID = p_shipment_id) THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Shipment already has a delivery';
    END IF;

    SELECT Max_Load_Capacity, Status INTO v_capacity, v_veh_status
      FROM VEHICLE WHERE Vehicle_ID = p_vehicle_id FOR UPDATE;
    IF v_capacity IS NULL THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Vehicle does not exist';
    END IF;
    IF v_veh_status <> 'Available' THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Vehicle is not available';
    END IF;
    IF v_weight > v_capacity THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Shipment weight exceeds vehicle capacity';
    END IF;

    SELECT Status INTO v_drv_status FROM DRIVER WHERE Driver_ID = p_driver_id FOR UPDATE;
    IF v_drv_status IS NULL THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Driver does not exist';
    END IF;
    IF v_drv_status <> 'Available' THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Driver is not available';
    END IF;

    SELECT COALESCE(MAX(Delivery_ID), 900) + 1 INTO v_new_id FROM DELIVERY;

    INSERT INTO DELIVERY (Delivery_ID, Shipment_ID, Vehicle_ID, Driver_ID, Dispatch_Time, Delivery_Status)
    VALUES (v_new_id, p_shipment_id, p_vehicle_id, p_driver_id, NOW(), 'In Transit');

    UPDATE VEHICLE        SET Status = 'On Trip'    WHERE Vehicle_ID = p_vehicle_id;
    UPDATE DRIVER         SET Status = 'On Trip'    WHERE Driver_ID  = p_driver_id;
    UPDATE SHIPMENT       SET Status = 'Dispatched' WHERE Shipment_ID = p_shipment_id;
    UPDATE CUSTOMER_ORDER SET Order_Status = 'Shipped' WHERE Order_ID = v_order_id;

    COMMIT;
    SET p_delivery_id = v_new_id;
    SET p_message = CONCAT('SUCCESS: Delivery ', v_new_id, ' created and dispatched');
END //

DELIMITER ;


-- ============================================================================
-- SECTION 8: ANALYTICAL JOIN QUERIES (PHASE 3) & STORED PROGRAM TESTS (PHASE 4)
-- ============================================================================

-- 9.1 End-to-End Customer Order Fulfilment (8-table JOIN)
SELECT
    co.Order_ID,
    CONCAT(c.First_Name, ' ', COALESCE(c.Last_Name, '')) AS Customer_Name,
    co.Order_Date,
    co.Order_Status,
    p.Product_Name,
    oi.Quantity_Ordered,
    oi.Unit_Price_At_Order,
    oi.Quantity_Ordered * oi.Unit_Price_At_Order AS Line_Subtotal,
    s.Shipment_ID,
    v.Vehicle_Number,
    CONCAT(d.First_Name, ' ', COALESCE(d.Last_Name, '')) AS Driver_Name,
    del.Delivery_Status,
    del.Delivery_Time
FROM CUSTOMER_ORDER co
JOIN CUSTOMER c      ON co.Customer_ID = c.Customer_ID
JOIN ORDER_ITEM oi   ON co.Order_ID = oi.Order_ID
JOIN PRODUCT p       ON oi.Product_ID = p.Product_ID
LEFT JOIN SHIPMENT s ON co.Order_ID = s.Order_ID
LEFT JOIN DELIVERY del ON s.Shipment_ID = del.Shipment_ID
LEFT JOIN VEHICLE v  ON del.Vehicle_ID = v.Vehicle_ID
LEFT JOIN DRIVER d   ON del.Driver_ID = d.Driver_ID
ORDER BY co.Order_ID, oi.Order_Item_ID;

-- 9.2 Warehouse Inventory Stock and Reorder Alert (3-table JOIN)
SELECT
    w.Warehouse_Name,
    w.City,
    p.Product_ID,
    p.Product_Name,
    i.Quantity_On_Hand,
    p.Reorder_Level,
    i.Reorder_Status,
    CASE
        WHEN i.Quantity_On_Hand <= p.Reorder_Level
            THEN (p.Reorder_Level * 2 - i.Quantity_On_Hand)
        ELSE 0
    END AS Suggested_Replenish_Units
FROM INVENTORY i
JOIN PRODUCT p   ON i.Product_ID = p.Product_ID
JOIN WAREHOUSE w ON i.Warehouse_ID = w.Warehouse_ID
ORDER BY w.Warehouse_ID, p.Product_ID;

-- ----------------------------------------------------------------------------
-- Phase 4 Interactive Verification Calls (Uncomment to execute step-by-step)
-- ----------------------------------------------------------------------------
-- CALL sp_cursor_reorder_alerts(@alerts);
-- SELECT @alerts AS Alerts_Created;
-- SELECT * FROM REORDER_ALERT;
--
-- CALL sp_cursor_reconcile_order_totals(@checked, @corrected);
-- SELECT @checked AS Orders_Checked, @corrected AS Orders_Corrected;
-- SELECT * FROM ORDER_TOTAL_AUDIT;
--
-- CALL sp_place_order(402, 102, 2, 3, @oid, @msg);
-- SELECT @oid AS Order_ID, @msg AS Message;
--
-- CALL sp_dispatch_shipment(602, 702, 802, @did, @msg);
-- SELECT @did AS Delivery_ID, @msg AS Message;
--
-- SELECT i.Inventory_ID, p.Product_Name, fn_suggested_reorder_qty(i.Inventory_ID) AS Suggested_Qty
--   FROM INVENTORY i JOIN PRODUCT p ON p.Product_ID = i.Product_ID;
--
-- SELECT Order_ID, Total_Amount AS Stored_Total, fn_order_total(Order_ID) AS Calculated_Total
--   FROM CUSTOMER_ORDER;
--
-- UPDATE DELIVERY SET Delivery_Status = 'Out for Delivery' WHERE Delivery_ID = 902;
-- UPDATE DELIVERY SET Delivery_Status = 'Delivered' WHERE Delivery_ID = 902;
-- SELECT * FROM DELIVERY_AUDIT;
