import asyncio
import os

from dotenv import load_dotenv
from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes

from database import async_session
from graph import add_edge, add_node, get_node_by_label, get_stats, search_nodes

load_dotenv()

BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "")


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text(
        "Slobodan3000 — Neural Knowledge Graph\n\n"
        "Commands:\n"
        "/learn <text> — add a concept node\n"
        "/connect <node1> | <node2> — connect two concepts\n"
        "/query <text> — find related concepts\n"
        "/status — graph stats"
    )


async def learn(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not context.args:
        await update.message.reply_text("Usage: /learn <concept>")
        return

    label = " ".join(context.args)
    async with async_session() as session:
        existing = await get_node_by_label(session, label)
        if existing:
            await update.message.reply_text(f"Node '{label}' already exists (id={existing.id}).")
            return
        node = await add_node(session, label=label, type="text", content=label)
        await update.message.reply_text(f"Learned: '{node.label}' (id={node.id})")


async def connect(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not context.args or "|" not in " ".join(context.args):
        await update.message.reply_text("Usage: /connect <concept1> | <concept2>")
        return

    text = " ".join(context.args)
    parts = [p.strip() for p in text.split("|", 1)]
    if len(parts) != 2 or not parts[0] or not parts[1]:
        await update.message.reply_text("Usage: /connect <concept1> | <concept2>")
        return

    async with async_session() as session:
        source = await get_node_by_label(session, parts[0])
        target = await get_node_by_label(session, parts[1])
        if not source:
            await update.message.reply_text(f"Node '{parts[0]}' not found. Use /learn first.")
            return
        if not target:
            await update.message.reply_text(f"Node '{parts[1]}' not found. Use /learn first.")
            return
        edge = await add_edge(session, source_id=source.id, target_id=target.id)
        await update.message.reply_text(
            f"Connected: '{source.label}' -> '{target.label}' (weight={edge.weight:.2f})"
        )


async def query(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not context.args:
        await update.message.reply_text("Usage: /query <text>")
        return

    text = " ".join(context.args)
    async with async_session() as session:
        nodes = await search_nodes(session, text)
        if not nodes:
            await update.message.reply_text("No matching concepts found.")
            return
        lines = [f"- {n.label} (id={n.id}, type={n.type})" for n in nodes[:10]]
        await update.message.reply_text("Related concepts:\n" + "\n".join(lines))


async def status(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    async with async_session() as session:
        stats = await get_stats(session)
        await update.message.reply_text(
            f"Graph Stats:\n"
            f"  Nodes: {stats['node_count']}\n"
            f"  Edges: {stats['edge_count']}"
        )


def main() -> None:
    if not BOT_TOKEN:
        print("Error: TELEGRAM_BOT_TOKEN not set in environment")
        return

    app = Application.builder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("learn", learn))
    app.add_handler(CommandHandler("connect", connect))
    app.add_handler(CommandHandler("query", query))
    app.add_handler(CommandHandler("status", status))

    print("Slobodan3000 bot starting...")
    app.run_polling()


if __name__ == "__main__":
    main()
