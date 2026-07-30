/*==============================================================*/
/* DBMS name:      MySQL 5.0                                    */
/* Created on:     2026/5/7 0:04:57                             */
/*==============================================================*/


drop table if exists building;

drop table if exists card_rarity;

drop table if exists chest;

drop table if exists chest_drop;

drop table if exists chest_drop2;

drop table if exists chest_drop3;

drop table if exists ownership;

drop table if exists ownership2;

drop table if exists ownership3;

drop table if exists player;

drop table if exists spell;

drop table if exists troop;

drop table if exists upgrade_rule;

/*==============================================================*/
/* Table: building                                              */
/*==============================================================*/
create table building
(
   card_id              int not null,
   rarity_id            varchar(64) not null,
   card_name            char(64) not null,
   elixir_cost          int not null,
   unlock_arena         int not null,
   lifetime             decimal(3,3) not null,
   hit_points           int not null,
   producible           bool default 0,
   primary key (card_id)
);

/*==============================================================*/
/* Table: card_rarity                                           */
/*==============================================================*/
create table card_rarity
(
   rarity_id            varchar(64) not null,
   rarity_name          varchar(64) not null,
   primary key (rarity_id)
);

/*==============================================================*/
/* Table: chest                                                 */
/*==============================================================*/
create table chest
(
   chest_level          int not null,
   upgrade_rate         float not null,
   primary key (chest_level)
);

/*==============================================================*/
/* Table: chest_drop                                            */
/*==============================================================*/
create table chest_drop
(
   car_card_id          int not null,
   che_chest_level      int not null,
   chest_level          int,
   card_id              int,
   upgrade_rate         float,
   quantity             int default 1,
   primary key (car_card_id, che_chest_level)
);

/*==============================================================*/
/* Table: chest_drop2                                           */
/*==============================================================*/
create table chest_drop2
(
   car_card_id          int not null,
   che_chest_level      int not null,
   chest_level          int,
   card_id              int,
   upgrade_rate         float,
   quantity             int default 1,
   primary key (car_card_id, che_chest_level)
);

/*==============================================================*/
/* Table: chest_drop3                                           */
/*==============================================================*/
create table chest_drop3
(
   car_card_id          int not null,
   che_chest_level      int not null,
   chest_level          int,
   card_id              int,
   upgrade_rate         float,
   quantity             int default 1,
   primary key (car_card_id, che_chest_level)
);

/*==============================================================*/
/* Table: ownership                                             */
/*==============================================================*/
create table ownership
(
   car_card_id          int not null,
   pla_player_id        int not null,
   card_id              int not null,
   current_level        int not null default 1,
   quantity             int not null default 1,
   player_id            int not null,
   primary key (car_card_id, pla_player_id)
);

/*==============================================================*/
/* Table: ownership2                                            */
/*==============================================================*/
create table ownership2
(
   car_card_id          int not null,
   pla_player_id        int not null,
   card_id              int not null,
   current_level        int not null default 1,
   quantity             int not null default 1,
   player_id            int not null,
   primary key (car_card_id, pla_player_id)
);

/*==============================================================*/
/* Table: ownership3                                            */
/*==============================================================*/
create table ownership3
(
   car_card_id          int not null,
   pla_player_id        int not null,
   card_id              int not null,
   current_level        int not null default 1,
   quantity             int not null default 1,
   player_id            int not null,
   primary key (car_card_id, pla_player_id)
);

/*==============================================================*/
/* Table: player                                                */
/*==============================================================*/
create table player
(
   player_id            int not null,
   nickname             varchar(64),
   trophies             int default 0,
   arena                int default 0,
   gold                 int default 1000,
   gems                 int default 100,
   last_login           datetime,
   primary key (player_id)
);

/*==============================================================*/
/* Table: spell                                                 */
/*==============================================================*/
create table spell
(
   card_id              int not null,
   rarity_id            varchar(64) not null,
   card_name            char(64) not null,
   elixir_cost          int not null,
   unlock_arena         int not null,
   radius               float not null,
   duration             decimal(3,3) not null comment 's-ms',
   damage               int not null,
   primary key (card_id)
);

/*==============================================================*/
/* Table: troop                                                 */
/*==============================================================*/
create table troop
(
   card_id              int not null,
   rarity_id            varchar(64) not null,
   card_name            char(64) not null,
   elixir_cost          int not null,
   unlock_arena         int not null,
   hit_points           int not null,
   damage               int not null,
   attack_speed         float not null,
   targets_air          bool default 0,
   primary key (card_id)
);

/*==============================================================*/
/* Table: upgrade_rule                                          */
/*==============================================================*/
create table upgrade_rule
(
   level_number         int not null,
   rarity_id            varchar(64) not null,
   required_count       int not null,
   gold_required        int not null,
   primary key (level_number)
);

alter table building add constraint FK_Relationship_4 foreign key (rarity_id)
      references card_rarity (rarity_id) on delete restrict on update restrict;

alter table chest_drop add constraint FK_chest_drop foreign key (che_chest_level)
      references chest (chest_level) on delete restrict on update restrict;

alter table chest_drop add constraint FK_chest_drop2 foreign key (car_card_id)
      references spell (card_id) on delete restrict on update restrict;

alter table chest_drop2 add constraint FK_chest_drop3 foreign key (car_card_id)
      references troop (card_id) on delete restrict on update restrict;

alter table chest_drop2 add constraint FK_chest_drop4 foreign key (che_chest_level)
      references chest (chest_level) on delete restrict on update restrict;

alter table chest_drop3 add constraint FK_chest_drop5 foreign key (car_card_id)
      references building (card_id) on delete restrict on update restrict;

alter table chest_drop3 add constraint FK_chest_drop6 foreign key (che_chest_level)
      references chest (chest_level) on delete restrict on update restrict;

alter table ownership add constraint FK_ownership foreign key (pla_player_id)
      references player (player_id) on delete restrict on update restrict;

alter table ownership add constraint FK_ownership2 foreign key (car_card_id)
      references spell (card_id) on delete restrict on update restrict;

alter table ownership2 add constraint FK_ownership3 foreign key (car_card_id)
      references troop (card_id) on delete restrict on update restrict;

alter table ownership2 add constraint FK_ownership4 foreign key (pla_player_id)
      references player (player_id) on delete restrict on update restrict;

alter table ownership3 add constraint FK_ownership5 foreign key (car_card_id)
      references building (card_id) on delete restrict on update restrict;

alter table ownership3 add constraint FK_ownership6 foreign key (pla_player_id)
      references player (player_id) on delete restrict on update restrict;

alter table spell add constraint FK_Relationship_2 foreign key (rarity_id)
      references card_rarity (rarity_id) on delete restrict on update restrict;

alter table troop add constraint FK_Relationship_3 foreign key (rarity_id)
      references card_rarity (rarity_id) on delete restrict on update restrict;

alter table upgrade_rule add constraint FK_Relationship_1 foreign key (rarity_id)
      references card_rarity (rarity_id) on delete restrict on update restrict;

