/*==============================================================*/
/* 五个数据库操作                                                */
/* Clash Royale 卡牌管理系统                                    */
/*==============================================================*/

SET NAMES utf8mb4;
SET CHARACTER SET utf8mb4;

/*==============================================================*/
/* 1. 事务删除                                                   */
/* 功能：删除某个玩家及其拥有卡牌记录                            */
/* 说明：由于没有 ON DELETE CASCADE，需要先删除 ownership 中     */
/*       该玩家的记录，再删除 player 表中的玩家记录              */
/*==============================================================*/

DELIMITER //

CREATE PROCEDURE sp_delete_player(IN p_player_id INT)
BEGIN
    DECLARE EXIT HANDLER FOR SQLEXCEPTION
    BEGIN
        ROLLBACK;
        SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT = '删除玩家失败，事务已回滚';
    END;

    START TRANSACTION;

    -- 检查玩家是否存在
    IF NOT EXISTS (SELECT 1 FROM player WHERE player_id = p_player_id) THEN
        SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT = '玩家不存在';
    END IF;

    -- 先删除该玩家的所有卡牌拥有记录
    DELETE FROM ownership WHERE player_id = p_player_id;

    -- 再删除玩家记录
    DELETE FROM player WHERE player_id = p_player_id;

    COMMIT;
END //

DELIMITER ;

/*==============================================================*/
/* 2. 触发器控制下的添加                                         */
/* 功能：添加玩家拥有卡牌记录时检查数据合法性                    */
/* 检查规则：                                                   */
/*   - quantity 必须大于 0                                       */
/*   - current_level 必须大于等于 1                              */
/*   - 同一玩家不能重复添加同一张卡牌（由联合主键保证）          */
/*==============================================================*/

DELIMITER //

CREATE TRIGGER trg_ownership_before_insert
BEFORE INSERT ON ownership
FOR EACH ROW
BEGIN
    -- 检查 quantity 是否大于 0
    IF NEW.quantity <= 0 THEN
        SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT = 'quantity 必须大于 0';
    END IF;

    -- 检查 current_level 是否大于等于 1
    IF NEW.current_level < 1 THEN
        SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT = 'current_level 必须大于等于 1';
    END IF;
END //

DELIMITER ;

/*==============================================================*/
/* 3. 存储过程控制下的更新                                       */
/* 功能：玩家升级某张已拥有卡牌                                  */
/* 涉及表：ownership, player, upgrade_rule, card, card_rarity   */
/* 更新内容：                                                   */
/*   - 提升卡牌等级                                             */
/*   - 扣除玩家金币                                             */
/*   - 扣除所需卡牌数量                                         */
/*==============================================================*/

DELIMITER //

