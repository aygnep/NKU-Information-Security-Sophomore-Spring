from flask import Flask, flash, redirect, render_template, request, url_for
import pymysql

from config import SECRET_KEY
from db import call_procedure, check_connection, execute, fetch_all


app = Flask(__name__)
app.secret_key = SECRET_KEY


def get_error_message(error):
    if isinstance(error, pymysql.MySQLError) and error.args:
        return str(error.args[-1])
    return str(error)


def fetch_players():
    return fetch_all(
        """
        SELECT player_id, nickname, trophies, arena, gold, gems
        FROM player
        ORDER BY player_id
        """
    )


def fetch_cards():
    return fetch_all(
        """
        SELECT card_id, card_name, card_type, rarity_id
        FROM card
        ORDER BY card_id
        """
    )


@app.route("/")
def index():
    db_status = "连接成功"
    db_error = None
    try:
        check_connection()
    except pymysql.MySQLError as error:
        db_status = "连接失败"
        db_error = get_error_message(error)

    return render_template("index.html", db_status=db_status, db_error=db_error)


@app.route("/collection", methods=["GET", "POST"])
def collection():
    player_id = request.form.get("player_id", "").strip()
    rows = []

    try:
        if player_id:
            rows = fetch_all(
                """
                SELECT *
                FROM v_player_card_collection
                WHERE player_id = %s
                ORDER BY card_id
                """,
                (player_id,),
            )
        else:
            rows = fetch_all(
                """
                SELECT *
                FROM v_player_card_collection
                ORDER BY player_id, card_id
                """
            )
    except pymysql.MySQLError as error:
        flash(get_error_message(error), "error")

    return render_template(
        "collection.html",
        rows=rows,
        player_id=player_id,
        players=fetch_players_safe(),
    )


@app.route("/ownership/add", methods=["GET", "POST"])
def ownership_add():
    if request.method == "POST":
        card_id = request.form.get("card_id", "").strip()
        player_id = request.form.get("player_id", "").strip()
        current_level = request.form.get("current_level", "").strip()
        quantity = request.form.get("quantity", "").strip()

        try:
            execute(
                """
                INSERT INTO ownership (card_id, player_id, current_level, quantity)
                VALUES (%s, %s, %s, %s)
                """,
                (card_id, player_id, current_level, quantity),
            )
            flash("添加成功：触发器检查通过，已写入 ownership 表。", "success")
            return redirect(url_for("ownership_add"))
        except pymysql.MySQLError as error:
            flash(get_error_message(error), "error")

    return render_template(
        "ownership_add.html",
        players=fetch_players_safe(),
        cards=fetch_cards_safe(),
    )


@app.route("/upgrade", methods=["GET", "POST"])
def upgrade():
    if request.method == "POST":
        player_id = request.form.get("player_id", "").strip()
        card_id = request.form.get("card_id", "").strip()

        try:
            call_procedure("sp_upgrade_card", (player_id, card_id))
            flash("升级成功：已通过存储过程扣除金币和卡牌数量。", "success")
            return redirect(url_for("upgrade"))
        except pymysql.MySQLError as error:
            flash(get_error_message(error), "error")

    return render_template(
        "upgrade.html",
        players=fetch_players_safe(),
        cards=fetch_cards_safe(),
    )


@app.route("/player/delete", methods=["GET", "POST"])
def delete_player():
    if request.method == "POST":
        player_id = request.form.get("player_id", "").strip()

        try:
            call_procedure("sp_delete_player", (player_id,))
            flash("删除成功：事务已提交，玩家和拥有卡牌记录已删除。", "success")
            return redirect(url_for("delete_player"))
        except pymysql.MySQLError as error:
            flash(get_error_message(error), "error")

    return render_template("delete_player.html", players=fetch_players_safe())


@app.route("/statistics")
def statistics():
    rows = []
    try:
        rows = fetch_all(
            """
            SELECT
                p.player_id,
                p.nickname,
                cr.rarity_name,
                COUNT(*) AS card_count,
                SUM(o.quantity) AS total_quantity
            FROM ownership o
                JOIN player p ON o.player_id = p.player_id
                JOIN card c ON o.card_id = c.card_id
                JOIN card_rarity cr ON c.rarity_id = cr.rarity_id
            GROUP BY p.player_id, p.nickname, cr.rarity_name
            ORDER BY p.player_id, cr.rarity_name
            """
        )
    except pymysql.MySQLError as error:
        flash(get_error_message(error), "error")

    return render_template("statistics.html", rows=rows)


def fetch_players_safe():
    try:
        return fetch_players()
    except pymysql.MySQLError:
        return []


def fetch_cards_safe():
    try:
        return fetch_cards()
    except pymysql.MySQLError:
        return []


if __name__ == "__main__":
    app.run(debug=True)
