"""Execution context definition."""

from dataclasses import dataclass

from custom_tcg.rebuild.interface import (
    IAction,
    ICard,
    IExecutionContext,
    IPlayer,
)


@dataclass
class ExecutionContext(IExecutionContext):
    """Match context for an action."""

    player: IPlayer
    process: ICard
    ready: list[IAction]
    choices: list[IAction]
    players: list[IPlayer]