CREATE PROCEDURE sp_upgrade_card(
    IN p_player_id INT,
    IN p_card_id INT
)
BEGIN
    DECLARE v_current_level INT;
    DECLARE v_quantity INT;
    DECLARE v_gold INT;
    DECLARE v_rarity_id VARCHAR(64);
    DECLARE v_required_count INT;
    DECLARE v_gold_required INT;
    DECLARE v_new_level INT;

    DECLARE EXIT HANDLER FOR SQLEXCEPTION
    BEGIN
        ROLLBACK;
        SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT = '卡牌升级失败，事务已回滚';
    END;

    START TRANSACTION;

    -- 检查玩家是否存在
    IF NOT EXISTS (SELECT 1 FROM player WHERE player_id = p_player_id) THEN
        SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT = '玩家不存在';
    END IF;

    -- 检查卡牌是否存在
    IF NOT EXISTS (SELECT 1 FROM card WHERE card_id = p_card_id) THEN
        SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT = '卡牌不存在';
    END IF;

    -- 检查玩家是否拥有该卡牌
    IF NOT EXISTS (SELECT 1 FROM ownership WHERE player_id = p_player_id AND card_id = p_card_id) THEN
        SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT = '玩家未拥有该卡牌';
    END IF;

    -- 获取当前卡牌等级和数量
    SELECT current_level, quantity INTO v_current_level, v_quantity
    FROM ownership
    WHERE player_id = p_player_id AND card_id = p_card_id;

    -- 获取卡牌稀有度
    SELECT rarity_id INTO v_rarity_id
    FROM card
    WHERE card_id = p_card_id;

    -- 获取下一级升级所需的卡牌数量和金币
    SET v_new_level = v_current_level + 1;

    SELECT required_count, gold_required INTO v_required_count, v_gold_required
    FROM upgrade_rule
    WHERE level_number = v_new_level AND rarity_id = v_rarity_id;

    -- 检查升级规则是否存在（可能已达到最高等级）
    IF v_required_count IS NULL THEN
        SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT = '已达到最高等级，无法升级';
    END IF;

    -- 检查卡牌数量是否足够
    IF v_quantity < v_required_count THEN
        SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT = '卡牌数量不足，无法升级';
    END IF;

    -- 获取玩家当前金币
    SELECT gold INTO v_gold
    FROM player
    WHERE player_id = p_player_id;

    -- 检查金币是否足够
    IF v_gold < v_gold_required THEN
        SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT = '金币不足，无法升级';
    END IF;

    -- 执行升级：扣除金币
    UPDATE player
    SET gold = gold - v_gold_required
    WHERE player_id = p_player_id;

    -- 执行升级：扣除卡牌数量，提升等级
    UPDATE ownership
    SET quantity = quantity - v_required_count,
        current_level = v_new_level
    WHERE player_id = p_player_id AND card_id = p_card_id;

    COMMIT;
END //

DELIMITER ;

/*==============================================================*/
/* 4. 含有视图的查询                                             */
/* 功能：查询玩家卡牌收藏详情                                    */
/* 视图包含：玩家昵称、卡牌名称、卡牌稀有度、当前等级、         */
/*           拥有数量、圣水消耗、解锁竞技场                      */
/*==============================================================*/

CREATE VIEW v_player_card_collection AS
SELECT
    p.player_id,
    p.nickname AS player_nickname,
    c.card_id,
    c.card_name,
    cr.rarity_name,
    o.current_level,
    o.quantity,
    c.elixir_cost,
    c.unlock_arena
FROM
    ownership o
    JOIN player p ON o.player_id = p.player_id
    JOIN card c ON o.card_id = c.card_id
    JOIN card_rarity cr ON c.rarity_id = cr.rarity_id;

/*==============================================================*/
/* 5. 聚合查询                                                   */
/* 功能：统计每个玩家拥有各稀有度卡牌的数量和总数量              */
/*==============================================================*/

-- 5.1 统计每个玩家拥有各稀有度卡牌的数量
SELECT
    p.player_id,
    p.nickname,
    cr.rarity_name,
    COUNT(*) AS card_count,
    SUM(o.quantity) AS total_quantity
FROM
    ownership o
    JOIN player p ON o.player_id = p.player_id
    JOIN card c ON o.card_id = c.card_id
    JOIN card_rarity cr ON c.rarity_id = cr.rarity_id
GROUP BY
    p.player_id, p.nickname, cr.rarity_name
ORDER BY
    p.player_id, cr.rarity_name;

-- 5.2 统计每个玩家拥有的卡牌种类数和总数量
SELECT
    p.player_id,
    p.nickname,
    COUNT(DISTINCT o.card_id) AS card_types,
    SUM(o.quantity) AS total_quantity
FROM
    ownership o
    JOIN player p ON o.player_id = p.player_id
GROUP BY
    p.player_id, p.nickname
ORDER BY
    total_quantity DESC;

-- 5.3 统计每种稀有度的卡牌被多少玩家拥有
SELECT
    cr.rarity_name,
    c.card_name,
    COUNT(DISTINCT o.player_id) AS player_count,
    SUM(o.quantity) AS total_quantity
FROM
    ownership o
    JOIN card c ON o.card_id = c.card_id
    JOIN card_rarity cr ON c.rarity_id = cr.rarity_id
