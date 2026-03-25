-- ============================================================
--  VIRAT'S CAFE — MySQL Database Schema
--  Run this file in MySQL to set up the database
-- ============================================================

-- Create & select the database
CREATE DATABASE IF NOT EXISTS virats_cafe CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE virats_cafe;

-- ============================================================
-- TABLE: menu_items
-- ============================================================
CREATE TABLE IF NOT EXISTS menu_items (
    id          INT AUTO_INCREMENT PRIMARY KEY,
    name        VARCHAR(150)   NOT NULL,
    category    ENUM('coffee','tea','food','desserts') NOT NULL,
    description TEXT,
    price       DECIMAL(8,2)   NOT NULL,
    badge       VARCHAR(50)    DEFAULT NULL,   -- 'Bestseller', 'New', 'Popular', etc.
    is_available TINYINT(1)    DEFAULT 1,
    created_at  TIMESTAMP      DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;

-- ============================================================
-- TABLE: reservations
-- ============================================================
CREATE TABLE IF NOT EXISTS reservations (
    id              INT AUTO_INCREMENT PRIMARY KEY,
    full_name       VARCHAR(200)  NOT NULL,
    email           VARCHAR(255)  NOT NULL,
    phone           VARCHAR(20)   DEFAULT NULL,
    guests          VARCHAR(20)   DEFAULT NULL,   -- e.g. '1 – 2', '3 – 4'
    preferred_date  DATETIME      DEFAULT NULL,
    special_requests TEXT         DEFAULT NULL,
    status          ENUM('pending','confirmed','cancelled') DEFAULT 'pending',
    created_at      TIMESTAMP     DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;

-- ============================================================
-- TABLE: orders
-- ============================================================
CREATE TABLE IF NOT EXISTS orders (
    id              INT AUTO_INCREMENT PRIMARY KEY,
    customer_name   VARCHAR(200)  DEFAULT 'Guest',
    customer_email  VARCHAR(255)  DEFAULT NULL,
    total_amount    DECIMAL(10,2) NOT NULL DEFAULT 0.00,
    status          ENUM('placed','preparing','ready','delivered','cancelled') DEFAULT 'placed',
    created_at      TIMESTAMP     DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;

-- ============================================================
-- TABLE: order_items  (line items for each order)
-- ============================================================
CREATE TABLE IF NOT EXISTS order_items (
    id          INT AUTO_INCREMENT PRIMARY KEY,
    order_id    INT           NOT NULL,
    item_name   VARCHAR(150)  NOT NULL,
    item_price  DECIMAL(8,2)  NOT NULL,
    quantity    INT           NOT NULL DEFAULT 1,
    FOREIGN KEY (order_id) REFERENCES orders(id) ON DELETE CASCADE
) ENGINE=InnoDB;

-- ============================================================
-- TABLE: contact_messages
-- ============================================================
CREATE TABLE IF NOT EXISTS contact_messages (
    id          INT AUTO_INCREMENT PRIMARY KEY,
    full_name   VARCHAR(200)  NOT NULL,
    email       VARCHAR(255)  NOT NULL,
    message     TEXT          NOT NULL,
    is_read     TINYINT(1)    DEFAULT 0,
    created_at  TIMESTAMP     DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;

-- ============================================================
-- SEED DATA — Menu Items
-- ============================================================
INSERT INTO menu_items (name, category, description, price, badge) VALUES
-- Coffee
('Signature Cappuccino', 'coffee', 'Rich espresso with velvety steamed milk and a perfect foam rosette.', 180.00, 'Bestseller'),
('Cold Brew Reserve',    'coffee', '18-hour steeped cold brew with a smooth, chocolatey finish.',           220.00, 'New'),
('Flat White',           'coffee', 'Double ristretto with silky micro-foam milk, an Aussie classic.',       160.00, NULL),
('Dalgona Whip',         'coffee', 'Whipped coffee cloud served over chilled milk – a visual delight.',     200.00, 'Popular'),
-- Tea
('Masala Chai',          'tea',    'Traditional Indian spiced tea with ginger, cardamom, and cinnamon.',    80.00,  'Bestseller'),
('Matcha Latte',         'tea',    'Ceremonial grade matcha whisked with oat milk and a hint of honey.',    190.00, NULL),
('Butterfly Pea Tea',    'tea',    'Magical colour-changing floral tea, served hot or iced.',               150.00, 'New'),
('Chamomile Dreams',     'tea',    'Soothing chamomile blended with lavender and raw honey.',               130.00, NULL),
-- Food
('Avocado Toast',        'food',   'Sourdough with smashed avo, poached egg, chilli flakes & microgreens.', 280.00, 'Bestseller'),
('Eggs Benedict',        'food',   'Classic hollandaise on toasted English muffins with smoked salmon.',    320.00, NULL),
('Paneer Bruschetta',    'food',   'Indian spiced cottage cheese on crispy baguette with herb chutney.',    240.00, 'New'),
('Croissant Sandwich',   'food',   'Buttery croissant stuffed with brie, turkey, and Dijon mustard.',       260.00, NULL),
-- Desserts
('Tiramisu',             'desserts','Classic Italian dessert with espresso-soaked ladyfingers and mascarpone.',220.00,'Bestseller'),
('Choco Lava Cake',      'desserts','Warm dark chocolate cake with a gooey flowing centre. Served with ice cream.',250.00,'New'),
('Crème Brûlée',         'desserts','Silky vanilla custard with a perfectly torched caramelised sugar crust.',230.00, NULL),
('Mango Cheesecake',     'desserts','No-bake cheesecake layered with fresh Alphonso mango compote.',        210.00, NULL);