GROUP BY
    cr.rarity_name, c.card_name
ORDER BY
    cr.rarity_name, player_count DESC;


/*==============================================================*/
/* 测试用例                                                      */
/*==============================================================*/

/*==============================================================*/
/* 1. 事务删除测试用例                                           */
/*==============================================================*/

-- 正常测试：删除玩家 3（新手玩家）
-- 注意：执行前请确认玩家 3 存在
-- CALL sp_delete_player(3);

-- 验证删除结果
-- SELECT * FROM player WHERE player_id = 3;
-- SELECT * FROM ownership WHERE player_id = 3;

-- 异常测试：删除不存在的玩家
-- CALL sp_delete_player(999);

/*==============================================================*/
/* 2. 触发器测试用例                                             */
/*==============================================================*/

-- 正常测试：插入合法数据
-- INSERT INTO ownership (card_id, player_id, current_level, quantity) VALUES (1, 3, 3, 10);

-- 异常测试：quantity <= 0
-- INSERT INTO ownership (card_id, player_id, current_level, quantity) VALUES (2, 3, 1, 0);

-- 异常测试：current_level < 1
-- INSERT INTO ownership (card_id, player_id, current_level, quantity) VALUES (2, 3, 0, 5);

-- 异常测试：重复添加（由联合主键保证，会报主键冲突错误）
-- INSERT INTO ownership (card_id, player_id, current_level, quantity) VALUES (1, 1, 1, 1);

/*==============================================================*/
/* 3. 存储过程测试用例                                           */
/*==============================================================*/

-- 正常测试：玩家 1 升级卡牌 1（骑士）
-- 注意：执行前请确认玩家 1 拥有足够的金币和卡牌数量
-- CALL sp_upgrade_card(1, 1);

-- 验证升级结果
-- SELECT * FROM ownership WHERE player_id = 1 AND card_id = 1;
-- SELECT * FROM player WHERE player_id = 1;

-- 异常测试：玩家不存在
-- CALL sp_upgrade_card(999, 1);

-- 异常测试：卡牌不存在
-- CALL sp_upgrade_card(1, 999);

-- 异常测试：玩家未拥有该卡牌
-- CALL sp_upgrade_card(3, 5);

-- 异常测试：卡牌数量不足
-- 注意：需要选择一个数量不足的玩家和卡牌组合
-- CALL sp_upgrade_card(3, 1);

-- 异常测试：金币不足
-- 注意：需要选择一个金币不足的玩家
-- CALL sp_upgrade_card(3, 1);

/*==============================================================*/
/* 4. 视图测试用例                                               */
/*==============================================================*/

-- 查询所有玩家的卡牌收藏
-- SELECT * FROM v_player_card_collection;

-- 查询特定玩家的卡牌收藏
-- SELECT * FROM v_player_card_collection WHERE player_id = 1;

-- 查询特定稀有度的卡牌
-- SELECT * FROM v_player_card_collection WHERE rarity_name = '史诗';

-- 查询特定等级的卡牌
-- SELECT * FROM v_player_card_collection WHERE current_level >= 8;

/*==============================================================*/
/* 5. 聚合查询测试用例                                           */
/*==============================================================*/

-- 统计每个玩家拥有各稀有度卡牌的数量（已在上面定义）
-- 直接执行 5.1, 5.2, 5.3 的查询即可

-- 额外聚合查询示例：统计宝箱掉落的卡牌分布
SELECT
    ch.chest_name,
    cr.rarity_name,
    COUNT(*) AS drop_count,
    SUM(cd.quantity) AS total_quantity
FROM
    chest_drop cd
    JOIN chest ch ON cd.chest_level = ch.chest_level
    JOIN card c ON cd.card_id = c.card_id
    JOIN card_rarity cr ON c.rarity_id = cr.rarity_id
GROUP BY
    ch.chest_level, ch.chest_name, cr.rarity_name
ORDER BY
    ch.chest_level, cr.rarity_name;
